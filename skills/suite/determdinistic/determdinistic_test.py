import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from importlib.util import find_spec
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import os
from unittest import mock
from determdinistic import audit, calculate, mermaid_ascii, pretty, tables_in, tickets, tickets_sql_cli  # noqa: E402


class AuditTests(unittest.TestCase):
    def test_unclosed_frontmatter_is_reported_and_preserved(self):
        source = "---\n- Status: example\n"
        report, fixed = audit(source)
        self.assertEqual(report["diagnostics"], [{"line": 1, "code": "unclosed_frontmatter"}])
        self.assertEqual(fixed, source)

    def test_normalizes_fields_and_preserves_other_bytes(self):
        source = (
            "\ufeff---\r\n- Example: metadata\r\n---\r\n"
            "# Release\r\n- **Status** :  Open\r\n* Owner: Zoë  \r\n\r\n"
            "````text\r\n \t````\r\n- Example: code\r\n````\r\n"
            "<!--\r\n\r\n- Example: comment\r\n-->\r\n"
            "## Details\r\n+ Status: `ready`"
        )
        report, fixed = audit(source)
        self.assertEqual(
            report["sections"][1:],
            [
                {"heading": ["Release"], "line": 4, "values": {"Status": "Open", "Owner": "Zoë"}},
                {"heading": ["Release", "Details"], "line": 16, "values": {"Status": "`ready`"}},
            ],
        )
        self.assertEqual(
            fixed,
            source.replace("**Status** :  Open", "**Status:** Open")
            .replace("Owner: Zoë", "**Owner:** Zoë")
            .replace("Status: `ready`", "**Status:** `ready`"),
        )
        clean_report, second_fix = audit(fixed)
        self.assertEqual(clean_report["diagnostics"], [])
        self.assertEqual(second_fix, fixed)

    def test_flags_ambiguous_values_and_preserves_their_source(self):
        source = (
            "- Status: Open\n- status: Closed\n- Owner:\n"
            "- Notes: first line\nsecond line\n\n"
            "- Detail: first line\n\n  another paragraph\n"
        )
        report, fixed = audit(source)
        self.assertEqual(report["sections"][0]["values"], {})
        self.assertEqual(
            [(item["line"], item["code"]) for item in report["diagnostics"]],
            [(1, "duplicate_key"), (2, "duplicate_key"), (3, "empty_value"),
             (4, "multiline_value"), (7, "multiline_value")],
        )
        self.assertEqual(fixed, source)


