"""One moment of a session, read from the hook event and the transcript. Rules ask it questions; only this file knows the file format."""
import json
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from functools import cached_property
from pathlib import Path

NOTE = re.compile(r"(?:Another Claude session sent a message:)?\s*(?:<(cross-session-message|agent-message|side-sessions-event|task-notification|system-reminder|local-command|command-name|ci-monitor)|\[Cross-session (\w+) notice\]|(Background \(from the session that started this one\))|(?:The following is a <SYSTEM_MESSAGE>[^\n]*\n\s*)?(?:<SYSTEM_MESSAGE>\s*\n\s*)?(\[Message\]\s+timestamp=\S+\s+sender=))")
WORKER = r"\b(?:you|agents?|adk|kit|claude|ceo|cto|execs?|managers?|babysitter|leads?|labs?|elephants?|goldfish|campus|command|my edits|they)\b"
CORRECTS = re.compile(  # "supposed to" is his complaint only about who does the work, or about what was not done: "the map is supposed to show rivers" is an order
    rf"face\s?p(?:al|la)ms?\b|already told you|you're not \w+ing|you're blocking|wrong again|\byou (?:just )?(?:ignored|broke)\b|{WORKER}(?:\W+\w+){{0,3}}?\W+(?:supposed|meant) to\b|\b(?:was|were) (?:\w+ )?(?:supposed|meant) to\b"
    r"|\b(?:supposed|meant) to (?:\w+ )?(?:me\b|spawn|brief|babysit|delegate|order a|launch (?:a )?goldfish)"
    r"|\best[aá]n? mal\b|^\W*no (?:funciona|sirve)\b(?! hoy)|\b(?:esto|eso|sigue|as[ií]) (?:\w+ )?no (?:funciona|sirve)\b|\bya te (?:lo )?(?:dije|hab[ií]a dicho)\b"
    # complaints of d5282935 that he had to name again by hand, as kinds of sentence: why is it so, it is still not so, he swears
    r"|\bwhy (?:is|are)(?: \w+){1,2} (?:\w+ing|blocked|broken|stuck|missing)\b|\bwhy (?:aren|isn|doesn|didn|don|can)'?t\b|\b(?:is|are|was|were|still)(?: still)? not (?:being )?(?:\w+ing|legible|found)\b"
    r"|\b(?:is|are) hidden\b|\bmal estado\b|\bno (?:substantial|real) win|\bwtf\b|^\W*figure it out\W*$|\bfucked\b|\bcareless\b|\bslop\W*(?:$|\.)|\b(?:this|that|it) (?:is|was) (?:still )?(?:too |so |very )?(?:poor|careless|sloppy)\b|\bbullshit\b|\bstop asking\b|\ban? claude draft\b(?! (?:of|for)\b)|\b(?:rank|rat|grad|scor|judg)(?:e|es|ed|ing|s)? (?:\w+ ){1,3}as an? (?:\w+ )?draft\b|\bthat'?s (?:an? |just an? )(?:sketch|wireframe|draft|mockup|slop)\b|\b(?:too many|any more) facepalms|\byou'?re (?:also )?(?:duplicat|repeat|ignor|patroniz|block)ing\b", re.I | re.M)
SESSION = re.compile(r"local_[0-9a-f-]{8,}")
ORDER = ("SendMessage", "send_message")
START = ("start_session", "hand_off_to_session")
WAKE = "Nothing wakes you"
LOOK = ("get_session", "list_events", "export_transcript")


@dataclass
class Step:
    who: str  # him, note (another session or the app), call, say
    text: str = ""
    tool: str = ""
    given: dict = field(default_factory=dict)
    id: str = ""
    result: str = ""
    error: bool = False  # the call was refused or failed
    at: str = ""
    picks: list = field(default_factory=list)  # an answered card: [(his answer, the question whose button it is, or '')]


def typed(text):
    """What he typed himself: not what he quoted or pasted, a command he ran or its output, what the app adds, or the title of a retro."""
    text = re.sub(r"<(system-reminder|command-message|command-name|local-command-\w+|bash-\w+|pasted_content)\b[^>]*>.*?</\1\b[^>]*>|<!--.*?-->|</?command-args>", "", text, flags=re.S)
    return "\n".join(line for line in text.splitlines() if not re.match(r"\s*>|\s*/[\w:-]*\bretro\b", line)).strip()


def bare(text):
    """The message without the notices the app puts before it (2026-12-25: a shouted FACEPALM came behind two, and was taken for one); a notice alone stays one."""
    return re.sub(r"\A(?:\s*<system-reminder>.*?</system-reminder>)+\s*", "", text, flags=re.S) or text


