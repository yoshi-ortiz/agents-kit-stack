# REPORT: cooking PreToolUse, segunda vuelta

- ✅ Minados todos los proyectos (185 carpetas, 692 transcripts): railgate 540 casos, 25 malos, 5 fuera de entrenamiento; babysitgate 259 casos, 17 malos, 4 fuera.
- ✅ `cook.py` acepta `--arg ""` para gates sin argumento (babysitgate); un mensaje genera caso para ambos gates.
- ✅ Mutación railgate: 7 → 2 malos bloqueados, `reverted`. Fuera de entrenamiento 1 → 0.
- ⚠️ Mutación babysitgate (MIN alto): recompensa sube (159 → 7 falsas alarmas), `inconclusive`. El gate dispara por diseño en todo mensaje largo; "el dueño no se quejó" no es etiqueta limpia.
- 🧾 Registro actualizado: veredicto `inconclusive`, held-out 5 y 4 (<10). Faltan ~25 malos más; ya no existen más FACEPALM en transcripts.
- ⚠️ No corrí: modelo, enforce, hooks globales, push, casos de Codex.