class PrettyTests(unittest.TestCase):
    TABLE = "| Item | Qty |\n|---|--:|\n| a | 2 |\n| bbbb | 3.5 |\n"
    ALIGNED = "| Item | Qty |\n| ---- | --: |\n| a    |   2 |\n| bbbb | 3.5 |\n"

    def test_a_table_is_padded_to_its_widest_cell_and_keeps_its_alignment(self):
        self.assertEqual(tables_in(self.TABLE), self.ALIGNED)

    def test_aligning_is_idempotent_and_leaves_other_bytes_alone(self):
        source = "\ufeff# T\r\n\r\n| A | B |\r\n|:-|-:|\r\n| 1 | 22 |\r\n\r\ntext  \r\n"
        once = tables_in(source)
        self.assertEqual(tables_in(once), once)
        self.assertEqual(once, "\ufeff# T\r\n\r\n| A   |   B |\r\n| :-- | --: |\r\n| 1   |  22 |\r\n\r\ntext  \r\n")

    def test_escaped_pipes_wide_characters_and_a_long_cell(self):
        wide = tables_in("| A | B |\n|---|---|\n| y\\|z | 日本 |\n| q | w |\n")
        self.assertEqual(wide, "| A    | B    |\n| ---- | ---- |\n| y\\|z | 日本 |\n| q    | w    |\n")
        long = "x" * 60
        out = tables_in(f"| A | B |\n|---|---|\n| {long} | 1 |\n| s | 2 |\n", cap=10).splitlines()
        self.assertEqual(out[3], "| s          | 2   |")  # the column holds at the cap; the long cell overflows
        self.assertIn(long, out[2])

    def test_fenced_ragged_and_nested_tables_are_left_as_written(self):
        for source in ("```\n| A | B |\n|---|---|\n| 1 | 2 |\n```\n", "| A | B |\n|---|---|\n| 1 |\n",
                       "- item\n  | A | B |\n  |---|---|\n  | 1 | 2 |\n", "---\n| A |\n|---|\n| 1 |\n"):
            self.assertEqual(tables_in(source), source, source)

    def test_pretty_lays_out_csv_blocks_and_files_without_changing_their_cells(self):
        import csv
        import io
        source = "# T\n\n```csv\nfile,word\nAGENTS.md,\"a, b\"\nx.md,waste\n```\n"
        shown = pretty(source)
        self.assertIn("file       word\nAGENTS.md  a, b\nx.md       waste\n", shown)
        self.assertEqual(pretty(source, tabs=True), "# T\n\n```csv\nfile\tword\nAGENTS.md\ta, b\nx.md\twaste\n```\n")
        rows = list(csv.reader(io.StringIO("a,b\n1,\"2,3\"\n")))
        self.assertEqual(pretty("a,b\n1,\"2,3\"\n", tabs=True, csv_file=True), "\n".join("\t".join(r) for r in rows) + "\n")

    def test_cosmetic_separates_columns_with_pipes_and_falls_back_to_tabs_when_too_wide(self):
        script = Path(__file__).resolve().parent / "determdinistic.py"
        with tempfile.TemporaryDirectory() as d:
            page = Path(d, "a.csv")
            page.write_text("file,word\nAGENTS.md,\"a, b\"\n")
            run = lambda *a: subprocess.run([sys.executable, str(script), "cosmetic", str(page), *a], capture_output=True, text=True).stdout
            self.assertEqual(run(), "file      | word\nAGENTS.md | a, b\n")
            self.assertEqual(run("--width", "8"), "file\tword\nAGENTS.md\ta, b\n")
            self.assertEqual(page.read_text(), "file,word\nAGENTS.md,\"a, b\"\n")
            doc = Path(d, "bench.md")
            doc.write_text("# B\n\n```csv\npart,metric\ngates,\"a|b, c\"\n```\n\ntail\n")
            write = lambda f: subprocess.run([sys.executable, str(script), "cosmetic", str(f), "--write"], capture_output=True, text=True).returncode
            self.assertEqual(write(doc), 0)  # FACEPALM 2026-12-16: the table stays a csv code block, never a Markdown table
            self.assertEqual(doc.read_text(), "# B\n\n```csv\npart,  metric\ngates, \"a|b, c\"\n```\n\ntail\n")
            self.assertEqual(write(doc), 0)  # aligning twice changes nothing
            self.assertEqual(doc.read_text(), "# B\n\n```csv\npart,  metric\ngates, \"a|b, c\"\n```\n\ntail\n")
            self.assertEqual(write(page), 2)  # no sibling page: the table lives in the .md that holds the data
            read_by_code = Path(d, "vendors", "x.md")
            read_by_code.parent.mkdir()
            read_by_code.write_text("```csv\na\n1\n```\n")
            self.assertEqual(write(read_by_code), 2)

    def test_cli_fix_aligns_and_pretty_never_writes_the_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "a.md"
            path.write_text(self.TABLE)
            script = str(Path(__file__).with_name("determdinistic.py"))
            fixed = subprocess.run([sys.executable, script, str(path), "--fix"], capture_output=True, text=True)
            self.assertEqual((fixed.returncode, fixed.stdout), (0, self.ALIGNED))
            shown = subprocess.run([sys.executable, script, str(path), "--pretty", "--tabs"], capture_output=True, text=True)
            self.assertEqual((shown.returncode, shown.stdout), (0, self.ALIGNED))
            self.assertEqual(path.read_text(), self.TABLE)
            bad = subprocess.run([sys.executable, script, str(path), "--tabs"], capture_output=True, text=True)
            self.assertEqual(bad.returncode, 2)
            csv_path = Path(tmp) / "w.csv"
            csv_path.write_text("a,bb\n1,2\n")
            csv_out = subprocess.run([sys.executable, script, str(csv_path), "--pretty"], capture_output=True, text=True)
            self.assertEqual(csv_out.stdout, "a  bb\n1  2\n")