def asked(given):
    """The question these tool inputs put to him, or ''."""
    return given.get("ask") or " ".join(q.get("question", "") for q in given.get("questions") or [])


def _unwrap(val):
    if isinstance(val, str):
        s = val.strip()
        if len(s) >= 2 and (s[0], s[-1]) in (('"', '"'), ('{', '}'), ('[', ']')):
            try:
                return json.loads(s)
            except ValueError:
                return val
    return val


def agy_call(name, args):
    """Normalize an Antigravity tool call name and args to the canonical tool shape used by rules.py."""
    raw = str(name or "")
    given = {k: _unwrap(v) for k, v in (args.items() if isinstance(args, dict) else ())}
    if raw == "run_command":
        return "Bash", {**given, "command": given.get("CommandLine") or given.get("command") or ""}
    if raw in ("write_file", "write_to_file"):
        return "Write", {**given, "file_path": given.get("Path") or given.get("TargetFile") or given.get("file_path") or "", "content": given.get("Content") or given.get("CodeContent") or given.get("content") or ""}
    if raw in ("edit_file", "replace_file_content", "multi_replace_file_content"):
        edits = given.get("Edits") or given.get("ReplacementChunks") or ()
        new_str = given.get("Replacement") or given.get("ReplacementContent") or given.get("new_string") or (
            "\n".join(str(e.get("Replacement") or e.get("ReplacementContent") or "") for e in edits if isinstance(e, dict)) if isinstance(edits, list) else "")
        return "Edit", {**given, "file_path": given.get("Path") or given.get("TargetFile") or given.get("file_path") or "", "new_string": new_str}
    if raw in ("read_file", "view_file"):
        return "Read", {**given, "file_path": given.get("Path") or given.get("AbsolutePath") or given.get("file_path") or ""}
    if raw == "ask_question":
        return "AskUserQuestion", given
    if raw == "invoke_subagent":
        kind = "Explore" if str(given.get("TypeName") or "").lower() == "research" else str(given.get("TypeName") or given.get("subagent_type") or "")
        return "Agent", {**given, "prompt": given.get("Prompt") or given.get("prompt") or "", "model": given.get("Model") or given.get("model") or "", **({"subagent_type": kind} if kind else {})}
    if raw == "send_message":
        return "SendMessage", {**given, "to": given.get("Recipient") or given.get("to") or "", "message": given.get("Message") or given.get("message") or ""}
    if raw == "call_mcp_tool":
        inner = given.get("Arguments")
        return str(given.get("ToolName") or raw), (inner if isinstance(inner, dict) else {})
    return raw, given


def antigravity(row, out):
    """A row of an Antigravity transcript normalized to canonical Steps (him, note, say, call, result)."""
    kind, content, at = row["type"], str(row.get("content") or ""), row.get("created_at", "")
    card = next((s for s in reversed(out) if s.tool == "AskUserQuestion"), None)
    if kind == "PLANNER_RESPONSE" and row.get("source") == "MODEL":
        if row.get("status") == "CANCELED":
            return  # canceled planner turns emit no GENERIC results; adding their tool_calls shifts every later result
        if content.strip():
            out.append(Step("say", content, at=at))
        for c in row.get("tool_calls") or []:
            tool, given = agy_call(c.get("name"), c.get("args"))
            out.append(Step("call", tool=tool, given=given, at=at))
    elif kind == "USER_INPUT" and row.get("source") == "USER_EXPLICIT":
        found = re.search(r"<USER_REQUEST>(.*?)</USER_REQUEST>", content, re.S)
        if card and not card.result:
            card.result = "not answered"
        out.append(Step("him", (found[1] if found else content).strip(), at=at))
    elif kind == "SYSTEM_MESSAGE" and row.get("source") == "SYSTEM" and NOTE.match(content):
        out.append(Step("note", content, at=at))
    elif kind == "GENERIC" and row.get("source") == "MODEL":
        pending = next((s for s in out if s.who == "call" and not s.result), None)
        if not pending:
            return
        pending.result = content or "ok"
        pending.error = row.get("status") in ("ERROR", "CANCELED") or row.get("exit_code") not in (None, 0)
        if pending.tool == "AskUserQuestion" and re.match(r"(?:(?:Created At|Completed At|Duration): .*\n)*A1: ", content):
            asks = pending.given.get("questions") or []
            for n, said in re.findall(r"^A(\d+): (.*)", content, re.M):
                if 0 < int(n) <= len(asks) and isinstance(asks[int(n) - 1], dict):
                    said, q = " ".join(said.lower().split()), asks[int(n) - 1]
                    opts = [o.get("label", "") if isinstance(o, dict) else str(o) for o in q.get("options") or []]
                    chosen = said in (" ".join(o.lower().split()) for o in opts)
                    pending.picks.append((said, q.get("question", "") if chosen else ""))


