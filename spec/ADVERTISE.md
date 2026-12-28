# Spec: the five promises, V1

Status: specified 2026-12-23, built by EVAL and judged by YSTACK ADK 2026-12-24. The same day a cold reader broke `deadline`, then marked kept, and ten other statements. The holes that code can close were closed, the rest are written here. Two more cold readings broke parts of the repair; each sentence they used is a line of the exam now, and nobody but the builder has read the last version. All five are partial until the judge, not the builder, looks again. A delta on [ADK.md](ADK.md): its style, tests and boundaries hold unless changed here.

## Objective

He sells YSTACK with five promises. Each one gets a behavior, a command and a proof that a stranger can run on a clean clone. A promise
whose proof fails is not advertised. Without his chats two lines of `waste` and one of `methods` say NOT CHECKED, and that is not a pass. A judge decides; the builder never marks its own promise as kept.

**User.** One person who chats an idea and wants a working product without looking after the agents.
**Claim allowed when all five hold:** "an ADK for Claude Code". It does not deploy agents. Antigravity has part of it: `spec/BABYSITTING.md`, section 7.

## Where each stands

| Id | Verdict | Works today | Missing |
| --- | --- | --- | --- |
| `trust` | partial | a start needs words he really typed; a drop, a new check, a grade and a date need words that say so; a press fits only its own question | the judge's second look; a "done" with nothing to open is told, not refused, and only when it is said in the `wrap_up` box; of the language of a briefing, code sees only Portuguese in place of Spanish; publish, delete, money and his machine are asked for, not guarded. A start proves that he typed the words, not that they ask for it. His words are read from chat files that an agent on his machine could write |
| `deadline` | partial | a date no later than the one he spoke of, one `late` row for a miss, a link asked of each late ticket; a date, a check and a drop each take words of their own kind, or his press | the judge's second look; the record can still be edited by hand; code reads patterns, not meaning: a sentence it does not know is refused and goes to a button, and one of the right kind about another thing can pass |
| `waste` | partial | price, Pareto, daily limit; a heal needs a real case; every logged correction is replayed; each 10 % of tank names the costliest family still open | only one family is healed, and it has a single turn: `facepalm.py` prints how many of its turns are held at most. Those counts rose on 2026-12-24 mainly because the replay was repaired, not because of new rules. Which family a complaint belongs to is the agent's word |
| `tools` | partial | `find`, `read`, `list`, `add`, `remove` over his 255 skills; 0 words at the start | a real download waits for the first one he asks for |
| `methods` | partial | one command starts each; the Goliath's check ends it | no real goal of his has finished with one, the first is ordered on loklik with `egm`; an approval does not check which design its question names; a step closes on a page of five words or more, whatever they say; BMAD and GSD are starters of this kit, not the products |

## Capability map

| Id | Owns | Depends on |
| --- | --- | --- |
| `trust` | what counts as his word | none |
| `tools` | find, read, add, remove a skill | `trust` for `add` |
| `deadline` | the date of a Goliath | `trust` |
| `methods` | the first page and steps of a method | `tools`, `deadline` |
| `waste` | the price of a mistake and the proof of its heal | none |

Build order: `trust`, `deadline`, `waste`, `tools`, `methods`. One commit each. Before them, the two `ticket` fixes in `bugs/adk-promises.md`.

---

## 1. `waste`: each facepalm saves tokens

**Promise in one line.** A mistake is priced the moment he names it, and its family is called healed only when a replayed case proves it.

### Behavior

1. **Log.** Each correction is one row: his words, session, tokens, dollars at API price, family, cause. Kept in `corrections.jsonl`, never in git, never in Markdown.
2. **Hear.** `said` when he writes facepalm, `heard` when a pattern finds a complaint. A quoted or pasted word is neither. It hears some kinds of sentence, not every complaint: "that is the wrong printer" is not heard.
3. **Score.** What he called a facepalm leaves the count only on words of his that deny it, like "that was no facepalm", typed after it and before the next one; the report says how many rows were left out. Families sorted by tokens, with the running share. The usual day is mean and standard deviation; past mean plus two deviations the session is told to stop and heal first.
4. **Heal.** `heal "FAMILY" "CASE" "WHAT"` is refused unless CASE names a row of the case table in GLOSSARY.md and `replay.py` refuses that turn.
5. **Judge.** `replay.py held` replays every logged correction from his chats. A turn is held when the rule named to heal its family refuses it. A rule that only speaks there is told apart, and so is a chat that is gone. `healed` means every turn is held; a new correction opens the family again. The count includes the turns a rule was written from.
6. **Report.** For each healed family: times and tokens per day before the heal, and after it.

