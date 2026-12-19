#!/usr/bin/env python3
"""Wait for an Antigravity ConversationService session to go idle (0 LLM tokens while waiting),
then print its final PLANNER_RESPONSE once. Stdlib only.
"""
import json
import os
import sys
import time
import urllib.request
from pathlib import Path

BRAIN = Path.home() / ".gemini/antigravity/brain"


def get_state(conv_id, addr, token, urlopen=urllib.request.urlopen):
    req = urllib.request.Request(
        f"http://{addr}/product.v1.ConversationService/GetConversation",
        data=json.dumps({"conversationId": conv_id}).encode(),
        headers={
            "Content-Type": "application/json",
            "Connect-Protocol-Version": "1",
            "x-antigravity-csrf-token": token,
        },
        method="POST",
    )
    with urlopen(req, timeout=10) as resp:
        return json.loads(resp.read().decode()).get("state", {}).get("runState", "")


def last_reply(conv_id, brain=BRAIN):
    path = Path(brain) / conv_id / ".system_generated/logs/transcript.jsonl"
    if not path.is_file():
        return ""
    reply = ""
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            continue
        if row.get("type") == "PLANNER_RESPONSE" and row.get("content"):
            reply = row["content"]
    return reply


def wait_idle(conv_id, fetch, sleep=time.sleep, interval=2.0, timeout=300.0):
    deadline = time.monotonic() + timeout
    while True:
        state = fetch(conv_id)
        if state == "RUN_STATE_IDLE":
            return state
        if time.monotonic() >= deadline:
            return state or "TIMEOUT"
        sleep(interval)


def create_conversation(project_id, title, prompt, addr, token, model="pro", urlopen=urllib.request.urlopen):
    payload = {
        "projectId": project_id,
        "title": title,
        "model": model,
        "prompt": [{"text": prompt}],
    }
    req = urllib.request.Request(
        f"http://{addr}/product.v1.ConversationService/CreateConversation",
        data=json.dumps(payload).encode(),
        headers={
            "Content-Type": "application/json",
            "Connect-Protocol-Version": "1",
            "x-antigravity-csrf-token": token,
        },
        method="POST",
    )
    with urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode()).get("conversation", {}).get("id", "")


def list_open(project_id, addr, token, urlopen=urllib.request.urlopen):
    """[(id, title, runState)] of the project's open top-level conversations."""
    req = urllib.request.Request(
        f"http://{addr}/product.v1.ConversationService/ListConversations",
        data=json.dumps({"projectId": project_id, "pageSize": 20}).encode(),
        headers={"Content-Type": "application/json", "Connect-Protocol-Version": "1", "x-antigravity-csrf-token": token},
        method="POST",
    )
    with urlopen(req, timeout=15) as resp:
        rows = json.loads(resp.read().decode()).get("conversations", [])
    return [(c["id"], c.get("annotations", {}).get("title", ""), c.get("state", {}).get("runState", "")) for c in rows]


def dispatch(project_id, title, prompt, addr, token, model="pro", timeout=600.0,
             create=None, fetch=None, read_reply=None, sleep=time.sleep, new=False, existing=None):
    """Create a cross-project conversation, wait at 0 LLM tokens until idle, and return (conv_id, reply).

    Reuse before spawn: a project that already has open threads refuses a new one unless `new` is set (owner facepalm 2026-12-18)."""
    if not new:
        rows = (existing or (lambda: list_open(project_id, addr, token)))()
        if rows:
            return "", "EXISTING THREADS (coach one, or rerun with --new):\n" + "\n".join(f"- {i} {t!r} {s}" for i, t, s in rows)
    create = create or (lambda: create_conversation(project_id, title, prompt, addr, token, model=model))
    fetch = fetch or (lambda cid: get_state(cid, addr, token))
    read_reply = read_reply or last_reply
    conv_id = create()
    if not conv_id:
        return "", ""
    print(f"dispatched: {conv_id}", flush=True)
    state = wait_idle(conv_id, fetch, sleep=sleep, timeout=timeout)
    if state != "RUN_STATE_IDLE":
        return conv_id, f"TIMEOUT ({state})"
    return conv_id, read_reply(conv_id)


def main(argv):
    addr = os.environ.get("ANTIGRAVITY_LS_ADDRESS", "")
    token = os.environ.get("ANTIGRAVITY_CSRF_TOKEN", "")
    if not addr or not token:
        print("missing ANTIGRAVITY_LS_ADDRESS or ANTIGRAVITY_CSRF_TOKEN", file=sys.stderr)
        return 2
    if argv and argv[0] == "dispatch":
        new = "--new" in argv
        argv = [a for a in argv if a != "--new"]
        if len(argv) not in (4, 5):
            print("usage: agy_wait.py dispatch [--new] <project_id> <title> <prompt_file> [model]", file=sys.stderr)
            return 2
        project_id, title, prompt_file = argv[1], argv[2], argv[3]
        model = argv[4] if len(argv) == 5 else "pro"
        prompt = Path(prompt_file).read_text(encoding="utf-8")
        conv_id, reply = dispatch(project_id, title, prompt, addr, token, model=model, new=new)
        if not conv_id:
            print(reply or "failed to create conversation", file=sys.stderr)
            return 1
        print(reply if reply else f"{conv_id}: idle (no PLANNER_RESPONSE found)")
        return 0 if not reply.startswith("TIMEOUT") else 1
    if len(argv) != 1:
        print("usage: agy_wait.py <conversation_id> | dispatch <project_id> <title> <prompt_file> [model]", file=sys.stderr)
        return 2
    conv_id = argv[0]
    state = wait_idle(conv_id, lambda cid: get_state(cid, addr, token))
    if state != "RUN_STATE_IDLE":
        print(f"timeout waiting for {conv_id} (last state: {state})", file=sys.stderr)
        return 1
    reply = last_reply(conv_id)
    print(reply if reply else f"{conv_id}: idle (no PLANNER_RESPONSE found)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
