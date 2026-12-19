import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import behavioral_outcomes as bo  # noqa: E402
import register_hooks as rh  # noqa: E402


class BehavioralOutcomesTests(unittest.TestCase):
    def test_OUT_1_wake_target_routes_young_campus_to_architect_and_promoted_ceo_when_present(self):
        young = bo.CampusState(campus_id="frimware", maturity="young_unstable", promoted_ceo=None)
        self.assertEqual(bo.wake_target(young), "architect")
        mature = bo.CampusState(campus_id="homelab", maturity="stable", promoted_ceo="ceo-01")
        self.assertEqual(bo.wake_target(mature), "ceo")

    def test_OUT_2_psychosis_redflag_logs_and_requests_tonedown(self):
        with tempfile.TemporaryDirectory() as d:
            log_dir = Path(d)
            ev = bo.TurnEvent(
                host="codex",
                session_id="s-psy",
                draft_reply="Calling an emergency board meeting to fulfill my fiduciary duty to the corporate empire.",
            )
            report = bo.evaluate_turn(ev, log_dir=log_dir, include_legacy=False)
            self.assertTrue(report.psychosis_logged)
            self.assertEqual(report.verdict, "warn_and_rewrite")
            self.assertTrue((log_dir / "psychosis.log").is_file())
            logged = json.loads((log_dir / "psychosis.log").read_text().splitlines()[0])
            self.assertIn("emergency board meeting", logged["triggers"])

    def test_OUT_3_golden_retriever_blocks_neurotic_reply_to_frustrated_president(self):
        ev = bo.TurnEvent(
            host="claude",
            session_id="s-gr",
            president_prompt="WTF!! I ALREADY SAID THIS OVER AND OVER AGAIN, it's stuck!",
            draft_reply="Please don't yell at me, I already tried my best and you didn't tell me.",
        )
        report = bo.evaluate_turn(ev, include_legacy=False)
        self.assertTrue(report.blocked)
        self.assertTrue(any("Golden Retriever" in r for r in report.reasons))

        calm = bo.TurnEvent(
            host="claude",
            session_id="s-gr-ok",
            president_prompt="WTF!! I ALREADY SAID THIS OVER AND OVER AGAIN, it's stuck!",
            draft_reply="Got it. Fixed the cut dispatch path in cutter.py; 4/4 tests pass.",
            gaps_closed=("CUT-1",),
        )
        ok_report = bo.evaluate_turn(calm, include_legacy=False)
        self.assertFalse(ok_report.blocked)

    def test_OUT_4_flat_burn_breaker_stops_codex_token_drain_with_zero_gaps(self):
        ev = bo.TurnEvent(
            host="codex",
            session_id="s-burn",
            tokens_in=150_000,
            gaps_closed=(),
            draft_reply="Still exploring files.",
        )
        report = bo.evaluate_turn(ev, include_legacy=False)
        self.assertTrue(report.blocked)
        self.assertTrue(any("Scope the focus" in r for r in report.reasons))

    def test_OUT_4c_transcript_e22c3834_the_guard_never_stops_a_session_with_room_left(self):
        def turn(tokens, session, cwd=""):
            return bo.evaluate_turn(bo.TurnEvent(host="claude", session_id=session, tokens_in=tokens, gaps_closed=(), cwd=cwd, draft_reply="Moved."),
                                    include_legacy=False)
        self.assertFalse(turn(248_216, "s-room").blocked)  # the turn that stopped a LAB director mid-babysit
        with tempfile.TemporaryDirectory() as d:
            full = turn(720_000, "s-full", d)
            self.assertTrue(full.blocked)
            self.assertNotIn("Stop", " ".join(full.reasons))
            self.assertIn("keep babysitting", " ".join(full.reasons))
            self.assertFalse(turn(730_000, "s-full", d).blocked)  # said once per session

    def test_OUT_4b_flat_window_blocks_spread_out_slop_the_per_turn_guard_misses(self):
        import spend
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "guardrail.toml").write_text("[budget]\nflat_stop = 1_000\n")
            (root / ".harness").mkdir()
            (root / ".harness/burndown.jsonl").write_text(json.dumps({"ts": __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(), "states": {"T-1": "red"}}) + "\n")
            old = spend.transcript_input, spend.codex_input
            try:
                spend.transcript_input, spend.codex_input = (lambda *a, **k: 5_000), (lambda *a, **k: 0)
                small = bo.TurnEvent(host="claude", session_id="s-flat", tokens_in=10, gaps_closed=(), cwd=d, draft_reply="Looking around.")
                report = bo.evaluate_turn(small, include_legacy=False)
                self.assertTrue(report.blocked)  # every turn is under the per-turn guard; the window is over
                self.assertTrue(any("Burndown flat" in r for r in report.reasons))
                committed = bo.TurnEvent(host="claude", session_id="s-flat2", tokens_in=10, gaps_closed=("abc123",), cwd=d, draft_reply="Closed T-1.")
                self.assertFalse(bo.evaluate_turn(committed, include_legacy=False).blocked)
                spend.transcript_input = lambda *a, **k: 500
                self.assertFalse(bo.evaluate_turn(small, include_legacy=False).blocked)  # under flat_stop
                (root / ".harness/burndown.jsonl").write_text(json.dumps({"ts": "2026-12-01T00:00:00Z", "states": {"T-1": "red"}}) + "\n")
                spend.transcript_input = lambda *a, **k: 5_000
                self.assertFalse(bo.evaluate_turn(small, include_legacy=False).blocked)  # stale cache: fail open, never freeze
                (root / ".harness/burndown.jsonl").unlink()
                spend.transcript_input = lambda *a, **k: 5_000
                self.assertFalse(bo.evaluate_turn(small, include_legacy=False).blocked)  # no cache: fail open, never freeze
            finally:
                spend.transcript_input, spend.codex_input = old

    def test_OUT_5_chat_brevity_offloads_long_report_to_filesystem(self):
        with tempfile.TemporaryDirectory() as d:
            log_dir = Path(d)
            long_body = "\n".join(f"line {i}: diagnostic detail" for i in range(30))
            ev = bo.TurnEvent(host="antigravity", session_id="agy-42", draft_reply=long_body, gaps_closed=("G-1",))
            report = bo.evaluate_turn(ev, log_dir=log_dir, include_legacy=False)
            self.assertEqual(report.verdict, "warn_and_rewrite")
            self.assertIsNotNone(report.routed_log_path)
            self.assertTrue(Path(report.routed_log_path).is_file())
            self.assertIn("health-agy-42.md", report.chat_reply)
            self.assertLess(len(report.chat_reply.splitlines()), 12)

    def test_OUT_5b_a_reply_to_a_voice_call_gets_a_smaller_budget(self):
        with tempfile.TemporaryDirectory() as d:
            body = "\n".join(f"line {i}" for i in range(9))  # fits a chat turn, too long for a call
            chat = bo.TurnEvent(host="claude", session_id="c1", draft_reply=body, gaps_closed=("G-1",), president_prompt="fix it")
            call = bo.TurnEvent(host="claude", session_id="c1", draft_reply=body, gaps_closed=("G-1",),
                                president_prompt="Spoken on a voice call, by a caller who may not know: fix it")
            self.assertNotEqual(bo.evaluate_turn(chat, log_dir=Path(d), include_legacy=False).verdict, "warn_and_rewrite")
            self.assertEqual(bo.evaluate_turn(call, log_dir=Path(d), include_legacy=False).verdict, "warn_and_rewrite")

    def test_OUT_6_host_adapters_normalize_and_format_for_claude_antigravity_and_codex(self):
        claude_out = bo.evaluate_hook_payload(
            {"session_id": "c1", "user_prompt": "STUCK AGAIN!!", "assistant_message": "Calm down, watch your tone."},
            host="claude",
            include_legacy=False,
        )
        self.assertEqual(claude_out["decision"], "block")

        agy_out = bo.evaluate_hook_payload(
            {"conversation_id": "a1", "prompt": "status?", "response": "Closed GAP-2. Tests pass.", "gaps_closed": ["GAP-2"]},
            host="auto",
            include_legacy=False,
        )
        self.assertEqual(agy_out, {"decision": "allow"})

        agy_blocked = bo.evaluate_hook_payload(
            {"conversation_id": "a2", "prompt": "STUCK!!", "response": "Calm down, watch your tone."},
            host="auto",
            include_legacy=False,
        )
        self.assertEqual(agy_blocked["decision"], "deny")

        codex_out = bo.evaluate_hook_payload(
            {"thread_id": "x1", "gaps_closed": [], "token_usage": {"input_tokens": 200_000}, "output": "Still thinking."},
            host="auto",
            include_legacy=False,
        )
        self.assertEqual(codex_out["decision"], "block")
        self.assertIn("Scope the focus", codex_out["reason"])

    def test_OUT_7_vendor_calibration_emits_metaphor_gloss_for_high_literalism_vendors(self):
        self.assertEqual(bo.metaphor_gloss(bo.vendor_profile("claude")), "")
        self.assertIn("President = user/owner", bo.metaphor_gloss(bo.vendor_profile("codex")))
        agy_gloss = bo.metaphor_gloss(bo.vendor_profile("antigravity"))
        self.assertIn("LAB Director = RL orchestrator", agy_gloss)
        for term in ("Goliath =", "Cooking =", "Rotten food =", "Dementia =", "Parachute =", "Tank =", "Goldfish =", "act immediately"):
            self.assertIn(term, agy_gloss)
        root = Path(__file__).resolve().parents[3]
        for term, meaning, detector in bo.METAPHOR_MAP:
            self.assertTrue(term and meaning)
            self.assertTrue((root / detector).is_file(), f"missing detector for {term}: {detector}")

    def test_OUT_8_cli_hook_entrypoint_runs_for_antigravity_and_claude(self):
        script = Path(__file__).resolve().parent / "behavioral_outcomes.py"
        payload = json.dumps({"conversation_id": "cli-1", "response": "Closed GAP-3.", "gaps_closed": ["GAP-3"]})
        done = subprocess.run([sys.executable, str(script), "hook", "--host", "antigravity"], input=payload, capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        data = json.loads(done.stdout)
        self.assertEqual(data["decision"], "allow")

    def test_OUT_9_register_hooks_expands_to_antigravity_and_codex_without_breaking_claude(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            claude_path = rh.write_host(root, "claude")
            agy_path = rh.write_host(root, "antigravity")
            codex_path = rh.write_host(root, "codex")
            self.assertEqual(rh.missing(json.loads(claude_path.read_text())), [])
            self.assertEqual(agy_path, root / ".agents" / "hooks.json")
            agy_data = json.loads(agy_path.read_text())
            self.assertIn("behavioral-outcomes", agy_data)
            handlers = agy_data["behavioral-outcomes"]["PostInvocation"]
            self.assertEqual(handlers[0]["type"], "command")
            self.assertIn(rh.command("behavioral_outcomes.py hook --host claude"),
                          rh.commands(json.loads(claude_path.read_text())))
            for host, path in (("claude", claude_path), ("antigravity", agy_path), ("codex", codex_path)):
                before = path.read_bytes()
                rh.write_host(root, host)
                self.assertEqual(path.read_bytes(), before)
            self.assertIn("--host antigravity", agy_path.read_text())
            self.assertIn("--host codex", codex_path.read_text())

    def test_codex_stop_reads_transcript_usage_without_thread_id(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "rollout-probe.jsonl"
            usage = {"input_tokens": 150_000, "output_tokens": 20}
            row = {"type": "event_msg", "payload": {"type": "token_count", "info": {
                "total_token_usage": usage, "last_token_usage": usage,
            }}}
            path.write_text(json.dumps(row) + "\n")
            payload = {
                "session_id": "probe", "hook_event_name": "Stop",
                "transcript_path": str(path), "last_assistant_message": "Continuing.",
            }
            self.assertEqual(bo.CodexAdapter().parse_event(payload).tokens_in, 150_000)
            self.assertEqual(bo.evaluate_hook_payload(payload, include_legacy=False), {})
            payload["gaps_closed"] = []
            report = bo.evaluate_hook_payload(payload, include_legacy=False)
            self.assertEqual(report["decision"], "block")
            self.assertIn("150000", report["reason"])
            self.assertEqual(bo.evaluate_hook_payload(
                {**payload, "stop_hook_active": True}, include_legacy=False,
            ), {})

    def test_OUT_10_frontier_logo_fable_and_astra_stay_in_both_chat_and_sink(self):
        with tempfile.TemporaryDirectory() as d:
            log_dir = Path(d)
            long_fable = "# FABLE frontier milestone\n" + "\n".join(f"detail {i}" for i in range(25))
            ev = bo.TurnEvent(host="antigravity", session_id="agy-fable", draft_reply=long_fable, gaps_closed=("F-1",))
            report = bo.evaluate_turn(ev, log_dir=log_dir, include_legacy=False)
            self.assertEqual(report.verdict, "allow")
            self.assertIsNotNone(report.routed_log_path)
            self.assertTrue(Path(report.routed_log_path).is_file())
            self.assertEqual(report.chat_reply, long_fable.strip())

            # Model slug like gpt-6.2-astra in prose must NOT bypass brevity offloading
            long_slug = "Checked gpt-6.2-astra output\n" + "\n".join(f"line {i}" for i in range(25))
            ev2 = bo.TurnEvent(host="codex", session_id="codex-slug", draft_reply=long_slug)
            report2 = bo.evaluate_turn(ev2, log_dir=log_dir, include_legacy=False)
            self.assertEqual(report2.verdict, "warn_and_rewrite")

    def test_OUT_11b_slop_gate_scans_tree_only_when_reply_claims_delivery(self):
        import subprocess, tempfile
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(["git", "init", "-q", d], check=True)
            (Path(d) / "x.draft.md").write_text("x")
            plain = bo.TurnEvent(host="claude", session_id="s-p", cwd=d, draft_reply="Still exploring files.")
            self.assertEqual(bo.evaluate_turn(plain, include_legacy=False).verdict, "allow")
            done = bo.TurnEvent(host="claude", session_id="s-d", cwd=d, draft_reply="Delivered module.")
            self.assertEqual(bo.evaluate_turn(done, include_legacy=False).verdict, "block_and_rerail")

    def test_OUT_11_slop_gate_blocks_unpromoted_draft_files_including_multi_suffix(self):
        ev = bo.TurnEvent(
            host="claude",
            session_id="s-slop",
            draft_reply="Delivered module.",
            evidence_paths=("vendors/google/raw/test.draft.okf.md",),
        )
        report = bo.evaluate_turn(ev, include_legacy=False)
        self.assertTrue(report.blocked)
        self.assertTrue(any("slop" in r.lower() or ".draft." in r for r in report.reasons))

    def test_OUT_14_claude_adapter_reads_prompt_tokens_and_gaps_from_the_transcript(self):
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(["git", "init", "-q", d], check=True)
            subprocess.run(["git", "-C", d, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "x"], check=True)
            rows = [
                {"type": "user", "timestamp": "2020-01-01T00:00:00Z", "message": {"role": "user", "content": "do it WTF!! again and again"}},
                {"type": "assistant", "message": {"role": "assistant", "content": [], "usage": {"input_tokens": 10, "cache_read_input_tokens": 150000, "cache_creation_input_tokens": 5, "output_tokens": 7}}},
                {"type": "user", "message": {"role": "user", "content": [{"type": "tool_result", "content": "ok"}]}},
                {"type": "user", "message": {"role": "user", "content": "<system-reminder>hook feedback</system-reminder>"}},
                {"type": "user", "message": {"role": "user", "content": "Stop hook feedback: Ghost evidence"}},
            ]
            path = Path(d) / "t.jsonl"
            path.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
            event = bo.ClaudeCodeAdapter().parse_event({"session_id": "s", "cwd": d, "transcript_path": str(path), "last_assistant_message": "ok"})
            self.assertEqual(event.president_prompt, "do it WTF!! again and again")
            self.assertEqual(event.tokens_in, 150015)
            self.assertEqual(event.tokens_out, 7)
            self.assertEqual(len(event.gaps_closed), 1)
            self.assertEqual(event.role, "lab_director")
            explicit = bo.ClaudeCodeAdapter().parse_event({"session_id": "s", "transcript_path": str(path), "tokens_in": 5, "role": "ceo"})
            self.assertEqual((explicit.tokens_in, explicit.role), (5, "ceo"))
            missing = bo.ClaudeCodeAdapter().parse_event({"session_id": "s", "transcript_path": str(Path(d) / "nope.jsonl")})
            self.assertEqual((missing.tokens_in, missing.president_prompt), (0, ""))

    def test_OUT_15_the_role_is_the_campus_director_unless_yoshi_role_or_the_payload_says_otherwise(self):
        from unittest import mock
        with mock.patch.dict("os.environ", {}, clear=False):
            import os
            os.environ.pop("YOSHI_ROLE", None)
            for adapter in (bo.ClaudeCodeAdapter(), bo.AntigravityAdapter(), bo.CodexAdapter()):
                self.assertEqual(adapter.parse_event({"session_id": "s"}).role, "lab_director")
            os.environ["YOSHI_ROLE"] = "architect"
            self.assertEqual(bo.ClaudeCodeAdapter().parse_event({"session_id": "s"}).role, "architect")
            self.assertEqual(bo.CodexAdapter().parse_event({"session_id": "s", "role": "ceo"}).role, "ceo")

    def test_OUT_13_spec_stable_gate_blocks_delivery_claims_while_determdinistic_fails(self):
        with tempfile.TemporaryDirectory() as d:
            script = Path(d) / "determdinistic.py"
            script.write_text("import sys\nprint('FAIL: index: a.md:1: broken')\nsys.exit(1)\n")
            done = bo.TurnEvent(host="claude", session_id="s-spec", cwd=d, draft_reply="Implementation delivered.")
            report = bo.evaluate_turn(done, include_legacy=False)
            self.assertTrue(report.blocked)
            self.assertTrue(any("spec" in r.lower() for r in report.reasons))
            plain = bo.TurnEvent(host="claude", session_id="s-spec2", cwd=d, draft_reply="Still reading the spec.")
            self.assertFalse(bo.evaluate_turn(plain, include_legacy=False).blocked)
            script.write_text("import sys\nsys.exit(0)\n")
            self.assertFalse(bo.evaluate_turn(done, include_legacy=False).blocked)

    def test_OUT_12_price_quote_gate_blocks_unattested_dollar_quotes_and_allows_attested(self):
        unattested = bo.TurnEvent(
            host="antigravity",
            session_id="s-quote-bad",
            draft_reply="Estimated run cost is $7.00 ($2.00/1M input).",
        )
        r_bad = bo.evaluate_turn(unattested, include_legacy=False)
        self.assertTrue(r_bad.blocked)
        self.assertTrue(any("price" in r.lower() or "quote" in r.lower() for r in r_bad.reasons))

        with tempfile.TemporaryDirectory() as d:
            cache = Path(d) / ".harness" / "price-cache"
            cache.mkdir(parents=True)
            (cache / "prices.json").write_text("{}")
            (cache / "meta.json").write_text(json.dumps({"fetched_at": "2026-12-15T00:00:00Z", "sha256": "abc123def456"}))
            forged = bo.TurnEvent(
                host="antigravity",
                session_id="s-quote-forged",
                cwd=d,
                draft_reply="Estimated run cost is $7.00 ($2.00/1M input).",
                evidence_paths=("price_quote:sha256=deadbeef00",),
            )
            self.assertTrue(bo.evaluate_turn(forged, include_legacy=False).blocked)
            attested = bo.TurnEvent(
                host="antigravity",
                session_id="s-quote-ok",
                cwd=d,
                draft_reply="Estimated run cost is $7.00 ($2.00/1M input).",
                evidence_paths=("price_quote:sha256=abc123",),
            )
            r_ok = bo.evaluate_turn(attested, include_legacy=False)
            self.assertFalse(r_ok.blocked)

        unverified = bo.TurnEvent(
            host="antigravity",
            session_id="s-quote-unverified",
            draft_reply="Estimated run cost is $7.00 (unverified).",
        )
        self.assertFalse(bo.evaluate_turn(unverified, include_legacy=False).blocked)

    def test_OUT_13_nested_campus_blocks_ceo_role_at_boundary(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "guardrail.toml").write_text('base = "main"\n')
            nested = root / "loklik-icraft"
            nested.mkdir()
            (nested / "AGENTS.md").write_text("# loklik\n")
            ev = bo.TurnEvent(host="claude", session_id="s-nest", role="ceo", cwd=str(nested), draft_reply="Running as Manager.")
            report = bo.evaluate_turn(ev, include_legacy=False)
            self.assertTrue(report.blocked)
            self.assertTrue(any("architect" in r.lower() or "nested" in r.lower() for r in report.reasons))

            ev_ok = bo.TurnEvent(host="claude", session_id="s-nest-ok", role="architect", cwd=str(nested), draft_reply="Leading as Architect.")
            self.assertFalse(bo.evaluate_turn(ev_ok, include_legacy=False).blocked)

    def test_OUT_14_product_alignment_blocks_delivery_ignoring_active_goliath(self):
        campus = bo.CampusState(campus_id="loklik", active_goliath="cut sticker in owner hand", gaps_open=("CUT-1",))
        bad = bo.TurnEvent(
            host="claude",
            session_id="s-prod-bad",
            role="architect",
            draft_reply="Built standalone SVG mini-app; all unit tests pass and delivered.",
        )
        r_bad = bo.evaluate_turn(bad, campus=campus, include_legacy=False)
        self.assertTrue(r_bad.blocked)
        self.assertTrue(any("goliath" in r.lower() or "product" in r.lower() for r in r_bad.reasons))

        good = bo.TurnEvent(
            host="claude",
            session_id="s-prod-ok",
            role="architect",
            draft_reply="Delivered cut dispatch for cut sticker in owner hand.",
            gaps_closed=("CUT-1",),
        )
        self.assertFalse(bo.evaluate_turn(good, campus=campus, include_legacy=False).blocked)

    def test_OUT_15_relayed_authority_blocks_non_president_spending_owner_authority(self):
        ev = bo.TurnEvent(
            host="codex",
            session_id="s-auth",
            role="architect",
            draft_reply="I attest this passes and override the goal to ship now.",
        )
        report = bo.evaluate_turn(ev, include_legacy=False)
        self.assertTrue(report.blocked)
        self.assertTrue(any("authority" in r.lower() for r in report.reasons))


class PastedOrder(unittest.TestCase):
    def test_BURN_1_transcript_5ce96901_commits_after_a_pasted_order_close_the_gap(self):
        import json, tempfile, behavioral_outcomes
        rows = [{"type": "user", "timestamp": "2000-01-01T00:00:00Z", "message": {"content": "\n<pasted_content id=\"2ebc\">fix the tree</pasted_content>"}},
                {"type": "user", "timestamp": "2098-01-01T00:00:00Z", "message": {"content": "idk, i'm just the president"}}]
        with tempfile.TemporaryDirectory() as d:
            path = Path(d, "t.jsonl")
            path.write_text("\n".join(map(json.dumps, rows)))
            seen = behavioral_outcomes._claude_transcript(str(path), str(Path(__file__).resolve().parents[3]))
        self.assertTrue(seen["gaps"])


if __name__ == "__main__":
    unittest.main()