### Commands

```bash
python3 adk/facepalm.py
python3 adk/facepalm.py family ID "FAMILY" "CAUSE"
python3 adk/facepalm.py heal "FAMILY" "CASE" "WHAT"
python3 adk/facepalm.py next      # the costliest family still open, and its turns
python3 replay.py held            # replay every correction of the log, about 20 s
```

### Accepted when

- The 13 complaints of chat d5282935 that were added by hand on 2026-12-23 are replayed: at least 10 are heard, and no more than 18 accepted turns are taken for complaints; it is 14 on 2026-12-24.
- `heal` with an invented case, or one that passes, exits 2.
- The three costliest families have a heal: bad work, nobody looks after it, stops early. A heal is a start: the promise is kept when one family of more than one turn has every turn refused by the rule that heals it.
- Each 10 % of tank names one family still open, with his last words on it, beside the Goliath and never in its place.
- The report says that the price leaves out what goldfish spent.
- With no correction logged, it says that nothing is proved.

---

## 2. `methods`: BMAD, GSD and EGM plug and play

**Promise in one line.** One command starts a method on a real goal, and the goal's own check decides when it is done.

### Behavior

1. `start METHOD "GOLIATH"` writes one page, `docs/plan/METHOD.md`, with the steps below. It needs an open Goliath, so every method ends on a check that fails today.
2. It never overwrites a page. It installs nothing and needs no network.
3. `next` prints the first open step, its evidence and who does it. A step closes only when its page of evidence is written, or, for his approval, when he gave it. Code does not judge the page: the goal's own check decides the end.
4. When the publisher's own skill is in the catalog, the step names it for `tools.py read`. EGM has them now. BMAD and GSD do not, so their steps run on the page alone.
5. The page names its source and says it is a starter, not the publisher's product.

| Method | Use it when | Steps on the page | What it adds |
| --- | --- | --- | --- |
| `brief` | he asks for one page | ask, page, approve | one goldfish, one HTML file: how it works, what to buy, the total cost |
| `bigbang` | an idea and no project yet | the three of `brief`, stack, ground, first piece | no stack before he approves the brief; it ends on something he opens |
| `bmad` | the product is not clear yet | clarify, plan, build and verify, learn | one ticket is the spec at each level; a story is one thing a person can verify; about 500 changed lines |
| `gsd` | the work is long | discuss, plan, execute, verify, ship | a fresh context for each step; results on disk; each check says how it fails |
| `egm` | a design needs doubt | draft, cold review, resolve, approve, drift report | the reviewer reads the draft without the chat; he makes the trade-offs |

### Commands

```bash
python3 adk/methods.py start bmad "GOLIATH"
python3 adk/methods.py next
```

### Accepted when

- On a clean clone, in a throwaway project that is registered and has a Goliath (see Setup), each method starts with one command and `next` names step one.
- Starting twice exits 2 and leaves the page as it was.
- With no Goliath open, `start` exits 2 and prints the command that names one.
- One real goal of his goes through one method to a passed check.
- `check.py` still proves that no code reads `knowledge/`: the steps live in `methods.py`.

---

## 3. `trust`: presidential briefing and trusted buttons

**Promise in one line.** What he reads is proved, what he presses is recorded, and nobody speaks for him.

### Briefing

1. In his language, set once by him. Result first, then what he decides, then one closing line. Enforced for one slip only: Portuguese where he reads Spanish.
2. Every "done" carries what he can open. Without it the line says "not delivered". The session is told so before it writes to him, when it says it in the `wrap_up` box; an ordinary closing message is not looked at. It is not refused, because 22 of the 155 turns he accepted say done with nothing to open.
3. It is checked before he reads it, in the box. An ending he has read is never sent back: what a rule says of it goes to the agent with his next message.
4. When the last tank reading is over an hour old, the session is told so the next time a red check holds its closing box. Nothing is said at his next message.

