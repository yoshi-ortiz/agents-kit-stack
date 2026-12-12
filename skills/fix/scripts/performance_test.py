import json
import sys
import tempfile
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import performance  # noqa: E402


class Performance(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.home = self.root / "home"
        self.home.mkdir()

    def test_PERF_1_a_vendor_cache_older_than_its_limit_is_stale_and_unproven_with_the_command_to_refresh(self):
        d = self.home / ".cache/kit/vendors/anthropic"
        d.mkdir(parents=True)
        (d / "meta.json").write_text(json.dumps({"fetched": time.time() - 9 * 86400, "models": [{"id": "m"}]}))
        verdict, why, missing = performance.vendors({"max_age_days": 3, "anthropic": {"agents": ["claude-code"], "models": "x"}}, self.home)
        self.assertEqual(verdict, "unproven")
        self.assertIn("anthropic", why)
        self.assertIn("refresh", missing)

    def test_PERF_1_a_fresh_cache_with_models_is_proven_and_a_missing_one_is_unproven(self):
        d = self.home / ".cache/kit/vendors/anthropic"
        d.mkdir(parents=True)
        (d / "meta.json").write_text(json.dumps({"fetched": time.time() - 3600, "models": [{"id": "m"}]}))
        self.assertEqual(performance.vendors({"max_age_days": 3, "anthropic": {"agents": ["x"], "models": "x"}}, self.home)[0], "proven")
        self.assertEqual(performance.vendors({"max_age_days": 3, "openai": {"agents": ["x"], "docs": "u"}}, self.home)[0], "unproven")

    def test_PERF_2_a_quantum_rail_with_no_jump_logged_is_unproven_and_one_with_jumps_is_proven_only_when_clean(self):
        self.assertEqual(performance.quantum(self.home, dirty=0, bad_subjects=0)[0], "unproven")
        (self.home / ".claude").mkdir()
        (self.home / ".claude/jumps.jsonl").write_text("\n".join(json.dumps({"n": i}) for i in range(3)) + "\n")
        self.assertEqual(performance.quantum(self.home, dirty=0, bad_subjects=0)[0], "proven")
        self.assertEqual(performance.quantum(self.home, dirty=63, bad_subjects=0)[0], "unproven")  # a dirty tree is not a hygienic rail
        self.assertEqual(performance.quantum(self.home, dirty=0, bad_subjects=2)[0], "unproven")

    def test_PERF_3_the_table_names_every_area_with_a_verdict_and_what_is_missing(self):
        table = performance.render([("a", "proven", "ok", ""), ("b", "unproven", "x", "do y")])
        self.assertIn("a", table)
        self.assertIn("unproven", table)
        self.assertIn("do y", table)

    def test_codex_briefs_measure_final_answers_and_exclude_annotation_context_from_grants(self):
        path = self.root / "codex.jsonl"
        messages = [
            ("user", None, "# AGENTS.md instructions"),
            ("user", None, "WTF, wrong model"),
            ("user", None, "Go ahead"),
            ("assistant", "commentary", "A progress update from the assistant."),
            ("assistant", "final_answer", "Checked.\n\nTLDR: Revisado."),
            ("user", None, "# Response annotations:\nQuoted text: approval"),
            ("assistant", "final_answer", "Should I go ahead?"),
        ]
        rows = [{"type": "response_item", "payload": {"type": "message", "role": role, "phase": phase,
                 "content": [{"type": "input_text" if role == "user" else "output_text", "text": text}]}}
                for role, phase, text in messages]
        path.write_text("\n".join(json.dumps(row) for row in rows))
        self.assertEqual(performance.codex_briefs([path]), {
            "transcripts": 1, "final_replies": 2, "median_reply_words": 3.5,
            "replies_ending_in_tldr": 1, "possible_reasks_in_last_reply": 1,
            "complaints": {"turns": 2, "complaints": 1, "per_100": 50.0},
        })
        path.write_text("\n".join(json.dumps(row) for row in rows[-2:]))
        self.assertEqual(performance.codex_briefs([path])["possible_reasks_in_last_reply"], 0)

    def test_PERF_1_a_vendor_with_no_docs_or_model_source_is_not_asked_for_a_cache(self):
        verdict, why, _ = performance.vendors({"max_age_days": 3, "cursor": {"agents": ["cursor"]}}, self.home)
        self.assertEqual(verdict, "unproven")  # nothing to check proves nothing
        self.assertNotIn("stale", why)

    def test_PERF_1_every_tier_the_harness_names_must_resolve_to_a_model_in_the_cached_spec_to_be_proven(self):
        d = self.home / ".cache/kit/vendors/openai"
        d.mkdir(parents=True)
        (d / "meta.json").write_text(json.dumps({"fetched": time.time() - 60, "models": [{"id": "gpt-6.2-sol"}, {"id": "gpt-6.1-terra"}, {"id": "gpt-6-luna"}]}))
        spec = {"max_age_days": 3, "openai": {"agents": ["codex"], "models": "x", "tiers": {"top": ["astra", "sol"], "mid": ["terra"], "small": ["luna"]}}}
        self.assertEqual(performance.vendors(spec, self.home)[0], "proven")  # sol stands for top, terra for mid, luna for small
        spec["openai"]["tiers"]["small"] = ["mini"]
        verdict, why, _ = performance.vendors(spec, self.home)
        self.assertEqual(verdict, "unproven")
        self.assertIn("small", why)
        self.assertIn("not in the docs either", why)


if __name__ == "__main__":
    unittest.main()
