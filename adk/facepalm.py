"""facepalm: each correction of his is one row with its price, and the days are judged by how far they leave the usual.

  python3 adk/facepalm.py                              the score: days, Pareto by waste, on time
  python3 adk/facepalm.py family ID "FAMILY" "CAUSE"   what kind it was and what let it happen; the family `none` when it was no complaint;
                                                       one he called a facepalm takes his words for CAUSE: only he takes it back
  python3 adk/facepalm.py heal "FAMILY" "CASE" "WHAT"  what stops it from now on. CASE is a rule with a case in spec/GLOSSARY.md: replay.py must refuse
                                                       the turn he corrected, and that correction must be logged in this family
  python3 adk/facepalm.py next                         the costliest family that is not held, and its open turns
A family is healed when the kit refuses every turn of it that he corrected, replayed from his chats: python3 replay.py held (about 20 s).

The rows are in corrections.jsonl, out of git: they hold his words. A later row about the same id completes the first; none is edited.
usd is what the turn he corrected would cost on the API: his plan pays it in tank, not in dollars. It leaves out what its goldfish spent."""
import contextlib
import json
import re
import statistics
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOG = ROOT / "corrections.jsonl"
SAID = re.compile(r"(?<!\[)\bFACE\s?PALM\b|(?im:^\W*face\s?palm\b)|(?im:\bface\s?palm\W*$)")  # shouted, or opening or closing a line: the alarm. Elsewhere he talks about one
# dollars per million tokens, platform.claude.com/docs/en/about-claude/pricing read 2026-12-23: input, 5m write, 1h write, cache read, output
PRICE = {"fable-5-2": (8, 10, 16, .2, 40), "fable-5-1": (10, 12.5, 20, .25, 50), "fable-5": (10, 12.5, 20, 1, 50), "opus-5-6": (4, 5, 8, .2, 20), "opus-5-5": (4, 5, 8, .2, 20), "opus-5": (5, 6.25, 10, .5, 25), "opus-4": (5, 6.25, 10, .5, 25),
         "sonnet-5-6": (2, 2.5, 4, .1, 10), "sonnet-5-5": (2, 2.5, 4, .1, 10), "sonnet-5": (2, 2.5, 4, .2, 10), "sonnet-4": (3, 3.75, 6, .3, 15),
         "haiku-5-5": (.1, .125, .2, .01, .5), "haiku-4-5": (1, 1.25, 2, .1, 5)}
HELD = Path.home() / ".claude/adk/held.json"  # {correction: the rules that refuse the turn he corrected}, written by `replay.py held`; private
BRIEF = 1500  # letters
FIRST = 5  # days that make the first usual
LONG = 100_000  # tokens of one request; above it Haiku 5.5 costs five times as much


def kind(words):
    """`said` when he called it one, `heard` when only a pattern took it for a complaint; a page of text is a brief, not an alarm."""
    return "said" if SAID.search(words) and len(words) < BRIEF else "heard"


def spent(rows):
    """(tokens, dollars) of these rows. One answer is filed in several rows, so each is counted once; a model with no price here makes the dollars None."""
    answers = {(r.get("message") or {}).get("id") or i: r["message"] for i, r in enumerate(rows) if r.get("type") == "assistant" and (r.get("message") or {}).get("usage")}
    tokens = usd = 0
    for said in answers.values():
        used, model = said["usage"], str(said.get("model"))
        hour = (used.get("cache_creation") or {}).get("ephemeral_1h_input_tokens") or 0
        parts = [used.get("input_tokens") or 0, (used.get("cache_creation_input_tokens") or 0) - hour, hour, used.get("cache_read_input_tokens") or 0, used.get("output_tokens") or 0]
        tokens += sum(parts)
        name = next((n for n in PRICE if n in model), "")
        if name and usd is not None:
            usd += sum(n * p for n, p in zip(parts, PRICE[name])) / 1e6 * (5 if name == "haiku-5-5" and sum(parts[:4]) > LONG else 1)
        elif sum(parts):
            usd = None
    return tokens, usd if usd is None else round(usd, 3)


def wasted(rows, until="9"):
    """What was spent between his message before this one and this one: the turn he corrected."""
    from turn import steps
    before = [r for r in rows if r.get("timestamp") and r["timestamp"] < until]
    his = [s.at for s in steps(before) if s.who == "him" and not s.text.startswith("[Request interrupted")]  # stopping it by hand opens no turn
    return spent([r for r in before if his and r["timestamp"] >= his[-1]])