def steps(rows):
    """Transcript rows as steps, oldest first."""
    out, calls = [], {}
    for row in rows:
        kind, note = row.get("type"), row.get("attachment") or {}
        if row.get("isSidechain") or row.get("isCompactSummary"):  # a summary the app writes is not his voice
            continue
        if kind in ("USER_INPUT", "PLANNER_RESPONSE", "GENERIC", "SYSTEM_MESSAGE"):
            antigravity(row, out)
            continue
        if kind not in ("user", "assistant", "system", "attachment"):  # the app also files copies of what it sent (`api-request-blob`): a refused start came back as a new one
            continue
        content = (row.get("message") or {}).get("content") or ""
        if kind == "system":  # a voice call: the lines he spoke
            content = "\n".join(re.findall(r"^User \(voice\): (.*)", str(row.get("content", "")), re.M))
        elif note.get("type") == "queued_command":
            kind, content = "user", note.get("prompt") or ""
        for block in [{"type": "text", "text": content}] if isinstance(content, str) else content:
            if block["type"] == "tool_result" and block.get("tool_use_id") in calls:
                calls[block["tool_use_id"]].result = json.dumps(block.get("content"))
                calls[block["tool_use_id"]].error = bool(block.get("is_error"))
                if calls[block["tool_use_id"]].tool == "AskUserQuestion":
                    from flow import cards
                    calls[block["tool_use_id"]].picks = cards(row)
            elif block["type"] == "tool_use":
                calls[block["id"]] = Step("call", tool=block["name"].split("__")[-1], given=block["input"], id=block["id"], at=row.get("timestamp", ""))
                out.append(calls[block["id"]])
            elif block["type"] == "text" and block["text"].strip() and kind in ("user", "system", "assistant"):
                who = "say" if kind == "assistant" else "note" if NOTE.match(bare(block["text"])) else "him"
                if who == "note" or not row.get("isMeta"):  # the rest the app adds: skill bodies, reminders
                    out.append(Step(who, block["text"], at=row.get("timestamp", "")))
    return out


def ends(agent, text):
    """Whether this text holds the notification or the report of that goldfish."""
    marks = [f"<tool-use-id>{agent.id}</tool-use-id>"]
    if found := re.search(r"agentId: (\w+)", agent.result):
        marks += [f"<task-id>{found[1]}</task-id>", f'<agent-message from="{found[1]}"']
    return any(mark in text for mark in marks)


