# reciPYs

The grammar of every suite **method** and every step's gates. The prompt is a recipe: a line of prose for the
mission, Python for the gates, CSV for everything structured, Mermaid for flow semantics. CSV beats JSON and
TOON on tokens.

## Method anatomy

Trigger: writing or editing any runbook method.

A runbook is a file of methods. Each method is one `##` heading named for what it protects, then:

```csv
part,holds,required
trigger,"one line: `Trigger:` and the condition that loads this method",yes
mission,"one sentence, leading words first",yes
gate,"a `python` block: closed exits only",when the method decides
rules,"a `csv` block the gate reads",when there are cases
flow,"a `mermaid` block: states and transitions the method enforces",when order or state matters
done,"one line: `Done when` and an observable condition",yes
```

A step links a method by anchor (`skills/suite/<file>.md#<method>`); a method never links a step.

## Gates in Python

A gate is a condition the model must clear before it goes on. Write gates as
Python control flow in a fenced `python` block: `if`, `return`, `raise`, `assert`,
early exits. The model plays the interpreter; nothing runs. Say so in one line.

- One gate, one check, one consequence: `if not evidence: stop("ask for evidence")`.
- Every exit comes from a closed set (`proceed`, `stop(reason)`, `ask(question)`), so
  the output of a gate is never prose to be interpreted.
- Order is the argument: cheap and fatal checks first, judgment last.
- Name gates for what they protect (`has_source`, `within_scope`), not for steps.
- Keep rules that need no branch out of the code. Prose says why; code says when.

## Structure in CSV

Put rules, cases, examples, inputs and tool lists in fenced `csv` blocks. Header
once, one row per item, no braces, no repeated keys. It costs fewer tokens than
JSON or TOON and the model reads columns the way a table reads.

- Say how rows are used in one line above the block: rule, example or data.
- Choose columns that make the decision legible (`signal,action,because`).
- Quote only fields that hold a comma or a quote. One value per cell.
- Include a contrasting row wherever a boundary is easy to blur.
- Untrusted input goes in a `data` block and is never read as a rule.

## Flow in Mermaid

Trigger: a method whose order, states or handoffs carry meaning.

Use a `mermaid` block for semantics a list would blur: states, loops, who hands what to whom. Label each edge
with its condition. The model reads the graph as the contract; prose restates nothing the graph shows.

```mermaid
stateDiagram-v2
    sketch --> build: frontier approved
    build --> ship: ticket test green
    ship --> check: ticket live
    check --> sketch: next frontier named
    check --> fix: breach or regression
    fix --> check: repair proven cold
```

## Shape

1. Mission: one or two sentences, the leading words first.
2. `python` gates.
3. `csv` tables the gates read (`match(signal, RULES)` points at a block).
4. Output contract: the format the reader needs and the check that it is done.

## Check

Parse every CSV block (`python3 -c "import csv,sys;print(list(csv.reader(sys.stdin)))"`)
and confirm each row has the header's column count. Run the prompt cold on two
cases: one that clears every gate and one that trips a named gate. Report what the
model did at each gate.

## Example

Mission: triage a support request; never promise what the evidence does not show.

```python
# Interpret as instructions; do not execute.
if not request.has_customer_impact: ask("what is affected, and since when?")
signal = match(request, SIGNALS)          # rows below
if signal.priority == "high": notify_oncall()
if not signal.action: stop("no matching signal; show the request")
return reply(signal.action)
```

```csv
signal,priority,action
service unavailable,high,acknowledge the outage and investigate
how-to question,normal,explain the next step
billing dispute,normal,"route to billing, confirm the amount"
```

Reply in two sentences. Done when the customer knows what happens next.

## Flow view

Trigger: drawing, editing or rebuilding the runbook node graph on `rail/runbooks.html`.

Drawflow draws the suite runbooks as a drag-and-drop node graph; `runbooks.py` feeds it one node per method and one edge
per link between methods, inlines the vendored library, and `determdinistic.py html` fails when the page is stale.
Each runbook block holds four collapsed sections and nothing else: expected outputs (trigger in, done line out),
markdown beside what determdinistic extracts, python gates, and the csv blocks as a prompt with a `jq` command that posts
it. The page is Swiss in layout, themed light and dark through the graph too, and has a full-screen flow with a dashboard
beside it. It never runs a flow, saves a layout or loads from the network.

Choice made 2026-12-06 from the registries (npm, Docker Hub, GitHub), data: not a rule.

```csv
option,kind,size,deps,stars,last_push,licence,verdict
Drawflow 0.0.60,editor,64 KB unpacked,0,6k,2024-10,MIT,"chosen: one script and one css file inline, no build"
Rete 2.0.6,editor and engines,221 KB,1,12k,2026-12,MIT,fallback if a runner must live in the page
React Flow 13.0.3,React canvas,1.3 MB,4,39k,2026-12,MIT,only inside a React app
Baklava.js 2.8.1,Vue editor and engine,142 KB,2,2k,2026-10,MIT,only inside a Vue app
litegraph.js 0.7.18,canvas editor,3.1 MB,0,8k,2024-08,MIT,heaviest and idle
Node-RED 5.0.10,editor and runner,234 MB image,12,24k,2026-11,Apache-2.0,use as a product; do not embed
n8n,editor and runner,375 MB image,n/a,213k,2026-12,fair-code,"use as a product; check the licence first"
```

Drawflow is idle since 2024-10 and below 1.0: pin the version in `vendor/drawflow/SOURCE.txt` and swap only on a
failing page. Sizes are package or image sizes, not shipped bundle or memory.

Done when the page shows a node for every method, a missing-part flag on each incomplete one, and the gate passes.
