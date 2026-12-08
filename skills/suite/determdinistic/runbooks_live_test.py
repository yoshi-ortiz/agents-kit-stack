"""LIVE: the runbook editor serves a cheap version, rebuilds its page only when a source changed, and the page reloads itself."""
import http.client
import importlib.util
import json
import re
import sys
import tempfile
import time
import threading
import unittest
from pathlib import Path

BUILD = Path(__file__).resolve().parent / "runbooks.py"
RUNBOOK = "# Demo\n\n## One\n\nTrigger: when one.\n\nDone when one is done.\n"


def load():
    spec = importlib.util.spec_from_file_location("runbooks_live", BUILD)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class LiveEditor(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / "guardrail.toml").write_text('roadmap = "TODO.md"\n[context]\nroot = "AGENTS.md"\nfiles = ["*.md"]\n')
        (self.root / "AGENTS.md").write_text("# Index\n")
        (self.root / "skills/suite").mkdir(parents=True)
        self.runbook = self.root / "skills/suite/demo.md"
        self.runbook.write_text(RUNBOOK)
        self.rb = load()
        self.compiles = 0
        real = self.rb.compile_html

        def counting(*a, **k):
            self.compiles += 1
            return real(*a, **k)
        self.rb.compile_html = counting
        self.srv = self.rb.make_server(self.root, 0)
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.addCleanup(self.srv.server_close)
        self.addCleanup(self.srv.shutdown)

    def get(self, path, host=None):
        c = http.client.HTTPConnection("127.0.0.1", self.srv.server_port)
        c.request("GET", path, headers={"Host": host or f"127.0.0.1:{self.srv.server_port}"})
        r = c.getresponse()
        return r.status, r.read()

    def test_LIVE_1_the_version_changes_with_a_source_and_only_then(self):
        status, body = self.get("/version")
        self.assertEqual(status, 200)
        first = json.loads(body)["v"]
        self.assertEqual(json.loads(self.get("/version")[1])["v"], first)
        self.runbook.write_text(RUNBOOK + "\n## Two\n\nTrigger: when two.\n\nDone when two is done.\n")
        self.assertNotEqual(json.loads(self.get("/version")[1])["v"], first)
        self.assertEqual(self.get("/version", host="evil.example")[0], 403)

    def test_LIVE_2_the_page_compiles_once_per_change_not_once_per_request(self):
        self.get("/")
        self.get("/")
        self.get("/")
        self.assertEqual(self.compiles, 1)
        self.runbook.write_text(RUNBOOK + "\n## Two\n\nTrigger: when two.\n\nDone when two is done.\n")
        status, page = self.get("/")
        self.assertEqual((status, self.compiles), (200, 2))
        self.assertIn(b"Two", page)

    def test_LIVE_3_a_hand_edited_or_deleted_page_is_rebuilt(self):
        self.get("/")
        page = self.root / "rail/runbooks.html"
        page.write_text(page.read_text().replace("Suite runbooks", "ZZEDITZZ", 1))
        self.get("/")
        self.assertNotIn("ZZEDITZZ", page.read_text())
        page.unlink()
        self.assertEqual(self.get("/")[0], 200)
        self.assertTrue(page.is_file())

    def test_LIVE_4_the_page_polls_the_version_and_reloads_only_when_nothing_is_unsaved(self):
        script = re.findall(r"<script>(.*?)</script>", self.get("/")[1].decode(), re.S)[-1]
        self.assertIn("fetch('/version'", script)
        self.assertIn("!pending.length&&!saving", script)
        self.assertIn("location.reload()", script)
        self.assertIn("A runbook changed", script)


A = "# A\n\n## A1\n\nTrigger: t1.\n\nDone when d1.\n\n## A2\n\nTrigger: t2.\n\nDone when d2.\n"


