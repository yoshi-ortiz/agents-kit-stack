"""One command layer for the map and the agents: every edit writes the files, or says why not, and can be undone."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import runbooks_cmd as cmd  # noqa: E402

A = "# A\n\n## One\n\nTrigger: t1.\n\nDo it.\n\n```python\nstop()\n```\n\nDone when d1.\n\nHands to [Two](b.md#two).\n"
B = "# B\n\n## Two\n\nTrigger: t2.\n\nDone when d2.\n"


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "skills/suite").mkdir(parents=True)
        (self.root / "rail").mkdir()
        self.write("a", A)
        self.write("b", B)
        (self.root / "rail/runbooks.layout.csv").write_text("kind,key,x,y,w,h,label,flow\nrunbook,a,0,0,,,loop,yes\n")

    def write(self, name, text):
        (self.root / f"skills/suite/{name}.md").write_text(text)

    def read(self, name):
        return (self.root / f"skills/suite/{name}.md").read_text()

    def run_(self, command, /, **args):
        return cmd.run(self.root, command, args)


class Commands(Base):
    def test_renaming_a_method_rewrites_every_link_to_it(self):
        self.assertTrue(self.run_("rename_method", method="b--two", name="Second step")["ok"])
        self.assertIn("## Second step", self.read("b"))
        self.assertIn("(b.md#second-step)", self.read("a"))

    def test_renaming_a_runbook_changes_its_title_and_not_its_file(self):
        self.assertTrue(self.run_("rename_runbook", runbook="b", title="Bee")["ok"])
        self.assertTrue(self.read("b").startswith("# Bee\n"))

    def test_moving_a_method_to_another_runbook_carries_its_links(self):
        self.assertTrue(self.run_("move_method", method="b--two", runbook="a")["ok"])
        self.assertNotIn("## Two", self.read("b"))
        self.assertIn("## Two", self.read("a"))
        self.assertIn("(a.md#two)", self.read("a"))

    def test_create_and_delete_a_method_and_a_runbook(self):
        self.assertTrue(self.run_("create_method", runbook="b", name="Three")["ok"])
        self.assertIn("## Three", self.read("b"))
        self.assertTrue(self.run_("delete_method", method="b--two")["ok"])
        self.assertNotIn("Two", self.read("a"))  # the generated hand-off line goes with its target
        self.assertTrue(self.run_("create_runbook", title="New one")["ok"])
        self.assertTrue((self.root / "skills/suite/new-one.md").is_file())
        self.assertTrue(self.run_("delete_runbook", runbook="new-one")["ok"])
        self.assertFalse((self.root / "skills/suite/new-one.md").exists())

    def test_nouls_prose_and_code_are_written_and_the_first_fence_is_created(self):
        self.run_("set_noul", method="b--two", field="Trigger", value="new trigger.")
        self.run_("set_section", method="b--two", kind="text", value="Plain prose.")
        self.run_("set_section", method="b--two", kind="recipe", value="proceed('a')")
        text = self.read("b")
        for want in ("Trigger: new trigger.", "Plain prose.", "```python\nproceed('a')\n```", "Done when d2."):
            self.assertIn(want, text)
        self.run_("set_section", method="a--one", kind="text", value="Changed.")
        self.assertIn("```python\nstop()\n```", self.read("a"))
        self.assertIn("Changed.", self.read("a"))
        self.assertNotIn("Do it.", self.read("a"))

    def test_saving_prose_as_shown_never_duplicates_a_wrapped_done_line(self):
        self.write("b", "# B\n\n## Two\n\nTrigger: t2.\n\nProse here.\n\nDone when a long line\nthat wraps.\n")
        shown = "Trigger: t2.\n\nProse here.\n\nDone when a long line\nthat wraps."
        self.assertTrue(self.run_("set_section", method="b--two", kind="text", value=shown)["ok"])
        self.assertEqual((self.read("b").count("that wraps."), self.read("b").count("Prose here."), self.read("b").count("Trigger:")), (1, 1, 1))

    def test_a_bad_edit_changes_nothing(self):
        before = self.read("b")
        for out in (self.run_("set_section", method="b--two", kind="recipe", value="def ("),
                    self.run_("rename_method", method="b--two", name="x\ny"),
                    self.run_("create_runbook", title="../../escape"),
                    self.run_("create_method", runbook="b", name="Two")):
            self.assertFalse(out["ok"], out)
        self.assertEqual(self.read("b"), before)

    def test_link_unlink_retarget_and_place(self):
        self.assertTrue(self.run_("link", method="b--two", to="a--one")["ok"])
        self.assertIn("Hands to [One](a.md#one).", self.read("b"))
        self.assertTrue(self.run_("unlink", method="b--two", to="a--one")["ok"])
        self.assertNotIn("Hands to", self.read("b"))
        self.assertTrue(self.run_("place", items=[{"runbook": "b", "x": 40, "y": 60, "zone": "tools"}])["ok"])
        self.assertIn("runbook,b,40,60,,,tools,", (self.root / "rail/runbooks.layout.csv").read_text())

    def test_undo_and_redo_restore_the_files_and_refuse_a_changed_one(self):
        self.run_("rename_method", method="b--two", name="Z")
        self.assertTrue(self.run_("undo")["ok"])
        self.assertEqual((self.read("a"), self.read("b")), (A, B))
        self.assertTrue(self.run_("redo")["ok"])
        self.assertIn("## Z", self.read("b"))
        self.write("b", self.read("b") + "\nsomeone else\n")
        self.assertFalse(self.run_("undo")["ok"])
        self.assertIn("someone else", self.read("b"))

    def test_a_write_from_an_old_read_is_refused(self):
        base = {"skills/suite/b.md": "0" * 12}
        out = cmd.run(self.root, "rename_runbook", {"runbook": "b", "title": "X"}, base)
        self.assertEqual((out["ok"], out["reason"]), (False, "stale: reread"))


class Http(Base):
    def test_the_page_runs_a_command_over_http_and_another_origin_cannot(self):
        import http.client
        import threading
        import runbooks
        (self.root / "guardrail.toml").write_text('roadmap = "TODO.md"\n')
        srv = runbooks.make_server(self.root, 0)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        self.addCleanup(srv.server_close)
        self.addCleanup(srv.shutdown)

        def post(origin):
            c = http.client.HTTPConnection("127.0.0.1", srv.server_port)
            c.request("POST", "/cmd", json.dumps({"cmd": "rename_runbook", "args": {"runbook": "b", "title": "Via http"}}), {"Origin": origin})
            r = c.getresponse()
            return r.status, r.read()
        self.assertEqual(post("http://evil.example")[0], 403)
        self.assertEqual(self.read("b"), B)
        status, body = post(f"http://127.0.0.1:{srv.server_port}")
        self.assertEqual((status, json.loads(body)["ok"]), (200, True))
        self.assertTrue(self.read("b").startswith("# Via http"))


class Mcp(Base):
    def talk(self, *messages):
        p = subprocess.run([sys.executable, str(HERE / "runbooks_mcp.py"), "--root", str(self.root)],
                           input="".join(json.dumps(m) + "\n" for m in messages), capture_output=True, text=True, timeout=60)
        return [json.loads(line) for line in p.stdout.splitlines()]

    def call(self, i, tool, /, **args):
        return {"jsonrpc": "2.0", "id": i, "method": "tools/call", "params": {"name": tool, "arguments": args}}

    def test_an_agent_edits_through_the_same_commands_and_never_deletes_a_runbook_or_rewrites_a_fence(self):
        out = self.talk({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}},
                        {"jsonrpc": "2.0", "method": "notifications/initialized"},
                        {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
                        self.call(3, "rename_method", method="b--two", name="Agent named"),
                        self.call(4, "delete_runbook", runbook="b"),
                        self.call(5, "set_section", method="a--one", kind="recipe", value="proceed()"),
                        self.call(6, "get_graph"))
        self.assertEqual([o["id"] for o in out], [1, 2, 3, 4, 5, 6])
        names = [t["name"] for t in out[1]["result"]["tools"]]
        self.assertNotIn("delete_runbook", names)
        self.assertIn("## Agent named", self.read("b"))
        self.assertIn("+## Agent named", out[2]["result"]["content"][0]["text"])
        self.assertTrue(out[3]["result"]["isError"])
        self.assertTrue(out[4]["result"]["isError"])
        self.assertIn("stop()", self.read("a"))


if __name__ == "__main__":
    unittest.main()
