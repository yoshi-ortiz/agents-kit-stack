# REPORT: cooking replays PreToolUse gates

- ✅ `cook.py` ahora repite gates PreToolUse: `cook.py GATE OLD NEW --arg session [--patch 'viejo=>nuevo']`.
- ✅ Test rojo primero: COOK_5 (bloquea start de goldfish a campus desde LAB), COOK_6 (mutación empeora), COOK_7 (30% held-out por hash). Los 7 de `cook_test.py` en verde.
- ✅ `cook.py minepre` minó 154 casos reales en `.harness/evals/cases/pretooluse.jsonl`: 20 malos, 134 buenos, 41 held-out.
- ✅ Resultado railgate session en dev: 7 de 17 malos bloqueados, 5 falsas alarmas (train); held-out 1 de 3.
- ✅ Mutación (regla rota) bajó a 2 de 17: veredicto `reverted`.
- 🧾 Registro: `.harness/evals/cooking/2026-12-17-pretooluse-episode.md` N=20 malos, held-out 3 malos, veredicto `inconclusive` (faltan malos held-out).
- ⚠️ No corrí: babysitgate.py, ningún modelo, ningún gate a enforce. `watch_test.py` ya falla en dev (guardrail.toml sin 5 tests); no es de este cambio.
- ⚠️ Etiquetas ruidosas: "malo" = llamada antes de un FACEPALM, no siempre por rol equivocado.