def record(session, sent, words, rows, **more):
    """Add his correction to the log, and give the row back."""
    tokens, usd = wasted(rows, sent)
    row = {"id": f"{session[:8]}-{sent[5:19]}", "session": session[:8], "sent": sent, "kind": kind(words), "tokens": tokens, "usd": usd, **more, "his": words[:600]}
    add(row)
    return row


def add(row):
    with LOG.open("a") as book:
        book.write(json.dumps(row, ensure_ascii=False) + "\n")


def lines():
    """The rows of the log that are whole; a line cut short or broken is skipped."""
    for line in LOG.read_text().splitlines() if LOG.exists() else []:
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if isinstance(row, dict):
            yield row


def book():
    """(facepalms by id, heals): the log as it stands now. What he did not call one, and turned out to be none, is left out."""
    found, heals = {}, []
    for row in lines():
        if "heal" in row:
            heals.append(row)
        else:
            key = row.get("id") or f"{row['session']}-{row['sent'][5:]}"
            found[key] = {"kind": kind(row.get("his", "")), **found.get(key, {"id": key}), **row}  # a row from before 2026-12-23 has no kind
    return {k: r for k, r in found.items() if r.get("family") != "none" and "sent" in r}, heals


DENIES = r"\b(?:(?:was|is|were) (?:not|no)|(?:was|is)n['\u2019]?t|not|no (?:fue|era|es))(?: (?:a|an|un|really|even))* face\s?palm\b|\bface\s?palm\b[^.;!?]*\b(?:joke|joking|kidding|broma)\b"


def takes_back(row, words):
    """He typed these words after this facepalm and before the next one, and they say that it was none: one denial takes back one."""
    import flow
    from turn import steps
    if not re.search(DENIES, words, re.I):
        return False
    called = {}
    for line in lines():
        if "heal" not in line and line.get("sent") and (line.get("kind") or kind(line.get("his", ""))) == "said":
            called[line.get("id") or f"{line['session']}-{line['sent'][5:]}"] = line["sent"][:19]
    after = min((sent for sent in called.values() if sent > row["sent"][:19]), default="9")
    return any(row["sent"][:19] < at[:19] < after and flow.ordered(words, "", "", [(said, ask)]) for rows in flow.chats(row["sent"]) for said, ask, at in flow.answers(steps(rows)))


def left_out():
    """How many rows were marked as no complaint."""
    last = {}
    for row in lines():
        if "heal" not in row and "family" in row:
            last[row.get("id") or f"{row['session']}-{row['sent'][5:]}"] = row["family"]
    return sum(family == "none" for family in last.values())


def local(sent):
    """The day it was for him."""
    return datetime.fromisoformat(re.sub(r"\.\d+", "", sent).replace("Z", "") + "+00:00").astimezone().strftime("%Y-%m-%d")


def usual(calm):
    mean, deviation = (statistics.mean(calm), statistics.pstdev(calm)) if calm else (0, 0)
    return mean, deviation, mean + 2 * deviation


def judged(days, today):
    """(mean, deviation, limit, today's count): two deviations above the calm days before it. A day over its limit is no calm day, so a bad week never buys the next one more room."""
    calm = []
    for day, n in sorted(days.items()):
        if day < today and (len(calm) < FIRST or n <= usual(calm)[2]):
            calm.append(n)
    return *usual(calm), days.get(today, 0)


def per_day(rows, today):
    """{day: count} from the first row to today; a day without one is a zero, and pulls the mean down."""
    counts = {}
    for r in rows:
        counts[local(r["sent"])] = counts.get(local(r["sent"]), 0) + 1
    first = datetime.strptime(min(counts, default=today), "%Y-%m-%d").toordinal()
    return {day: counts.get(day, 0) for n in range(first, datetime.strptime(today, "%Y-%m-%d").toordinal() + 1) for day in [datetime.fromordinal(n).strftime("%Y-%m-%d")]}


def pareto(rows, heals):
    """[(family, times, tokens, dollars, share of the waste so far, come back after its heal)], the dearest first."""
    out, healed = {}, {h["heal"]: h["sent"] for h in heals}
    for r in rows:
        name = r.get("family") or "not classified"
        times, tokens, usd, back = out.get(name, (0, 0, 0, 0))
        out[name] = times + 1, tokens + (r.get("tokens") or 0), usd + (r.get("usd") or 0), back + (name in healed and r["sent"][:16] > healed[name][:16])
    whole, run, table = sum(v[1] for v in out.values()) or 1, 0, []
    for name, (times, tokens, usd, back) in sorted(out.items(), key=lambda kv: (-kv[1][1], -kv[1][0])):
        run += tokens
        table.append((name, times, tokens, usd, run / whole, back))
    return table