class MermaidTests(unittest.TestCase):
    SOURCE = "graph LR\n  A[sketch] --> B[build]\n"
    HAVE = shutil.which("node") and (Path.home() / ".cache/determdinistic/node_modules/beautiful-mermaid").is_dir()

    @unittest.skipUnless(HAVE, "node and beautiful-mermaid are not installed")
    def test_mermaid_blocks_are_drawn_as_box_diagrams_in_the_pretty_view(self):
        source = f"# T\n\n```mermaid\n{self.SOURCE}```\n\ntail\n"
        shown = pretty(source)
        self.assertIn("```text\n┌", shown)
        self.assertIn("│ sketch ├", shown)
        self.assertNotIn("mermaid", shown)
        self.assertTrue(shown.endswith("```\n\ntail\n"))
        self.assertIn("+--", pretty(source, ascii_only=True))

    def test_a_missing_package_leaves_the_source_and_says_why(self):
        with tempfile.TemporaryDirectory() as empty, mock.patch.dict(os.environ, {"DETERMDINISTIC_NODE": empty}):
            notes = []
            source = f"```mermaid\n{self.SOURCE}```\n"
            self.assertEqual(pretty(source, notes=notes), source)
            self.assertEqual(len(notes), 1)
            self.assertEqual(mermaid_ascii(self.SOURCE)[0], None)

    def test_ascii_without_pretty_is_an_error(self):
        script = str(Path(__file__).with_name("determdinistic.py"))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "a.md"
            path.write_text("# T\n")
            self.assertEqual(subprocess.run([sys.executable, script, str(path), "--ascii"], capture_output=True).returncode, 2)


class CalculationTests(unittest.TestCase):
    def test_sums_one_named_column_exactly(self):
        source = (
            "# Ledger\n| Item | Amount |\n| --- | ---: |\n"
            "| Flour \\| Sugar | 10000000000000000000000000000.1 |\n"
            "| Credit | -10000000000000000000000000000 |\n"
            "| Tax | .2 |\n\n# Other section\n"
        )
        self.assertEqual(calculate(source, 2, "Amount"), "0.3")
        with self.assertRaisesRegex(ValueError, "line 6.*requires a plain decimal"):
            calculate(source.replace(".2 |", "$0.20 |"), 2, "Amount")
        with self.assertRaisesRegex(ValueError, "line 6.*expected 2"):
            calculate(source.replace(".2 |", ".2 | extra |"), 2, "Amount")
        with self.assertRaisesRegex(ValueError, "nonempty and unique"):
            calculate(source.replace("Item | Amount", "Amount | Amount"), 2, "Amount")

    def test_counts_items_not_marker_values_or_nested_items(self):
        source = (
            "# Checklist\n3. First\n   1. Child\n   2. Child\n"
            "\n99. Second\n    continuation\n\n# Another list\n1. Unrelated\n"
        )
        self.assertEqual(calculate(source, 2), 2)
        with self.assertRaisesRegex(ValueError, "expected the first item"):
            calculate("```md\n1. example\n```\n", 2)

    def test_cli_exit_status_for_an_expectation(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "gate.md"
            path.write_bytes(b"| Amount |\n| --- |\n| 0.1 |\n| 0.2 |\n")
            script = Path(__file__).with_name("determdinistic.py")
            command = [sys.executable, str(script), str(path), "--sum", "1", "Amount", "--expect"]
            for expected, status in (("0.30", 0), ("0.31", 1)):
                result = subprocess.run([*command, expected], capture_output=True, check=False)
                self.assertEqual(result.returncode, status, result.stderr)
                self.assertEqual(
                    json.loads(result.stdout), {"actual": "0.3", "expected": expected, "matches": status == 0}
                )


@unittest.skipUnless(find_spec("duckdb"), "analytics requires DuckDB")
class QueryTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "ledger.md"
        self.path.write_text(
            "```md\n# Expenses\n| Vendor | Amount |\n| --- | --- |\n```\n\n"
            "# Expenses\n\n| Vendor | Amount |\n| --- | --- |\n"
            "| B | 3.01 |\n| A | 0.10 |\n| A | 0.20 |\n",
            encoding="utf-8",
        )
        script = Path(__file__).with_name("determdinistic.py")
        self.command = [sys.executable, str(script), "query", str(self.path), "--table", "Expenses"]

    def run_query(self, *args):
        return subprocess.run([*self.command, *args], capture_output=True, check=False)

    def test_grouped_statistics_are_sorted_and_total_preserves_scale(self):
        args = (
            "--group-by", "Vendor", "--decimal", "Amount=2", "--metric", "sum:Amount",
            "--metric", "count", "--metric", "median:Amount", "--metric", "p95:Amount",
            "--metric", "stddev:Amount",
        )
        result = self.run_query(*args)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, self.run_query(*args).stdout)
        report = json.loads(result.stdout)
        self.assertEqual(report["header_line"], 9)
        first, second = report["rows"]
        self.assertEqual((first["Vendor"], first["sum:Amount"], first["count"]), ("A", "0.30", 2))
        self.assertAlmostEqual(first["median:Amount"], 0.15)
        self.assertAlmostEqual(first["p95:Amount"], 0.195)
        self.assertAlmostEqual(first["stddev:Amount"], 0.0707106781)
        self.assertEqual(second["Vendor"], "B")
        self.assertIsNone(second["stddev:Amount"])

    def test_exact_and_statistical_gates(self):
        for expected, status in (("3.31", 0), ("3.30", 1)):
            result = self.run_query("--metric", "sum:Amount", "--expect", expected)
            self.assertEqual(result.returncode, status, result.stderr)
            self.assertEqual(json.loads(result.stdout)["matches"], status == 0)

        args = ("--metric", "avg:Amount", "--expect", "1.10333")
        result = self.run_query(*args)
        self.assertEqual(result.returncode, 2)
        self.assertIn(b"requires --tolerance", result.stderr)
        result = self.run_query(*args, "--tolerance", "0.00001")
        self.assertEqual(result.returncode, 0, result.stderr)
        result = self.run_query("--metric", "sum:Amount", "--decimal", "Amount=1")
        self.assertEqual(result.returncode, 2)
        self.assertIn(b"line 11", result.stderr)


