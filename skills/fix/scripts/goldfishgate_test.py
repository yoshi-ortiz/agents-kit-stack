import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import goldfishgate as g  # noqa: E402

START = "mcp__ccd_session__start_session"
SONNET, HAIKU = "claude-sonnet-5-5", "claude-haiku-5-5"


def use(i, model=SONNET, name=START, **given):
    call = {"title": f"Genius: {i}", "effort": "low", "model": model, **given}
    return {"type": "assistant", "message": {"content": [{"type": "tool_use", "id": f"t{i}", "name": name, "input": call}]}}


def done(i, ok=True):
    text = f"Started (session_id: local_{i}{i}, name: x)" if ok else "refused"
    return {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": f"t{i}", "content": text, "is_error": not ok}]}}


class GoldfishGate(unittest.TestCase):
    def run_gate(self, records, model=SONNET, **given):
        with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as f:
            f.write("".join(json.dumps(r) + "\n" for r in records))
        self.addCleanup(Path(f.name).unlink)
        call = {"title": "Genius: next", "effort": "high" if model == HAIKU else "low", **({"model": model} if model else {}), **given}
        return g.gate({"tool_name": START, "tool_input": call, "transcript_path": f.name, "tool_use_id": "t9"}, err=io.StringIO())

    def test_GF_1_the_first_sonnet_goldfish_and_any_haiku_one_pass(self):
        self.assertEqual(self.run_gate([use(9)]), 0)
        self.assertEqual(self.run_gate([use(1), done(1)], model=HAIKU), 0)

    def test_GF_2_a_second_sonnet_goldfish_is_refused_even_before_the_first_returns(self):
        self.assertEqual(self.run_gate([use(1), done(1)]), 2)
        self.assertEqual(self.run_gate([use(1), use(9)]), 2)

    def test_GF_3_a_goldfish_must_name_its_model(self):
        self.assertEqual(self.run_gate([], model=None), 2)

    def test_GF_4_a_refused_stopped_downgraded_or_reported_one_frees_the_slot(self):
        report = {"type": "user", "message": {"content": "<side-sessions-event> local_11 finished"}}
        for after in ([done(1, ok=False)], [done(1), report], [done(1), use(2, name="x__stop_session", session_id="local_11")],
                      [done(1), use(2, HAIKU, name="x__set_session_model", session_id="local_11")]):
            self.assertEqual(self.run_gate([use(1), *after]), 0, after)

    def test_GF_5_a_listing_that_only_names_the_child_does_not_close_it(self):
        listing = {"type": "attachment", "attachment": {"text": "Linked sessions now: local_11 running"}}
        self.assertEqual(self.run_gate([use(1), done(1), listing]), 2)

    def test_GF_7_a_haiku_goldfish_runs_at_effort_high(self):
        self.assertEqual(self.run_gate([], model=HAIKU, effort="low"), 2)
        self.assertEqual(self.run_gate([], model=HAIKU, effort="high"), 0)

    def test_GF_6_a_cto_start_is_not_a_goldfish(self):
        self.assertEqual(self.run_gate([use(1), done(1)], title="CTO: next epic", effort="medium"), 0)


if __name__ == "__main__":
    unittest.main()