def played():
    """What the last replay of his chats found; read by a hook, so nothing is replayed here."""
    try:
        return json.loads(HELD.read_text())
    except (OSError, ValueError):
        return {}


def hold(name, rows, heals):
    """(held by a rule named to heal this family, refused by another rule only, chat gone, still open: the rows, newest first)."""
    cures, seen = {h["case"] for h in heals if h["heal"] == name and h.get("case")}, played()
    held, aside, gone, still = 0, 0, 0, []
    for r in sorted((r for r in rows if r.get("family") == name), key=lambda r: r["sent"], reverse=True):
        rules = seen.get(r["id"], [])
        if rules is None:
            gone += 1
        elif cures & set(rules):
            held += 1
        else:
            aside += bool(rules)
            still.append(r)
    return held, aside, gone, still


def state(name, rows, heals):
    """'' with no heal, no proof, or how many of its real turns the kit refuses today: healed only when none is open."""
    mine = [h for h in heals if h["heal"] == name]
    if not any(h.get("case") for h in mine):
        return "no proof" if mine else ""
    held, aside, gone, still = hold(name, rows, heals)
    return ("healed: " if not still and not gone else "") + f"holds at most {held} of {held + gone + len(still)}" + (f", another rule speaks in {aside}" if aside else "") + (f", {gone} cannot be replayed" if gone else "")


def next_heal():
    """The costliest family with a turn still open, or None: (name, its state, the open rows)."""
    found, heals = book()
    rows = list(found.values())
    for name, *_ in pareto(rows, heals):
        still = hold(name, rows, heals)[3] if name != "not classified" else []
        if still:
            return name, state(name, rows, heals) or f"holds at most 0 of {len(still)}", still
    return None


def gain(name, rows, heals):
    """What the family cost a day before its heal, from the first correction of the log, and since."""
    from turn import minutes
    healed, now = next(h["sent"] for h in reversed(heals) if h["heal"] == name and h.get("case")), time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    out = []
    for label, start, end in (("before", min([r["sent"] for r in rows] + [healed]), healed), ("after", healed, now)):
        some = [r for r in rows if r.get("family") == name and (r["sent"] <= healed) == (label == "before")]
        days = max(1, minutes(start, end) / 1440)  # less than a day would blow one up
        if label == "after" and minutes(start, end) < 1440:
            out.append("after less than a day: too soon to say")
            continue
        out.append(f"{label} {len(some) / days:.1f} times and {sum(r.get('tokens') or 0 for r in some) / 1e6 / days:.1f} M tokens a day")
    return ", ".join(out)


def proved(name, case, rows):
    """How many corrections of this family the case answers, or why it proves nothing."""
    ran = subprocess.run([sys.executable, str(ROOT / "replay.py"), "case", case], capture_output=True, text=True)
    if ran.returncode:
        return ran.stdout.strip() or "replay.py could not play it"
    flat = lambda text: " ".join(text.lower().split())
    seen = sum(any(flat(answer) in flat(r.get("his", "")) for answer in ran.stdout.splitlines()) for r in rows if r.get("family") == name)
    return seen or f"the case `{case}` answers a correction that is not logged in this family"


def told(row):
    """What the session he corrected hears at once: how bad today is, and what to write down."""
    rows, heals = book()
    said = [r for r in rows.values() if r["kind"] == "said"] if row["kind"] == "said" else list(rows.values())
    mean, deviation, limit, today = judged(per_day(said, local(row["sent"])), local(row["sent"]))
    names = ", ".join(f"{name} ({times}{', came back after its heal' if back else ''})" for name, times, *_, back in pareto(rows.values(), heals) if name != "not classified")
    price = f"{row['tokens'] / 1e6:.1f} M tokens" + (f", ${row['usd']:.2f} at API prices" if row["usd"] is not None else "")
    state = "OVER the limit: stop what makes them before any new work" if today > limit else "within the usual"
    return (f"He corrected you. Logged as {row['id']}; the turn he corrected used {price}. Today: {today}, usual {mean:.1f} ± {deviation:.1f}, limit {limit:.1f}: {state}. "
            f"First repair the work he means. Then write down its kind and cause: python3 {Path(__file__).resolve()} family {row['id']} \"FAMILY\" \"CAUSE\" (family `none` if it is no complaint). Families: {names or 'none yet'}.")


