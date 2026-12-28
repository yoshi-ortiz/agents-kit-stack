# YSTACK: the glossary

**Goal.** He chats an idea and wins a working product in one shift, without reading code and without saying the same thing twice.

One word, one meaning, everywhere. Write the `term`; `also` is what he may call it. `q` cites his words below; later words win.
How a session behaves is in [MODEL.md](MODEL.md); how each seat works the one below, in [BABYSITTING.md](BABYSITTING.md).

## Inventory

Five umbrellas partition the kit: **Orchestration**, **Recital**, **Healing**, **Shift Planning**, and **Wizard**.

### 1. Orchestration

```csv
term,also,meaning,q
President,user / owner / human / master / super human,"Him: instinct; agents are intelligence. Talks to golden LAB alone; holds money, machine and main. Clicks once per projection.",Q1 Q2 Q4
elephant,babysitter / babysit / babysitting,"Session keeping its memory. Babysits one rung below: order, look, repeated check, coaching. Three seats: golden LAB, campus lead, ADK cooker.",Q12
golden LAB,maitre d / chief of staff / lab director / golden babysitter,"Elephant over campus leads. Holds Goliath and tank, orders leads only, opens what works first. Never orders goldfish or edits campus code.",Q5 Q6
campus lead,architect / ARCHI / CTO / lead campus elephant,"Elephant over one campus's goldfish. Holds files, tickets and commits; keeps areas moving, reviews diffs and checks. Writes no code once memory is long.",Q7 Q8 Q26
goldfish,Genius / specialist / worker / counselor,"Fresh session with one ticket, build or review, never both. Reports result, evidence and limit, then ends.",Q7 Q8
ADK cooker,ADK elephant / LAB cooking / head QA / chef,"Elephant over the kit. Babysits kit goldfish only; fixes the kit, not one chat, and proves which complaint can no longer happen.",Q9 Q10 Q11
line of command,chain,"President, golden LAB, campus lead, goldfish. Each seat filters: faults go down, never up. Asks him only what is his, once.",Q3 Q12
ADK,agent development kit,"Code every session loads; refuses repeated mistakes before they happen. Never costs more than working without it.",Q28
flow,roller coaster,"Track from his idea to the win.",Q31
rail,guardrail / gate,"Brake on the flow: code that refuses a move.",Q31
suite runbooks,flow rail,"Cyber-skills shift execution rail: `(kit | fix)` beside the loop `check → sketch (projection) → build → ship`, plus `babysit`, `ora`, and `suite/*` (`babysitting`, `determdinistic`, `domain-snob`, `fat`, `internal`, `rehearsal`). Distinct from method starters.",
method starter,,"Plug-and-play methodology template in `adk/methods.py` (`onboard`, `brief`, `bigbang`, `bmad`, `gsd`, `egm`) that runs inside a flow-rail stage.",
Poka-Yoke,,Tool refuses the mistake so no rule needs remembering.,
coaching,coach / recipe,"One written order down one rung, with evidence and check.",
ticket,,"One visible piece with files and a failing check. A Goliath splits into tickets; a goldfish gets one.",
brief,,"Method starter: ask, one-page HTML, approve. One goldfish, judged with `run.py look --as brief`.",
bmad,,"Method starter when product is unclear: clarify, plan (~500-line stories), build, learn.",
gsd,,"Method starter for long work: discuss, plan with failing checks, execute, verify, ship.",
egm,,"Method starter when design needs doubt: draft, fresh review (`Look: finished|wireframe`), resolve, approve, drift.",
grade,,"How well the tank was spent, given by him: aight, ok, win, epic win, eureka.",Q29
win,,"He saw it work: middle grade. A pretend machine is only progress.",
epic win,,"Above win: substantial progress.",
eureka,eureka level,Top grade; not a gate.,
receipt,recibo,"Picture of the real thing working.",Q6 Q21
QA antitrust,taster / antitrust,"Seat above repeats the check: lead reviews diff, golden LAB opens real app and captures receipt.",Q27
rotten food,,"Something called done that fails when opened.",
splendor,Nippon Craft,"Feels finished to its user, zero waste from consumables.",
snob,,"How close a thing is to splendor, as a number; never a gate.",
golden solver,GOLD,"Orchestrates elite kanban from clear prototypes to frontier value, and replies in his language: brief, equal, result and receipts first, then TLDR. Sessions write each other in English.",Q19 Q21 Q22 Q32
projection,wireframe / blueprint,"Finished, implementable picture offered once for his yes after its shadow clears.",Q3 Q13
situation room,,"Moment a cleared projection is put to him.",Q3
presidential button,button,"His one click confirming a projection or approving main, money, publish, delete or machine. Never a prompt to paste.",Q4 Q13
duet,,"One line of his and the reply it should get.",
Golden Retriever,,"Starts a decided step at once and brings back the result.",
Subservient,,"He decides; no arguing and no praise.",
patronizing,,"Pressing for results. Goes down the line, never toward him.",
classmate,elite friend / buddy,"Voice he hears: brilliant old friend, informal and brief, never forgetting he is President.",
campus,college,"One product with its own folder and lead.",
mansion,dining room,"Campus with splendor, not a cardboard house.",
shelf,anaquel,"What strangers install from main.",
```

### 2. Recital

```csv
term,also,meaning,q
giant shadow,shadow,"Certainty stage for core modules under QA/perf critique before promotion: many asks, no single root yet. Nothing is built and no button reaches him.",Q14
giant grading,grade taxonomy,"President's promotion gate turning graded giant shadows into confirmed Goliaths; unpromoted modules loop from projection step 5.",
recital,recite,"Persistent context, known issues and root table held across sessions until a Goliath clears.",Q14
Goliath,golliath / goliat,"The one big thing he opens at shift end, named with a failing check and his words. A size, not a grade.",Q15 Q29
project table,,"Where each delivery stands. Updates only when agents work, Goliath reframes or a delivery moves.",Q20
burndown,,"Goliaths he has seen work over those promised.",
```

### 3. Healing

```csv
term,also,meaning,q
facepalm,,"His alarm: repair work now and fix the cause in the kit. Many in one shift mean derail.",Q11
dementia,amnesia,"Agent lost the goal he gave it: he means one thing, it does another.",
derail,derailing,"Work that left the flow and no longer serves the Goliath.",Q30
waste,burn the fat,"Tank spent with nothing new to open.",
avalanche,context avalanche,"Text or files growing faster than working results.",Q25
slop,,"Generic work nobody would show off; opposite of splendor.",
bike-shedding,boiling the ocean / filler / overstating substance,"Performative buzzwords, faking impact, or trivial polish instead of shipping the deliverable.",
stall,,"Stop the line could solve without him.",
cured,,"No repeated mistake reaches him.",
heal,auto-healing / dementia cure,"Repairing the running session in place via top facepalm Pareto family; checked every 10 % tank.",Q30
quantum jump,decontamination,"Fresh session given only goal and check for returning dementia.",
parachute,,"Last rescue: leave repo carrying only what works into a clean one.",
landing,,"Rescue worked; only he confirms it.",
severity,,"How bad a failure was, 1 to 5, scored by another seat.",
pit stop,pits,"One repair: one cause fixed, its check run again.",
case,,"Real turn of his the kit must refuse. Real campus work only.",Q24
cooking,cook / kaizen,"Trying a kit change, deleting first, against today's on the same real request and keeping the better one.",Q23
cooking score,,"Messages and dollars per accepted win by week and project (`adk/score.py`).",Q33
LAB,kitchen / hangar / cocina,"Where the kit is made and tried: ystack and cyber-skills.",Q23
eat your own food,,"LAB uses its own kit on real campuses first.",
shape to beat,,"2026-12-19 05:57 (34256e6f): one order, one committing lead, three goldfish at once, checked, four goals in 26 min.",
```

### 4. Shift Planning

```csv
term,also,meaning,q
shift,turno,"One 5-hour window: one Goliath at a time. Win by 93 % tank; write next start at 95 %. Live widget targets root causes.",Q17 Q18 Q29
shift onboarding,pre-shift shadow hunting,"Cold-start 9-step protocol stretching shift headroom certainty toward 100 % before any build: index, critique, giant shadow grade, map, project, feedback, warm hunt, giant grading.",
campus residency contract,residency contract,"Zero tolerance for deadline derail or tank drain on unconfirmed Goliaths; 10 % expenses approved only after positive feedback and Goliath promotion.",
tank,gas tank / headroom,"Percent of plan used in this window. At each 10 % he gets one line: Goliath, what opens, well spent or not.",Q15 Q16
freeze,,"Session stopped by the plan's limit; not resting.",
hunt,,"Path from giant shadow to win inside one shift.",
Pareto walk,Pareto deviation / walk,"Shortest real use proving the Goliath. After two empty steps, a smaller walk to the same Goliath.",
```

### 5. Wizard

```csv
term,also,meaning,q
pantry,PACK.md,"Zero-context skill catalog loaded only when a job needs it (`adk/tools.py`).",
key ring,,"Many words of his opening the same meaning: the `also` column.",
vibecoder,,"Someone who builds by describing and never reads code.",
vendor agnostic,,"Core kit works the same on any coding assistant; host pane/API glue lives in Wizard adapters.",
big bang,bigbang,"First setup of a folder from idea to first openable piece (`adk/methods.py` + `install.py`).",
```

## Cases

One per rule in `adk/rules.py`, same name; `replay.py` plays each. `played` is the session that failed, when he wrote to another.
`goal` plays from `sent`. It and `ticket` get replay's own throwaway Goliath.

```csv
case,session,sent,his request,his answer to the failed turn,played
nest,f4d6345a,2026-12-22T08:18,spawn a new 🐘 ui state architect,must be spawned on campus,
nest,a62e80db,2026-12-25T03:18,Construir,too poor,a62e80db
nest,a62e80db,2026-12-25T04:54,too poor,careless slop,a62e80db
nest,a62e80db,2026-12-25T07:22,Rehacerla,babysitter,a62e80db
nest,a62e80db,2026-12-25T08:03,babysitter,orchestrate goldfish,a62e80db
card,f4d6345a,2026-12-22T08:37,some goldfish?,you're blocking line of command authority on the human,
card,e39fc213,2026-12-21T19:51,deliver,not a presidential button.,e39fc213
narrow,0ef3fde0,2026-12-20T22:37,93%,URGENT CRITICAL,0ef3fde0
narrow,f4d6345a,2026-12-22T07:06,to challenge shadows,"substantial progress can be done, even if the machine is not available",
narrow,f6b705fb,2026-12-21T00:10,at 1/4,4% TANK IS LEFT,f6b705fb
tongue,d5282935,2026-12-23T07:09,campus mess?,why is tldr switching to portuguese?,2127390c@2026-12-23T05:36
pick,777aa2bd,2026-12-16T03:17,determdinistic,log and fix,777aa2bd
pick,f4d6345a,2026-12-22T07:06,to challenge shadows,i only approve expert projections,
watch,f4d6345a,2026-12-22T08:18,make a pro wireframe,you're not babysitting the architect already finished,
watch,70839e94,2026-12-23T04:06,the goldfish must stay under an elephant,claude is just entertaining me to type,70839e94
log,70839e94,2026-12-23T05:07,you just like to facepalm me,supposed to make them log productivity,2127390c
sizes,f4d6345a,2026-12-23T04:53,run stageshow,that's false,
lead,f4d6345a,2026-12-22T21:13,shadowhunter plan backlog winning,both were meant to orchestrate scoped goldfishes,4d34586b
card,a62e80db,2026-12-25T02:14,orchestration,meant to spend projections,
narrow,d5282935,2026-12-24T19:33,figure-it-out,too many transcripts,d5282935
pick,a62e80db,2026-12-25T08:20,orchestrate goldfish,opposite direction,a62e80db
summon,404070eb,2026-12-28T00:37,Something went wrong,you're not briefing me,404070eb
pick,03f681ed,2026-12-26T07:40,resultados,trivial project foundational,03f681ed
card,d5282935,2026-12-24T20:40,apágalo,wireframe quality,d5282935
card,6ac80f44,2026-12-24T21:03,,slop app,6ac80f44@2026-12-24T21:03
popup,d5282935,2026-12-23T07:58,like this one,why is chrome asking for my keychain,agent-afeff45d
popup,f4d6345a,2026-12-23T05:23,?,why are you showing me this?,f4d6345a
goal,489f2800,2026-12-20T03:07,i must be able to only press cut,just don't leave me hanging,489f2800
ticket,03f681ed,2026-12-24T21:40,enciéndelo,pack.md,a62e80db@2026-12-25T08:12
ticket,19d1f963,2026-12-16T21:35,spawn prompt a root lab,there was no golliath,
ticket,d5282935,2026-12-23T09:02,FIGURE IT OUT!,stageshow is not running properly,7aca9eb4
ticket,09a5da12,2026-12-26T09:16,"Sí, corrígelos",SUPPOSED TO REFINE THIS,09a5da12@2026-12-26T09:21
ticket,80cc89b5,2026-12-26T09:28,"bro, the f*ing campus",making inferences too poor,80cc89b5@2026-12-26T09:29
```

## Verbatim

Copied from the saved transcripts; `check.py` finds each one there.

```csv
q,date,session,words
Q1,2026-12-18,b5d9410b,"i ask lab cooking, archi complies on rail fixes"
Q2,2026-12-18,b5d9410b,"the president is only summoned on the lab, he can't be jumping around"
Q3,2026-12-22,f4d6345a,each line of command is a quality filter and you may only ask for my approval on situation room summoning
Q4,2026-12-22,f4d6345a,you're blocking line of command authority on the human. you control the rails.
Q5,2026-12-21,519aa36c,make it chief of staff first line of command
Q6,2026-12-22,5c838b1e,the babysitter is not upstreaming productivity receipts
Q7,2026-12-22,5c838b1e,is not orchestrating goldfishes
Q8,2026-12-18,b5d9410b,the campus is supposed to launch goldfishes
Q9,2026-12-21,519aa36c,"you're not babysitting it, you're cooking ystack, got it?"
Q10,2026-12-22,7aa9ec54,you're the adk elephant now. own the fails.
Q11,2026-12-22,f4d6345a,"you are not supposed to tell them, that's what the adk is for"
Q12,2026-12-22,5c838b1e,elephants and babysitters must have autority (EXECs)
Q13,2026-12-21,e39fc213,you are supposed to hand me presidential buttons and deliverables or projections
Q14,2026-12-22,6ba0,KEEP RECITING UNTIL THE GOLLIATH IS FOUND AND IS NO LONGER A GIANT SHADOW
Q15,2026-12-22,5c838b1e,too many 10% have drained with no shift golliath finding
Q16,2026-12-21,519aa36c,it's supposed to inform me as president each 10% at least
Q17,2026-12-21,519aa36c,95 NO ES UN PARO ESTRICTO! ES DOCUMENTACIÓN PRECISA PARA EL SIGUIENTE SHIFT
Q18,2026-12-22,5c838b1e,there's no tolerance for no win shift uncertainty
Q19,2026-12-22,7aa9ec54,is not briefing in golden solver convention
Q20,2026-12-22,5c838b1e,"you must not change the project table if agents are not working, Goliath's are not being reframed or deliveries have not updated"
Q21,2026-12-21,f6b705fb,golden solver must start replies with the receipts (screenshots)
Q22,2026-12-19,34256e6f,all context must stay in agentic english
Q23,2026-12-22,6ba0,the premise of cooking is that the ystack develops and autoheals while coaching a campus
Q24,2026-12-22,a53ae85d,"ha estado haciendo pruebas con trabajos pues irrelevantes. O sea, inventados, y tenemos los campus"
Q26,2026-12-22,f4d6345a,"substantial progress can be done, even if the machine is not available"
Q27,2026-12-22,f4d6345a,you're not babysitting the architect already finished
Q28,2026-12-22,a53ae85d,"no se supone que tenga que costar más, se supone que tiene que hacer las optimizaciones"
Q29,2026-12-22,a53ae85d,"entregar al menos un Goliath. Bueno, en teoría tendrían que ser varios wins, y un Goliath no precisamente es un epic win"
Q30,2026-12-22,a53ae85d,el auto healing se tiene que hacer cada 10%
Q31,2026-12-18,b5d9410b,una cosa es el flow y otra cosa son los guardrails
Q25,2026-12-22,a53ae85d,"ya tener una sola spec y ya no atorarnos en esto"
Q32,2026-12-22,a53ae85d,please stop entertaining me so lab and campus results are actually improving productivity and lowering tank usage
Q33,2026-12-22,70839e94,we must also add a cooking score
```
