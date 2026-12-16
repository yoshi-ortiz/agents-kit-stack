import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jump  # noqa: E402

NOW = "2026-12-16T12:00:00+00:00"
STALLED = [{"sessionId": "local_ceo", "title": "CEO", "cwd": "/c", "state": "idle", "live": True,
            "lastActivityAt": "2026-12-16T11:00:00+00:00"}]


class HealFirst(unittest.TestCase):
    def test_HEAL_1_a_stalled_chain_is_healed_in_place_before_any_cold_start(self):
        with tempfile.TemporaryDirectory() as tmp:
            log, tank = Path(tmp, "jumps.jsonl"), Path(tmp, "tank.json")
            tank.write_text(json.dumps({"ts": jump.when(NOW).timestamp(), "five": 1, "week": 1}))

            def run(*extra):
                out = []
                code = jump.main(["--cwd", "/c", "--open", "1", "--now", NOW, "--tank", str(tank), "--log", str(log),
                                  "--record", *extra], stdin=io.StringIO(json.dumps(STALLED)), out=out.append)
                return code, out[-1]

            code, line = run()
            self.assertEqual((code, line.split(":")[0]), (0, "heal"))
            self.assertIn("local_ceo", line)
            code, line = run()  # healed once and still stalled: only now is a cold session the hygiene fix
            self.assertEqual((code, line.split(":")[0]), (1, "jump"))

    def test_HEAL_2_the_owners_order_still_jumps_at_once(self):
        tank = {"ts": jump.when(NOW).timestamp()}
        self.assertEqual(jump.decide(STALLED, "/c", 1, tank, jump.when(NOW), [], ordered=True)[0], "jump")


if __name__ == "__main__":
    unittest.main()