class LocalBot(unittest.TestCase):
    """The page asks a local agent, started from a command the owner wrote in .bigbang/bot.json, and never from the request."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / "guardrail.toml").write_text('roadmap = "TODO.md"\n[context]\nroot = "AGENTS.md"\nfiles = ["*.md"]\n')
        (self.root / "AGENTS.md").write_text("# Index\n")
        (self.root / "skills/suite").mkdir(parents=True)
        (self.root / "skills/suite/a.md").write_text(A)
        self.rb = load()
        self.rb.append_rows(self.root, "2026-12-06T10:00:00.000Z,reorder,a--a1,a--a2,\n")
        self.srv = self.rb.make_server(self.root, 0)
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.addCleanup(self.srv.server_close)
        self.addCleanup(self.srv.shutdown)
        self.marker = self.root / "marker.txt"

    def configure(self, cmd):
        (self.root / ".bigbang").mkdir(exist_ok=True)
        (self.root / ".bigbang/bot.json").write_text(json.dumps({"local": {"cmd": cmd}}))

    def post(self, body):
        port = self.srv.server_port
        c = http.client.HTTPConnection("127.0.0.1", port)
        c.request("POST", "/bot", body=body, headers={"Host": f"127.0.0.1:{port}", "Origin": f"http://127.0.0.1:{port}", "content-type": "application/json"})
        r = c.getresponse()
        return r.status, json.loads(r.read())

    def wait_for(self, path, seconds=5):
        end = time.time() + seconds
        while time.time() < end and not path.exists():
            time.sleep(0.05)
        return path.exists()

    def test_LIVE_5_a_local_command_the_owner_wrote_gets_the_prompt_and_the_pending_tasks(self):
        self.configure([sys.executable, "-c", "import sys,pathlib; pathlib.Path('marker.txt').write_text(sys.argv[-1])"])
        status, body = self.post('{"action":"implement"}')
        self.assertEqual((status, body["ok"], body["tasks"]), (200, True, 1))
        self.assertTrue(self.wait_for(self.marker))
        text = self.marker.read_text()
        self.assertTrue(text.startswith(self.rb.BOT_PROMPT[:60]))
        self.assertIn("a--a1", text)

    def test_LIVE_6_a_second_click_while_the_bot_runs_is_refused(self):
        self.configure([sys.executable, "-c", "import time; time.sleep(3)"])
        self.assertTrue(self.post('{"action":"implement"}')[1]["ok"])
        status, body = self.post('{"action":"implement"}')
        self.assertFalse(body["ok"])
        self.assertIn("already running", body["reason"])

    def test_LIVE_7_the_request_can_never_choose_the_command(self):
        self.configure([sys.executable, "-c", "import pathlib; pathlib.Path('marker.txt').write_text('config')"])
        self.post(json.dumps({"action": "implement", "cmd": ["touch", "intruder.txt"], "local": {"cmd": ["touch", "intruder.txt"]}}))
        self.assertTrue(self.wait_for(self.marker))
        time.sleep(0.3)
        self.assertEqual(self.marker.read_text(), "config")
        self.assertFalse((self.root / "intruder.txt").exists())

    def test_LIVE_8_a_probe_starts_nothing_and_a_bad_or_missing_config_is_not_set_up(self):
        self.configure([sys.executable, "-c", "import pathlib; pathlib.Path('marker.txt').write_text('ran')"])
        self.assertTrue(self.post('{"action":"probe"}')[1]["ok"])
        time.sleep(0.5)
        self.assertFalse(self.marker.exists())
        for bad in ("claude", [], [1, 2], None):
            (self.root / ".bigbang/bot.json").write_text(json.dumps({"local": {"cmd": bad}}))
            status, body = self.post('{"action":"implement"}')
            self.assertEqual((status, body["ok"]), (503, False), bad)
            self.assertIn("not set up", body["reason"])


class StateWriters(unittest.TestCase):
    """STATE-2 and STATE-3: a compare-and-swap per runbook file replaces the global lock."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / "guardrail.toml").write_text('roadmap = "TODO.md"\n[context]\nroot = "AGENTS.md"\nfiles = ["*.md"]\n')
        (self.root / "AGENTS.md").write_text("# Index\n")
        (self.root / "skills/suite").mkdir(parents=True)
        for n in ("a", "b"):
            (self.root / f"skills/suite/{n}.md").write_text(RUNBOOK.replace("Demo", n.upper()))
        self.rb = load()

    def edge(self, src, dst):
        return f"2026-12-07T10:00:00Z,add_edge,{src}--one,{dst}--one,\n"

    def rev(self, name):
        return self.rb.rev(self.root / f"skills/suite/{name}.md")

    def test_STATE_2_two_runbooks_write_without_the_global_lock(self):
        out = []
        ts = [threading.Thread(target=lambda s=s: out.append(self.rb.append_rows(self.root, self.edge(s, "b" if s == "a" else "a"),
              {f"skills/suite/{s}.md": self.rev(s)}))) for s in ("a", "b")]
        [t.start() for t in ts]
        [t.join() for t in ts]
        self.assertEqual(sorted(out), [(1, ""), (1, "")])
        self.assertIn("Hands to", (self.root / "skills/suite/a.md").read_text())
        self.assertIn("Hands to", (self.root / "skills/suite/b.md").read_text())
        self.assertFalse((self.root / "rail/.runbooks.lock").exists())

    def test_STATE_3_a_second_write_from_the_same_read_is_refused(self):
        base = {"skills/suite/a.md": self.rev("a")}
        self.assertEqual(self.rb.append_rows(self.root, self.edge("a", "b"), base), (1, ""))
        mine = (self.root / "skills/suite/a.md").read_text()
        self.assertEqual(self.rb.append_rows(self.root, self.edge("a", "b").replace("add_edge", "del_edge"), base), (0, "stale: reread"))
        self.assertEqual((self.root / "skills/suite/a.md").read_text(), mine)
        self.assertEqual(self.rb.append_rows(self.root, self.edge("a", "b"), {"skills/suite/a.md": self.rev("a")})[1], "")


