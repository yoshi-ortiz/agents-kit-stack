"""Exercise the promoted CLI, its compatibility route, and truthful usage failures."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import shutil

ROOT = Path(__file__).resolve().parents[2]
CLI = ROOT / "fix/scripts/pits.py"
KIT = ROOT / "kit/packages.py"


def spend_rows(root):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import spend
    return spend.rows(root)


class PitsTests(unittest.TestCase):
    def test_RAILS_23_codex_repeated_status_poll_while_child_runs_is_waste(self):
        def call(name, ident, arguments, result):
            return {"type": "event_msg", "payload": {"type": "item_completed", "item": {
                "type": "McpToolCall", "server": "codex_app", "tool": name, "id": ident,
                "arguments": arguments, "result": result}}}

        start = call("create_thread", "start", {}, {"threadId": "fish"})
        status = {"threads": [{"id": "fish", "status": "active"}]}
        first = call("list_threads", "first", {}, status)
        second = call("list_threads", "second", {}, status)
        idle = {"threads": [{"id": "fish", "status": "idle"}]}
        wait = call("wait_threads", "wait", {"targets": [{"threadId": "fish"}]}, {
            "wake": {"reason": "turnCompleted", "threadId": "fish", "turnId": "done"}})
        usage = {"type": "event_msg", "payload": {"type": "token_count", "info": {
            "total_token_usage": {"input_tokens": 1000}, "last_token_usage": {"input_tokens": 1000}}}}
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "codex.jsonl"
            for rows, expected in (
                ([start, first, second, wait, usage], 1),
                ([start, first, wait, second, usage], 0),
                ([start, call("list_threads", "idle", {}, idle),
                  call("list_threads", "idle-again", {}, idle), usage], 0),
                ([first, second, usage], 0),
            ):
                source.write_text("\n".join(map(json.dumps, rows)))
                result = self.run_cli(root, source)
                self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
                self.assertEqual("use wait_threads" in result.stdout, bool(expected))

    def test_RAILS_22_codex_turns_tools_and_repeated_questions_are_visible(self):
        def message(role, text, ident):
            return {"type": "response_item", "payload": {"type": "message", "role": role,
                    "id": ident, "content": [{"type": "input_text" if role == "user" else "output_text",
                                              "text": text}]}}
        rows = [message("user", "# AGENTS.md instructions\ncontext", "context"),
                message("user", "<skill>injected skill</skill>", "skill"),
                message("user", "Inspect the widget", "u1"),
                {"type": "event_msg", "payload": {"type": "user_message", "message": "Inspect the widget"}},
                {"type": "response_item", "payload": {"type": "custom_tool_call", "name": "exec",
                    "call_id": "tool1", "input": "text(await tools.exec_command({cmd:'agent-desktop status'}));"}},
                {"type": "response_item", "payload": {"type": "custom_tool_call_output",
                    "call_id": "tool1", "output": "x" * 8000}},
                {"type": "response_item", "payload": {"type": "function_call", "name": "js",
                    "namespace": "mcp__cua_repl", "call_id": "tool2", "arguments": '{"code":"await cua.getState()"}'}},
                {"type": "response_item", "payload": {"type": "function_call_output",
                    "call_id": "tool2", "output": "y" * 4000}},
                message("assistant", "Can you open the panel?", "a1"),
                message("user", "go", "u2"),
                message("assistant", "Can you open the panel?", "a2"),
                {"type": "event_msg", "payload": {"type": "token_count", "info": {
                    "total_token_usage": {"input_tokens": 1000, "output_tokens": 10},
                    "last_token_usage": {"input_tokens": 1000, "output_tokens": 10}}}}]
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "codex.jsonl"
            source.write_text("\n".join(map(json.dumps, rows)))
            result = self.run_cli(root, source)
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("owner 2 turns", result.stdout)
            self.assertIn("exec 2.0k", result.stdout)
            self.assertIn("mcp__cua_repl__js 1.0k", result.stdout)
            self.assertIn("asked twice", result.stdout)

    def test_RAILS_23_codex_roles_wakes_and_executed_commands(self):
        sys.path.insert(0, str(CLI.parent))
        import pits
        def msg(text):
            return {"type": "response_item", "payload": {"type": "message", "role": "user", "content": [{"type": "input_text", "text": text}]}}
        rows = [msg("You are the CEO. Deliver RAILS-23."),
                {"type": "event_msg", "payload": {"type": "item_completed", "item": {"type": "CommandExecution", "id": "cmd", "command": ["zsh", "-c", "git commit -m done"], "status": "completed", "exit_code": 0}}},
                msg("Message Type: FINAL_ANSWER\nTask name: /root/fish\nSender: /root/fish\nPayload:\nDone"),
                {"type": "response_item", "payload": {"type": "custom_tool_call", "name": "exec", "call_id": "opaque", "input": "git push"}}]
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "rows.jsonl"
            source.write_text("\n".join(map(json.dumps, rows)))
            m = pits.measure(source)
            self.assertEqual(m["role"], "ceo")
            self.assertEqual(m["wakes"].get("child"), 1)
            self.assertEqual(m["built"], ["git commit -m done"])

    def test_RAILS_23_confirmed_hosted_and_native_starts(self):
        sys.path.insert(0, str(CLI.parent))
        import pits
        def item(value):
            return {"type": "event_msg", "payload": {"type": "item_completed", "item": value}}
        def hosted(ident, result):
            return item({"type": "McpToolCall", "server": "codex_app", "tool": "create_thread", "id": ident,
                         "arguments": {"title": ident, "model": "gpt-6-luna", "reasoning_effort": "low", "prompt": "Raw evidence: x Outside check: y"},
                         "result": {"content": [{"type": "text", "text": json.dumps(result)}], "isError": False}})
        rows = [{"type": "response_item", "payload": {"type": "message", "role": "user", "content": [{"type": "input_text", "text": "You are the CTO"}]}},
                hosted("confirmed", {"threadId": "child"}), hosted("queued", {"clientThreadId": "queued"}),
                item({"type": "SubAgentActivity", "id": "native", "kind": "started", "agent_path": "/root/fish"}),
                {"type": "response_item", "payload": {"type": "function_call_output", "call_id": "x", "output": "<codex_delegation><source_thread_id>child</source_thread_id><input>Done</input></codex_delegation>"}},
                {"type": "response_item", "payload": {"type": "function_call", "namespace": "collaboration", "name": "wait_agent", "call_id": "wait", "arguments": "{}"}}]
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "rows.jsonl"
            source.write_text("\n".join(map(json.dumps, rows)))
            m = pits.measure(source)
            self.assertEqual(m["goldfish"]["nested"], 1)
            self.assertEqual(m["goldfish"]["hosted"], 1)
            self.assertEqual(m["wakes"].get("child"), 1)
            self.assertFalse(m["unarmed"])
            self.assertEqual(m["goldfish"]["subagent"], 0)

    def test_RAILS_23_direct_calls_dedup_and_untrusted_results(self):
        sys.path.insert(0, str(CLI.parent))
        import pits
        def call(name, ident, args):
            return {"type": "response_item", "payload": {"type": "function_call", "namespace": "codex_app", "name": name, "call_id": ident, "arguments": json.dumps(args)}}
        def output(ident, result):
            return {"type": "response_item", "payload": {"type": "function_call_output", "call_id": ident, "output": json.dumps(result)}}
        def hosted(ident, args, result):
            return {"type": "event_msg", "payload": {"type": "item_completed", "item": {"type": "McpToolCall", "id": ident, "server": "codex_app", "tool": "create_thread", "arguments": args, "result": result}}}
        msg = {"type": "response_item", "payload": {"type": "message", "role": "user", "content": [{"type": "input_text", "text": "You are the CTO"}]}}
        wrap = lambda value: {"content": [{"type": "text", "text": value}], "isError": False}
        args = {"title": "one", "model": "gpt-6-luna", "thinking": "low"}
        event = hosted("echo", args, wrap('{"threadId":"real"}'))
        rows = [msg, call("create_thread", "a", args), event, event,
                call("create_thread", "b", {"title": "two"}), output("b", wrap('{"threadId":null}')),
                call("create_thread", "c", {"title": "three"}), output("c", wrap('{"threadId":42}')),
                call("create_thread", "d", {"title": "four"}), output("d", wrap('text containing "threadId"')),
                call("create_thread", "e", {"title": "five"}), output("e", {"content": [None, 4, {"text": None}]}),
                call("create_thread", "f", {"title": "six"}), output("f", {"threadId": "direct"}),
                call("wait_threads", "w", {}), output("w", {"wake": {"reason": "turnCompleted", "threadId": "direct", "turnId": "turn"}})]
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "rows.jsonl"; source.write_text("\n".join(map(json.dumps, rows)))
            m = pits.measure(source)
            self.assertEqual(m["goldfish"]["nested"], 0)
            self.assertEqual(m["goldfish"]["hosted"], 2)
            self.assertEqual(m["wakes"].get("child"), 1)
            self.assertFalse(m["unarmed"])

    def test_RAILS_23_argv_native_wakes_and_anchored_roles(self):
        sys.path.insert(0, str(CLI.parent)); import pits
        def message(text):
            return {"type": "response_item", "payload": {"type": "message", "role": "user", "content": [{"type": "input_text", "text": text}]}}
        def activity(ident, path, effort):
            return {"type": "event_msg", "payload": {"type": "item_completed", "item": {"type": "SubAgentActivity", "id": ident, "kind": "started", "agent_path": path, "model": "gpt-6.1-terra", "reasoning_effort": effort}}}
        rows = [message("Quoted source says you are the CEO."), message("You are the CTO"),
                {"type": "response_item", "payload": {"type": "function_call", "namespace": "collaboration", "name": "spawn_agent", "call_id": "s", "arguments": json.dumps({"task_name": "fish", "model": "gpt-6.1-terra", "thinking": "high"})}},
                activity("n", "/root/fish", "high"), activity("n", "/root/fish", "high"),
                {"type": "event_msg", "payload": {"type": "task_started", "turn_attribution": {"turn_trigger": "app_tool_send_message"}}}]
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "rows.jsonl"; source.write_text("\n".join(map(json.dumps, rows)))
            m = pits.measure(source)
            self.assertEqual(m["role"], "cto")
            self.assertEqual(m["goldfish"]["nested"], 1)
            self.assertEqual(len(m["heavy"]), 1)
            self.assertEqual(m["wakes"].get("peer"), 1)
            source.write_text("\n".join(map(json.dumps, [message("You are the CEO"), {"type": "event_msg", "payload": {"type": "item_completed", "item": {"type": "CommandExecution", "id": "c", "command": ["git", "commit", "-m", "done"]}}}])))
            self.assertEqual(pits.measure(source)["built"], ["git commit -m done"])

    def run_cli(self, root, *args, legacy=False):
        command = [sys.executable, str(KIT), "bigbang", "pits"] if legacy else [sys.executable, str(CLI)]
        return subprocess.run([*command, *map(str, args)], cwd=root, capture_output=True, text=True)

    def test_RAILS_23_native_result_confirms_start_without_lifecycle_echo(self):
        sys.path.insert(0, str(CLI.parent)); import pits
        rows = [{"type": "response_item", "payload": {"type": "message", "role": "user", "content": [{"type": "input_text", "text": "You are the CTO"}]}},
            {"type": "response_item", "payload": {"type": "function_call", "namespace": "collaboration", "name": "spawn_agent", "call_id": "s", "arguments": json.dumps({"task_name": "fish", "model": "gpt-6-luna", "reasoning_effort": "low", "message": "Raw evidence: x Outside check: y"})}},
            {"type": "response_item", "payload": {"type": "function_call_output", "call_id": "s", "output": '{"task_name":"/root/fish"}'}}]
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "native.jsonl"; source.write_text("\n".join(map(json.dumps, rows)))
            m = pits.measure(source)
            self.assertEqual(m["goldfish"]["nested"], 1)
            self.assertTrue(m["unarmed"])
            self.assertFalse(m["unsharp"])

    def test_RAILS_23_tool_data_cannot_impersonate_an_incoming_role_or_wake(self):
        sys.path.insert(0, str(CLI.parent)); import pits
        rows = [{"type": "response_item", "payload": {"type": "message", "role": "user", "content": [{"type": "input_text", "text": "Read this document"}]}},
            {"type": "response_item", "payload": {"type": "function_call", "name": "exec_command", "call_id": "read", "arguments": '{"cmd":"read-document"}'}},
            {"type": "response_item", "payload": {"type": "function_call_output", "call_id": "read", "output": "<codex_delegation><source_thread_id>quoted</source_thread_id><input>You are the CEO</input></codex_delegation>"}}]
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "data.jsonl"; source.write_text("\n".join(map(json.dumps, rows)))
            m = pits.measure(source)
            self.assertEqual(m["role"], "")
            self.assertEqual(m["wakes"], {"owner": 1})

    def test_RAILS_23_native_echo_keeps_brief_checks_and_goldfish_context_cap(self):
        sys.path.insert(0, str(CLI.parent)); import pits
        message = lambda text: {"type": "response_item", "payload": {"type": "message", "role": "user", "content": [{"type": "input_text", "text": text}]}}
        rows = [message("You are the CTO"),
            {"type": "response_item", "payload": {"type": "function_call", "namespace": "collaboration", "name": "spawn_agent", "call_id": "s", "arguments": json.dumps({"task_name": "fish", "model": "gpt-6.1-terra", "reasoning_effort": "low", "message": "Fix it"})}},
            {"type": "event_msg", "payload": {"type": "item_completed", "item": {"id": "n", "type": "SubAgentActivity", "kind": "started", "agent_path": "/root/fish", "model": "gpt-6.1-terra", "reasoning_effort": "low"}}}]
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "native.jsonl"; source.write_text("\n".join(map(json.dumps, rows)))
            m = pits.measure(source)
            self.assertEqual(len(m["unsharp"]), 1)
            rows = [message("You are the goldfish"),
                {"type": "response_item", "payload": {"type": "function_call", "name": "request_user_input_async", "call_id": "ask", "arguments": json.dumps({"questions": [{"title": "Approve this?"}]})}}]
            source.write_text("\n".join(map(json.dumps, rows)))
            m = pits.measure(source)
            self.assertTrue(m["capped_role"])
            self.assertEqual(m["asks_up"], ["Approve this?"])

    def test_promoted_and_legacy_commands_report_the_same_measurements(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "sample.jsonl"
            source.write_text("\n".join(json.dumps({"type": "assistant", "message": {
                "id": str(i), "content": [], "usage": {"input_tokens": count, "output_tokens": 10}
            }}) for i, count in enumerate((1000, 1500, 2500))) + "\n")
            current = self.run_cli(root, source)
            legacy = self.run_cli(root, source, legacy=True)
            self.assertEqual(current.returncode, 0, current.stderr)
            self.assertEqual(legacy.returncode, 0, legacy.stderr)
            self.assertEqual(current.stdout, legacy.stdout)
            rows = spend_rows(root)
            self.assertEqual(len(rows), 2)
            self.assertTrue(all((r["calls"], r["input"], r["startup"]) == (3, 5000, 1000) for r in rows))

    def test_unmeasured_empty_malformed_and_missing_transcripts_fail_without_receipts(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "bad.jsonl"
            for content in ("", "not json", *[json.dumps({"type": "assistant", "message": {
                    "id": "unmeasured", "content": [], "usage": usage}})
                    for usage in ({}, {"input_tokens": -1}, {"input_tokens": "100"})]):
                source.write_text(content)
                result = self.run_cli(root, source)
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIn("FAIL: pits:", result.stdout)
                self.assertNotIn("Traceback", result.stderr)
                self.assertEqual(spend_rows(root), [])
            self.assertEqual(self.run_cli(root, root / "missing.jsonl").returncode, 1)
            self.assertEqual(self.run_cli(root).returncode, 1)

    def test_codex_cumulative_usage_deduplicates_reports_and_counts_cache_once(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "codex.jsonl"
            source.write_text("\n".join(json.dumps({"type": "event_msg", "payload": {
                "type": "token_count", "info": {"total_token_usage": {
                    "input_tokens": tokens, "cached_input_tokens": 800,
                    "output_tokens": output
                }, "last_token_usage": {"input_tokens": 1000, "output_tokens": 10}}}})
                for tokens, output in ((1000, 10), (1000, 10), (2500, 30))) + "\n")
            result = self.run_cli(root, source)
            self.assertEqual(result.returncode, 0, result.stderr)
            row = spend_rows(root)[0]
            self.assertEqual((row["calls"], row["input"], row["output"], row["startup"]), (2, 2500, 30, 1000))

    def test_codex_response_records_exclude_resume_history_other_threads_and_duplicates(self):
        rows = [{"type": "session_meta", "payload": {"id": "terra"}},
                {"type": "event_msg", "payload": {"type": "token_count", "info": {
                    "total_token_usage": {"input_tokens": 40000000, "output_tokens": 200000}}}}]
        def record(response, thread="terra"):
            return {"type": "token_usage_record", "payload": {"response_id": response, "thread_id": thread,
                    "usage": {"input_tokens": 1000, "cached_input_tokens": 800,
                              "output_tokens": 10, "reasoning_output_tokens": 5}}}
        rows += [record("a"), record("a"), record("child", "review"), record("b")]
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "terra.jsonl"
            source.write_text("\n".join(json.dumps(r) for r in rows))
            result = self.run_cli(root, source)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            row = spend_rows(root)[0]
            self.assertEqual((row["calls"], row["input"], row["output"]), (2, 2000, 20))
            shutil.rmtree(root / ".harness/pits")
            repeated = self.run_cli(root, source, source)
            self.assertEqual(repeated.returncode, 0, repeated.stdout + repeated.stderr)
            self.assertIn("already counted; skipped", repeated.stdout)
            self.assertEqual(len(spend_rows(root)), 1)

    def test_codex_resumed_cumulative_opening_balance_is_not_a_call(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "resume.jsonl"
            info = {"total_token_usage": {"input_tokens": 40001000, "output_tokens": 200010},
                    "last_token_usage": {"input_tokens": 1000, "output_tokens": 10}}
            source.write_text(json.dumps({"type": "event_msg", "payload": {"type": "token_count", "info": info}}))
            result = self.run_cli(root, source)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            row = spend_rows(root)[0]
            self.assertEqual((row["calls"], row["input"], row["output"]), (1, 1000, 10))
            del info["last_token_usage"]
            source.write_text(json.dumps({"type": "event_msg", "payload": {"type": "token_count", "info": info}}))
            result = self.run_cli(root, source)
            self.assertEqual(result.returncode, 1)
            self.assertIn("cannot distinguish resumed history", result.stdout)


    def test_RAILS_6_goldfish_subagents_without_a_refused_start_fail(self):
        def use(i, name, given):
            return {"type": "assistant", "message": {"id": f"m{i}", "usage": {"input_tokens": 10, "output_tokens": 1},
                                                    "content": [{"type": "tool_use", "id": f"t{i}", "name": name,
                                                                 "input": given}]}}
        def result(i, text):
            return {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": f"t{i}",
                                                             "content": text}]}}
        rows = [use(1, "mcp__ccd_session__start_session", {"title": "Goldfish T-1"}),
                result(1, "Refused: this turn was started by another session"),
                use(2, "Agent", {"description": "Goldfish T-1 fallback"}),
                use(3, "Agent", {"description": "Goldfish T-2"})]
        with tempfile.TemporaryDirectory() as home:
            path = Path(home) / "cto.jsonl"
            path.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
            run = self.run_cli(home, path)
            self.assertEqual(run.returncode, 1, run.stdout + run.stderr)
            self.assertIn("pits: goldfish nested 1 · subagent 2 · refused starts 1", run.stdout)
            self.assertIn("FAIL: pits: goldfish: 1 ran as subagents without a refused session start", run.stdout)

    def replay(self, rows):
        with tempfile.TemporaryDirectory() as home:
            path = Path(home) / "s.jsonl"
            path.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
            return self.run_cli(home, path)

    @staticmethod
    def say(i, *content):
        return {"type": "assistant", "message": {"id": f"m{i}", "usage": {"input_tokens": 10, "output_tokens": 1},
                                                "content": list(content)}}

    def test_RAILS_2_same_owner_question_twice_fails(self):
        ask = {"type": "text", "text": "Done.\nShould I push to main?"}
        once = self.replay([self.say(1, ask)])
        self.assertEqual(once.returncode, 0, once.stdout + once.stderr)
        run = self.replay([self.say(1, ask), self.say(2, {"type": "text", "text": "Should I push to MAIN?"})])
        self.assertEqual(run.returncode, 1, run.stdout + run.stderr)
        self.assertIn('FAIL: pits: owner: asked twice: "should i push to main"', run.stdout)

    def test_RAILS_3_owner_asked_for_evidence_a_safety_gate_names_fails(self):
        gate = {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "t1",
                "content": "FAIL: blade: no cut-depth reading from a dry run"}]}}
        ask = self.say(2, {"type": "text", "text": "Can you take a cut-depth reading so the blade gate passes?"})
        run = self.replay([self.say(1, {"type": "tool_use", "id": "t1", "name": "Bash", "input": {}}), gate, ask])
        self.assertEqual(run.returncode, 1, run.stdout + run.stderr)
        self.assertIn("FAIL: pits: safety gate: asked the owner for evidence the blade gate names", run.stdout)
        self.assertIn("smallest non-destructive experiment", run.stdout)
        suite = {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "t1",
                 "content": "FAIL: splendor: no cut-depth reading"}]}}
        self.assertEqual(self.replay([suite, ask]).returncode, 0)

    @staticmethod
    def owner(text):
        return {"type": "user", "message": {"content": text}}

    def tool(self, i, name, given):
        return self.say(i, {"type": "tool_use", "id": f"t{i}", "name": name, "input": given})

    def test_RAILS_12_ceo_doing_build_work_fails(self):
        merge = self.tool(1, "Bash", {"command": "git checkout -q dev && git merge --no-ff fix/x"})
        run = self.replay([self.owner("CEO shot ROADMAP.md"), merge])
        self.assertEqual(run.returncode, 1, run.stdout + run.stderr)
        self.assertIn("FAIL: pits: ceo: did build work itself: `git checkout -q dev && git merge", run.stdout)
        self.assertEqual(self.replay([self.owner("cto: ROADMAP.md"), merge]).returncode, 0)
        builder = self.owner("Background (from the session that started this one): build.\n\ntask:\nshot: ROADMAP.md")
        self.assertEqual(self.replay([builder, merge]).returncode, 0)
        status = self.tool(1, "Bash", {"command": "git status -sb; git log --oneline -3"})
        self.assertEqual(self.replay([self.owner("CEO shot ROADMAP.md"), status]).returncode, 0)

    def test_RAILS_13_shot_first_load_ignored_fails(self):
        shot = [self.owner("CEO shot ROADMAP.md"), self.tool(1, "Bash", {"command": "task shot"}),
                {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "t1",
                 "content": "first: load /ponytail:ponytail full and keep it on"}]}}]
        run = self.replay(shot)
        self.assertEqual(run.returncode, 1, run.stdout + run.stderr)
        self.assertIn("FAIL: pits: shot: `first: load /ponytail:ponytail` was never loaded", run.stdout)
        quoted = [shot[0], self.tool(1, "Bash", {"command": "cat transcript.jsonl"}), shot[2]]
        self.assertEqual(self.replay(quoted).returncode, 0)
        self.assertEqual(self.replay(shot + [self.tool(2, "Skill", {"skill": "ponytail:ponytail"})]).returncode, 0)
        brief = [self.owner("shot ROADMAP.md"), self.tool(1, "Bash", {"command": "bigbang brief"}),
                 {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "t1",
                  "content": "## Load\n- ceo: first: load /bigbang\n- cto: first: load /ponytail:ponytail\n"}]}}]
        run = self.replay(brief)  # `shot ROADMAP.md` is a CEO; it loads its own line, not the CTO's
        self.assertIn("FAIL: pits: shot: `first: load /bigbang` was never loaded", run.stdout)
        self.assertNotIn("/ponytail:ponytail", run.stdout)
        self.assertEqual(self.replay(brief + [self.tool(2, "Skill", {"skill": "bigbang"})]).returncode, 0)

    def test_RAILS_14_chain_started_without_a_wake_fails(self):
        start = self.tool(1, "mcp__ccd_session__start_session", {"title": "CTO: MVP-0", "prompt": "cto: ROADMAP.md"})
        run = self.replay([self.owner("CEO shot ROADMAP.md"), start])
        self.assertEqual(run.returncode, 1, run.stdout + run.stderr)
        self.assertIn("FAIL: pits: wake: the ceo started a session and armed no wake", run.stdout)
        wake = self.tool(2, "ScheduleWakeup", {"delaySeconds": 1200})
        self.assertEqual(self.replay([self.owner("CEO shot ROADMAP.md"), start, wake]).returncode, 0)
        self.assertEqual(self.replay([self.owner("split this off"), start]).returncode, 0)

    def test_RAILS_15_cto_running_goldfish_one_at_a_time_fails(self):
        def start(i):
            return self.tool(i, "mcp__ccd_session__start_session", {"title": f"Goldfish T-{i}", "model": "claude-sonnet-5-5",
                             "effort": "low", "prompt": "Raw evidence: the red test. Outside check: the receipt."})
        def ok(i):
            return {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": f"t{i}",
                                                             "content": "Started session"}]}}
        report = self.owner("<side-sessions-event>goldfish finished a turn</side-sessions-event>")
        serial = [self.owner("Background (from the session that started this one): MVP-0.\n\ncto: ROADMAP.md"), start(1), ok(1), report, start(2), ok(2), report,
                  self.tool(9, "ScheduleWakeup", {"delaySeconds": 3600})]
        parallel = [self.owner("cto: ROADMAP.md"), start(1), ok(1), start(2), ok(2), report, report,
                    self.tool(9, "ScheduleWakeup", {"delaySeconds": 3600})]
        with tempfile.TemporaryDirectory() as home:
            (Path(home) / "guardrail.toml").write_text("[loop]\nswe = 3\n")
            path = Path(home) / "cto.jsonl"
            path.write_text("\n".join(json.dumps(r) for r in serial) + "\n")
            run = self.run_cli(home, path)
            self.assertEqual(run.returncode, 1, run.stdout + run.stderr)
            self.assertIn("FAIL: pits: goldfish: the cto started 1 with none running while [loop] swe allows 3", run.stdout)
            path.write_text("\n".join(json.dumps(r) for r in parallel) + "\n")
            self.assertEqual(self.run_cli(home, path).returncode, 0)
        self.assertEqual(self.replay(serial).returncode, 0)  # no guardrail: swe 1, serial is the cap

    def test_RAILS_16_start_card_left_for_the_owner_fails(self):
        card = self.tool(1, "mcp__ccd_session__start_session", {"initiation": "own_initiative", "title": "SWE MVP0a-16",
                                                                "model": "claude-haiku-5-5",
                                                                "prompt": "Raw evidence: x. Outside check: y."})
        wake = self.tool(2, "ScheduleWakeup", {"delaySeconds": 1800})
        run = self.replay([self.owner("cto: ROADMAP.md"), card, wake])
        self.assertEqual(run.returncode, 1, run.stdout + run.stderr)
        self.assertIn('FAIL: pits: card: the cto left a start card for the owner: "SWE MVP0a-16"', run.stdout)
        self.assertEqual(self.replay([self.owner("split this off"), card]).returncode, 0)
        ancestry = self.tool(3, "Bash", {"command": "git merge-base --is-ancestor 8ee43ba1 dev && echo on-dev"})
        self.assertEqual(self.replay([self.owner("CEO shot ROADMAP.md"), ancestry]).returncode, 0)

    def test_RAILS_18_goldfish_above_sonnet_low_fails(self):
        def start(i, **given):
            return self.tool(i, "mcp__ccd_session__start_session", {"title": f"SWE T-{i}", **given,
                             "prompt": "Raw evidence: x. Outside check: y."})
        wake = self.tool(9, "ScheduleWakeup", {"delaySeconds": 1800})
        cto = self.owner("cto: ROADMAP.md")
        run = self.replay([cto, start(1, model="claude-sonnet-5-5", effort="high"), start(2), wake])
        self.assertEqual(run.returncode, 1, run.stdout + run.stderr)
        self.assertIn('FAIL: pits: model: goldfish "SWE T-1 (claude-sonnet-5-5, high)" runs above the cap', run.stdout)
        self.assertIn('FAIL: pits: model: goldfish "SWE T-2 (inherited)" runs above the cap', run.stdout)
        held = [cto, start(1, model="claude-sonnet-5-5", effort="low"), start(2, model="claude-haiku-5-5", title="SWE T-2 CLI chore"),
                self.tool(3, "Agent", {"description": "SWE T-3", "model": "sonnet",
                                       "prompt": "Raw evidence: x. Outside check: y."}), wake]
        self.assertNotIn("model:", self.replay(held).stdout)
        gemini = [cto, start(1, model="gemini-4-carbon-low", effort="low"), start(2, model="gemini-3.8-flash-low", title="SWE T-2 cli chore"), wake]
        self.assertNotIn("model:", self.replay(gemini).stdout)
        coding = [cto, start(4, model="claude-haiku-5-5", title="SWE T-4 sidebar fix"), wake]
        self.assertIn('goldfish "SWE T-4 sidebar fix (claude-haiku-5-5)" runs above the cap', self.replay(coding).stdout)
        self.assertNotIn("model:", self.replay(gemini).stdout)
        run = self.replay([cto, start(1, model="gemini-4-neon-medium"), wake])
        self.assertIn('FAIL: pits: model: goldfish "SWE T-1 (gemini-4-neon-medium)" runs above the cap', run.stdout)

    def test_RAILS_20_background_service_outliving_two_wakes_fails(self):
        tunnel = self.tool(1, "Bash", {"command": "bash cpu/capsule/hot-tunnel.sh", "run_in_background": True})
        started = {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "t1",
                   "content": "Command running in background with ID: bhzn6ua43. Output is being written to: x"}]}}
        hand = self.owner("<agent-message>[Subagent hand-back] done</agent-message>")
        died = self.owner("<task-notification><task-id>bhzn6ua43</task-id><status>failed</status></task-notification>")
        run = self.replay([self.owner("cto: ROADMAP.md"), tunnel, started, hand, hand, died])
        self.assertEqual(run.returncode, 1, run.stdout + run.stderr)
        self.assertIn("FAIL: pits: background: `bash cpu/capsule/hot-tunnel.sh` outlived two wakes", run.stdout)
        quick = [self.owner("cto: ROADMAP.md"), tunnel, started, died, hand, hand]
        self.assertNotIn("background:", self.replay(quick).stdout)

    def test_RAILS_21_subordinate_asking_the_owner_fails(self):
        ask = self.tool(1, "mcp__ccd_turn__wrap_up", {"recap": "r", "ask": "Start the MVP0a-16 session?"})
        goldfish = self.owner("Background (from the session that started this one): fix MVP0a-16.")
        for first in (self.owner("cto: ROADMAP.md"), goldfish):
            run = self.replay([first, ask])
            self.assertEqual(run.returncode, 1, run.stdout + run.stderr)
            self.assertIn('FAIL: pits: owner: a subordinate asked the owner "Start the MVP0a-16 session?"', run.stdout)
        self.assertNotIn("subordinate", self.replay([self.owner("CEO shot ROADMAP.md"), ask]).stdout)

    def test_RAILS_27_cto_context_past_the_cap_must_hand_off(self):
        def big(i, tokens):
            return {"type": "assistant", "message": {"id": f"m{i}", "usage": {"input_tokens": tokens, "output_tokens": 1},
                                                    "content": []}}
        wake = self.tool(9, "ScheduleWakeup", {"delaySeconds": 1800})
        long = [self.owner("cto: ROADMAP.md"), *[big(i, 100_000 + i * 60_000) for i in range(6)], wake]
        run = self.replay(long)
        self.assertEqual(run.returncode, 1, run.stdout + run.stderr)
        self.assertIn("FAIL: pits: context: 3 of 7 calls re-read over 250k tokens", run.stdout)
        short = [self.owner("cto: ROADMAP.md"), *[big(i, 100_000) for i in range(6)], wake]
        self.assertNotIn("context:", self.replay(short).stdout)
        ceo = [self.owner("CEO shot ROADMAP.md"), *[big(i, 400_000) for i in range(3)], wake]
        self.assertNotIn("context:", self.replay(ceo).stdout)

    def test_RAILS_10_dropped_end_state_prints_derail_and_breaches_only_when_it_rises(self):
        def turn(i, text, tokens=1000):
            return [self.owner(f"go {i}"), {"type": "assistant", "message": {
                "id": f"m{i}", "usage": {"input_tokens": tokens, "output_tokens": 1},
                "content": [{"type": "text", "text": text}]}}]
        held = [r for i in range(4) for r in turn(i, "ENG-101 next: the add journey")]
        drops = turn(0, "ENG-101 first") + [r for i in range(1, 4) for r in turn(i, "polishing the logger")]
        with tempfile.TemporaryDirectory() as home:
            root = Path(home)
            (root / "ROADMAP.md").write_text("## Epic: ENG-100 · demo\n- ENG-101 · entry: a · visible: b\n")
            for name, rows in (("held", held), ("drops", drops), ("again", drops)):
                (root / f"{name}.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n")
            first = self.run_cli(root, root / "held.jsonl")
            self.assertIn("pits: end state restated in 4/4 turns · derail 0%", first.stdout)
            self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
            run = self.run_cli(root, root / "drops.jsonl")
            self.assertIn("pits: end state restated in 1/4 turns · derail 50%", run.stdout)
            self.assertIn("FAIL: pits: dementia: derail 50% rose from 0% in the previous unknown-role pits row", run.stdout)
            self.assertNotIn("dementia:", self.run_cli(root, root / "again.jsonl").stdout)  # flat: no breach
            row = spend_rows(root)[-1]
            self.assertEqual((row["turns"], row["unstated"], row["derail"]), (4, 3, 0.5))

    def test_RAILS_11_declared_tools_report_and_unused_tool_owner_question_fails(self):
        ask = self.say(1, {"type": "text", "text": "Which VLAN is the NAS on?"})
        probe = self.tool(2, "Bash", {"command": "nmap -sn 10.0.0.0/24 | head"})
        with tempfile.TemporaryDirectory() as home:
            root = Path(home)
            (root / "guardrail.toml").write_text('[tools]\nmcp = ["tree-sitter"]\ncli = ["nmap"]\n')
            for name, rows in (("idle", [ask]), ("busy", [probe, ask])):
                (root / f"{name}.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n")
            run = self.run_cli(root, root / "idle.jsonl")
            self.assertIn('FAIL: pits: owner: asked "which vlan is the nas on" while declared mcp tree-sitter, '
                          'cli nmap never ran', run.stdout)
            busy = self.run_cli(root, root / "busy.jsonl").stdout
            self.assertIn("declared mcp tree-sitter never ran", busy)
            self.assertNotIn("cli nmap", busy)

    def test_cold_shot_leaving_the_earlier_chain_open_fails(self):
        me, old, new = "local_" + "a" * 36, "local_" + "b" * 36, "local_" + "c" * 36
        listing = json.dumps([{"sessionId": old, "title": "CTO old", "startedBy": "local_" + "d" * 36},
                              {"sessionId": "local_" + "d" * 36, "title": "CEO old"}])
        rows = [self.owner("shot ROADMAP.md"), self.tool(1, "mcp__ccd_session_mgmt__list_sessions", {}),
                {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "t1", "content": listing}]}},
                self.tool(2, "mcp__ccd_session__start_session", {"title": "CTO new", "prompt": "cto: Raw evidence: x. Outside check: y."}),
                {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "t2", "content": f"started {new}"}]}},
                self.tool(3, "ScheduleWakeup", {"delaySeconds": 1800})]
        run = self.replay(rows)
        self.assertIn("FAIL: pits: cold shot: started a chain while 1 session(s) of an earlier chain stayed open", run.stdout)
        done = rows + [self.tool(4, "mcp__ccd_session_mgmt__archive_session", {"session_id": old})]
        self.assertNotIn("cold shot:", self.replay(done).stdout)

    def test_suite_rails_are_never_read_as_safety_gates(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("fix_pits", CLI)
        pits = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(pits)
        sys.path.insert(0, str(ROOT / "kit" / "bigbang"))
        import modules
        self.assertLessEqual({m.name for m in modules.MODULES}, pits.SUITE)

    def test_RAILS_4_unsharpened_goldfish_brief_fails(self):
        def start(i, prompt):
            return self.say(i, {"type": "tool_use", "id": f"t{i}", "name": "mcp__ccd_session__start_session",
                                "input": {"title": f"Goldfish T-{i}", "prompt": prompt}})
        sharp = "Raw evidence: the failing test output. Outside check: the receipt screenshot."
        run = self.replay([start(1, sharp), start(2, "Fix T-2.")])
        self.assertEqual(run.returncode, 1, run.stdout + run.stderr)
        self.assertIn('FAIL: pits: brief: goldfish brief "Goldfish T-2" is unsharpened', run.stdout)
        self.assertNotIn("T-1", run.stdout)

    def test_RAILS_5_peer_wakes_above_deliveries_fail(self):
        def wake(text):
            return {"type": "user", "message": {"content": text}}
        peer = wake("<cross-session-message>status?</cross-session-message>")
        child = wake("<side-sessions-event>goldfish finished a turn</side-sessions-event>")
        held = self.replay([peer, self.say(1), child, self.say(2)])
        self.assertEqual(held.returncode, 0, held.stdout + held.stderr)
        run = self.replay([peer, self.say(1), peer, self.say(2), child, self.say(3)])
        self.assertEqual(run.returncode, 1, run.stdout + run.stderr)
        self.assertIn("FAIL: pits: wake budget: 2 peer wakes for 1 deliveries", run.stdout)

    def test_contracts_table_is_rendered_from_the_declarations(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("contracts", ROOT / "fix/scripts/contracts.py")
        contracts = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(contracts)
        doc = (ROOT.parent / "draft/contracts.md").read_text()
        self.assertIn(contracts.table(), doc, "run: python3 skills/fix/scripts/contracts.py --write draft/contracts.md")
        self.assertTrue(contracts.within_cap("goldfish", "claude-haiku-5-5", "high", brief="CLI chore: rename files"))
        self.assertFalse(contracts.within_cap("goldfish", "claude-haiku-5-5", "low", brief="fix the sidebar overlap"))
        self.assertTrue(contracts.within_cap("goldfish", "sonnet", "", effort_known=False))
        self.assertFalse(contracts.within_cap("goldfish", "claude-sonnet-5-5", ""))
        self.assertFalse(contracts.within_cap("goldfish", "claude-opus-5-5", "low"))
        self.assertTrue(contracts.within_cap("goldfish", "gpt-6.1-terra", "low"))
        self.assertTrue(contracts.within_cap("goldfish", "gpt-6-luna", "medium", brief="cli chore"))
        self.assertFalse(contracts.within_cap("goldfish", "gpt-6.2-sol", "low"))
        m = {"calls": [300_000, 100_000], "capped_role": True, "role": "cto",
             "wakes": {"peer": 3}, "deliveries": 1, "by_wake": {"peer": 120_000}, "repeated": ["why?"]}
        found = contracts.breaches(m)
        self.assertEqual([t for _, t in found], [120_000, 50_000, None])

    def test_RAILS_23_tank_logs_the_plan_percent_and_drives_carefully(self):
        import spend
        from datetime import datetime, timedelta, timezone
        budget = {"careful_five_hour": 88, "careful_week": 88}
        with tempfile.TemporaryDirectory() as tmp:
            self.assertIn("tank: unmeasured", spend.tank_line(tmp))
            self.assertEqual(spend.tank_fails(tmp, budget), [])
            spend.record_tank(tmp, "Pro", 33, 52, week_resets="w1")
            spend.record_tank(tmp, "Pro", 40, 58, week_resets="w1")
            line = spend.tank_line(tmp, budget=budget)
            self.assertIn("Pro · 5h 40% · week 58% (+6 since the first log this weekly window)", line)
            self.assertIn("no extra usage, the limit is a hard stop", line)
            self.assertNotIn("DRIVE CAREFULLY", line)
            spend.record_tank(tmp, "Pro", 88, 70, week_resets="w1")
            line = spend.tank_line(tmp, budget=budget)
            self.assertIn("DRIVE CAREFULLY past 5-hour 88%", line)
            self.assertEqual(spend.tank_fails(tmp, budget), [])  # careful is never a freeze
            spend.record_tank(tmp, "Pro", 88, 100, week_resets="w1")
            self.assertIn("DRIVE CAREFULLY past 5-hour 88% and weekly 88%", spend.tank_line(tmp, budget=budget))
            self.assertEqual(len(spend.tank_fails(tmp, budget)), 1)  # the plan itself has stopped
            later = datetime.now(timezone.utc) + timedelta(hours=2)
            self.assertIn("stale: re-read get_usage", spend.tank_line(tmp, later))
        done = subprocess.run([sys.executable, str(CLI), "--tank", "plan=Pro", "5h=101", "week=1"],
                              capture_output=True, text=True, cwd=ROOT)
        self.assertEqual(done.returncode, 1, done.stdout)
        self.assertIn("percent outside 0..100", done.stdout)

    def test_RAILS_28_brief_without_screenshots_fails(self):
        import contracts
        base = {"role": "ceo", "calls": [10], "owner_briefs": 3, "shown": 0, "capped_role": False}
        self.assertTrue(any("0 receipt screenshots" in t for t, _ in contracts.breaches(base)))
        self.assertFalse(any("screenshots" in t for t, _ in contracts.breaches({**base, "shown": 2})))
        self.assertFalse(any("screenshots" in t for t, _ in contracts.breaches({**base, "role": "cto", "capped_role": True})))

    def test_RAILS_29_ceo_asking_for_a_decided_step_fails(self):
        import contracts
        asks = ["Approve the one live Hermes pass on the PC GPU?"]
        self.assertTrue(any("CEO asked" in t for t, _ in contracts.breaches({"role": "ceo", "owner_asks": asks})))
        self.assertFalse(contracts.breaches({"role": "ceo", "owner_asks": ["Which demo order do you want?"]}))
        two = ["Which demo order?", "Which title?"]
        self.assertTrue(any("2 asks" in t for t, _ in contracts.breaches({"role": "ceo", "owner_asks": two})))

    def test_RAILS_30_method_change_needs_a_valid_cooking_record(self):
        import cooking
        good = "Baseline: a\nChange: b\nWaste: 70 -> 50\nGoliath burn: inf -> 18\nBreach: none\nHeld-out: b agrees\nInterval: -9 .. -4 (95% bootstrap, seed 7)\nN: 12\nMinimum effect: 2\nSettings tried: 1\nClean findings: 0 of 9 sessions\nVerdict: kept\n"
        self.assertEqual(cooking.judge(good), [])
        self.assertTrue(cooking.judge(good.replace("Verdict: kept", "Verdict: kept\nBreach: x").replace("Breach: none", "Breach: rot")))
        self.assertIn("rotten food", cooking.judge(good.replace("inf -> 18", "5 -> 9"))[0])
        self.assertIn("lacks", cooking.judge("Baseline: a\n")[0])
        self.assertIn("Expires", cooking.judge(good.replace("kept", "provisional"))[0])
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, ".harness/evals/cooking").mkdir(parents=True)
            record = Path(tmp, ".harness/evals/cooking/2026-01-01-x.md")
            record.write_text(good)
            self.assertEqual(cooking.check(["skills/fix/SKILL.md", ".harness/evals/cooking/2026-01-01-x.md"], tmp), [])
            self.assertIn("no cooking record", cooking.check(["skills/suite/babysitting/babysitter.md"], tmp)[0])
            self.assertEqual(cooking.check(["README.md"], tmp), [])
            record.write_text(good.replace("Verdict: kept", "Verdict: provisional\nExpires: 2026-01-02"))
            from datetime import date
            self.assertEqual(cooking.audit(tmp, date(2026, 1, 1)), [])
            self.assertIn("expired", cooking.audit(tmp, date(2026, 1, 3))[0])

    def test_RAILS_31_owner_brief_in_the_wrong_language_fails(self):
        import contracts
        en = "The batch landed on dev and the burndown moved from 21 to 24 of 33, but the live pass is parked."
        es = "El lote quedó en dev y el burndown pasó de 21 a 24 de 33, pero la pasada en vivo está pendiente."
        hit = lambda texts, lang="es": [t for t, _ in contracts.breaches({"owner_lang": lang, "owner_texts": texts}) if "language:" in t]
        self.assertTrue(hit([en, es]))
        self.assertFalse(hit([es]))
        self.assertFalse(hit([en], lang=""))

    def test_antigravity_transcript_is_measured_and_detects_ceo_role(self):
        import re
        import pits
        rows = [
            {"type": "USER_INPUT", "content": "<USER_REQUEST>\nshot ROADMAP.md\n</USER_REQUEST>\n<ADDITIONAL_METADATA>ignored</ADDITIONAL_METADATA>"},
            {"type": "PLANNER_RESPONSE", "step_index": 1, "model": "gemini-4-carbon-medium",
             "input_tokens": 20000, "cache_read_tokens": 5000, "output_tokens": 300,
             "content": "CONF-1 · visible: live demo",
             "tool_calls": [{"name": "run_command", "args": {"CommandLine": "\"git status -sb\""}}]},
            {"type": "SYSTEM_MESSAGE", "content": "[Message] sender=sub-1 content=done"},
            {"type": "PLANNER_RESPONSE", "step_index": 2, "model": "gemini-4-carbon-medium",
             "input_tokens": 4000, "cache_read_tokens": 25000, "output_tokens": 200,
             "content": "CONF-1 · done"},
        ]
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "transcript.jsonl"
            p.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
            m = pits.measure(p, end_ids=re.compile(r"\bCONF-1\b"))
            self.assertEqual(m["role"], "ceo")
            self.assertEqual(m["calls"], [25000, 29000])
            self.assertEqual(m["output"], 500)
            self.assertEqual(m["wakes"], {"owner": 1, "child": 1})
            self.assertEqual(m["derail"], 0.0)
            self.assertIn("Bash", m["tools"])

    def test_antigravity_session_id_and_no_record_flag(self):
        import os
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import pits
        uid = "7626047d-262f-4bce-b994-40f38d29d632"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            p = root / "brain" / uid / ".system_generated" / "logs" / "transcript.jsonl"
            p.parent.mkdir(parents=True)
            rows = [
                {"type": "USER_INPUT", "content": "<USER_REQUEST>\nhi\n</USER_REQUEST>"},
                {"type": "PLANNER_RESPONSE", "step_index": 1, "input_tokens": 1000, "output_tokens": 50, "content": "ok"},
            ]
            p.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
            self.assertEqual(pits.session_id(p), uid)
            self.assertEqual(pits.session_id(root / "abc123.jsonl"), "abc123")
            out = []
            cwd = os.getcwd()
            try:
                os.chdir(root)
                code = pits.main(["--no-record", str(p)], out.append)
            finally:
                os.chdir(cwd)
            self.assertEqual(code, 0, out)
            self.assertTrue(any(f"pits: {uid[:8]}" in l for l in out), out)
            self.assertFalse((root / ".harness/pits").exists())

    def test_RAILS_32_dispatch_needs_a_fresh_tank_below_careful(self):
        import spend
        from datetime import datetime, timedelta, timezone
        budget = {"careful_five_hour": 88, "careful_week": 88}
        with tempfile.TemporaryDirectory() as tmp:
            self.assertIsNone(spend.dispatch_tank(tmp, {}))  # no careful line, no gate
            self.assertIn("no reading", spend.dispatch_tank(tmp, budget)[0])
            spend.record_tank(tmp, "Pro", 40, 50)
            self.assertIsNone(spend.dispatch_tank(tmp, budget))
            spend.record_tank(tmp, "Pro", 92, 50)
            self.assertIn("past its careful line (5-hour 88%)", spend.dispatch_tank(tmp, budget)[0])
            later = datetime.now(timezone.utc) + timedelta(hours=2)
            self.assertIn("no reading", spend.dispatch_tank(tmp, budget, later)[0])

    def test_cooking_checkpoints_cap_a_shot_and_gate_main(self):
        import cooking
        head = ("Baseline: a\nChange: b\nWaste: 40 -> 30\nGoliath burn: inf -> 18\nBreach: none\nHeld-out: b agrees\nInterval: -9 .. -4 (95% bootstrap, seed 7)\nN: 12\nMinimum effect: 2\nSettings tried: 1\nClean findings: 0 of 9 sessions\nVerdict: kept\n")
        point = lambda at, verdict="kept", burn="9 -> 7": f"Checkpoint: {at} abc1234 PC-3 waste 40 -> 30 burn {burn} receipt receipts/PC-3/a.md {verdict}\n"
        ok = head + "Shot: 06:00-06:50\n" + point("06:15") + point("06:35") + point("06:50")
        self.assertEqual(cooking.judge(ok), [])
        self.assertTrue(cooking.main_eligible(ok))
        long = head + "Shot: 06:00-07:00\n" + point("06:15") + point("07:00")
        self.assertIn("45 min pass", " ".join(cooking.judge(long)))
        self.assertIn("no `Checkpoint:` line", cooking.judge(head + "Shot: 06:00-06:30\n")[0])
        self.assertIn("kept without a better reward", cooking.judge(head + point("06:15", burn="7 -> 9"))[0])
        slice_reverted = head + "Shot: 06:00-06:30\n" + point("06:15", "reverted", "7 -> 9") + point("06:30")
        self.assertEqual(cooking.judge(slice_reverted), [])
        self.assertFalse(cooking.main_eligible(slice_reverted))
        self.assertEqual(cooking.judge(head), [])  # a record with no shot span is unchanged
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(cooking.slice_limit(tmp), 20)
            Path(tmp, "guardrail.toml").write_text("[budget]\ncheckpoint_minutes = 10\n")
            self.assertEqual(cooking.slice_limit(tmp), 10)

    def test_RAILS_33_tank_gate_refuses_new_sessions_past_careful(self):
        import io
        import os
        import tankgate
        usage = {"plan": {"status": "ok", "plan": "Pro", "windows": [
            {"label": "5-hour limit", "percentUsed": 97}, {"label": "Weekly \u00b7 all models", "percentUsed": 61}]}}
        with tempfile.TemporaryDirectory() as tmp:
            tankgate.FILE, tankgate.ALERTS = Path(tmp, "tank.json"), Path(tmp, "alerts.log")
            err = io.StringIO()
            self.assertEqual(tankgate.gate({}, now=1000, err=err), 2)  # no reading: ask once
            self.assertIn("get_usage", err.getvalue())
            self.assertEqual(tankgate.gate({}, now=1100, err=io.StringIO()), 0)  # then never freeze a session
            tankgate.record({"tool_response": json.dumps(usage)}, now=2000)
            err = io.StringIO()
            self.assertEqual(tankgate.gate({}, now=2100, err=err), 2)
            self.assertIn("5-hour 97%", err.getvalue())
            careful_only = {"plan": {**usage["plan"], "windows": [{"label": "5-hour limit", "percentUsed": 92}, {"label": "Weekly", "percentUsed": 61}]}}
            tankgate.record({"tool_response": json.dumps(careful_only)}, now=2200, err=io.StringIO())
            self.assertEqual(tankgate.gate({}, now=2300, err=io.StringIO()), 0)  # careful drives carefully, it never freezes
            tankgate.record({"tool_response": json.dumps({"plan": {**usage["plan"], "windows": [
                {"label": "5-hour limit", "percentUsed": 40}, {"label": "Weekly", "percentUsed": 61}]}})}, now=3000)
            self.assertEqual(tankgate.gate({}, now=3100, err=io.StringIO()), 0)
            self.assertEqual(tankgate.gate({}, now=3000 + 3700, err=io.StringIO()), 2)  # stale again: one ask

    def test_tank_alerts_log_each_level_once_and_rearm_below_eighty_five(self):
        import io
        import tankgate
        def usage(five, week=50):
            return {"plan": {"status": "ok", "plan": "Pro", "windows": [
                {"label": "5-hour limit", "percentUsed": five}, {"label": "Weekly \u00b7 all models", "percentUsed": week}]}}
        with tempfile.TemporaryDirectory() as tmp:
            tankgate.FILE, tankgate.ALERTS = Path(tmp, "tank.json"), Path(tmp, "alerts.log")
            read = lambda five, week=50: (lambda err: (tankgate.record({"tool_response": json.dumps(usage(five, week))},
                                                                       now=1000, err=err), err.getvalue()))(io.StringIO())
            self.assertEqual(read(78), (0, ""))
            code, text = read(79)
            self.assertEqual(code, 2)
            self.assertIn("tank alert (line 80%): 5-hour 79%", text)  # fires at 79, reads as 80
            self.assertEqual(read(88), (0, ""))  # the same level is reported once
            self.assertIn("tank careful (line 90%): 5-hour 89%", read(89)[1])  # fires at 89, reads as 90
            self.assertIn("tank critical (line 95%): 5-hour 95%", read(95)[1])  # third level at 95
            self.assertEqual(read(97), (0, ""))  # critical holds to reset
            self.assertIn("tank alert (line 80%): weekly 80%", read(30, 80)[1])  # the 5h window fell and re-armed
            self.assertEqual(read(30, 80), (0, ""))
            self.assertIn("tank alert (line 80%): 5-hour 79%", read(79, 80)[1])  # 5h re-armed under 79
            self.assertEqual(len(Path(tmp, "alerts.log").read_text().splitlines()), 5)

    def test_REF_31_every_test_a_contract_or_the_jump_spec_names_exists(self):
        sys.path.insert(0, str(CLI.parent))
        import contracts, re
        src = "".join(p.read_text() for p in ROOT.rglob("*_test.py"))
        named = [(c.name, n) for c in contracts.CONTRACTS for n in re.findall(r"`(test_[A-Za-z0-9_]+)`", c.check)]
        named += [("draft/quantum-jump.md", n) for n in re.findall(r"`(test_[A-Za-z0-9_]+)`", (ROOT.parent / "draft/quantum-jump.md").read_text())]
        self.assertGreater(len(named), 40)
        self.assertEqual([x for x in named if f"def {x[1]}(" not in src], [])  # a renamed or never-written test fails here
        rows = contracts.table()
        for name in ("A jump hands over its children", "The jump survives the tank", "Nesting is the hierarchy", "One tank line"):
            self.assertIn(name, rows)  # a row that an insert silently dropped fails here

    def test_REF_26_every_reading_is_logged_and_the_status_line_is_the_same_at_every_level(self):
        import io
        import os
        import tankgate
        def usage(five, week):
            return {"plan": {"status": "ok", "plan": "Pro", "windows": [
                {"label": "5-hour limit", "percentUsed": five}, {"label": "Weekly \u00b7 all models", "percentUsed": week}]}}
        with tempfile.TemporaryDirectory() as tmp:
            tankgate.FILE, tankgate.ALERTS = Path(tmp, "tank.json"), Path(tmp, "alerts.log")
            self.assertTrue(tankgate.status(now=10).startswith("tank unread:"))
            for now, five, week in ((100, 4, 40), (200, 4, 40), (300, 4, 90), (400, 95, 90)):
                tankgate.record({"tool_response": json.dumps(usage(five, week))}, now=now, err=io.StringIO())
            rows = [json.loads(l) for l in Path(tmp, "tank-ledger.jsonl").read_text().splitlines()]
            self.assertEqual([(r["ts"], r["five"], r["week"], r["level"]) for r in rows],
                             [(100, 4, 40, "ok"), (200, 4, 40, "ok"), (300, 4, 90, "careful"), (400, 95, 90, "critical")])  # repeats and holds are logged
            self.assertTrue(all(r["careful"] == 89 for r in rows))
            line = tankgate.status(now=450)
            self.assertTrue(line.startswith("tank critical:"), line)
            self.assertIn("5-hour 95%", line)
            self.assertIn("weekly 90%", line)
            self.assertIn("hard stop", line)
            tankgate.record({"tool_response": json.dumps(usage(4, 40))}, now=500, err=io.StringIO())
            self.assertTrue(tankgate.status(now=510).startswith("tank ok:"))
            self.assertTrue(tankgate.status(now=500 + 3700).startswith("tank unread:"))  # stale reads as unread, never as ok

    def test_REF_26_one_careful_line_for_the_alerts_the_gate_and_the_status(self):
        import io
        import os
        import tankgate
        week90 = {"plan": {"status": "ok", "plan": "Pro", "windows": [
            {"label": "5-hour limit", "percentUsed": 4}, {"label": "Weekly \u00b7 all models", "percentUsed": 90}]}}
        with tempfile.TemporaryDirectory() as tmp:
            tankgate.FILE, tankgate.ALERTS = Path(tmp, "tank.json"), Path(tmp, "alerts.log")
            try:
                for env, careful, code in (({}, 89, 2), ({"TANK_CAREFUL": "95"}, 95, 0), ({"TANK_LEVELS": "85,95,98"}, 95, 0),
                                           ({"TANK_CAREFUL": "oops"}, 89, 2)):  # code: 2 means past careful; the gate itself never freezes there
                    os.environ.pop("TANK_CAREFUL", None)
                    os.environ.pop("TANK_LEVELS", None)
                    os.environ.update(env)
                    tankgate.record({"tool_response": json.dumps(week90)}, now=1000, err=io.StringIO())
                    self.assertEqual(tankgate.careful(), careful, env)
                    self.assertEqual(tankgate.gate({}, now=1100, err=io.StringIO()), 0, env)  # past careful the gate lets work start
                    self.assertEqual(tankgate.status(now=1100).startswith("tank careful:"), code == 2, env)
            finally:
                os.environ.pop("TANK_CAREFUL", None)
                os.environ.pop("TANK_LEVELS", None)

    def test_RAILS_34_receipt_gate_refuses_a_claim_without_its_screenshot(self):
        import io
        import receiptgate
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "receipts/PC-2").mkdir(parents=True)
            Path(tmp, "receipts/PC-2/live.png").write_bytes(b"x")
            trail = Path(tmp, "t.jsonl")
            use = lambda name: json.dumps({"message": {"content": [{"type": "tool_use", "name": name}]}})
            trail.write_text(use("mcp__ccd_turn__wrap_up") + "\n")
            brief = {"cwd": tmp, "transcript_path": str(trail), "tool_input": {"recap": "PC-2 quedó en vivo"}}
            err = io.StringIO()
            self.assertEqual(receiptgate.check("brief", brief, err=err), 2)
            self.assertIn("live.png", err.getvalue())
            self.assertEqual(receiptgate.check("brief", {**brief, "tool_input": {"recap": "Working on it"}}, err=io.StringIO()), 0)
            bare = {"cwd": tmp, "tool_input": {"message": "PC-2 is live on dev"}}
            self.assertEqual(receiptgate.check("delivery", bare, err=io.StringIO()), 2)
            coaching = {"cwd": tmp, "tool_input": {"message": "Use start_session so each goldfish can deliver; no receipt needed"}}
            self.assertEqual(receiptgate.check("delivery", coaching, err=io.StringIO()), 0)  # not a result claim
            named = {"cwd": tmp, "tool_input": {"message": "PC-2 is live; receipts/PC-2/live.png says \"Took control of windows\""}}
            self.assertEqual(receiptgate.check("delivery", named, err=io.StringIO()), 0)
            self.assertEqual(receiptgate.check("brief", {"cwd": tmp + "/none", "tool_input": {"recap": "live"}}, err=io.StringIO()), 0)
            sent = json.dumps({"message": {"content": [{"type": "tool_use", "name": "SendUserFile",
                                                        "input": {"files": [str(Path(tmp, "receipts/PC-2/live.png"))]}}]}})
            trail.write_text(sent + "\n" + use("mcp__ccd_turn__wrap_up") + "\n")
            self.assertEqual(receiptgate.check("brief", brief, err=io.StringIO()), 2)  # sent, but no words about it
            said = {**brief, "tool_input": {"recap": "PC-2 quedó en vivo: «Took control of windows» cumple el visible"}}
            self.assertEqual(receiptgate.check("brief", said, err=io.StringIO()), 0)  # attached once and quoted: no loop
            again = {"cwd": tmp, "transcript_path": str(trail), "tool_use_id": "now",
                     "tool_input": {"files": [str(Path(tmp, "receipts/PC-2/live.png"))]}}
            self.assertEqual(receiptgate.attach(again, err=io.StringIO()), 2)  # a second send is refused
            trail.write_text(use("mcp__ccd_turn__wrap_up") + "\n")
            self.assertEqual(receiptgate.attach(again, err=io.StringIO()), 0)  # a first send passes

    def test_RAILS_35_rail_gate_refuses_a_decided_ask_and_the_wrong_language(self):
        import io
        import railgate
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "notes.md").write_text("Owner briefs are in Spanish.")
            Path(tmp, "guardrail.toml").write_text('[loop]\nnotes = "notes.md"\n')
            es = "El lote quedó en dev y el burndown pasó de 21 a 24 de 33, pero la pasada en vivo está pendiente."
            en = "The batch landed on dev and the burndown moved from 21 to 24 of 33, but the live pass is parked."
            self.assertEqual(railgate.brief({"cwd": tmp, "tool_input": {"recap": es}}, err=io.StringIO()), 0)
            self.assertEqual(railgate.brief({"cwd": tmp, "tool_input": {"recap": en}}, err=io.StringIO()), 2)
            err = io.StringIO()
            ask = {"cwd": tmp, "tool_input": {"recap": es, "ask": "Approve the live pass?"}}
            self.assertEqual(railgate.brief(ask, err=err), 2)
            self.assertIn("already decided", err.getvalue())
            choice = {"cwd": tmp, "tool_input": {"recap": es, "ask": "¿Qué título prefieres?"}}
            self.assertEqual(railgate.brief(choice, err=io.StringIO()), 0)
            self.assertEqual(railgate.brief({"cwd": tmp + "/none", "tool_input": {"recap": en}}, err=io.StringIO()), 0)


class JumpTests(unittest.TestCase):
    CWD = "/campus"
    NOW = "2026-12-02T23:00:00+00:00"

    def load(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("jump", ROOT / "fix/scripts/jump.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def chain(self, last="2026-12-02T22:21:00+00:00", state="idle", running=False):
        return [{"sessionId": "ceo", "cwd": self.CWD, "state": state, "isRunning": running, "lastActivityAt": last},
                {"sessionId": "lab", "cwd": "/lab", "state": "idle", "isRunning": False,
                 "lastActivityAt": "2026-12-02T22:59:00+00:00"}]

    def decide(self, sessions, open_tickets=2, five=12, week=80, jumps=(), age=60):
        from datetime import datetime
        jump = self.load()
        now = datetime.fromisoformat(self.NOW)
        tank = {"five": five, "week": week, "ts": now.timestamp() - age}
        healed = {"cwd": self.CWD, "ts": now.timestamp() - 1200, "phase": "healed"}  # already healed in place once
        return jump.decide(sessions, self.CWD, open_tickets, tank, now, [healed, *jumps])

    def test_REF_22_a_stalled_chain_with_an_open_ticket_gets_the_jump(self):
        self.assertEqual(self.decide(self.chain())[0], "jump")  # idle since 22:21, 39 min, tank 80%, 2 open
        self.assertEqual(self.decide(self.chain(running=True))[0], "none")  # working
        self.assertEqual(self.decide(self.chain(last="2026-12-02T22:55:00+00:00"))[0], "none")  # quiet only 5 min
        self.assertEqual(self.decide(self.chain(), open_tickets=0)[0], "none")  # nothing open
        self.assertEqual(self.decide([s for s in self.chain() if s["cwd"] != self.CWD])[0], "none")  # no campus session

    def test_REF_22_a_due_jump_waits_for_the_owner_the_reading_and_the_hour(self):
        self.assertEqual(self.decide(self.chain(state="needs_input"))[0], "wait")  # the owner is asked
        verdict, why = self.decide(self.chain(), week=90)
        self.assertEqual(verdict, "jump")  # the careful tank never blocks the one replacement CEO
        self.assertIn("this one replacement CEO only", why)
        self.assertEqual(self.decide(self.chain(), age=7200)[0], "wait")  # no reading from the last hour
        recent = {"cwd": self.CWD, "ts": 1796252400 - 600}
        from datetime import datetime
        self.assertEqual(self.decide(self.chain(), jumps=[{**recent, "ts": datetime.fromisoformat(self.NOW).timestamp() - 600}])[0], "wait")

    def test_REF_27_an_owner_ordered_jump_skips_the_ask_and_the_idle_minutes_never_the_hour_or_the_reading(self):
        from datetime import datetime
        asking = self.chain(state="needs_input")
        self.assertEqual(self.decide(asking)[0], "wait")
        jump = self.load()
        now = datetime.fromisoformat(self.NOW)
        tank = {"five": 4, "week": 90, "ts": now.timestamp() - 60}
        go = lambda sessions, t=tank, jumps=(): jump.decide(sessions, self.CWD, 2, t, now, list(jumps), ordered=True)[0]
        self.assertEqual(go(asking), "jump")
        self.assertEqual(go(self.chain(last="2026-12-02T22:59:00+00:00")), "jump")  # one minute quiet
        self.assertEqual(go(asking, t={**tank, "ts": now.timestamp() - 7200}), "wait")  # no reading
        self.assertEqual(go(asking, jumps=[{"cwd": self.CWD, "ts": now.timestamp() - 600}]), "wait")  # the hour
        self.assertEqual(go(self.chain(running=True)), "none")  # a working chain is never replaced

    def test_REF_27_the_jumps_own_start_passes_the_tank_gate_once_and_nothing_else_does(self):
        jump = self.load()
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp, "jumps.jsonl")
            log.write_text(json.dumps({"ts": 1000, "cwd": self.CWD, "why": "x"}) + "\n")
            start = lambda **kw: {"tool_name": "mcp__ccd_session__start_session",
                                  "tool_input": {"cwd": self.CWD, "prompt": "shot ROADMAP.md", **kw}}
            allow = lambda payload, now=1100: jump.allow_start(payload, log=log, now=now)
            self.assertFalse(allow(start(prompt="shot ROADMAP.md and also fix X")))  # the prompt is the whole rail
            self.assertFalse(allow(start(cwd="/other")))  # another campus
            self.assertFalse(allow({**start(), "tool_name": "Agent"}))  # never a subagent
            self.assertFalse(allow(start(), now=1000 + 601))  # the token expired
            self.assertTrue(allow(start()))
            self.assertFalse(allow(start()))  # one use
            self.assertTrue(json.loads(log.read_text().splitlines()[0])["used"])

    def test_REF_22_the_cli_prints_one_line_records_the_jump_and_never_archives(self):
        import io, subprocess
        with tempfile.TemporaryDirectory() as tmp:
            tank = Path(tmp, "tank.json")
            log = Path(tmp, "jumps.jsonl")
            from datetime import datetime
            ts = datetime.fromisoformat(self.NOW).timestamp()
            tank.write_text(json.dumps({"five": 12, "week": 80, "ts": ts - 60}))
            args = [sys.executable, str(ROOT / "fix/scripts/jump.py"), "--cwd", self.CWD, "--open", "2", "--now", self.NOW,
                    "--tank", str(tank), "--log", str(log), "--record"]
            log.write_text(json.dumps({"cwd": self.CWD, "ts": ts - 1200, "phase": "healed"}) + "\n")
            run = lambda: subprocess.run(args, input=json.dumps(self.chain()), text=True, capture_output=True)
            first = run()
            self.assertEqual(first.returncode, 1, first.stderr)
            self.assertIn("start_session initiation user_asked, context fresh, cwd /campus, prompt `shot ROADMAP.md`", first.stdout)
            self.assertNotIn("archive", first.stdout.lower())
            self.assertEqual(len(log.read_text().splitlines()), 2)
            second = run()
            self.assertEqual((second.returncode, second.stdout.split(":")[0]), (0, "wait"))  # one jump per hour


class DeliveryTests(unittest.TestCase):
    def load(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("delivery", ROOT / "fix/scripts/delivery.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def chain(self, ceo, cto, fish, fish_state="unread"):
        return [
            {"sessionId": "ceo", "name": "ceo", "state": "idle", "isRunning": False, "lastActivityAt": ceo},
            {"sessionId": "cto", "name": "cto", "state": "idle", "isRunning": False, "startedBy": "ceo", "lastActivityAt": cto},
            {"sessionId": "fish", "name": "fish", "state": fish_state, "isRunning": False, "startedBy": "cto", "lastActivityAt": fish},
        ]

    def test_delivery_to_an_idle_receiver_is_flagged_until_it_wakes(self):
        delivery, now = self.load(), self.load().when("2026-12-02T05:54:00Z")
        sessions = self.chain("2026-12-02T05:45:00Z", "2026-12-02T05:41:00Z", "2026-12-02T05:41:30Z")
        hops = delivery.stale_hops(sessions, now)
        self.assertEqual([(h["child"], h["receiver"]) for h in hops], [("fish", "cto")])
        self.assertIn("read it, QA it", hops[0]["wake"])
        woke = self.chain("2026-12-02T05:45:00Z", "2026-12-02T05:50:00Z", "2026-12-02T05:41:30Z")
        self.assertEqual(delivery.stale_hops(woke, now), [])

    def test_delivery_waits_out_the_grace_and_never_flags_a_running_receiver(self):
        delivery = self.load()
        sessions = self.chain("2026-12-02T05:45:00Z", "2026-12-02T05:41:00Z", "2026-12-02T05:50:00Z")
        self.assertEqual(delivery.stale_hops(sessions, delivery.when("2026-12-02T05:53:00Z")), [])
        self.assertEqual(len(delivery.stale_hops(sessions, delivery.when("2026-12-02T05:55:00Z"))), 1)
        sessions[1]["state"] = "working"
        self.assertEqual(delivery.stale_hops(sessions, delivery.when("2026-12-02T06:30:00Z")), [])
        sessions[1]["state"], sessions[2]["isArchived"] = "idle", True
        self.assertEqual(delivery.stale_hops(sessions, delivery.when("2026-12-02T06:30:00Z")), [])

    def test_delivery_cli_exits_one_and_names_the_receiver_to_wake(self):
        import io
        delivery = self.load()
        sessions = self.chain("2026-12-02T05:45:00Z", "2026-12-02T05:41:00Z", "2026-12-02T05:41:30Z")
        lines = []
        code = delivery.main(["--now", "2026-12-02T05:54:00Z"], stdin=io.StringIO(json.dumps(sessions)), out=lines.append)
        self.assertEqual((code, len(lines)), (1, 1))
        self.assertIn("SendMessage cto:", lines[0])
        young = self.chain("2026-12-02T05:45:00Z", "2026-12-02T05:41:00Z", "2026-12-02T05:51:00Z")
        lines.clear()
        self.assertEqual(delivery.main(["--now", "2026-12-02T05:53:00Z"], stdin=io.StringIO(json.dumps(young)), out=lines.append), 0)
        self.assertEqual(lines, ["recheck: 181 s"])
        self.assertEqual(delivery.main(["--bogus"], stdin=io.StringIO("[]"), out=lines.append), 2)


class Firing(unittest.TestCase):
    def test_a_gate_firing_is_one_line_in_its_sessions_own_log(self):
        import tempfile
        import firing
        with tempfile.TemporaryDirectory() as tmp:
            firing.log("g", 2, "s/1", base=tmp)
            self.assertIn('"refuse"', (Path(tmp) / "g/s-1.jsonl").read_text())


class SeparateLedgers(unittest.TestCase):
    """Each session writes its own file; the ledger is merged only when read."""

    def test_every_session_and_tank_reading_has_its_own_file_and_old_rows_still_read(self):
        import spend
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".harness").mkdir()
            (root / spend.LEDGER).write_text(json.dumps({"ts": "2026-01-01T00:00:00Z", "session": "old", "input": 5}) + "\n")
            spend.record(root, {"ts": "2026-02-01T00:00:00Z", "session": "a/1", "input": 1, "derail": 0.1})
            spend.record(root, {"ts": "2026-03-01T00:00:00Z", "session": "b", "input": 2})
            spend.record(root, {"ts": "2026-03-02T00:00:00Z", "session": "a/1", "input": 9, "derail": 0.7})
            spend.record_tank(root, "pro", 10, 20)
            files = sorted(p.name for p in (root / spend.DIR).iterdir())
            self.assertEqual(files, ["a-1.jsonl", "b.jsonl", "tank.jsonl"])
            self.assertEqual({k: v["input"] for k, v in spend.sessions(root).items()}, {"old": 5, "a/1": 9, "b": 2})
            self.assertEqual(spend.previous(root, "derail", session="a/1"), 0.7)
            self.assertEqual(len(spend.tanks(root)), 1)
            self.assertEqual((root / spend.LEDGER).read_text().count("\n"), 1)  # the old file is only read, never written again


class SeparatePushback(unittest.TestCase):
    def test_each_session_logs_to_its_own_file_and_a_repeat_is_still_found(self):
        import watch
        found = [{"kind": "sabotage", "turn": 1, "line": "want me to?", "rule": "closing-ask"}]
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "pushback"
            first = watch.escalate(found, folder, "s/1")
            second = watch.escalate(found, folder, "s2")
            self.assertEqual(sorted(p.name for p in folder.iterdir()), ["s-1.jsonl", "s2.jsonl"])
            self.assertFalse(any(f["kind"] == "breach" for f in first))
            self.assertTrue(any(f["kind"] == "breach" for f in second))


if __name__ == "__main__":
    unittest.main()
