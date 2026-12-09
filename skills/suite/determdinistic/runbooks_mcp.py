#!/usr/bin/env python3
"""Stdio MCP server for the runbooks: the editor's own commands, minus what the spec keeps from agents.

No delete_runbook, and no rewriting of text inside a fence. Nothing is committed.
"""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import runbooks as rb  # noqa: E402
import runbooks_cmd as cmd  # noqa: E402

S = {"type": "string"}
METHOD = {"type": "string", "description": "method key from get_graph, as runbook--method"}


def tool(name, description, required=(), /, **props):
    return {"name": name, "description": description, "inputSchema": {"type": "object", "properties": props, "required": list(required)}}


TOOLS = [
    tool("get_graph", "Runbooks, their methods, hand-offs and card positions."),
    tool("get_method", "One method's trigger, done line, prose and code.", ["method"], method=METHOD),
    tool("lint", "Methods missing a trigger, mission or done line."),
    tool("create_runbook", "New runbook file.", ["title"], title=S),
    tool("rename_runbook", "Change a runbook's title; its file name stays.", ["runbook", "title"], runbook=S, title=S),
    tool("create_method", "Add a method to a runbook.", ["runbook", "name"], runbook=S, name=S),
    tool("rename_method", "Rename a method and rewrite every link to it.", ["method", "name"], method=METHOD, name=S),
    tool("delete_method", "Delete a method.", ["method"], method=METHOD),
    tool("move_method", "Move or reorder a method.", ["method", "runbook"], method=METHOD, runbook=S, after=METHOD),
    tool("set_noul", "Set Trigger or Done when.", ["method", "field", "value"], method=METHOD, field={"type": "string", "enum": ["Trigger", "Done when"]}, value=S),
    tool("set_section", "Replace a method's prose.", ["method", "value"], method=METHOD, value=S),
    tool("link", "Add a hand-off.", ["method", "to"], method=METHOD, to=METHOD),
    tool("unlink", "Remove a hand-off.", ["method", "to"], method=METHOD, to=METHOD),
    tool("place", "Move cards; layout only.", ["items"], items={"type": "array", "items": {"type": "object"}}),
    tool("put_shape", "Draw or change a section, sticky note or ink stroke on the board.", ["id", "kind", "x", "y"], id=S, kind=S, x={"type": "integer"}, y={"type": "integer"}, w={"type": "integer"}, h={"type": "integer"}, label=S),
    tool("delete_shape", "Remove a drawing from the board.", ["id"], id=S),
    tool("set_behavior", "Reword a behavior rule or bind it to a method.", ["id", "field", "value"], id=S, field={"type": "string", "enum": ["outcome", "when", "then", "method"]}, value=S),
    tool("get_behaviors", "Behavior rules with derived evidence level and last log."),
    tool("add_block", "Add an empty entity, noul, spec or gate block.", ["id", "kind", "x", "y"], id=S, kind=S, x={"type": "integer"}, y={"type": "integer"}),
    tool("edit_row", "Edit a block, craft, role or behavior.", ["table", "key", "field", "value"], table=S, key=S, field=S, value=S),
    tool("wire", "Connect a block to a block or method; again to disconnect.", ["id", "to"], id=S, to=S),
    tool("propose", "Propose edit commands for the owner to accept or reject in the app; nothing changes until accepted.", ["note", "steps"], note=S, steps={"type": "array"}),
    tool("get_comments", "Open comments on the map; tag filters, for example agent.", tag=S),
    tool("add_comment", "Comment on a node.", ["target", "text"], target=S, text=S),
    tool("resolve_comment", "Close a comment you acted on.", ["id"], id=S, note=S),
    tool("undo", "Undo your own last edit."),
    tool("redo", "Redo the last undone edit."),
]


def files(root):
    return [rb.parse(p, p.relative_to(root).as_posix()) for p in rb.sources(root)]


def call(root, name, args):
    """(text, is_error)"""
    if name not in {t["name"] for t in TOOLS}:
        return f"no tool {name}", True
    if name == "get_graph":
        return json.dumps({"runbooks": [{"runbook": f["slug"], "title": f["title"], "methods": [{"method": f"{f['slug']}--{m['slug']}", "name": m["name"],
                                        "links": [u for _, u in m["links"]]} for m in f["methods"]]} for f in files(root)], "positions": rb.read_layout(root)}), False
    if name == "get_behaviors":
        import behaviors
        return json.dumps(behaviors.build(root)), False
    if name in ("get_comments", "add_comment", "resolve_comment"):
        import comments
        try:
            if name == "add_comment":
                return comments.add(root, "agent", args["target"], args["text"]), False
            if name == "resolve_comment":
                comments.resolve(root, "agent", args["id"], args.get("note", ""))
                return "resolved", False
        except (KeyError, ValueError) as e:
            return str(e), True
        return json.dumps(comments.open_(root, args.get("tag"))), False
    if name == "propose":
        import proposal
        try:
            proposal.propose(root, args["note"], args["steps"])
        except (KeyError, ValueError, TypeError) as e:
            return str(e), True
        return "waiting for the owner", False
    if name == "lint":
        return json.dumps([{"method": f"{f['slug']}--{m['slug']}", "missing": m["missing"]} for f in files(root) for m in f["methods"] if m["missing"]]), False
    if name == "get_method":
        for f in files(root):
            for m in f["methods"]:
                if f"{f['slug']}--{m['slug']}" == args.get("method"):
                    return json.dumps({k: m[k] for k in ("name", "trigger", "done", "prose_text", "gates", "csvs", "flows")}), False
        return "no such method", True
    if name == "set_section":
        if args.get("kind", "text") != "text":
            return "agents may not rewrite text inside a fence", True
        args = {**args, "kind": "text"}
    out = cmd.run(root, name, args, actor="agent")
    return (out["diff"] or "no change", False) if out["ok"] else (out["reason"], True)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--root", default=str(HERE.parents[2]))
    root = Path(ap.parse_args().root).resolve()
    for line in sys.stdin:
        try:
            msg = json.loads(line)
        except ValueError:
            continue
        if "id" not in msg:
            continue
        method, params = msg.get("method"), msg.get("params") or {}
        reply = {"jsonrpc": "2.0", "id": msg["id"]}
        if method == "initialize":
            reply["result"] = {"protocolVersion": params.get("protocolVersion", "2025-06-18"), "capabilities": {"tools": {}},
                               "serverInfo": {"name": "runbooks", "version": "1"}}
        elif method == "tools/list":
            reply["result"] = {"tools": TOOLS}
        elif method == "tools/call":
            text, bad = call(root, params.get("name"), params.get("arguments") or {})
            reply["result"] = {"content": [{"type": "text", "text": text}], "isError": bad}
        elif method == "ping":
            reply["result"] = {}
        else:
            reply["error"] = {"code": -32601, "message": "unknown method"}
        print(json.dumps(reply), flush=True)


if __name__ == "__main__":
    main()
