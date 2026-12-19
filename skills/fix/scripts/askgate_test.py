import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import askgate  # noqa: E402


class AskGate(unittest.TestCase):
    def test_ASK_1_a_permission_tail_is_found(self):
        for t in ("Built it. Say go to build that.", "Done.\n\nWant me to wire the hook?", "Which upgrade? A/B/C", "Is that what you meant?",
                  "Should I register the hook?", "Let me know if you'd like the rest."):
            self.assertTrue(askgate.asks(t), t)

    def test_ASK_5_the_asks_this_session_ended_with_are_found(self):
        # session 9ad0f63c, 2026-12-16: replies the owner called litigation; the quotes are stripped before matching
        for t in ('Say "sí" and I\'ll send that to the CTO.', "Yes or no?", "Tell me if you want it built.",
                  "Say if you want a cooking record written.", 'Say "guárdalo" and I\'ll put it in .harness/.', "Say so and I'll do it."):
            self.assertTrue(askgate.asks(t), t)

    def test_ASK_1_a_plain_result_is_not(self):
        for t in ("Built it. 12 tests pass.", "Broken: the hook is not registered.", "I want me-time is not an ask."):
            self.assertEqual(askgate.asks(t), [], t)

    def test_ASK_2_the_spanish_tldr_line_is_skipped_and_only_the_tail_counts(self):
        self.assertEqual(askgate.asks("Done.\n\nTLDR: Listo, ¿quieres que siga?"), [])
        self.assertEqual(askgate.asks("Should I proceed? " + "x" * 600 + " done."), [])

    def test_ASK_3_quoted_phrases_are_not_asks(self):
        self.assertEqual(askgate.asks('The detector matches "want me to" and `shall I`.'), [])

    def test_ASK_4_each_session_gets_its_own_file_and_replay_counts_turns(self):
        with tempfile.TemporaryDirectory() as d:
            tr = Path(d) / "s1.jsonl"
            rows = [{"type": "user", "message": {"content": "go"}},
                    {"type": "assistant", "message": {"id": "a", "content": [{"type": "text", "text": "Done. Want me to push?"}]}},
                    {"type": "user", "message": {"content": "yes"}},
                    {"type": "assistant", "message": {"id": "b", "content": [{"type": "text", "text": "Pushed."}]}}]
            tr.write_text("\n".join(json.dumps(r) for r in rows))
            self.assertEqual(askgate.replay([tr]), {"s1": (1, 2)})
            copy = Path(d) / "s1-resumed.jsonl"
            copy.write_text("\n".join(json.dumps(r) for r in rows))
            self.assertEqual(askgate.replay([tr, copy]), {"s1": (1, 2), "s1-resumed": (0, 0)})  # a resumed session repeats its history: each reply counts once
            askgate.record({"session_id": "s1", "transcript_path": str(tr)}, Path(d) / "log")
            askgate.record({"session_id": "s2", "transcript_path": str(tr)}, Path(d) / "log")
            self.assertEqual(sorted(p.name for p in (Path(d) / "log").iterdir()), ["s1.json", "s2.json"])
            self.assertEqual(json.loads((Path(d) / "log/s1.json").read_text())["asks"], 1)


