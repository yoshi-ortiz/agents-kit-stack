#!/usr/bin/env python3
"""A proposed upgrade of the board: the agent writes it, the owner accepts or rejects it in the app's After view.

It is a list of edit commands, so nothing changes until it is accepted, and accepting is one Undo.

  proposal.py propose "what it does" '[["place_card", {"card": "role:Owner", "x": 1, "y": 2}]]'
  proposal.py show | accept | reject
"""
import json
import shutil
import sys
import tempfile
import threading
import time
from pathlib import Path

import runbooks as rb
import runbooks_cmd as cmd

FILE = ".harness/.locks/proposal.json"  # ignored by git
COPIED = ("skills", "context", ".harness", "GLOSSARY.md", "AGENTS.md", "README.md")
_preview = {}
_build = threading.Lock()  # one builder of the preview copy; a second request waits for it and reads the same folder


def pending(root):
    try:
        return json.loads((Path(root) / FILE).read_text())
    except (OSError, ValueError):
        return None


def reject(root):
    with rb.locked(root, ["proposal.json"]):
        (Path(root) / FILE).unlink(missing_ok=True)


def _copy(root):
    folder = Path(tempfile.mkdtemp(prefix="runbooks-after-"))
    skip = shutil.ignore_patterns(".locks", "__pycache__", "vendor", "node_modules", ".git")
    for name in COPIED:
        source = Path(root) / name
        if source.is_dir():
            shutil.copytree(source, folder / name, ignore=skip)
        elif source.is_file():
            shutil.copy2(source, folder / name)
    return folder


def _apply(folder, steps):
    out = cmd.run(folder, "batch", {"steps": steps})
    if not out["ok"]:
        shutil.rmtree(folder, ignore_errors=True)
        raise ValueError(out["reason"])
    return folder


def steps_of(waiting):
    """The agent's steps, then the owner's amendments made while looking at After."""
    return list(waiting["steps"]) + list(waiting.get("amends", []))


def _save(root, note, steps, amends, redone=()):
    path = Path(root) / FILE
    path.parent.mkdir(parents=True, exist_ok=True)
    rb.atomic_write(path, json.dumps({"note": str(note)[:300], "steps": steps, "amends": amends, "redone": list(redone), "ts": time.time_ns()}))


def propose(root, note, steps):
    with rb.locked(root, ["proposal.json"]):  # the agent and the owner both write this file: one at a time, read and write together
        return _propose(root, note, steps)


def _propose(root, note, steps):
    old = pending(root)
    amends = list(old.get("amends", [])) if old else []
    try:
        shutil.rmtree(_apply(_copy(root), steps + amends), ignore_errors=True)  # the owner's edits stay when they still fit
    except ValueError:
        if not amends:
            raise
        amends = []
        shutil.rmtree(_apply(_copy(root), steps), ignore_errors=True)  # refused here, never saved
    _save(root, note, steps, amends)


def amend(root, name, args):
    with rb.locked(root, ["proposal.json"]):
        if name in ("undo", "redo"):
            return _walk(root, name)
        return _amend(root, name, args)


def undo_amend(root):
    return amend(root, "undo", {})


def redo_amend(root):
    return amend(root, "redo", {})


def _walk(root, name):
    """Undo and redo in After move along your own edits; the agent's steps stay."""
    waiting = pending(root)
    if not waiting:
        return {"ok": False, "reason": "no upgrade is waiting: edit your board"}
    amends, redone = list(waiting.get("amends", [])), list(waiting.get("redone", []))
    if name == "undo":
        if not amends:
            return {"ok": False, "reason": "nothing of yours to undo here"}
        redone.append(amends.pop())
    else:
        if not redone:
            return {"ok": False, "reason": "nothing to redo"}
        amends.append(redone.pop())
    _save(root, waiting["note"], waiting["steps"], amends, redone)
    try:
        preview(root)
    except ValueError as e:
        _save(root, waiting["note"], waiting["steps"], waiting.get("amends", []), waiting.get("redone", []))  # put it back
        return {"ok": False, "reason": str(e)}
    return {"ok": True, "reason": "", "diff": ""}


def _amend(root, name, args):
    """The owner edits while looking at After: the edit joins the proposal, shown in After at once and kept when it is accepted."""
    waiting = pending(root)
    if not waiting:
        return {"ok": False, "reason": "no upgrade is waiting: edit your board"}
    if name == "batch" or name not in cmd.COMMANDS:
        return {"ok": False, "reason": f"{name} is for your board, not for After"}
    amends = list(waiting.get("amends", [])) + [[name, dict(args)]]
    try:
        folder = preview(root)
    except ValueError as e:
        return {"ok": False, "reason": str(e)}
    with _build:  # your edit goes onto the copy After already shows: one command, not a new copy of the repo, so quick edits keep up with the hand
        out = cmd.run(folder, name, dict(args))
        if not out["ok"]:
            return {"ok": False, "reason": out["reason"]}
        _save(root, waiting["note"], waiting["steps"], amends)
        _preview["stamp"] = _stamp(root, pending(root))  # the copy now matches the saved proposal: nothing to rebuild
    return {"ok": True, "reason": "", "diff": ""}


def _stamp(root, waiting):
    return (str(root), waiting["ts"], tuple(sorted((str(p), p.stat().st_mtime_ns) for pattern in ("draft/*.csv", ".harness/*.csv", "skills/suite/*/*.md", "skills/*/*.md") for p in Path(root).glob(pattern))))


def preview(root):
    """A throwaway copy with the proposal applied to what is on disk now."""
    waiting = pending(root)
    if not waiting:
        raise ValueError("no upgrade is waiting")
    stamp = _stamp(root, waiting)
    with _build:
        if _preview.get("failed", (None,))[0] == stamp:
            raise ValueError(_preview["failed"][1])  # said once; the same look is not rebuilt
        if _preview.get("stamp") != stamp:
            old = _preview.get("old", [])
            keep = [_preview["folder"]] if _preview.get("folder") else []
            for gone in old:  # a copy is removed two builds late, so a request still reading the last one never loses it
                shutil.rmtree(gone, ignore_errors=True)
            _preview.clear()
            try:
                _preview.update(stamp=stamp, folder=_apply(_copy(root), steps_of(waiting)), old=keep)
            except ValueError as e:
                _preview.update(failed=(stamp, str(e)), old=keep)
                raise
        return _preview["folder"]


def stale(root):
    """Why the waiting proposal no longer fits your board, or '' when it fits (or none waits)."""
    if not pending(root):
        return ""
    try:
        preview(root)
    except ValueError as e:
        return str(e)
    return ""


def accept(root):
    with rb.locked(root, ["proposal.json"]):  # an edit that lands during the accept waits, then finds nothing to amend, instead of vanishing
        waiting = pending(root)
        if not waiting:
            return {"ok": False, "reason": "no upgrade is waiting"}
        out = cmd.run(root, "batch", {"steps": steps_of(waiting)})
        if out["ok"]:
            (Path(root) / FILE).unlink(missing_ok=True)
        return out


if __name__ == "__main__":
    root, args = Path(__file__).resolve().parents[3], sys.argv[1:]
    if args[:1] == ["propose"] and len(args) == 3:
        propose(root, args[1], json.loads(args[2]))
    elif args[:1] == ["accept"]:  # the tick, from a shell, when the app is in the way
        out = accept(root)
        print("accepted: one Undo in the app restores your board" if out["ok"] else "not accepted: " + out["reason"])
        sys.exit(0 if out["ok"] else 1)
    elif args[:1] == ["reject"]:
        reject(root)
    else:
        print(json.dumps(pending(root), indent=1))
