# Lo que quiero del LAB (BORRADOR)

Sale de lo que me dijiste. El orden de prioridades es mi propuesta: cámbialo.

## Para qué es
Hacer **cooking** (mejorar los runbooks), **babysitting** del proyecto y **desarrollar la PC**. La PC está en `PC VERBATIM.draft.md`.

## Qué es una entrega: un Goliath
Propuesta mínima (estilo ponytail):
- **Un Goliath** es algo grande que yo puedo **usar o ver funcionando**, con **un comando o un paseo** que lo demuestra.
- No cuenta: prosa, planes, reportes, tablas ni reglas escritas.
- Uno a la vez. Si no cabe en una sesión, se corta la parte más chica que ya se pueda usar.

Ejemplos: "abro y cierro el escritorio sin cortar la IA"; "una sesión nueva continúa sin que repita nada".

## Prioridad 1: toda sesión entrega algo

**Primero que nada: cada sesión tiene que terminar con una entrega.**

- Al empezar, dice qué va a entregar y cómo voy a comprobarlo.
- La entrega es algo que yo puedo ver o usar, no un plan ni un reporte.
- Al cerrar, me la enseña para que la apruebe. Si no la logra, dice "roto" y por qué.

| Lo que quiero | Estado hoy |
| --- | --- |
| Cada sesión empieza diciendo qué va a entregar | Sin control |
| Tabla corta: roadmap, en qué se trabaja y su estado | Sin control |
| No quemar la cuota de 5 horas sin entregar | Hay aviso de cuota, no obliga a entregar |
| No pedir lo mismo otra vez | Parcial |
| Que no se pierdan cambios en worktrees | Parcial; hay una copia vieja de Codex sin guardar |
| Leer las sesiones para encontrar mis enojos implícitos | Se puede a mano, no es automático |

### Entregas medidas con evals
- Cada entrega tiene una prueba que se corre y da un resultado, no una explicación. Antes de construir se corre y falla; al entregar, pasa.
- En algún momento funcionó y luego no quedó definido: todo se volvió prosa y contexto, sin implementar. Si no hay eval, no es entrega.
- El progreso no se pierde ni se rehace: queda guardado y anotado, para que la siguiente sesión siga desde ahí.

### Auto healing (aprender solo, en ciclo)
Lo he pedido muchísimas veces y se ignora. Siempre se me olvidan cosas y no quiero repetirlas.
- Los facepalms se anotan solos: cuando escribo FACEPALM, cuando interrumpo y cuando se nota mi enojo.
- Cada deseo queda anotado una vez, con su estado, hasta que se entrega.
- Cada error mío o tuyo se detecta, sin que yo lo tenga que decir.
- Se le pone una prueba y un control; la siguiente sesión ya nace corregida.
- Se mide si el error volvió. Si volvió, se cambia la cura, no se repite el aviso.
- Se arregla primero la sesión en curso; una nueva solo si no hay de otra.

Estado hoy: hay una parte pequeña (anota `FACEPALM` e interrupciones, y unos cuantos controles). No detecta enojos implícitos ni mide solo si el error volvió.

### Primera entrega propuesta
Una sesión nueva lee mis dos archivos y continúa sin que yo repita nada. Se prueba en Claude y en **Antigravity** (hoy no tengo Codex, y me queda poca cuota).

## Prioridad 2: cualquier agente
| Lo que quiero | Estado hoy |
| --- | --- |
| Continuar lo de Claude en Codex o Antigravity sin explicar de nuevo | **Roto en Codex** (lo que tú viste); Antigravity funciona a medias |
| Lo pedí muchas veces: para **cualquier** agente | Escrito como regla, no probado en vivo |

## Prioridad 3: las skills no llenan el contexto
| Lo que quiero | Estado hoy |
| --- | --- |
| El proyecto corre las skills, como pstack o Matt Pocock | No cumple |
| Cargar solo la que se usa, no todas | **Roto** (lo que tú viste), sin medir |

## Prioridad 4: trabajar de verdad
1. **Cooking:** cada error da una prueba y un control; se queda si no vuelve.
2. **Babysitting:** el director aconseja al Arquitecto, un mensaje a la vez, y no escribe en el proyecto.
3. **PC:** elegir la primera meta.

## Bugs de mis pedidos (y cómo debe acomodarlos el agente)
No son culpa mía que arreglar a solas: el agente los tiene que absorber.

| Cómo pido | Qué ha salido mal | Qué debe hacer el agente |
| --- | --- | --- |
| Varias cosas en un solo mensaje, hablado o escrito | Hace una y se pierden las demás | Listarlas, ordenarlas y llevar el estado de cada una |
| "Eso", "la carpeta", "deprécalo" sin decir cuál | Actúa en el lugar equivocado (podó el bid y no context/; creyó que era el repo y era el proyecto) | Decir en una línea qué entendió antes de borrar o mover |
| Corrijo a media tarea | Sigue con el plan viejo | Parar, cambiar el plan y decir qué deshizo |
| Palabras mías (cooking, babysit, slop) | Las interpreta distinto cada vez | Usar siempre el mismo significado del glosario |
| Pido algo sin decir cómo se comprueba | Entrega prosa | Proponer el eval antes de empezar |

## Reglas de trabajo
- Sin avalancha de contexto: podar y condensar, no agregar documentos.
- Un objetivo a la vez, con su prueba de "terminado".
- El director no se detiene: antes de llenarse, enfoca, deja traspaso y sigue.
- Primero se arregla la sesión en curso; una nueva solo si no hay otra cura.
- Tickets solo cuando yo los pida o diga `cook`, `splendor`, `derail` o `dementia`.
- El detalle espera a que la arquitectura esté cerrada.
- Entregado es solo lo que yo apruebo.
- Trabajamos en v0.9; solo yo la subo a v1.0a.

## Cómo me hablas
Resultado primero, corto, en español. Si está roto, di "roto". Di lo que no probaste.

## Otras cosas que no quiero volver a pedir
- Las tablas se ven legibles: en los `.md`, bloques `csv` alineados.
- Trabajo en curso no es entrega; entregado es solo lo que apruebo.

## Estado hoy
- Entregas aprobadas: ninguna. Goliath entregado: ninguno.
- El repositorio quedó limpio y guardado en `dev`, sin publicar; 584 pruebas pasan.
- Casi todo lo de arriba es **lista de deseos**: todavía no está implementado.