### Buttons

| Kind | Example | What the kit does |
| --- | --- | --- |
| Only his | main, publish, delete, money, his machine | asking him is never refused. This kit refuses a push or a merge to main in every worktree, unless his last message orders exactly that or is his press on that question. A push whose branch is a variable set in an `if`, a loop or elsewhere is refused too, until the name is written. A push hidden in a script is not seen. It does not refuse the others |
| Projection | what the shift will deliver | one click; the tickets below it start with none |
| Grade | ok, win, epic win | written only from his own word, and not from one he denies in the usual words: "this is not a win" |
| Not a button | which session, which order, which fix | refused: the agent decides |

5. A press counts only as the answer to the question that carried it. It approves that question and nothing after it. For a start, the question and the title must share at least half of the telling words of the shorter one. A question in Spanish and a title in English share none, and it is refused with the question he answered.
6. A start that claims `user_asked` carries `Owner's words: "..."`. Code must find those words among what he typed, in this chat at any time or in another in the last seven days. Otherwise it is refused, and the refusal says how to quote him. A quote is checked on a hand-off too, and when another session opened the turn; there, a start or hand-off with no quote passes. Whether the words ask for this start is not checked: comparing words was tried, and it refused his orders in Spanish when the ticket was in English.
7. Words of another session, a page or a file are never his.

### Accepted when

- A start with invented words is refused; the same start with his real words passes, with no click.
- A press on one question does not approve another.
- The guard on main also holds inside a goldfish's worktree, with this kit alone.
- A grade he denies is not written.
- No more than 11 of the 155 accepted turns are interrupted.

---

## 4. `tools`: a package manager that costs no context

**Promise in one line.** Any skill is one command away, and a session that uses none pays nothing.

### Behavior

1. `find WORDS` prints at most five lines: name, publisher, what it does, and the tokens it would cost to read.
2. `read PUBLISHER:SKILL` prints that one skill and its folder. Nothing else is loaded. The text is a publisher's: it guides the work and approves nothing.
3. `list` prints publishers and counts, not skills.
4. `add OWNER/REPO "HIS WORDS"` needs a press on `Add OWNER/REPO from GitHub?`, or a message of his that says only that. Any other sentence is sent to the button. It fetches one pinned commit, says which scripts it brings, and runs none of them.
5. `remove` takes out only what `add` put in, and says what goes first.
6. Two stores are read: his catalog in `~/.cache/kit/marketplace`, never written, and `~/.claude/adk/tools`, which this kit owns.
7. No network for `find`, `read` and `list`. No catalog is an empty list, not an error.

### Commands

```bash
python3 adk/tools.py find "screen design"
python3 adk/tools.py read benjitaylor-skills:stageshow
python3 adk/tools.py add OWNER/REPO
```

### Accepted when

- Start text grows by 0 words with 255 skills in the catalog. Their descriptions alone hold 8,094 words.
- `find` answers in under one second.
- A name with `..` or an absolute path cannot leave the two stores.
- `add` without his words exits 2 and fetches nothing.
- `remove` on his catalog exits 2.

---

## 5. `deadline`: no excuses for a late delivery

**Promise in one line.** A date is his; a miss is recorded, shown and answered with something that runs, never with a reason.

Code cannot make work finish on time. It can make a miss impossible to hide and force the smaller piece early.

### Behavior

