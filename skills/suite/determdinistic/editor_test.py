"""The light editor: a static app, a JSON model, events when files change, and the commands. No generated page."""
import http.client
import json
import sys
import tempfile
import threading
import subprocess
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import editor  # noqa: E402

A = "# A\n\n## One\n\nTrigger: t1.\n\nProse.\n\n```python\nstop()\n```\n\nDone when d1.\n\nHands to [Two](b.md#two).\n"
B = "# B\n\n## Two\n\nTrigger: t2.\n\nDone when d2.\n"


class Editor(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "skills/suite").mkdir(parents=True)
        (self.root / "skills/suite/a.md").write_text(A)
        (self.root / "skills/suite/b.md").write_text(B)
        self.srv = editor.make_server(self.root, 0)
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.addCleanup(self.srv.server_close)
        self.addCleanup(self.srv.shutdown)
        self.origin = f"http://127.0.0.1:{self.srv.server_port}"

    def call(self, method, path, body=None, headers=None):
        c = http.client.HTTPConnection("127.0.0.1", self.srv.server_port, timeout=10)
        c.request(method, path, body, headers or {"Origin": self.origin})
        r = c.getresponse()
        return r.status, r.getheader("content-type"), r.read()

    def test_EDITOR_1_the_model_holds_each_method_with_clean_prose_and_resolved_hand_offs(self):
        model = json.loads(self.call("GET", "/model")[2])
        one = model["runbooks"][0]["methods"][0]
        self.assertEqual((one["key"], one["trigger"], one["done"], one["text"], one["recipe"], one["links"]), ("a--one", "t1.", "d1.", "Prose.", "stop()", ["b--two"]))
        self.assertTrue(model["runbooks"][0]["rev"])

    def test_EDITOR_2_a_command_writes_and_answers_with_the_new_model(self):
        status, _, body = self.call("POST", "/cmd", json.dumps({"cmd": "rename_method", "args": {"method": "b--two", "name": "Next"}}))
        out = json.loads(body)
        self.assertEqual((status, out["ok"], out["model"]["runbooks"][0]["methods"][0]["links"]), (200, True, ["b--next"]))

    def test_EDITOR_3_the_app_is_static_files_and_nothing_else_is_served(self):
        for path, kind in (("/", "text/html"), ("/app/main.js", "text/javascript"), ("/app/app.css", "text/css"), ("/sw.js", "text/javascript"),
                           ("/app/manifest.webmanifest", "application/manifest+json"), ("/blockly/blockly_compressed.js", "text/javascript")):
            status, got, _ = self.call("GET", path)
            self.assertEqual((status, got.split(";")[0]), (200, kind), path)
        for path in ("/app/../editor.py", "/blockly/../../runbooks.py", "/etc/passwd"):
            self.assertEqual(self.call("GET", path)[0], 404, path)
        self.assertFalse((self.root / ".harness/runbooks.html").exists())

    def test_EDITOR_6_specs_and_skills_are_listed_and_readable_and_no_other_file_is(self):
        (self.root / "draft").mkdir()
        (self.root / "context/onto.md").write_text("# Onto spec\n")
        (self.root / "skills/kit").mkdir()
        (self.root / "skills/kit/SKILL.md").write_text("# Kit\n")
        (self.root / "secret.txt").write_text("no")
        listed = {d["path"]: d["kind"] for d in json.loads(self.call("GET", "/model")[2])["docs"]}
        self.assertEqual(listed, {"context/onto.md": "spec", "skills/kit/SKILL.md": "skill"})
        self.assertEqual(self.call("GET", "/doc?path=context/onto.md")[2], b"# Onto spec\n")
        for bad in ("secret.txt", "../etc/passwd", "skills/suite/a.md"):
            self.assertEqual(self.call("GET", "/doc?path=" + bad)[0], 404, bad)

    def test_EDITOR_4_other_hosts_and_origins_are_refused(self):
        self.assertEqual(self.call("GET", "/model", headers={"Host": "evil.example"})[0], 403)
        self.assertEqual(self.call("POST", "/cmd", '{"cmd":"undo"}', {"Origin": "http://evil.example"})[0], 403)

    def test_EDITOR_5_a_changed_file_is_pushed_as_an_event(self):
        c = http.client.HTTPConnection("127.0.0.1", self.srv.server_port, timeout=10)
        c.request("GET", "/events")
        r = c.getresponse()
        first = json.loads(r.fp.readline()[6:])
        r.fp.readline()
        (self.root / "skills/suite/b.md").write_text(B + "\nmore\n")
        line = r.fp.readline()
        while not line.startswith(b"data: "):
            line = r.fp.readline()
        self.assertNotEqual(json.loads(line[6:])["data"], first["data"])
        c.close()


class Stamp(unittest.TestCase):
    def test_a_restarted_server_gives_the_same_stamp_for_the_same_files(self):
        code = f"import sys; sys.path.insert(0, {str(HERE)!r}); import editor, pathlib; print(editor.stamp([pathlib.Path({str(HERE / 'editor.py')!r})]))"
        runs = {subprocess.run([sys.executable, "-B", "-c", code], capture_output=True, text=True, check=True).stdout for _ in range(2)}
        self.assertEqual(len(runs), 1)


if __name__ == "__main__":
    unittest.main()
