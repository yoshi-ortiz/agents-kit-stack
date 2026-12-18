"""pits: where a session's tokens went, Pareto first, from Claude or Codex JSONL, at $0.

`python3 scripts/pits.py [--no-record] <transcript.jsonl>...` prints one block per session and appends a row per session to
.harness/pits.jsonl (unless `--no-record`), the attempt ledger: rerun after a runbook change, keep the change only if the numbers drop.
"""
import json
import re
import subprocess
import sys
import time
import tomllib
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).absolute().parent))
import contracts  # noqa: E402  the rules, their fixes and the role spec live there
import spend  # noqa: E402  the ledger this script appends to
import watch  # noqa: E402  automatic session pushback and repeat-breach logging

LEDGER = spend.LEDGER
PUSHBACK_LEDGER = ".harness/pushback"  # a folder: one file per session


CONTEXT_CAP = contracts.context_cap("cto")  # the role spec's cap; contracts.py reads it per role
PEER = ("cross-session-message", "Another Claude session sent")
CHILD = ("side-sessions-event", "finished a turn", "[Subagent hand-back]")  # a background subagent's report
# The suite's own rails print `FAIL: <module>:` too; a safety gate is the campus's own check.
SUITE = {"babysitter", "burndown", "catalog", "devenv", "domains", "gate", "git", "goals", "guardrail", "index",
         "loop", "mcp", "scaffold", "shots", "splendor", "stage0", "tanks", "verify", "ledger", "pits"}
GATE = re.compile(r"FAIL: ([A-Za-z][\w-]*): ([^\"\\]*)")  # `FAIL: <gate>: <missing evidence>`
# A line of the first prompt opens with the chain role (a CTO's may follow the "Background" its starter adds);
# a quote mid-line ("the owner typed CEO shot") is not one.
ROLE = re.compile(r"^\s*(?:/?loop\s+)*(ceo shot|shot:|cto:|shot\b)", re.M)  # the owner opens a cold CEO with `shot ROADMAP.md`
EXPLICIT_ROLE = re.compile(r"^\s*you are (?:the )?(?:(?:sole|active|campus|elephant)\s+)*(ceo|cto|goldfish)\b", re.I | re.M)
REFUSED = ("refus", "propose the session instead")  # how hosts word a start they will not make
TAGS = re.compile(r"<system-reminder>.*?</system-reminder>|<[^>]+>", re.S)
BUILD = re.compile(r"\bgit\b[^|;&]*\b(merge|commit|push|rebase|cherry-pick)\b(?![-\w])")  # not merge-base  # the CTO's work, not the CEO's
FIRST = re.compile(r"(?:- (\w+): )?first: load (/[\w:-]+)")  # `bigbang brief` names, per role, a skill to keep on for the shot
SHARPEN = ("raw evidence:", "outside check:")  # sharpen's answers 2 and 4, labelled in every goldfish brief


def trigger(text):
    return "child" if re.search(r"^Message Type: (?:MESSAGE|FINAL_ANSWER)\s*\nTask name:.*\nSender:.*\nPayload:", text, re.M) or any(c in text for c in CHILD) else "peer" if "<codex_delegation>" in text or any(p in text for p in PEER) else "owner"


def words(text):
    return {w for w in re.findall(r"[a-z]{4,}", text.lower())}


def codex_result(body):
    """Decode only structured tool results; arbitrary text is never a successful start."""
    if isinstance(body, str):
        try:
            body = json.loads(body)
        except (ValueError, TypeError):
            return []
    if not isinstance(body, dict) or body.get("isError"):
        return []
    entries = body.get("content")
    if entries is None:
        return [body]
    if not isinstance(entries, list):
        return []
    decoded = []
    for entry in entries:
        if not isinstance(entry, dict) or not isinstance(entry.get("text"), str):
            continue
        try:
            value = json.loads(entry["text"])
        except ValueError:
            continue
        if isinstance(value, dict):
            decoded.append(value)
    return decoded


def command_text(command):
    if isinstance(command, str):
        return command
    if not isinstance(command, list) or not all(isinstance(x, str) for x in command):
        return ""
    if len(command) >= 3 and command[-2] in ("-c", "-lc"):
        return command[-1]
    return " ".join(command)


CODEX_THREAD_TOOLS = ("create_thread", "wait_threads", "list_threads")