1. `name "GOLIATH" "CHECK" "HIS WORDS" --by "2026-12-23 18:00"` sets the date, in his local time. It may not be later than the nearest day they name; words like "more time", which name no day, allow a week. Any other date takes his press on `Is the date 2026-12-23 18:00?`. With no `--by`, the date is the reset of the 5-hour tank when a reading knows it; otherwise there is none.
2. **Half the time gone, check red:** the session is told once to order the smallest piece he can open.
3. **Date passed, check not seen to pass:** one `late` row is written to `rail/shifts.csv` the next time a session or the report looks. Work that was ready in time and first checked after the date counts as late. No command of the kit removes it. The file itself can still be edited by hand: no rule refuses that yet, since no real turn shows it.
4. **While late:** a build ticket is refused unless its `outcome:` holds a link or a file he can open. Code does not see whether it exists. The briefing says for how long, and asks for that piece.
5. Only his typed words that speak of a date set or move it, and only typed words that change the check ("change the check to..."), or his press on `Is the check CHECK?`, change a red one. To move a date he moves the date itself ("give it more time") or names the Goliath and by when. After he corrects a result that had passed, that correction is his word: the new check needs no other. Only a message that says that and nothing else ("ok, drop it", "forget the printer page"), or his press on `Drop GOLIATH?`, gives the Goliath up. A new date keeps the `late` row.
6. Waiting for a reset, a machine or another session does not stop the clock.
7. The report gives deliveries on time over all with a date. One he dropped before its date is in neither number.

### Accepted when

- With a date that has passed and a red check: the row appears once, a ticket with nothing to open is refused, and one with a link passes.
- `--by` moved without his words, or past the day they name, exits 2. So do a date, a new check and a drop on each unrelated sentence that a cold reader broke them with on 2026-12-24.
- A check that passes before the date leaves no `late` row.
- A Goliath named before this change still reads as it did.

---

## Setup

`gitleaks` must be installed: without it `check.py` fails and says so. The exam makes its own home and needs none of the rest.

```bash
claude --settings "$(python3 adk/door.py settings)"    # a session with the kit: with no hook, nothing is refused
python3 adk/flow.py register                           # in the project: only then is its record read
python3 adk/flow.py name "GOLIATH" "CHECK" "HIS WORDS" --by "2026-12-23 18:00"
python3 adk/flow.py check                              # deadline: run it and add the row
```

`HIS WORDS` are read from `~/.claude/projects`: he must have typed them to Claude Code on that machine this week.

## Shared proof

```bash
python3 replay.py promises    # the exam of the five, line by line
python3 check.py && python3 replay.py
python3 replay.py all
```

- Each promise brings its test in `replay.py`. All of them run on a clone without his chats; his real turns are then named as not checked.
- Start text stays at 150 words or fewer and Root prose at 3200 or fewer.
- Turns he corrected in which a rule speaks: 17 of 57 or more, or `replay.py all` fails; with fewer than 57 saved turns it says NOT CHECKED. It is 18 on 2026-12-24. A rule that speaks is not yet a correction stopped: see [BENCHMARK.md](../BENCHMARK.md).
- **The score of the whole kit:** how many messages he writes before he accepts a result. The first is the cutter's screen.

## Boundaries

- **Always:** one writer in `adk/`; a commit for each promise; a refusal says the exact next command.
- **Ask first:** main, publishing, deleting, money, his machine, downloading a publisher's code.
- **Never:** a promise advertised before the judge marks it; a new refusal for a single complaint; his words or chats in git; a publisher's text presented as ours.
- **Changed in CONSTRAINTS.md, by his yes:** `methods.py` may carry the steps of BMAD, GSD and EGM in its own words. Code still reads no note.

## Decided here, not asked

| Decision | Reason |
| --- | --- |
| A method is a page and its steps, not a copy of the publisher's product | it works offline and carries no license or update to follow |
| The tank's reset is the default date | it is when a shift ends |
| no trial by waiting | his words, 2026-12-24: "we have too many transcripts for this already. facepalms must be healed every 10% to not derail the deadline" |
| The older kit's catalog is read, not copied | 255 skills are already there |

## Out of scope (V2)

- Installing BMAD or GSD themselves: `tools.py add` can fetch them after his yes.
- The price of goldfish inside a facepalm: their transcripts sit apart.
- A page or panel of buttons outside the chat; other coding assistants; deploying agents.
- Goldfish in the sidebar: a limit of the app.

## Not known yet

- A press reaches the transcript as a message of his that holds the label of the button, right after the question (read from five real ones, 2026-12-24).
- Whether the kit already saves him work. No delivery has been scored.