LINEAR = r"[A-Z][A-Z0-9]*-[0-9]+"
REQ = r"R[0-9]+(?:\.[0-9]+)?"
ROADMAP = (
    "## Epic: ENG-100 · Convert · benchmark: books open\n"
    "Order: ENG-102, ENG-101\n"
    "- ENG-101 · req: R1, R2 · entry: `Files tab` · visible: opens\n"
    "- BUG-7 · req: R2 · visible: y · limit: hardware\n"
    "```\n- ENG-999 · req: R1\n```\n"
    "## R1.1 · 2026-11-27 · refines R1\n"
    "- ENG-101 · req: R3\n"
)


class TicketTests(unittest.TestCase):
    def test_links_are_many_to_many_and_skip_code(self):
        report = tickets(ROADMAP, [LINEAR, REQ], "ROADMAP.md")
        ids = [t["id"] for t in report["tickets"]]
        self.assertEqual(ids, ["ENG-100", "ENG-101", "BUG-7", "R1.1", "ENG-101"])
        edges = {(e["from"], e["field"], e["to"]) for e in report["links"]}
        self.assertTrue({("ENG-101", "req", "R1"), ("ENG-101", "req", "R2"), ("BUG-7", "req", "R2"),
                         ("ENG-100", "Order", "ENG-102"), ("R1.1", "refines", "R1")} <= edges)
        self.assertNotIn("ENG-999", ids)
        self.assertEqual(report["tickets"][0]["label"], "Epic")
        self.assertEqual(report["tickets"][2]["fields"]["limit"], "hardware")
        self.assertEqual([d["code"] for d in report["diagnostics"]], ["duplicate_ticket"])

    def test_any_convention_by_pattern(self):
        custom = "- S1 · req: R1\n- TODO-3 · req: R1 · blocks: S1\n- ENG-5 · req: R1\n"
        report = tickets(custom, [r"(S|TODO)-?[0-9]+", REQ])
        self.assertEqual([t["id"] for t in report["tickets"]], ["S1", "TODO-3"])
        self.assertIn({"from": "TODO-3", "field": "blocks", "to": "S1", "file": "", "line": 2}, report["links"])

    def test_a_line_that_only_mentions_an_id_is_not_a_ticket(self):
        text = ('- 2026-11-23: "Approve both" (one S8 proof run)\n'
                '- 2026-11-27: "deliver s7" (read as: S7 first)\n'
                "- Refri-pc is untouched: S3 runs elsewhere\n"
                "- **S8** [ui] Model runtime. Status: tests a0d6\n"
                "- Epic: S9 · req: R1\n")
        report = tickets(text, [r"S[0-9]+", REQ])
        self.assertEqual([(t["id"], t["label"]) for t in report["tickets"]], [("S8", ""), ("S9", "Epic")])
        self.assertEqual(report["diagnostics"], [])

    def test_indented_ticket_bullets_are_children_of_the_last_top_level_one(self):
        text = ("## Epic\n- ENG-1 · entry: home · visible: list\n  - **Tickets**, one per finding:\n"
                "    - ENG-2 · tag · the list loads\n- ENG-3 · entry: x · visible: y\n## Goals\n  - ENG-4 · orphan\n")
        report = tickets(text, [r"ENG-[0-9]+"])
        self.assertEqual([(t["id"], t.get("parent")) for t in report["tickets"]],
                         [("ENG-1", None), ("ENG-2", "ENG-1"), ("ENG-3", None), ("ENG-4", None)])

    def test_table_rows_are_tickets(self):
        text = ("| Order | Step | Blocked by |\n| --- | --- | --- |\n"
                "| 1 | S12 session naming | nothing |\n| 2 | S4 Codex follows the CLI | S12 |\n"
                "\n| Order | Note |\n| --- | --- |\n| 3 | after S4 |\n")
        report = tickets(text, [r"S[0-9]+"])
        self.assertEqual([(t["id"], t["kind"]) for t in report["tickets"]], [("S12", "row"), ("S4", "row")])
        self.assertEqual(report["tickets"][1]["fields"], {"Order": "2", "Blocked by": "S12"})
        self.assertEqual(report["tickets"][0]["text"], ["session naming"])
        self.assertIn({"from": "S4", "field": "Blocked by", "to": "S12", "file": "", "line": 4}, report["links"])

    def test_a_row_about_a_known_ticket_is_a_reference(self):
        text = ("- **S1** Composer.\n\n| Story | Files |\n| --- | --- |\n| S1 | `a.py` |\n\n"
                "| Idea | Justified by |\n| --- | --- |\n| A socket bridge | S1 losing history |\n")
        report = tickets(text, [r"S[0-9]+"])
        self.assertEqual([(t["id"], t["kind"]) for t in report["tickets"]], [("S1", "item")])
        self.assertEqual(report["diagnostics"], [])

    def test_a_required_field_is_read_from_the_text_or_reported(self):
        text = "- **S1** Composer. Status: live da4d [QA](qa.md)\n- S2 · status: tests\n- **S3** Nested menus.\n"
        report = tickets(text, [r"S[0-9]+"], require=["status"])
        self.assertEqual([t["fields"].get("status") for t in report["tickets"]], ["live", "tests", None])
        self.assertEqual(report["diagnostics"], [{"file": "", "line": 3, "code": "missing_field", "key": "status"}])