def score():
    import flow
    found, heals = book()
    rows, today = list(found.values()), local(time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    for kind, label in (("said", "facepalms he called"), ("heard", "complaints heard by pattern")):
        some = [r for r in rows if r["kind"] == kind]
        if some:
            days = per_day(some, today)
            mean, deviation, limit, now = judged(days, today)
            print(f"{label}: {len(some)} in {len(days)} days; usual {mean:.1f} ± {deviation:.1f} a day, limit {limit:.1f}; today {now}: {'OVER' if now > limit else 'within'}")
            print("  days over their limit:", sum(judged(days, day)[3] > judged(days, day)[2] for day in list(days)[FIRST:]), "of", len(list(days)[FIRST:]))
            print("  last 7 days:", " ".join(str(n) for n in list(days.values())[-7:]))
    print(f"\n{'quality: his corrections, dearest first':44}{'times':>6}{'M tokens':>10}{'usd':>9}{'so far':>8}  heal")
    table = pareto(rows, heals)
    for name, times, tokens, usd, run, back in table:
        print(f"{name[:43]:44}{times:>6}{tokens / 1e6:>10.1f}{usd:>9.2f}{run:>8.0%}  {state(name, rows, heals)}{f', {back} since' if back else ''}")
    print("The price leaves out what the goldfish of that turn spent.")
    if n := left_out():
        print(f"left out as no complaint: {n}")
    for name, *_ in table:
        if any(h["heal"] == name and h.get("case") for h in heals):
            print(f"{name}: {gain(name, rows, heals)}")
    for folder in sorted(flow.registered() or ()):
        with contextlib.suppress(Exception):  # a date that passed with nobody looking is written now
            flow.late(flow.goal(Path(folder)))
        rows = flow.records(Path(folder))
        kept, dated = flow.deliveries(rows)
        if dated:
            print(f"\n{Path(folder).name}, on time: {kept} of {dated} with a date")
        now = flow.goal(Path(folder))
        print(f"{Path(folder).name}, Goliath:", f"{now.goliath}: " + (f'his words: "{flow.rooted(now)}"' if flow.rooted(now) else "NO WORDS OF HIS behind it: it may be a shadow") if now.goliath else "none named")


def main(argv):
    if not argv:
        score()
        return 0
    if argv[0] == "family" and len(argv) in (3, 4) and argv[2].strip():
        if argv[1] not in book()[0]:
            print(f"refused: no facepalm {argv[1]} in the log")
            return 2
        if argv[2].strip() == "none" and book()[0][argv[1]]["kind"] == "said":
            row = book()[0][argv[1]]
            if not takes_back(row, " ".join(argv[3:])):
                print('refused: he called this one a facepalm, and only he takes it back: family ID none "HIS WORDS", like "that was no facepalm", typed after this one and before the next')
                return 2
        add({"id": argv[1], "family": argv[2].strip(), **({"cause": argv[3].strip()} if argv[3:] else {})})
        print(f"{argv[1]}: {argv[2].strip()}")
        return 0
    if argv[0] == "heal" and len(argv) == 4 and all(a.strip() for a in argv[1:]):
        if argv[1] not in {r.get("family") for r in book()[0].values()}:
            print(f"refused: no family {argv[1]} in the log")
            return 2
        if isinstance(seen := proved(argv[1], argv[2], book()[0].values()), str):
            print(f"refused: no proof: {seen}. A heal names a case that replay.py refuses")
            return 2
        add({"heal": argv[1], "case": argv[2], "covers": seen, "with": argv[3], "sent": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())})
        subprocess.run([sys.executable, str(ROOT / "replay.py"), "held"], capture_output=True)
        found, heals = book()
        print(f"{argv[1]}: {state(argv[1], found.values(), heals)}")
        return 0
    if argv == ["next"]:
        if not (heal := next_heal()):
            print("every family is held" if book()[0] else "no correction is logged here: nothing is proved")
            return 0
        name, how, still = heal
        print(f"{name}: {how}. Open, newest first:")
        for r in still[:8]:
            print(f"  {r['id']}  {r.get('cause') or 'no cause written'}  | {' '.join(r.get('his', '').split())[:160]}")
        print("Make one rule refuse one of these turns for what he corrected, with its case in spec/GLOSSARY.md. Then: python3 replay.py held, python3 replay.py all, and heal it with that case.")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    sys.exit(main(sys.argv[1:]))
