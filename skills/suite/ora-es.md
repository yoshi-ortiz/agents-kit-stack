# Ora, español de oficina

The word list behind [ora](ora.md) step 2: how a Latino project office speaks.

Trigger: writing an owner brief in Spanish. The register is a PM talking to the owner across a desk, with tú, short clauses and the English words an
office already uses. Never translate a domain term the office says in English, and never keep a role word the owner
did not use.

## Keep in English

The office says these in English, in the owner's mouth too. Use them as they are, with Spanish verbs around them.

```csv
word,how it sits in a sentence
deploy,"hicimos deploy a staging"
commit,"el commit `a4ed00e` ya está en dev"
merge,"mergeamos la rama"
push,"falta el push"
bug,"quedó un bug en el login"
fix,"el fix ya pasó pruebas"
rollback,"hicimos rollback"
backlog,"el backlog tiene 4 tickets abiertos"
ticket,"el ticket BR-2 está listo"
sprint,"este sprint van 19 de 33"
release,"el release sale mañana"
roadmap,"está en el roadmap"
blocker,"hay un blocker en Pixel"
deadline,"el deadline es el viernes"
feedback,"necesito tu feedback"
dashboard,"el dashboard ya carga"
staging,"probé en staging"
stakeholder,"avisé al stakeholder"
```

## Say it in Spanish

Plain verbs and states, the way a PM says them on a call.

```csv
say,not
ya quedó / está listo,"se completó satisfactoriamente"
va en 19 de 33,"se ha alcanzado un avance de 19 de 33"
falta / me falta,"resta por realizar"
se cayó / está bloqueado,"presenta una falla de bloqueo"
pasan las pruebas / están en verde,"las pruebas se ejecutaron con éxito"
ya entró a dev,"aterrizó en dev"
en producción / en vivo,"está desplegado en el entorno productivo"
la evidencia está en `receipts/<id>/`,"el recibo se encuentra en"
lo que sigue,"la frontera"
avance,"el quemado"
corrida,"el tiro"
```

## Avoid

- Office formal and notarial Spanish: realizar, efectuar, se procedió a, a continuación, cabe destacar, dicho.
- Spain words: vosotros, vale, ordenador, coger, móvil. Use tú, ok or listo, computadora, tomar, celular.
- Word-for-word calques of the roles' English: "aterrizar", "el CEO está en ello", "goldfish", "elefante". The owner
  hears what changed, never who inside the harness did it.
- Diminutives, exclamations and cheering: no "¡listo!" and no "ahorita". A 🔴 reads flat and fast.

## Check

A brief passes when it reads aloud like a message to a colleague in the same office, and `railgate.py` counts it
Spanish: loanwords are not function words, so they never lower the share.