@unittest.skipUnless(find_spec("duckdb"), "ticket SQL requires DuckDB")
class TicketSqlTests(unittest.TestCase):
    def test_requirement_to_tickets_join(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "ROADMAP.md"
            path.write_text(ROADMAP)
            sql = "SELECT dst AS req, string_agg(DISTINCT src, ',' ORDER BY src) AS tickets FROM links " \
                  "WHERE field = 'req' GROUP BY dst ORDER BY dst"
            result = subprocess.run([sys.executable, str(Path(__file__).with_name("determdinistic.py")), "tickets",
                                     str(path), "--pattern", LINEAR, "--pattern", REQ, "--sql", sql],
                                    capture_output=True, text=True)
            rows = json.loads(result.stdout)["rows"]
            self.assertIn({"req": "R2", "tickets": "BUG-7,ENG-101"}, rows)


@unittest.skipUnless(shutil.which("duckdb"), "the CLI fallback needs the duckdb binary")
class TicketSqlCliTests(unittest.TestCase):
    def test_the_duckdb_cli_answers_when_the_module_is_absent(self):
        report = tickets(ROADMAP, [LINEAR, REQ], "ROADMAP.md")
        sql = "SELECT dst AS req, string_agg(DISTINCT src, ',' ORDER BY src) AS tickets FROM links " \
              "WHERE field = 'req' GROUP BY dst ORDER BY dst"
        rows = tickets_sql_cli([report], sql, shutil.which("duckdb"))
        self.assertIn({"req": "R2", "tickets": "BUG-7,ENG-101"}, rows)


if __name__ == "__main__":
    unittest.main()