class Turn:
    def __init__(self, event, rows=None):
        self.event, self._rows, self.torn = event, rows, 0  # torn: lines of the chat that could not be read
        self.home = event.get("cwd") or "."
        self.tool = (event.get("tool_name") or "").split("__")[-1]
        self.given = event.get("tool_input") or {}
        self.goldfish = bool(event.get("agent_id"))
        self.lab = any(name in self.home for name in ("/cyber-skills", "/ystack"))
        self.at = event.get("at") or datetime.now(timezone.utc).isoformat()

    @cached_property
    def rows(self):
        if self._rows is None:
            path = Path(self.event.get("transcript_path") or "/dev/null")
            self._rows = []
            for line in path.read_bytes().split(b"\n") if path.is_file() else []:
                if line.endswith(b"}") and not line.startswith(b'{"type":"api-request'):  # the last one may still be being written; those are the app's copies of what it sent
                    try:
                        self._rows.append(json.loads(line.decode(errors="ignore")))
                    except ValueError:
                        self.torn += 1
        return self._rows

    @property
    def memory(self):
        """Tokens this session already carried when this turn began; it reads them again at every step."""
        began = self.past[self.opened].at if self.past else ""
        for r in reversed(self.rows):
            if r.get("type") == "assistant" and r.get("timestamp", "") <= began and (u := (r.get("message") or {}).get("usage")):
                return sum(u.get(k) or 0 for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
            if r.get("type") == "PLANNER_RESPONSE" and r.get("source") == "MODEL" and (not began or r.get("created_at", "") <= began):
                return int(r.get("input_tokens") or 0) + int(r.get("cache_read_tokens") or 0)
        return 0

    @cached_property
    def past(self):
        """Every step before this moment."""
        return [s for s in steps(self.rows) if not s.id or s.id != self.event.get("tool_use_id")]

    @cached_property
    def opened(self):
        """Where this turn begins: the last thing he, or another session, said."""
        return max((i for i, s in enumerate(self.past) if s.who in ("him", "note")), default=0)

    @cached_property
    def began(self):
        """Where the work of this turn begins: his message, or a session's or goldfish's report. A shell's notification or a reminder does not restart it."""
        return max((i for i, s in enumerate(self.past) if self.opens(s)), default=0)

    def opens(self, step):
        """His message or a report."""
        tag = NOTE.match(step.text) if step.who == "note" else None
        return step.who == "him" or bool(tag) and (tag[2] == "idle" or tag[3] or tag[4] or tag[1] in ("cross-session-message", "agent-message")
                                                   or tag[1] == "task-notification" and any(a.tool == "Agent" and ends(a, step.text) for a in self.past))

    @property
    def ordered_here(self):
        """The last order came from another session, as a message or as the text that started this chat: he is not writing here."""
        return next((s.who == "note" for s in reversed(self.past) if s.who == "him" or "<cross-session-message" in s.text or (tag := NOTE.match(s.text)) and tag[3]), False)

    @property
    def starts(self):
        """The app lets this turn start a session he sees: he wrote here, or a session started that way has just ended. It refuses on a peer's message, a notification, and the task another session gave this chat (449d38d4, 07:52)."""
        ended = re.compile(r"\s*<(?:system-reminder>\s*The session .*finished a turn|side-sessions-event)")
        return next((s.who == "him" for s in reversed(self.past) if s.who in ("him", "note") and not ended.match(s.text)), False)

    @cached_property
    def since_him(self):
        """Every step since his last message."""
        return self.past[max((i for i, s in enumerate(self.past) if s.who == "him"), default=0):]

    @property
    def now(self):
        return self.past[self.opened:]

    @property
    def before(self):
        return self.past[:self.opened]

    @cached_property
    def insisted(self):
        """(rule, tool) he outranks in the turn his message opened: each refused a call, and that message was no correction."""
        his = [i for i, s in enumerate(self.past) if s.who == "him"]
        if not his or self.began != his[-1] or CORRECTS.search(typed(self.past[his[-1]].text)):
            return set()
        stretch = self.past[his[-2] if len(his) > 1 else 0:his[-1]]
        return {(name, s.tool) for s in stretch if s.error and (found := re.search(r"(?:hook error: .{0,40}?|^\W*)((?:\[\w+\] )+)", s.result)) for name in re.findall(r"\w+", found[1])}

    @property
    def ask(self):
        """The question about to be put to him, or ''."""
        return asked(self.given)

    @cached_property
    def goal(self):
        """Where the campus Goliath stands; an event that carries one is believed, and no record is read."""
        if "goal" in self.event:
            return self.event["goal"]
        import flow
        return flow.goal(flow.campus(self.home))

    @property
    def running(self):
        """Goldfish sent to the background that have not reported."""
        reported = " ".join(s.text for s in self.past if s.who == "note")
        return [s for s in self.past if s.tool == "Agent" and "Async agent launched" in s.result[:80] and not ends(s, reported)]

    def wakes(self, step):
        """This call wakes the chat by itself later: a subscription to a session, a timer, or a command that waits and has not ended."""
        if step.error:
            return False
        if step.tool == "SendMessage":  # it takes the name in ListAgents; for a local_ id it answers "Nothing was subscribed"
            return bool(step.given.get("notify_when_idle")) and "Subscribed" in step.result
        waits = step.tool == "Monitor" or "running in background" in step.result and re.search(r"\b(?:sleep|wait|until)\b", str(step.given.get("command")))
        return step.tool == "ScheduleWakeup" and not step.given.get("stop") or bool(waits) and not any(s.who == "note" and ends(step, s.text) for s in self.past)

    @property
    def unwoken(self):
        """Sessions ordered in this stretch of work that have not finished, when nothing will wake this chat for them."""
        stretch, open_ = self.past[self.began:], []
        # shortcut: one wake covers every order, since the lead looks at them all when it comes; pair them once an order is lost that way
        if self.running or any(self.wakes(s) for s in stretch):
            return []
        for i, s in enumerate(stretch, self.began):
            to = addressee(s.given)
            if s.tool in ORDER and not s.error and not re.search(r'success[\\": ]+false|delivery: undelivered', s.result) and to != "main" and not above(to, self.past[:i]) and not started(to, self.past[:i]):
                open_ = [o for o in open_ if o != to] + [to]
            elif s.who == "note" and re.search(r"exit code 0\b", s.text):  # the command that waited for the work saw it
                open_ = []
            else:
                open_ = [o for o in open_ if not (s.who == "note" and names(o, s.text) or s.tool == "get_session" and addressee(s.given) == o and re.search(r'state[\\": ]+(?:idle|unread|failed)', s.result))]
        return open_

    @property
    def hinted(self):
        """The kit already said in this stretch of work how to be woken."""
        began = self.past[self.began].at if self.past else ""
        return any((r.get("attachment") or {}).get("type") == "hook_additional_context" and r.get("timestamp", "") >= began and WAKE in str(r["attachment"].get("content")) for r in self.rows)

    @cached_property
    def usage(self):
        """(5-hour percent, when it was read) from the last get_usage, or (None, '') with none or once its window has reset."""
        for s in reversed(self.past):
            if s.tool == "get_usage" and (read := five_hours(s.result)):
                percent, reset = read
                over = minutes(reset, self.at) >= 0 if reset else minutes(s.at, self.at) >= 300
                return (None, "") if over else (percent, s.at)
        return None, ""

    @property
    def tank(self):
        return self.usage[0]

    @cached_property
    def reading(self):
        """The last get_usage of this chat, or ''."""
        return next((s.result for s in reversed(self.past) if s.tool == "get_usage" and five_hours(s.result)), "")

    @cached_property
    def spent(self):
        """The fuller of the two Claude windows at the last get_usage of this chat, or 0."""
        return max(self.tank or 0, week(self.reading, self.at))

    @property
    def refused(self):
        """The times `goal` already held the closing box of this turn."""
        return [s for s in self.past[self.began:] if s.tool == "wrap_up" and s.error and "[goal] " in s.result]

    @property
    def words(self):
        """What is about to reach him."""
        return self.event.get("last_assistant_message") or f"{self.given.get('recap', '')} {self.ask}"


def ordered(steps, wrote):
    """Sessions these steps started, and with `wrote` the ones they wrote to: {id: position of the last order}."""
    out = {}
    for i, s in enumerate(steps):
        if s.tool in START and (found := SESSION.search(s.result)):
            out[found[0]] = i
        elif s.tool in ORDER and SESSION.fullmatch(to := str(s.given.get("to") or s.given.get("session_id"))) and (wrote or to in out):
            out[to] = i
    return out


def addressee(given):
    return str(given.get("to") or given.get("session_id"))


def names(session, text):
    """That message came from this session, called by its id or its name."""
    return session in text and any(f'{key}="{session}"' in text for key in ("from", "from-session", "from-name"))


def above(session, steps):
    """It wrote here before this chat ever wrote to it: what goes to it is a report, not an order."""
    first = next((s for s in steps if s.who == "note" and names(session, s.text) or s.tool in ORDER and addressee(s.given) == session), None)
    return bool(first) and first.who == "note"


def started(session, steps):
    """The app itself wakes this chat for it: a helper, or a session started here and still under it."""
    return any(s.tool == "Agent" and not s.error and (session == s.given.get("name") or f"agentId: {session}" in s.result) or s.tool in START and session in s.result for s in steps) and not any(
        s.tool == "detach_session" and s.given.get("session_id") == session for s in steps)


def five_hours(text):
    """(5-hour percent, its reset or '') in the text of a get_usage result, whatever wraps it, or None."""
    if (window := re.search(r'label[\\": ]+5-hour[^}]*', text)) and (found := re.search(r'percentUsed[\\": ]+([\d.]+)', window[0])):
        reset = re.search(r'resetsAt[\\": ]+(\d[\d:.TZ+-]+)', window[0])
        return float(found[1]), reset[1] if reset else ""


def weekly(text):
    """(weekly percent of all models, its reset or '') in a get_usage result."""
    window = re.search(r'label[\\": ]+Weekly[^}]*', text)
    found = window and re.search(r'percentUsed[\\": ]+([\d.]+)', window[0])
    reset = window and re.search(r'resetsAt[\\": ]+(\d[\d:.TZ+-]+)', window[0])
    return float(found[1]) if found else 0, reset[1] if reset else ""


def week(text, at=""):
    """The weekly percent, or 0 once that window has reset by `at`."""
    percent, reset = weekly(text)
    return 0 if at and reset and minutes(reset, at) >= 0 else percent


def day(text):
    return datetime.fromisoformat(re.sub(r"\.\d+", "", text).replace("Z", "+00:00"))  # python 3.9 reads neither the Z nor every fraction


def minutes(start, end):
    return (day(end) - day(start)).total_seconds() / 60


def seen(session, steps):
    """Someone opened that session in these steps, or it reported by itself."""
    return any(s.tool in LOOK and s.given.get("session_id") == session or s.who == "note" and names(session, s.text) for s in steps)