def transcript_rows(rows):
    """Adapt Codex response items to the shared message/tool reader; usage stays separate."""
    messages = any(r.get("type") == "response_item" and r.get("payload", {}).get("type") == "message"
                   and r["payload"].get("role") == "user" for r in rows)
    completed, matched_lifecycle = set(), set()
    lifecycle = [((r.get("payload") or {}).get("item") or {}) for r in rows
                 if (r.get("payload") or {}).get("type") == "item_completed"]
    native_paths = {str((r.get("payload") or {}).get("item", {}).get("agent_path", "")) for r in rows
                    if (r.get("payload") or {}).get("item", {}).get("type") == "SubAgentActivity"
                    and (r.get("payload") or {}).get("item", {}).get("kind") == "started"}
    native_calls = {}
    for r in rows:
        q = r.get("payload") or {}
        if r.get("type") == "response_item" and q.get("type") == "function_call" and q.get("name") == "spawn_agent" and q.get("namespace") == "collaboration":
            try:
                args = json.loads(q.get("arguments") or "{}")
            except (ValueError, TypeError):
                continue
            if isinstance(args, dict) and isinstance(args.get("task_name"), str):
                native_calls[args["task_name"]] = args
    for number, row in enumerate(rows):
        p = row.get("payload") or {}
        if messages and row.get("type") == "event_msg" and p.get("type") == "user_message":
            continue  # older hosts duplicate the response message as an event
        if row.get("type") == "event_msg" and p.get("type") == "task_started":
            segment = []
            for later in rows[number + 1:]:
                q = later.get("payload") or {}
                if later.get("type") == "event_msg" and q.get("type") == "task_started":
                    break
                segment.append(later)
            evidence = any((q.get("type") == "message" and q.get("role") == "user" and
                            any(isinstance(c, dict) and c.get("text", "").strip() and not c.get("text", "").lstrip().startswith(("# AGENTS.md instructions", "<environment_context>", "<skill>")) for c in q.get("content", []) if isinstance(c, dict) and isinstance(c.get("text"), str))) or
                           (q.get("type") in ("function_call_output", "custom_tool_call_output") and isinstance(q.get("output"), str) and ("<codex_delegation>" in q["output"] or q["output"].startswith("Message Type:")))
                           for q in ((r.get("payload") or {}) for r in segment))
            trigger_name = (p.get("turn_attribution") or {}).get("turn_trigger")
            if not evidence and trigger_name in ("composer", "app_tool_create_thread", "app_tool_send_message"):
                label = "owner" if trigger_name == "composer" else "peer"
                yield {"type": "codex_wake", "wake": label}
            continue
        if row.get("type") == "event_msg" and p.get("type") == "item_completed":
            item = p.get("item") or {}
            kind, ident = item.get("type"), item.get("id") or f"event-{number}"
            if ident in completed:
                continue
            completed.add(ident)
            if kind == "CommandExecution":
                command = command_text(item.get("command"))
                yield {"type": "assistant", "message": {"id": ident, "content": [{"type": "tool_use", "id": ident, "name": "Bash", "input": {"command": command}}]}}
            elif kind == "McpToolCall" and item.get("server") == "codex_app" and item.get("tool") in CODEX_THREAD_TOOLS:
                yield {"type": "assistant", "message": {"id": ident, "content": [{"type": "tool_use", "id": ident, "name": item["tool"], "input": item.get("arguments") or {}}]}}
                yield {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": ident, "content": item.get("result") or {}}]}}
            elif kind == "SubAgentActivity" and item.get("kind") == "started":
                prior = native_calls.get(str(item.get("agent_path", "")).rsplit("/", 1)[-1], {})
                merged = {**prior, **{k: v for k, v in item.items() if v is not None}}
                efforts = [str(source.get(key, "")).lower() for source in (prior, item) for key in ("effort", "thinking", "reasoning_effort") if source.get(key)]
                if efforts:
                    merged["reasoning_effort"] = next((e for e in efforts if e != "low"), efforts[0])
                item = merged
                yield {"type": "assistant", "message": {"id": ident, "content": [{"type": "tool_use", "id": ident, "name": "native_started", "input": item}]}}
            continue
        if row.get("type") in ("USER_INPUT", "SYSTEM_MESSAGE"):
            text = re.sub(r"<ADDITIONAL_METADATA>.*?</ADDITIONAL_METADATA>|<USER_SETTINGS_CHANGE>.*?</USER_SETTINGS_CHANGE>", "", str(row.get("content") or ""), flags=re.S)
            text = re.sub(r"</?USER_REQUEST>", "", text).strip()
            if row.get("type") == "SYSTEM_MESSAGE" and "sender=" in text:
                text = "[Subagent hand-back] " + text
            yield {"type": "user", "message": {"content": [{"type": "text", "text": text}]}}
            continue
        if row.get("type") == "PLANNER_RESPONSE":
            blocks = []
            if row.get("content"):
                blocks.append({"type": "text", "text": str(row["content"])})
            for j, tc in enumerate(row.get("tool_calls") or []):
                tname, raw_args = tc.get("name", ""), tc.get("args") or {}
                parsed = {}
                for k, v in raw_args.items():
                    try:
                        parsed[k] = json.loads(v) if isinstance(v, str) else v
                    except ValueError:
                        parsed[k] = v
                if tname == "run_command":
                    tname, parsed = "Bash", {"command": str(parsed.get("CommandLine", ""))}
                blocks.append({"type": "tool_use", "id": f"agy-{row.get('step_index', number)}-{j}", "name": tname, "input": parsed})
            usage = {}
            if any(row.get(k) for k in ("input_tokens", "cache_read_tokens", "output_tokens")):
                usage = {"input_tokens": row.get("input_tokens", 0), "cache_read_input_tokens": row.get("cache_read_tokens", 0),
                         "cache_creation_input_tokens": 0, "output_tokens": row.get("output_tokens", 0)}
            yield {"type": "assistant", "message": {"id": f"agy-{row.get('step_index', number)}", "model": row.get("model", ""),
                   "content": blocks, "usage": usage}}
            continue
        if row.get("event") == "step_update":
            su = row.get("step_update") or {}
            if su.get("step_type") == "agent_response" and su.get("state") == "DONE" and su.get("usage"):
                u = su["usage"]
                yield {"type": "assistant", "message": {"id": f"agycli-{su.get('step_index', number)}", "content": [],
                       "usage": {"input_tokens": u.get("input_tokens", 0), "cache_read_input_tokens": u.get("cache_read_tokens", 0),
                                 "cache_creation_input_tokens": 0, "output_tokens": u.get("output_tokens", 0)}}}
            continue
        if row.get("type") != "response_item":
            yield row
            continue
        kind = p.get("type")
        if kind == "message" and p.get("role") in ("user", "assistant"):
            text = "\n".join(c.get("text", "") for c in p.get("content", [])
                             if isinstance(c, dict) and c.get("type") in ("input_text", "output_text", "text") and isinstance(c.get("text"), str))
            # Host-authored context and expanded skills are not owner wakes.
            if p["role"] == "user" and text.lstrip().startswith((
                    "# AGENTS.md instructions", "<environment_context>", "<skill>")):
                continue
            yield {"type": p["role"], "message": {"id": p.get("id") or f"codex-{number}",
                   "content": [{"type": "text", "text": text}]}}
        elif kind in ("function_call", "custom_tool_call"):
            name = "__".join(filter(None, (p.get("namespace"), p.get("name"))))
            given = p.get("input", "") if kind == "custom_tool_call" else json.loads(p.get("arguments") or "{}")
            if not isinstance(given, dict):
                given = {"code": given}  # keep opaque orchestration code; never execute it
            # Prefer a matching completed host item to its direct-call echo.
            if name.endswith("exec_command"):
                direct = command_text(given.get("cmd", given.get("command")))
                match = next((j for j, x in enumerate(lifecycle) if j not in matched_lifecycle and x.get("type") == "CommandExecution" and ((x.get("id") and x.get("id") in (p.get("call_id"), p.get("id"))) or (direct and command_text(x.get("command")) == direct))), None)
                if match is not None:
                    matched_lifecycle.add(match)
                    continue
            elif name.rsplit("__", 1)[-1] in CODEX_THREAD_TOOLS:
                tool = name.rsplit("__", 1)[-1]
                match = next((j for j, x in enumerate(lifecycle) if j not in matched_lifecycle and x.get("type") == "McpToolCall" and x.get("server") == "codex_app" and x.get("tool") == tool and ((x.get("id") and x.get("id") in (p.get("call_id"), p.get("id"))) or x.get("arguments") == given)), None)
                if match is not None:
                    matched_lifecycle.add(match)
                    continue
            if name.endswith("spawn_agent") and any(path.rsplit("/", 1)[-1] == given.get("task_name") for path in native_paths):
                continue  # the started activity is the authoritative occurrence
            if name.endswith("exec_command"):
                name, given = "Bash", {"command": command_text(given.get("cmd", given.get("command")))}
            elif name.rsplit("__", 1)[-1] in CODEX_THREAD_TOOLS:
                name = name.rsplit("__", 1)[-1]
            yield {"type": "assistant", "message": {"id": p.get("id") or f"codex-{number}",
                   "content": [{"type": "tool_use", "id": p.get("call_id") or p.get("id"),
                                "name": name, "input": given}]}}
        elif kind in ("function_call_output", "custom_tool_call_output"):
            yield {"type": "user", "message": {"content": [{"type": "tool_result",
                   "tool_use_id": p.get("call_id"), "content": p.get("output", "")}]}}


def measure(path, response_ids=None, end_ids=None, include_rows=False):
    """Per-call context sizes, what woke each turn, tool calls and result sizes, output tokens. With `end_ids`
    (a regex of the campus epic and ticket ids) it also measures which turns restate the end state."""
    seen, calls, wake, names = set(), [], "owner", {}
    wakes, by_wake, tools, results, output = Counter(), Counter(), Counter(), Counter(), 0
    nested, hosted, subagent, refused, starts = 0, 0, 0, 0, set()
    duplicate_responses = 0
    asked, gates, gate_asks, unsharp, ledger_ends = {}, {}, [], [], 0
    role, built, loads, loaded, chain, armed, briefs, shots = None, [], set(), set(), 0, 0, "", set()
    chains = set()  # start_session calls, by tool id
    codex_children, codex_wakes, handled_results, message_results, native_children = set(), set(), set(), set(), set()
    waiting_threads, previous_poll, repeated_polls = set(), None, 0
    bg, tasks, services = {}, {}, []  # background Bash by tool id, by task id; ones that outlived 2+ wakes
    sub, asks_up = False, []  # a session another one started; owner asks it raised in the app's box
    n_briefs, shown, owner_asks, owner_texts = 0, 0, [], []  # wrap_up briefs, SendUserFile attachments, the asks a role put to the owner
    cards, heavy = [], []  # starts a chain role turned into an owner card; goldfish on a model above the cap
    live, ran, idle = 0, 0, 0  # goldfish running now, started so far, started while none ran (serial)
    turns = []  # [input tokens, restated the end state] per turn; a turn opens at each wake
    commands = set()  # words of every Bash command, to tell which declared CLIs ran
    listed, mine, listings, archived = {}, set(), set(), 0  # sessions a listing showed {id: starter}; ones this one started

    def spent(size):
        if not turns:
            turns.append([0, False])
        turns[-1][0] += size

    def states(text):
        if end_ids is not None and end_ids.search(text):
            spent(0)
            turns[-1][1] = True
    rows = []
    for line in Path(path).read_text().splitlines():
        if line.strip().startswith("{"):
            try:
                rows.append(json.loads(line))
            except ValueError:
                pass
    response_ids = response_ids if response_ids is not None else set()
    usage_by_row = {id(rows[index]): usage for index, usage in spend.codex_usage(rows, response_ids)}
    for row in transcript_rows(rows):
        payload = row.get("payload") or {}
        if id(row) in usage_by_row:
            usage = usage_by_row[id(row)]
            if usage is None:
                duplicate_responses += 1
            else:
                size, produced = usage
                calls.append(size)
                by_wake[wake] += size
                spent(size)
                output += produced
            continue
        if row.get("type") == "codex_wake":
            previous_poll = None
            wake = row["wake"]
            wakes[wake] += 1
            turns.append([0, False])
            continue
        if row.get("type") == "event_msg" and payload.get("type") == "user_message":
            previous_poll = None
            wake = trigger(payload.get("message") or "")
            wakes[wake] += 1
            turns.append([0, False])
        msg = row.get("message") or {}
        content = msg.get("content")
        if row.get("type") == "user":
            parts = [content] if isinstance(content, str) else content or []
            text = " ".join(p if isinstance(p, str) else p.get("text", "") for p in parts
                            if isinstance(p, str) or p.get("type") == "text")
            if text.strip():
                previous_poll = None
                if not role:
                    sub = text.lstrip().startswith("Background (from the session that started this one)")
                    said = TAGS.sub(" ", text).lower()
                    found = ROLE.search(said)
                    # The CEO is the owner's own session, so its prompt opens with the role; a started one is a CTO or a builder.
                    opens = found and not said[:found.start()].strip()
                    explicit = EXPLICIT_ROLE.match(said)
                    role = explicit.group(1) if explicit else "cto" if found and found.group(1) == "cto:" else "ceo" if opens else ""
                wake = trigger(text)
                wakes[wake] += 1
                turns.append([0, False])
                live -= wake == "child" and live > 0
                for task in re.findall(r"<task-id>(\w+)</task-id>", text):
                    if task in tasks and sum(wakes.values()) - 1 - tasks[task][1] >= 2:
                        services.append(tasks[task][0])
                    tasks.pop(task, None)
            for p in parts:
                if isinstance(p, dict) and p.get("type") == "tool_result":
                    body = p.get("content")
                    result_id = p.get("tool_use_id")
                    # Incoming host deliveries have no originating tool call in
                    # this thread. Text returned by our own shell/read tools is
                    # data, even if it quotes a delivery envelope or a role.
                    incoming = result_id not in names
                    if result_id and result_id in handled_results:
                        continue
                    if result_id:
                        handled_results.add(result_id)
                    if isinstance(body, str) and (body.startswith("Message Type:") or body.startswith("<codex_delegation>")):
                        if body in message_results:
                            continue
                        message_results.add(body)
                    if incoming and isinstance(body, str) and re.match(r"Message Type: (?:MESSAGE|FINAL_ANSWER)\s*\nTask name:.*\nSender:.*\nPayload:", body):
                        wake = "child"
                        wakes[wake] += 1
                        turns.append([0, False])
                        live -= live > 0
                    if incoming and isinstance(body, str) and body.startswith("<codex_delegation>"):
                        source = re.search(r"<source_thread_id>([^<]+)</source_thread_id>", body)
                        wake = "child" if source and source.group(1) in codex_children else "peer"
                        previous_poll = None
                        wakes[wake] += 1
                        turns.append([0, False])
                        delegation = re.search(r"<input>(.*?)</input>", body, re.S)
                        text = delegation.group(1) if delegation else ""
                        explicit = EXPLICIT_ROLE.match(text)
                        if explicit and not role:
                            role = explicit.group(1).lower()
                    decoded = codex_result(body)
                    if names.get(result_id) == "list_threads":
                        # Activity in unrelated sidebar chats is not a child wake.
                        snapshot = {ident: row for result in decoded
                                    for row in (result.get("threads") or []) if isinstance(row, dict)
                                    if isinstance(ident := row.get("id", row.get("threadId")), str)
                                    and ident in waiting_threads and row.get("status") in ("active", "running")}
                        repeated_polls += bool(snapshot) and snapshot == previous_poll
                        previous_poll = snapshot
                    if names.get(result_id, "").endswith("spawn_agent"):
                        for result in decoded:
                            path = result.get("task_name")
                            if isinstance(path, str) and path.startswith("/") and path not in native_children:
                                native_children.add(path)
                                chain += 1
                                if role == "cto":
                                    nested += 1
                                    idle += ran > 0 and live == 0
                                    live, ran = live + 1, ran + 1
                    if names.get(result_id) == "wait_threads":
                        for result in decoded:
                            event = result.get("wake")
                            if isinstance(event, dict) and event.get("reason") == "turnCompleted" and event.get("threadId") in codex_children and isinstance(event.get("turnId"), str) and event["turnId"] not in codex_wakes:
                                codex_wakes.add(event["turnId"])
                                waiting_threads.discard(event["threadId"])
                                wake = "child"
                                wakes[wake] += 1
                                turns.append([0, False])
                                live -= live > 0
                    if result_id in chains and names.get(result_id) == "create_thread":
                        ids = [x.get("threadId") for x in decoded if isinstance(x.get("threadId"), str) and x["threadId"].strip()]
                        ids = [ident for ident in ids if ident not in codex_children]
                        codex_children.update(ids)
                        waiting_threads.update(ids)
                        chain += len(ids)
                        if result_id in starts:
                            hosted += len(ids)
                            if not ids:
                                continue
                    if p.get("tool_use_id") in starts and any(r in json.dumps(body).lower() for r in REFUSED):
                        refused += 1
                    elif p.get("tool_use_id") in starts:
                        idle += ran > 0 and live == 0
                        live, ran = live + 1, ran + 1
                    gates.update((g.lower(), words(why)) for g, why in GATE.findall(json.dumps(body))
                                 if g.lower() not in SUITE)
                    started = re.search(r"background with ID: (\w+)", json.dumps(body))
                    if started and p.get("tool_use_id") in bg:
                        tasks[started.group(1)] = (bg[p["tool_use_id"]], sum(wakes.values()))
                    if p.get("tool_use_id") in listings:
                        for found in re.finditer(r'"sessionId": "(local_[\w-]+)"(.*?)(?="sessionId"|\Z)',
                                                 json.dumps(body).replace('\\"', '"'), re.S):
                            starter = re.search(r'"startedBy": "(local_[\w-]+)"', found.group(2))
                            if '"isArchived": true' not in found.group(2):
                                listed[found.group(1)] = starter.group(1) if starter else None
                    if p.get("tool_use_id") in starts or p.get("tool_use_id") in chains:
                        mine.update(re.findall(r"local_[0-9a-f-]{36}", json.dumps(body)))
                    if p.get("tool_use_id") in shots:
                        loads.update(FIRST.findall(json.dumps(body)))
                    results[names.get(p.get("tool_use_id"), "?")] += len(body if isinstance(body, str) else json.dumps(body))
        elif row.get("type") == "assistant":
            for p in content or []:
                states(p.get("text", "") if p.get("type") == "text" else json.dumps(p.get("input") or {}))
                if p.get("type") == "text":
                    questions = [line.strip() for line in p.get("text", "").splitlines() if line.strip().endswith("?")]
                elif p.get("type") == "tool_use" and p.get("name") == "AskUserQuestion":
                    questions = [q.get("question", "") for q in (p.get("input") or {}).get("questions", [])]
                else:
                    questions = []
                for q in questions:
                    asked.setdefault(" ".join(re.findall(r"\w+", q.lower())), set()).add(msg.get("id"))
                    # shortcut: two shared words with the gate's failure mark a request for its evidence.
                    gate_asks += [(g, q) for g, why in sorted(gates.items()) if len(why & words(q)) >= 2]
                if p.get("type") == "tool_use":
                    if p["name"] != "list_threads":
                        previous_poll = None
                    names[p["id"]] = p["name"]
                    tools[p["name"]] += 1
                    given = json.dumps(p.get("input") or {}).lower()
                    ledger_ends += "ledger end " in given
                    i = p.get("input") or {}
                    if p["name"] == "Bash":
                        commands.update(re.findall(r"[\w.+-]+", str(i.get("command", ""))))
                    if p["name"] == "Bash" and role == "ceo" and BUILD.search(i.get("command", "")):
                        built.append(i["command"].splitlines()[0][:80])
                    if p["name"] == "Bash" and re.search(r"task shot|shot\.py|bigbang brief", i.get("command", "")):
                        shots.add(p["id"])
                    if p["name"] == "Bash" and str(i.get("run_in_background", "")).lower() == "true":
                        bg[p["id"]] = i.get("command", "").splitlines()[0][:80]
                    if p["name"] in ("TaskStop", "KillShell", "KillBash"):
                        for value in map(str, i.values()):
                            tasks.pop(value, None)
                    if p["name"].endswith("wrap_up"):
                        n_briefs += 1
                        owner_texts.append(f"{i.get('recap', '')} {i.get('ask', '')}")
                    if p["name"] == "SendUserFile":
                        shown += 1
                    if p["name"].endswith("wrap_up") and i.get("ask"):
                        asks_up.append(str(i["ask"])[:100])
                        owner_asks.append(str(i["ask"])[:100])
                    if p["name"].endswith(("request_user_input", "request_user_input_async")):
                        asks_up.extend(str(q.get("question") or q.get("title") or "owner input")[:100]
                                       for q in i.get("questions", []) if isinstance(q, dict))
                    if p["name"] == "Skill":
                        loaded.add("/" + str(i.get("skill", "")).lstrip("/"))
                    if p["name"].endswith("list_sessions"):
                        listings.add(p["id"])
                    archived += p["name"].endswith("archive_session")
                    if p["name"].endswith(("start_session", "create_thread", "spawn_agent")) or p["name"] == "native_started":
                        chains.add(p["id"])
                        chain += p["name"].endswith("start_session")
                        if role and i.get("initiation") in ("own_initiative", "offer"):
                            cards.append(i.get("title") or i.get("name") or "?")
                        briefs += str(i.get("prompt") or i.get("message") or "") + "\n"
                    armed += p["name"].endswith(("wait_threads", "wait_agent")) or p["name"] == "ScheduleWakeup" or (p["name"] == "SendMessage" and bool(i.get("notify_when_idle")))
                    # Every session a CTO starts is a goldfish, whatever its brief calls it.
                    goldfish = ("goldfish" in given or role == "cto") and (p["name"].endswith(("start_session", "create_thread", "spawn_agent")) or p["name"] in ("Agent", "Task", "native_started"))
                    observable_brief = p["name"] != "native_started" or "message" in i or "prompt" in i
                    if goldfish and observable_brief and not all(label in given for label in SHARPEN):
                        i = p.get("input") or {}
                        unsharp.append(i.get("title") or i.get("description") or str(i.get("prompt", ""))[:40])
                    model, effort = str(i.get("model", "")).lower(), str(i.get("reasoning_effort") or i.get("thinking") or i.get("effort", "")).lower()
                    # The Agent tool takes no effort, so a mid-tier subagent passes; a mid-tier session must say low.
                    capped = contracts.within_cap("goldfish", model, effort,
                                                  effort_known=p["name"] not in ("Agent", "Task"), brief=given)
                    if goldfish and role == "cto" and not capped:
                        heavy.append(f"{i.get('title') or i.get('description') or '?'} ({model or 'inherited'}"
                                     f"{', ' + effort if effort else ''})")
                    if p["name"].endswith(("start_session", "create_thread")) and goldfish:
                        nested += not p["name"].endswith("create_thread")
                        starts.add(p["id"])
                    elif p["name"] == "native_started":
                        path = i.get("agent_path") or i.get("agent_thread_id") or p["id"]
                        if path not in native_children:
                            native_children.add(path)
                            chain += 1
                            nested += role == "cto"
                            if role == "cto":
                                idle += ran > 0 and live == 0
                                live, ran = live + 1, ran + 1
                    elif p["name"] in ("Agent", "Task") and goldfish:
                        subagent += 1
                        idle += ran > 0 and live == 0
                        ran += 1
                        live += str(i.get("run_in_background", "")).lower() == "true"  # in-turn ones end before the next start
            if msg.get("id") in seen:
                continue
            seen.add(msg.get("id"))
            usage = msg.get("usage") or {}
            if not usage:
                continue
            size = sum(spend.count(usage, k) for k in ("input_tokens", "cache_read_input_tokens",
                                                       "cache_creation_input_tokens"))
            calls.append(size)
            by_wake[wake] += size
            spent(size)
            output += spend.count(usage, "output_tokens")
    turns = [tr for tr in turns if tr[0] or tr[1]]  # a wake with no model call is no turn
    skip = next((i for i, (_, said) in enumerate(turns) if not said), None)
    total = sum(n for n, _ in turns)
    dementia = {} if end_ids is None else {
        "turns": len(turns), "unstated": sum(1 for _, said in turns if not said),
        "derail": round(sum(n for n, said in turns[skip + 1:] if not said) / total, 3) if skip is not None and total else 0.0}
    ours = {listed[s] for s in mine if listed.get(s)} | mine  # this session and the chain it started
    grew = True
    while grew:
        grew = bool({s for s, by in listed.items() if by in ours} - ours)
        ours |= {s for s, by in listed.items() if by in ours}
    earlier = sorted(s for s, by in listed.items() if by and by not in ours and s not in ours)
    return {**dementia, "earlier": earlier if role == "ceo" and chain and not archived else [], "questions": sorted(q for q in asked if q), "commands": commands,
            "calls": calls, "wakes": dict(wakes), "by_wake": dict(by_wake), "tools": dict(tools),
            "results": dict(results), "output": output,
            "duplicate_responses": duplicate_responses,
            "repeated": sorted(q for q, ids in asked.items() if q and len(ids) > 1),
            "gate_asks": gate_asks, "unsharp": unsharp,
            "deliveries": max(wakes["child"], ledger_ends),
            "role": role or "", "built": built, "unloaded": sorted(s for r, s in loads if r in ("", role or "goldfish")  # another role's line is its own
                               and s not in loaded and s not in briefs),
            "unarmed": bool(role) and chain > 0 and not armed,
            "repeated_polls": repeated_polls,
            "capped_role": role in ("cto", "goldfish") or sub,
            "owner_briefs": n_briefs, "shown": shown, "owner_texts": [] if (role in ("cto", "goldfish") or sub) else owner_texts, "owner_asks": owner_asks if not (role in ("cto", "goldfish") or sub) else [],
            "serial": idle if role == "cto" else 0, "cards": cards, "heavy": heavy, "asks_up": asks_up if sub or role in ("cto", "goldfish") else [],
            "services": (services + [c for c, at in tasks.values() if sum(wakes.values()) - at >= 2]) if role else [],
            "goldfish": {"nested": nested, "hosted": hosted, "subagent": subagent, "refused": refused},
            **({"_rows": rows} if include_rows else {})}


def report(name, m):
    calls = m["calls"]
    if not calls:
        return [f"pits: {name} · no model calls"]
    total, base = sum(calls), min(calls)
    median = sorted(calls)[len(calls) // 2]
    k = lambda n: f"{n / 1000:.1f}k" if n < 1e6 else f"{n / 1e6:.2f}M"
    pareto = sorted([("startup context × calls", base * len(calls)),
                     ("conversation growth", total - base * len(calls))], key=lambda p: -p[1])
    lines = [f"pits: {name} · {len(calls)} calls · input {k(total)} · output {k(m['output'])}",
             f"pits: startup {k(base)}/call · median {k(median)}/call"]
    lines += [f"pits: pareto {i}. {label} {k(n)} ({100 * n // total}%)" for i, (label, n) in enumerate(pareto, 1)]
    wakes = ", ".join(f"{w} {m['wakes'].get(w, 0)} turns {k(m['by_wake'].get(w, 0))} ({100 * m['by_wake'].get(w, 0) // total}%)"
                      for w in ("owner", "child", "peer"))
    lines.append(f"pits: woken by {wakes}")
    if "turns" in m:
        lines.append(f"pits: end state restated in {m['turns'] - m['unstated']}/{m['turns']} turns · "
                     f"derail {round(100 * m['derail'])}%")
    top = sorted(m["results"].items(), key=lambda t: -t[1])[:3]
    if top:
        lines.append("pits: largest tool results " + ", ".join(f"{t} {k(n // 4)}" for t, n in top))
    g = m.get("goldfish") or {}
    if g.get("nested") or g.get("hosted") or g.get("subagent"):
        hosted_text = f" · hosted {g['hosted']}" if g.get("hosted") else ""
        lines.append(f"pits: goldfish nested {g['nested']}{hosted_text} · subagent {g['subagent']} · refused starts {g['refused']}")
    return lines


def breaches(m, swe=1, previous_derail=None, tools=None):
    """Contract breaches a transcript proves on its own, the measured costs first (contracts.py)."""
    settings = {"swe": swe, "previous_derail": previous_derail, "tools": tools or {}}
    return [contracts.line(message, tokens) for message, tokens in contracts.breaches(m, settings)]


def campus_ids(root, rail):
    """A regex of the epic and ticket ids in the campus ROADMAP.md (`[ids] pattern`), or None without one."""
    roadmap = root / (rail.get("roadmap") if isinstance(rail.get("roadmap"), str) and rail.get("roadmap") else "ROADMAP.md")
    if not roadmap.is_file():
        return None
    pattern = (rail.get("ids") or {}).get("pattern", "[A-Z][A-Z0-9]*-[0-9]+")
    ids = sorted(set(re.findall(pattern, roadmap.read_text())), key=len, reverse=True)
    return re.compile(r"(?<![\w-])(?:" + "|".join(map(re.escape, ids)) + r")(?![\w-])") if ids else None


def tank_main(argv, out=print):
    """`--tank plan=Pro 5h=33 week=52 [extra=on]`: log one `get_usage` reading to the pits ledger."""
    top = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    root = Path(top.stdout.strip()) if top.returncode == 0 else Path.cwd()
    pairs = dict(a.split("=", 1) for a in argv if "=" in a)
    try:
        plan, five, week = pairs["plan"], int(pairs["5h"]), int(pairs["week"])
        if not 0 <= five <= 100 or not 0 <= week <= 100:
            raise ValueError("percent outside 0..100")
    except (KeyError, ValueError) as error:
        out(f"FAIL: pits: --tank needs plan=<name> 5h=<pct> week=<pct> ({error}) · fix: copy them from get_usage")
        return 1
    spend.record_tank(root, plan, five, week, pairs.get("5h_resets"), pairs.get("week_resets"),
                      pairs.get("extra") in ("on", "true", "1"))
    out(spend.tank_line(root))
    return 0


UUID_RE = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", re.I)


def session_id(path):
    """Stable session id for a transcript path; Antigravity names every log `transcript.jsonl` under `<uuid>/.system_generated/logs/`."""
    p = Path(path)
    if p.name == "transcript.jsonl" and len(p.parents) >= 3:
        candidate = p.parents[2].name
        if UUID_RE.match(candidate):
            return candidate
    return p.stem


def main(argv, out=print):
    if argv and argv[0] == "--tank":
        return tank_main(argv[1:], out)
    record = True
    paths = []
    for arg in argv:
        if arg == "--no-record":
            record = False
        else:
            paths.append(arg)
    if not paths:
        out("FAIL: pits: name a transcript · fix: python3 scripts/pits.py <transcript.jsonl>")
        return 1
    top = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    root = Path(top.stdout.strip()) if top.returncode == 0 else Path.cwd()
    guard = root / "guardrail.toml"  # the campus's [loop] swe, the goldfish cap; bigbang validates it
    rail = tomllib.loads(guard.read_text()) if guard.is_file() else {}
    swe = (rail.get("loop") or {}).get("swe", 1)
    end_ids = campus_ids(root, rail)
    notes = root / (rail.get("loop") or {}).get("notes", "")
    owner_lang = "es" if notes.is_file() and re.search(r"briefs are in Spanish", notes.read_text()) else ""
    tools = rail.get("tools") if isinstance(rail.get("tools"), dict) else {}
    failed, response_ids = False, set()
    for path in paths:
        sid = session_id(path)
        try:
            m = measure(path, response_ids, end_ids, include_rows=True)
            raw_rows = m.pop("_rows", ())
            m["owner_lang"] = owner_lang
            if not m["calls"] and m["duplicate_responses"]:
                out(f"pits: {sid[:8]} · response usage already counted; skipped")
                continue
            if not m["calls"] or sum(m["calls"]) <= 0:
                raise ValueError("no measured model usage; provide a supported usage transcript")
        except (OSError, ValueError, TypeError, KeyError, AttributeError) as error:
            out(f"FAIL: pits: {path}: {error} · fix: provide a readable usage transcript (see fix/pits)")
            return 1
        for line in report(sid[:8], m):
            out(line)
        watch_notes, watch_breaches = watch.audit_rows(raw_rows, sid, root / PUSHBACK_LEDGER) if record else ([], [])
        for note in watch_notes:
            out(f"pits: {note}")
        broken = breaches(m, swe, spend.previous(root, "derail", role=m["role"]), tools) + watch_breaches  # a goldfish is no CTO baseline
        for problem in broken:
            out(f"FAIL: pits: {problem}")
        if record:
            spend.record(root, {"ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "session": sid,
                                         "calls": len(m["calls"]), "input": sum(m["calls"]),
                                         "startup": min(m["calls"], default=0), "output": m["output"],
                                         "wakes": m["wakes"], "by_wake": m["by_wake"], "goldfish": m["goldfish"],
                                         "role": m["role"], **{k: m[k] for k in ("turns", "unstated", "derail") if k in m}})
        failed = failed or bool(broken)
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
