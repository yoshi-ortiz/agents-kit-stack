# LAB: lo que quiero, en tres capas (BORRADOR)

Cada línea lleva su origen: **[V]** palabras del dueño, copiadas; **[G]** confirmado, con fuente; **[E]** inferencia de IA, sin confirmar. Nada pasa de V o E a G sin cita. Orden: lo confirmado manda, el ensayo va al final.

## VERBATIM: palabras del dueño, sin tocar
Fuentes: `~/Desktop/LAB VERBATIM.draft.md` (idéntico al borrador anterior de este archivo), `PC VERBATIM.draft.md`, `spec/master-conversation.essay.md`. Esos tres archivos son borradores escritos por IA ("Sale de lo que me dijiste"); solo cuentan como palabras suyas los fragmentos entre comillas.

- [V] "abro y cierro el escritorio sin cortar la IA" (LAB VERBATIM, ejemplos de Goliath)
- [V] "una sesión nueva continúa sin que repita nada" (LAB VERBATIM, ejemplos de Goliath)
- [V] "Eso", "la carpeta", "deprécalo" (LAB VERBATIM, cómo pide)
- [V] cooking, babysit, slop (LAB VERBATIM, palabras suyas que el agente interpreta distinto)
- [V] `cook`, `splendor`, `derail`, `dementia` (LAB VERBATIM, palabras que abren un ticket)
- [V] FACEPALM (LAB VERBATIM, lo que escribe cuando falla)
- [V] Ninguna cita entre comillas en `PC VERBATIM` ni en `master-conversation.essay.md`; sus significados son resumen de IA.

## GROUNDING: confirmado, con fuente
- [G] 84 de 144 filas del modelo no tienen observador. `python3 skills/fix/scripts/coverage.py table` (corrido hoy).
- [G] El libro de facepalms no existe: no hay `.harness/facepalms`. `ls .harness`; `rail/evals/root-causes/REPORT-goldfish-rootcauses.md` fila 4.
- [G] Hay una línea `Goliath:` única en el traspaso. `.harness/handoff.md:7`.
- [G] Goliath = "the big goal"; dementia = perder la meta o el contexto. `GLOSSARY.md:160,164`.
- [G] Existen en modo audit (solo registran): `lapgate.py` (`06e1b0b`), `handoffgate.py`, `handoffsync.py`, `hookcheck.py`, `tankgate.py`, `facepalm.py`. `ls skills/fix/scripts`; ninguno ha corrido en vivo (`spec/master-conversation.essay.md:60`, no verificado aquí).
- [G] Las skills del catálogo cargan bajo demanda como regla escrita. `AGENTS.md`, no negociable 2; no medido.
- [G] Ejemplo de "palabras mías" ya en el glosario: splendor, cooking/kaizen, Goliath. `GLOSSARY.md:158-191`.
- [G] Base del evaluador: `python3 determdinistic.py` → `broken: index · 3 problem(s)` en esta rama tras `dev` (overview.md x2, resume.md); no sube con este cambio.

## ESSAY: inferencia de IA, propuestas y lista de deseos (sin confirmar, puede estar alucinada)
**Prioridad 1: toda sesión entrega algo**
- [E] Orden de prioridades: propuesta de IA; el dueño la cambia.
- [E] Goliath mínimo: algo grande que se usa o se ve, con un comando o un paseo que lo demuestra; no cuentan prosa, planes ni reglas; uno a la vez.
- [E] Al empezar dice qué entrega y cómo se comprueba; al cerrar lo enseña o dice "roto" y por qué.
- [E] Pedidos: tabla de roadmap; no quemar la cuota de 5 h sin entregar; no pedir lo mismo; no perder cambios en worktrees; leer sesiones para enojos implícitos.
- [E] Entrega con eval: falla antes, pasa al entregar; el progreso queda anotado.
- [E] Auto healing: anotar facepalms e interrupciones solos, detectar errores, ponerles prueba y control, medir si vuelven y cambiar la cura si vuelven.
- [E] Primera entrega: una sesión nueva lee los dos archivos y continúa; se prueba en Claude y Antigravity.

**Prioridades 2 a 4**
- [E] Continuar en Codex o Antigravity sin re-explicar; cualquier agente.
- [E] Skills como pstack o Matt Pocock; cargar solo la que se usa.
- [E] Cooking (error → prueba + control), babysitting (el director aconseja al Arquitecto, sin escribir en el proyecto), PC (elegir meta).

**Cómo debe absorber el agente sus pedidos**
- [E] Varias cosas en un mensaje: listarlas, ordenarlas, llevar estado.
- [E] Referencias vagas: decir en una línea qué entendió antes de borrar o mover.
- [E] Corrección a media tarea: parar, cambiar plan, decir qué deshizo.
- [E] Pedido sin forma de comprobar: proponer el eval antes de empezar.

**Reglas y estado**
- [E] Podar en vez de agregar; un objetivo a la vez; el director enfoca y traspasa antes de llenarse; tickets solo si los pide; detalle tras cerrar la arquitectura; trabajo en v0.9 y solo el dueño sube a v1.0a.
- [E] Habla: resultado primero, corto, en español, "roto" si está roto, di lo que no probaste.
- [E] Tablas legibles: bloques `csv` alineados en los `.md`.
- [E] Sin verificar hoy: "584 pruebas pasan", "ninguna entrega aprobada", "Codex roto", "Antigravity a medias", repo "limpio en `dev`".