class StatePage(StateWriters):
    """STATE-3 through the page's own path: GET /rev, then POST /log with X-Base, as runbooks_app.js does."""

    def test_STATE_3_two_pages_write_from_one_read_over_http(self):
        srv = self.rb.make_server(self.root, 0)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        self.addCleanup(srv.server_close)
        self.addCleanup(srv.shutdown)
        port = srv.server_port

        def call(method, path, body=b"", headers=None):
            c = http.client.HTTPConnection("127.0.0.1", port)
            c.request(method, path, body, {"Origin": f"http://127.0.0.1:{port}", **(headers or {})})
            r = c.getresponse()
            return r.status, r.read()
        base = {"X-Base": json.dumps(json.loads(call("GET", "/rev")[1]))}  # both pages read the same revs
        row = self.edge("a", "b").encode()
        self.assertEqual(call("POST", "/log", row, base)[0], 200)
        self.assertEqual(call("POST", "/log", row.replace(b"add_edge", b"del_edge"), base), (409, b"stale: reread"))
        js = (Path(BUILD).parent / "runbooks_app.js").read_text()
        self.assertIn("X-Base", js)
        self.assertIn("/rev", js)


class RailLayout(unittest.TestCase):
    """The loop is an infinity: two lobes (build, run) crossing in the middle, rails above, the pit stop below."""

    def test_LAYOUT_1_the_loop_keeps_its_four_runbooks_in_order_wherever_the_cards_are_dragged(self):
        lay = load().read_layout(Path(__file__).resolve().parents[3])
        self.assertEqual(lay["flow"], ["project", "implement", "ship-and-land", "observe"])


class ZoomMap(unittest.TestCase):
    """One drawing at every zoom. The camera moves only when the person moves it, and never writes."""

    def setUp(self):
        self.js = "".join((Path(BUILD).parent / n).read_text() for n in ("runbooks_app.js", "runbooks_view.js"))
        self.camera = self.js.split("// camera:start")[1].split("// camera:end")[0]

    def test_ZOOM_1_no_representation_swap_and_no_camera_flight(self):
        for gone in ("const FAR=", "flyTo", "classList.toggle('far'", "setContainerVisible(!far"):
            self.assertNotIn(gone, self.js)
        self.assertIn("const zoomAt=", self.camera)

    def test_ZOOM_2_the_camera_emits_no_edit(self):
        for write in ("emit(", "row(", "/log", "moveBy", "setSection"):
            self.assertNotIn(write, self.camera)

    def test_ZOOM_3_one_wheel_event_cannot_jump_the_scale(self):
        self.assertIn("Math.max(-25,Math.min(25,", self.camera)

    def test_ZOOM_4_the_prompt_box_toggles_prose_csv_and_recipy(self):
        for part in ("function lens(", "['text','Prose']", "['prompt','CSV']", "['recipe','reciPY']", "setSection("):
            self.assertIn(part, self.js)

    def test_ZOOM_5_the_app_starts_on_the_audit_report_with_the_building_blocks(self):
        for part in ("const report=", "Building blocks overview", "'Nouls'", "'Skills'", "'Runbooks'", "'Gates'", "'Incomplete'", "app.dataset.mode='report'"):
            self.assertIn(part, self.js)


if __name__ == "__main__":
    unittest.main()