class AskAfterOrder(unittest.TestCase):
    def stop(self, owner, reply, **extra):
        rows = [{"type": "user", "message": {"content": owner}}, {"type": "assistant", "message": {"content": [{"type": "text", "text": reply}]}}]
        with tempfile.TemporaryDirectory() as d:
            path = Path(d, "t.jsonl")
            path.write_text("\n".join(map(json.dumps, rows)))
            return askgate.asked_after_order({"transcript_path": str(path), **extra})

    def test_ASK_ORDER_1_transcript_777aa2bd_told_to_fix_and_asked_which_to_start(self):
        reply = "Do you want me to start with step 3's yes, or build the gates first?\n\nTLDR: Dime si aprobar."
        self.assertIn("already ordered", self.stop("FACEPALM log and fix /addy-osmani:incremental-implementation", reply))

    def test_ASK_ORDER_2_transcript_de3450e6_told_fix_them_and_asked_to_start(self):
        self.assertTrue(self.stop("Fix them", "All untracked. Start the adapter fix now, in a fresh checkout?"))

    def test_ASK_ORDER_4_a_pasted_order_counts(self):
        self.assertTrue(self.stop('\n<pasted_content id="2ebc">\nplease fix the tree\n</pasted_content id="2ebc">', "Should I start?"))

    def test_ASK_ORDER_5_transcript_777aa2bd_a_complaint_that_a_check_missed_it_is_an_order_to_build_it(self):
        reply = "I'd write the red test first.\n\nShould I build the spec-coverage check, test first?\n\nTLDR: Dime si la construyo."
        self.assertIn("already ordered", self.stop("didn't determdinistic catch this? the whole purpose of the opus spec commit was to fresh develop that campus project", reply))

    def test_ASK_ORDER_6_transcript_1d0de25d_an_affirmed_order_in_his_words_then_an_answered_question(self):
        # 2026-12-16: he had already approved the contract; the reply asked him again
        reply = "Leí el campus y tu archivo.\n\n¿Tu borrador reemplaza lo aceptado el 15 de diciembre, o los permisos siguen en CT 101?\n\nTLDR: Decide si reemplaza."
        owner = "sounds good.\nthe campus is @[CTO • ARCHI Upgrade], don't prompt it yet.\n\nread only context that environment"
        self.assertIn("already ordered", self.stop(owner, reply))
        # session bd0f1f32: a yes followed by a question only his eyes can answer passes (bare yes as an order blocked 7 such turns)
        self.assertEqual(self.stop("Sí, corta", "El mat está fuera. ¿Desbloqueó y cortó bien: sí, funcionó, o no?"), "")

    def test_ASK_ORDER_3_a_question_from_the_owner_an_outward_step_and_a_second_stop_pass(self):
        self.assertEqual(self.stop("what happened?", "Want me to fix it?"), "")
        self.assertEqual(self.stop("Fix them", "Fixed. Push dev now?"), "")
        self.assertEqual(self.stop("Fix them", "Fixed: 76 of 76 pass."), "")
        self.assertEqual(self.stop("Fix them", "Should I go on?", stop_hook_active=True), "")


class NoMicromanagingTheOwner(AskAfterOrder):
    """2026-12-16: the LAB handed the owner its own staff work; he is not the CTO's line manager, the LAB is."""

    def test_ASK_STAFF_1_the_replies_he_corrected_are_held_and_a_result_passes(self):
        for reply in ("Dos cosas van en el chat de CTO easy: **Escríbele:** une la rama.", "Recomiendo que sí. **Tú:** abre la tarjeta `Genius: pin Mesa`.",
                      "No puedo ordenarle anidar; díselo tú.", "Para que deje de pedirlas, escríbele una vez en su chat:",
                      "Te pregunta si archiva la goldfish. Contéstale en su chat."):
            self.assertIn("line of command", self.stop("is the golliath focused?", reply), reply)
        self.assertEqual(self.stop("is it focused?", "Le di la orden yo; nada que hacer de tu lado."), "")
        self.assertEqual(self.stop("status", "Escríbele tú.", stop_hook_active=True), "")
        self.assertEqual(self.stop("status", "Evidencia: «escríbele», «abre la tarjeta»."), "")  # quoting the mistake is not the mistake


class ProgressIsATree(AskAfterOrder):
    """session 1d0de25d, 2026-12-16: asked for progress, it got a table; he wanted the codebase tree."""

    def test_TREE_1_a_progress_brief_with_no_tree_is_held_and_a_tree_passes(self):
        table = "| Orden | Paso | Comando |\n| --- | --- | --- |\n| 1 | GPU | x |"
        tree = "```text\nhost/\n\u251c\u2500\u2500 arbiter/ \u2705\n\u2514\u2500\u2500 menu/ \U0001f536\n```"
        for owner in ("draw the progress tree with what's done on the gpu", "dame el avance"):
            self.assertEqual(self.stop(owner, table), "", owner)   # a spec progress table alone is fine (owner, 2026-12-16)
            self.assertIn("tree", self.stop(owner, "Vamos bien, casi todo listo."), owner)
            self.assertIn("not both", self.stop(owner, tree + "\n\n" + table), owner)
            self.assertEqual(self.stop(owner, tree), "", owner)
        self.assertEqual(self.stop("is the test still in progress?", "Sigue corriendo."), "")
        for talk in ("this is what i mean by progress briefing, take ux note", "we're missing a spanish briefing prompt. should only brief progress"):
            self.assertEqual(self.stop(talk, "Anotado."), "", talk)   # talking about briefs asks for none

    def test_AGY_1_antigravity_jsonl_order_blocks_closing_question(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "agy.jsonl"
            p.write_text("\n".join([
                json.dumps({"type": "USER_INPUT", "content": "<USER_REQUEST>\nfix the hook now\n</USER_REQUEST>"}),
                json.dumps({"type": "PLANNER_RESPONSE", "content": "Ready. Should I run it?"}),
            ]) + "\n")
            self.assertIn("already ordered", askgate.asked_after_order({"transcript_path": str(p)}))


if __name__ == "__main__":
    unittest.main()
