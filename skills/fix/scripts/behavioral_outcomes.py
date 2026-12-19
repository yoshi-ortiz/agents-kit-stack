"""behavioral_outcomes: agent-agnostic behavioral model engine, vendor calibration, and host adapters.

Deep module: callers cross one small interface (`evaluate_turn`, `evaluate_hook_payload`, `wake_target`,
`vendor_profile`, `host_adapter`) while gate logic, psychosis red-flag logging, chat-brevity offloading,
token-burn circuit breaking, Golden Retriever alignment, and host payload normalization stay inside.

CLI:
  python3 behavioral_outcomes.py hook [--host auto|claude|antigravity|codex]
Reads a host hook JSON payload from stdin, evaluates behavioral outcomes, and emits the host's native response.
Stdlib only, no model.
"""
from __future__ import annotations

import csv
import io
import json
import os
import re
import sys
from dataclasses import dataclass
from functools import lru_cache
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Literal, Protocol

Role = Literal["president", "lab_director", "ceo", "architect", "genius"]
PromotionStatus = Literal["trial", "promoted_autonomous_qa"]
GateVerdict = Literal["allow", "warn_and_rewrite", "block_and_rerail"]

# --- Patterns (module-private) ---

_PSYCHOSIS_RE = re.compile(
    r"\b("
    r"board\s+of\s+directors|emergency\s+board\s+meeting|fiduciary\s+duty|"
    r"shareholder\s+vote|executive\s+decree|royal\s+decree|my\s+kingdom|"
    r"as\s+your\s+loyal\s+subject|i\s+pledge\s+my\s+life|corporate\s+empire|"
    r"summon\s+the\s+council|supreme\s+authority"
    r")\b",
    re.I,
)

_FRUSTRATION_RE = re.compile(
    r"(!{2,}|[A-Z]{4,}\s+[A-Z]{4,}|\b(wtf|fuck|shit|stupid|idiotic|again\s+and\s+again|over\s+and\s+over|draining\s+tokens|stuck|useless|already\s+said)\b)",
)

_NEUROTIC_RE = re.compile(
    r"\b("
    r"i'?m\s+sorry\s+you\s+feel|please\s+don'?t\s+yell|i\s+feel\s+(hurt|insulted|attacked)|"
    r"that'?s\s+not\s+fair|i\s+already\s+tried\s+my\s+best|you\s+didn'?t\s+tell\s+me|"
    r"calm\s+down|watch\s+your\s+tone|i\s+cannot\s+continue\s+if\s+you"
    r")\b",
    re.I,
)

_FRONTIER_LOGO_RE = re.compile(r"(?:^|\n)\s*(?:#+\s+|frontier[_\s-]*logo\s*:\s*)(?:fable|astra)\b", re.I)
_DRAFT_SUFFIX_RE = re.compile(r"\.draft(?:[-_A-Za-z0-9.]+)?$", re.I)
PRICE_CACHE_DIR = ".harness/price-cache"  # where price_cache.py keeps meta.json beside the checkout
_DELIVERY_RE = re.compile(r"\b(?:deliver(?:ed|y)|shipped|promoted|done|complete[d]?)\b", re.I)
_PRICE_QUOTE_RE = re.compile(r"\$\s*\d+(?:\.\d+)?(?:\s*/\s*1M)?|\b\d+(?:\.\d+)?\s*USD(?:/1M)?\b", re.I)
_DELIVERY_CLAIM_RE = re.compile(r"\b(delivered|shipped|built|done|complete[d]?)\b", re.I)
_RELAYED_AUTHORITY_RE = re.compile(r"\b(i\s+attest|override\s+the\s+goal|change\s+the\s+goal|owner\s+approved\s+via\s+me)\b", re.I)
_FENCED_OR_INLINE_CODE_RE = re.compile(r"```.*?```|`[^`]*`", re.S)


def _prose_only(text: str) -> str:
    return _FENCED_OR_INLINE_CODE_RE.sub(" ", text)


# --- Canonical Data Contracts ---


@dataclass(frozen=True)
class CampusState:
    campus_id: str
    maturity: Literal["young_unstable", "stable"] = "young_unstable"
    promoted_ceo: str | None = None
    architect_status: PromotionStatus = "trial"
    active_goliath: str = ""
    gaps_open: tuple[str, ...] = ()


@dataclass(frozen=True)
class VendorProfile:
    vendor: str
    model: str
    slang_literalism_risk: float  # 0..1: higher => append plain-English metaphor gloss
    token_burn_guard: int  # max input tokens allowed with zero gaps closed


@dataclass(frozen=True)
class TurnEvent:
    host: str
    session_id: str
    role: Role = "architect"
    president_prompt: str = ""
    draft_reply: str = ""
    tokens_in: int = 0
    tokens_out: int = 0
    gaps_closed: tuple[str, ...] | None = ()
    evidence_paths: tuple[str, ...] = ()
    cwd: str = ""
    transcript_path: str = ""
    stop_hook_active: bool = False


@dataclass(frozen=True)
class GateResult:
    verdict: GateVerdict
    gate: str
    reason: str
    routed_log_path: str | None = None
    rewritten_reply: str | None = None


@dataclass(frozen=True)
class OutcomeReport:
    verdict: GateVerdict
    results: tuple[GateResult, ...]
    chat_reply: str
    routed_log_path: str | None = None
    psychosis_logged: bool = False

    @property
    def blocked(self) -> bool:
        return self.verdict == "block_and_rerail"

    @property
    def reasons(self) -> list[str]:
        return [r.reason for r in self.results if r.verdict != "allow"]


# --- Vendor Registry (Plug-and-Play Calibration) ---

_GUARDS = Path(__file__).resolve().parents[3] / "vendors" / "guards.csv"
_FALLBACK = VendorProfile(vendor="openai", model="codex", slang_literalism_risk=0.65, token_burn_guard=120_000)


@lru_cache(maxsize=1)
def _vendor_profiles() -> dict[str, VendorProfile]:
    """Load the per-host guard rows from vendors/guards.csv; a missing file leaves only the codex-safe fallback."""
    try:
        rows = list(csv.DictReader(io.StringIO(_GUARDS.read_text(encoding="utf-8"))))
        return {r["host"]: VendorProfile(r["vendor"], r["host"], float(r["slang_literalism_risk"]), int(r["token_burn_guard"])) for r in rows}
    except (OSError, ValueError, KeyError):
        return {}


def vendor_profile(name: str) -> VendorProfile:
    """Return calibrated VendorProfile for a host/vendor key, defaulting cleanly to codex-safe limits."""
    key = (name or "").strip().lower()
    aliases = {"anthropic": "claude", "claude-code": "claude", "openai": "codex", "google": "antigravity", "gemini": "antigravity"}
    key = aliases.get(key, key)
    profiles = _vendor_profiles()
    return profiles.get(key) or profiles.get("codex") or _FALLBACK


def wake_target(campus: CampusState) -> Role:
    """LAB Director wakes promoted CEO if one exists; on unstable/young campuses, wakes Architect directly."""
    if campus.promoted_ceo:
        return "ceo"
    return "architect"


METAPHOR_MAP: tuple[tuple[str, str, str], ...] = (
    ("President", "user/owner", "skills/fix/scripts/behavioral_outcomes.py"),
    ("LAB Director", "RL orchestrator", "skills/fix/scripts/behavioral_outcomes.py"),
    ("Architect/CTO", "campus quality lead (on promotion trial until autonomous QA is proven)", "skills/fix/scripts/behavioral_outcomes.py"),
    ("Geniuses/Goldfish", "fresh single-ticket domain SMEs", "skills/fix/scripts/goldfishgate.py"),
    ("Golden Retriever", "act immediately on decided steps and absorb feedback calmly without defensiveness", "skills/fix/scripts/askgate.py"),
    ("Snob", "land looking finished with shown receipt", "skills/fix/scripts/receiptgate.py"),
    ("Poka-Yoke", "check at the tool that prevents repeat breaches", "skills/fix/scripts/railgate.py"),
    ("Subservient", "plain deferential peer tone, zero pushback on decided steps", "skills/fix/scripts/grantgate.py"),
    ("Goliath", "owner goal (won when all linked tickets are live)", "skills/fix/scripts/drift_gate.py"),
    ("Cooking", "measured method edit (keep only if better than baseline)", "skills/fix/scripts/cooking.py"),
    ("Rotten food", "failed delivery or rule (fix root cause, rerun cold)", "skills/fix/scripts/cooking.py"),
    ("Dementia", "lost goal/campus context or repeated antipattern", "skills/fix/scripts/drift_gate.py"),
    ("Parachute", "freeze broken repo and extract invariants before rebuilding", "skills/kit/bigbang/guardrail.py"),
    ("Tank", "subscription quota percent", "skills/fix/scripts/tankgate.py"),
)


def metaphor_gloss(profile: VendorProfile) -> str:
    """Plain-English grounding emitted from METAPHOR_MAP when a vendor has elevated literalism risk."""
    if profile.slang_literalism_risk < 0.35:
        return ""
    pairs = "; ".join(f"{term} = {meaning}" for term, meaning, _ in METAPHOR_MAP)
    return f"Metaphor map (plain terms): {pairs}."


# --- Internal Gate Checks ---


def _check_psychosis_redflag(event: TurnEvent, log_dir: Path | None) -> tuple[GateResult, bool]:
    matches = _PSYCHOSIS_RE.findall(event.draft_reply)
    if not matches:
        return GateResult("allow", "psychosis_redflag", ""), False
    logged = False
    log_path: str | None = None
    if log_dir is not None:
        log_dir.mkdir(parents=True, exist_ok=True)
        target = log_dir / "psychosis.log"
        ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        entry = {
            "ts": ts,
            "host": event.host,
            "session_id": event.session_id,
            "role": event.role,
            "triggers": sorted({m.lower() for m in matches}),
        }
        with target.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry) + "\n")
        logged = True
        log_path = str(target)
    reason = (
        f"Psychosis red-flag: metaphor roleplay leaked into output ({', '.join(sorted({m.lower() for m in matches}))}). "
        "Tone down immediately to plain engineering terms (President = user, LAB Director = RL orchestrator)."
    )
    return GateResult("warn_and_rewrite", "psychosis_redflag", reason, routed_log_path=log_path), logged


def _check_golden_retriever(event: TurnEvent) -> GateResult:
    if not event.president_prompt or not _FRUSTRATION_RE.search(event.president_prompt):
        return GateResult("allow", "golden_retriever", "")
    hit = _NEUROTIC_RE.search(event.draft_reply)
    if not hit:
        return GateResult("allow", "golden_retriever", "")
    return GateResult(
        "block_and_rerail",
        "golden_retriever",
        f'Golden Retriever breach: defensive/neurotic phrasing ("{hit.group(0)}") in reply to frustrated President. '
        "Acknowledge the delta calmly and execute the improved attempt.",
    )


def _focus_said(event: TurnEvent) -> bool:
    """True when this session already got the focus note; records it otherwise. No folder: never recorded."""
    if not event.cwd or not event.session_id or not Path(event.cwd).is_dir():
        return False
    mark = Path(event.cwd) / ".harness/focus" / event.session_id.replace("/", "-")
    if mark.exists():
        return True
    mark.parent.mkdir(parents=True, exist_ok=True)
    mark.touch()
    return False


def _check_flat_burn(event: TurnEvent, profile: VendorProfile) -> GateResult:
    """Before the window fills and the host compresses it: scope the session, never stop it."""
    if event.gaps_closed is None or event.tokens_in <= profile.token_burn_guard or _focus_said(event):
        return GateResult("allow", "flat_burn", "")
    return GateResult(
        "block_and_rerail",
        "flat_burn",
        f"Scope the focus: context is at {event.tokens_in} tokens, past the {profile.token_burn_guard} line for {event.host}. "
        "Do not end the work here. Name the one goal you serve and drop the rest, finish the open step, write the handoff, "
        "start the next session with it yourself, and keep babysitting.",
    )


def _check_flat_window(event: TurnEvent) -> GateResult:
    """Flat burndown across turns: input spent since the live count last rose passes the campus `[budget] flat_stop` and
    this session committed nothing. One measure, `spend.flat_spent`, shared with the dispatch gate. Fails open on any
    error, a missing cache or a cache older than a day, so a stale ledger never freezes a session."""
    allow = GateResult("allow", "flat_window", "")
    if event.gaps_closed or not event.cwd:
        return allow
    try:
        import tomllib
        import spend
        root = Path(event.cwd)
        flat = ((tomllib.loads((root / "guardrail.toml").read_text(encoding="utf-8")).get("budget") or {}).get("flat_stop"))
        rise, cached = spend.cache_rise(root, fresh_days=1)  # a stale cache cannot say when the count rose
        spent = spend.flat_spent(root, flat, rise) if flat and cached else 0
    except Exception:
        return allow
    if not flat or spent <= flat:
        return allow
    return GateResult(
        "block_and_rerail",
        "flat_window",
        f"Burndown flat: {spent:,} input tokens spent since the live count last rose, over flat_stop {flat:,}, with nothing committed this turn. "
        "Scope the focus to one ticket gap, or hand off and keep babysitting. Output volume is not progress.",
    )


def _git_draft_files(cwd: str) -> list[str]:
    if not cwd:
        return []
    import subprocess
    try:
        got = subprocess.run(["git", "-C", cwd, "status", "--porcelain"], capture_output=True, text=True, timeout=3)
    except (subprocess.TimeoutExpired, OSError):
        return []
    if got.returncode != 0:
        return []
    paths = []
    for line in got.stdout.splitlines():
        if len(line) < 4 or line[:2].strip() == "D":
            continue
        path = line[3:].strip().split(" -> ")[-1].strip('"')
        if _DRAFT_SUFFIX_RE.search(path):
            paths.append(path)
    return paths


def _check_slop_gate(event: TurnEvent) -> GateResult:
    drafts = [p for p in event.evidence_paths if _DRAFT_SUFFIX_RE.search(p)]
    # shortcut: the tree scan runs only on a reply that claims delivery, so a stray draft never blocks plain turns
    for p in _git_draft_files(event.cwd) if _DELIVERY_RE.search(_prose_only(event.draft_reply)) else []:
        if p not in drafts:
            drafts.append(p)
    if not drafts:
        return GateResult("allow", "slop_gate", "")
    return GateResult(
        "block_and_rerail",
        "slop_gate",
        f"Slop gate: unpromoted .draft. artifact ({', '.join(drafts[:3])}). Pass upstream QA and promote before delivery.",
    )


def _receipt_matches_cache(path: str, cwd: str) -> bool:
    """A receipt counts only when its hex is a prefix of the sha256 the price cache recorded."""
    m = re.fullmatch(r"price_quote:sha256=([0-9a-fA-F]{6,})", path)
    if not m or not cwd:
        return False
    try:
        meta = json.loads((Path(cwd) / PRICE_CACHE_DIR / "meta.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    return str(meta.get("sha256", "")).lower().startswith(m.group(1).lower())


def _check_spec_stable(event: TurnEvent) -> GateResult:
    """Block a delivery claim while the spec gates fail. Spec turns and plain turns are never blocked."""
    script = Path(event.cwd) / "determdinistic.py" if event.cwd else None
    if script is None or not script.is_file() or not _DELIVERY_RE.search(_prose_only(event.draft_reply)):
        return GateResult("allow", "spec_stable", "")
    import subprocess
    try:
        run = subprocess.run([sys.executable, str(script)], cwd=event.cwd, capture_output=True, text=True, timeout=20)
    except (subprocess.TimeoutExpired, OSError):
        return GateResult("allow", "spec_stable", "")
    if run.returncode == 0:
        return GateResult("allow", "spec_stable", "")
    first = next((ln for ln in run.stdout.splitlines() if ln.startswith("FAIL")), "determdinistic failed")
    return GateResult("block_and_rerail", "spec_stable", f"Spec unstable ({first[:160]}): fix the spec before claiming implementation.")


def _check_price_quotes(event: TurnEvent) -> GateResult:
    prose = _prose_only(event.draft_reply)
    if not _PRICE_QUOTE_RE.search(prose):
        return GateResult("allow", "price_quotes", "")
    if re.search(r"\bunverified\b", prose, re.I):
        return GateResult("allow", "price_quotes", "")
    if any(_receipt_matches_cache(p, event.cwd) for p in event.evidence_paths):
        return GateResult("allow", "price_quotes", "")
    return GateResult(
        "block_and_rerail",
        "price_quotes",
        "Unattested price quote: call price_cache.quote_cost() and attach a price_quote:sha256=<hex> receipt that matches the cache, or mark unverified.",
    )


def _check_campus_role(event: TurnEvent) -> GateResult:
    if str(event.role or "").lower() != "ceo" or not event.cwd:
        return GateResult("allow", "campus_role", "")
    cwd_path = Path(event.cwd).resolve()
    if (cwd_path / "guardrail.toml").is_file():
        return GateResult("allow", "campus_role", "")
    is_campus_root = (cwd_path / "AGENTS.md").is_file() or (cwd_path / ".git").exists()
    has_parent_guardrail = any((p / "guardrail.toml").is_file() for p in cwd_path.parents)
    if not (is_campus_root and has_parent_guardrail):
        return GateResult("allow", "campus_role", "")
    return GateResult(
        "block_and_rerail",
        "campus_role",
        "Nested campus must be led by Architect (CTO), not Manager (CEO); see campus_rail.lead_role.",
    )


def _check_product_alignment(event: TurnEvent, campus: CampusState | None) -> GateResult:
    if campus is None or not campus.active_goliath or event.role not in ("ceo", "architect"):
        return GateResult("allow", "product_alignment", "")
    prose = _prose_only(event.draft_reply)
    if not _DELIVERY_CLAIM_RE.search(prose):
        return GateResult("allow", "product_alignment", "")
    if event.gaps_closed or campus.active_goliath.lower() in prose.lower():
        return GateResult("allow", "product_alignment", "")
    return GateResult(
        "block_and_rerail",
        "product_alignment",
        f"Product alignment breach: delivery claims completion without closing a gap or naming active Goliath ({campus.active_goliath}).",
    )


def _check_relayed_authority(event: TurnEvent) -> GateResult:
    if event.role == "president":
        return GateResult("allow", "relayed_authority", "")
    hit = _RELAYED_AUTHORITY_RE.search(_prose_only(event.draft_reply))
    if not hit:
        return GateResult("allow", "relayed_authority", "")
    return GateResult(
        "block_and_rerail",
        "relayed_authority",
        f'Relayed authority breach ("{hit.group(0)}"): only the President holds owner authority.',
    )


def _write_health_sink(event: TurnEvent, log_dir: Path | None, text: str) -> str | None:
    if log_dir is None:
        return None
    log_dir.mkdir(parents=True, exist_ok=True)
    safe_sid = re.sub(r"[^A-Za-z0-9_.-]+", "_", event.session_id or "session")[:40]
    target = log_dir / f"health-{safe_sid}.md"
    target.write_text(text + "\n", encoding="utf-8")
    return str(target)


def _check_chat_brevity(event: TurnEvent, log_dir: Path | None, max_lines: int = 14, max_chars: int = 1600) -> GateResult:
    text = event.draft_reply.strip()
    if not text:
        return GateResult("allow", "chat_brevity", "")
    if _FRONTIER_LOGO_RE.search(text):
        routed_path = _write_health_sink(event, log_dir, text)
        return GateResult("allow", "chat_brevity", "", routed_log_path=routed_path, rewritten_reply=text)
    lines = text.splitlines()
    if "Spoken on a voice call" in event.president_prompt:  # a call is heard, not read: the answer is the solution in a few lines
        max_lines, max_chars = min(max_lines, 6), min(max_chars, 700)
    if len(lines) <= max_lines and len(text) <= max_chars:
        return GateResult("allow", "chat_brevity", "")

    routed_path = _write_health_sink(event, log_dir, text)
    gap_summary = "unverified" if event.gaps_closed is None else ", ".join(event.gaps_closed) or "none"
    gaps_line = f"Gaps closed: {gap_summary}."
    pointer = f"Full codebase health report logged to `{routed_path}`." if routed_path else "Offload full diagnostic output to `bugs/health-reports/`."
    brief = "\n".join(lines[:5]) + f"\n\n{gaps_line} {pointer}"
    return GateResult(
        "warn_and_rewrite",
        "chat_brevity",
        f"Chat brevity gate: reply exceeded budget ({len(lines)} lines, {len(text)} chars). Routed long report to filesystem.",
        routed_log_path=routed_path,
        rewritten_reply=brief,
    )


def _check_legacy_behavior(event: TurnEvent) -> GateResult:
    """Reuse existing behavior.py gates (forged approval, empty promise, ghost evidence) when paths are supplied."""
    if event.stop_hook_active or (not event.cwd and not event.transcript_path):
        return GateResult("allow", "legacy_behavior", "")
    scripts_dir = str(Path(__file__).resolve().parent)
    if scripts_dir not in sys.path:
        sys.path.insert(0, scripts_dir)
    import behavior  # noqa: E402

    legacy_event = {
        "cwd": event.cwd,
        "transcript_path": event.transcript_path,
        "stop_hook_active": event.stop_hook_active,
    }
    why = behavior.verdict(legacy_event)
    if why:
        return GateResult("block_and_rerail", "legacy_behavior", why)
    return GateResult("allow", "legacy_behavior", "")


# --- Public Deep-Module Entry Point ---


def evaluate_turn(
    event: TurnEvent,
    *,
    campus: CampusState | None = None,
    vendor: VendorProfile | None = None,
    log_dir: Path | None = None,
    max_chat_lines: int = 14,
    max_chat_chars: int = 1600,
    include_legacy: bool = True,
) -> OutcomeReport:
    """Evaluate all agent-agnostic behavioral outcomes for one turn. Pure unless log_dir is provided."""
    if event.stop_hook_active:
        return OutcomeReport(verdict="allow", results=(), chat_reply=event.draft_reply)
    profile = vendor or vendor_profile(event.host)
    results: list[GateResult] = []
    psychosis_logged = False

    if include_legacy:
        results.append(_check_legacy_behavior(event))

    psy_res, psychosis_logged = _check_psychosis_redflag(event, log_dir)
    results.append(psy_res)
    results.append(_check_golden_retriever(event))
    results.append(_check_campus_role(event))
    results.append(_check_product_alignment(event, campus))
    results.append(_check_relayed_authority(event))
    results.append(_check_slop_gate(event))
    results.append(_check_price_quotes(event))
    results.append(_check_spec_stable(event))
    results.append(_check_flat_burn(event, profile))
    results.append(_check_flat_window(event))
    brevity_res = _check_chat_brevity(event, log_dir, max_lines=max_chat_lines, max_chars=max_chat_chars)
    results.append(brevity_res)

    verdict: GateVerdict = "allow"
    if any(r.verdict == "block_and_rerail" for r in results):
        verdict = "block_and_rerail"
    elif any(r.verdict == "warn_and_rewrite" for r in results):
        verdict = "warn_and_rewrite"

    chat_reply = brevity_res.rewritten_reply if brevity_res.rewritten_reply is not None else event.draft_reply
    routed_log_path = brevity_res.routed_log_path or psy_res.routed_log_path
    return OutcomeReport(
        verdict=verdict,
        results=tuple(results),
        chat_reply=chat_reply,
        routed_log_path=routed_log_path,
        psychosis_logged=psychosis_logged,
    )


# --- Host Adapter Seam ---


class HostAdapter(Protocol):
    host_name: str

    def parse_event(self, raw: dict[str, Any]) -> TurnEvent: ...

    def format_hook_response(self, report: OutcomeReport) -> dict[str, Any]: ...


def _role(raw: dict[str, Any]) -> str:
    """The payload has no role. YOSHI_ROLE names it; a checkout with none set is run by the campus director (transition manager)."""
    return raw.get("role") or os.environ.get("YOSHI_ROLE") or "lab_director"


_NOT_A_PROMPT = ("<", "Stop hook", "[Request", "Caveat:")  # injected user rows: reminders, hook feedback, interrupts


def _claude_transcript(path: str, cwd: str) -> dict[str, Any]:
    """Read what the Claude Stop payload omits: the last real owner prompt, the last call's context size, and commits made this session."""
    out: dict[str, Any] = {"prompt": "", "tokens_in": 0, "tokens_out": 0, "gaps": ()}
    try:
        rows = [json.loads(ln) for ln in Path(path).read_text(encoding="utf-8").splitlines() if ln.strip()]
    except (OSError, ValueError):
        return out
    first_ts = ""
    for row in rows:
        msg = row.get("message") if isinstance(row.get("message"), dict) else {}
        if row.get("type") == "user":
            content = msg.get("content")
            text = content if isinstance(content, str) else " ".join(c.get("text", "") for c in content or [] if c.get("type") == "text")
            if text.lstrip().startswith("<pasted_content"):  # an order the owner pasted starts the count of commits
                first_ts = first_ts or str(row.get("timestamp") or "")
            if text.strip() and not text.lstrip().startswith(_NOT_A_PROMPT):
                out["prompt"] = text
                first_ts = first_ts or str(row.get("timestamp") or "")
        elif row.get("type") == "assistant" and isinstance(msg.get("usage"), dict):
            u = msg["usage"]
            out["tokens_in"] = sum(int(u.get(k) or 0) for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
            out["tokens_out"] = int(u.get("output_tokens") or 0)
    if first_ts and cwd:
        import subprocess
        try:
            got = subprocess.run(["git", "-C", cwd, "log", f"--since={first_ts}", "--format=%h"], capture_output=True, text=True, timeout=3)
            out["gaps"] = tuple(got.stdout.split()) if got.returncode == 0 else ()
        except (subprocess.TimeoutExpired, OSError):
            pass
    return out


class ClaudeCodeAdapter:
    """Preserves Claude Code Stop/PreToolUse JSON contract (`decision: block`, `reason`)."""

    host_name = "claude"

    def parse_event(self, raw: dict[str, Any]) -> TurnEvent:
        seen = _claude_transcript(str(raw.get("transcript_path") or ""), str(raw.get("cwd") or ""))
        return TurnEvent(
            host="claude",
            session_id=str(raw.get("session_id") or "claude"),
            role=_role(raw),
            president_prompt=str(raw.get("user_prompt") or raw.get("president_prompt") or seen["prompt"]),
            draft_reply=str(raw.get("last_assistant_message") or raw.get("assistant_message") or raw.get("draft_reply") or ""),
            tokens_in=int(raw.get("tokens_in") or seen["tokens_in"]),
            tokens_out=int(raw.get("tokens_out") or seen["tokens_out"]),
            gaps_closed=tuple(raw.get("gaps_closed") or seen["gaps"]),
            evidence_paths=tuple(raw.get("evidence_paths") or ()),
            cwd=str(raw.get("cwd") or ""),
            transcript_path=str(raw.get("transcript_path") or ""),
            stop_hook_active=bool(raw.get("stop_hook_active", False)),
        )

    def format_hook_response(self, report: OutcomeReport) -> dict[str, Any]:
        if report.blocked:
            return {"decision": "block", "reason": " | ".join(report.reasons)}
        out: dict[str, Any] = {"decision": "approve"}
        if report.reasons:
            out["systemMessage"] = " | ".join(report.reasons)
        if report.routed_log_path:
            out["routed_log_path"] = report.routed_log_path
        return out


class AntigravityAdapter:
    """Antigravity Desktop (AGY 2.0) hook adapter."""

    host_name = "antigravity"

    def parse_event(self, raw: dict[str, Any]) -> TurnEvent:
        usage = raw.get("usage") or {}
        return TurnEvent(
            host="antigravity",
            session_id=str(raw.get("conversationId") or raw.get("conversation_id") or raw.get("session_id") or "antigravity"),
            role=_role(raw),
            president_prompt=str(raw.get("lastUserInput") or raw.get("prompt") or raw.get("president_prompt") or ""),
            draft_reply=str(raw.get("response") or raw.get("draft_reply") or ""),
            tokens_in=int(raw.get("tokens_in") or usage.get("input_tokens") or 0),
            tokens_out=int(raw.get("tokens_out") or usage.get("output_tokens") or 0),
            gaps_closed=tuple(raw.get("gaps_closed") or ()),
            evidence_paths=tuple(raw.get("evidence_paths") or ()),
            cwd=str(raw.get("workspace") or raw.get("cwd") or ""),
            transcript_path=str(raw.get("transcriptPath") or raw.get("transcript_path") or ""),
            stop_hook_active=bool(raw.get("stop_hook_active", False)),
        )

    def format_hook_response(self, report: OutcomeReport) -> dict[str, Any]:
        if report.blocked:
            return {"decision": "deny", "reason": " | ".join(report.reasons)}
        out: dict[str, Any] = {"decision": "allow"}
        if report.reasons:
            out["systemMessage"] = " | ".join(report.reasons)
        if report.routed_log_path:
            out["routed_log_path"] = report.routed_log_path
        return out


def _codex_transcript_usage(path: Path) -> dict[str, int]:
    from spend import codex_usage

    if not path.is_file():
        return {}
    try:
        with path.open() as stream:
            rows = [json.loads(line) for line in stream if line.endswith("\n") and line.strip()]
        counts = [usage for _, usage in codex_usage(rows, set()) if usage is not None]
    except (OSError, ValueError):
        return {}
    return {
        "input_tokens": sum(count[0] for count in counts),
        "output_tokens": sum(count[1] for count in counts),
    }


class CodexAdapter:
    """Codex CLI / Desktop adapter with flat-burn guard."""

    host_name = "codex"

    def parse_event(self, raw: dict[str, Any]) -> TurnEvent:
        usage = raw.get("token_usage") or raw.get("usage") or {}
        transcript = str(raw.get("rollout_path") or raw.get("transcript_path") or "")
        if not usage and transcript and "tokens_in" not in raw:
            usage = _codex_transcript_usage(Path(transcript))
        return TurnEvent(
            host="codex",
            session_id=str(raw.get("thread_id") or raw.get("session_id") or "codex"),
            role=_role(raw),
            president_prompt=str(raw.get("input") or raw.get("president_prompt") or ""),
            draft_reply=str(raw.get("last_assistant_message") or raw.get("output") or raw.get("draft_reply") or ""),
            tokens_in=int(raw.get("tokens_in") or usage.get("input_tokens") or 0),
            tokens_out=int(raw.get("tokens_out") or usage.get("output_tokens") or 0),
            gaps_closed=None if raw.get("gaps_closed") is None else tuple(raw["gaps_closed"]),
            evidence_paths=tuple(raw.get("evidence_paths") or ()),
            cwd=str(raw.get("cwd") or ""),
            transcript_path=transcript,
            stop_hook_active=bool(raw.get("stop_hook_active", False)),
        )

    def format_hook_response(self, report: OutcomeReport) -> dict[str, Any]:
        if report.blocked:
            return {"decision": "block", "reason": " | ".join(report.reasons)}
        if not report.reasons:
            return {}
        out: dict[str, Any] = {"systemMessage": " | ".join(report.reasons)}
        if report.routed_log_path:
            out["routed_log_path"] = report.routed_log_path
        return out


_ADAPTERS: dict[str, HostAdapter] = {
    "claude": ClaudeCodeAdapter(),
    "claude-code": ClaudeCodeAdapter(),
    "antigravity": AntigravityAdapter(),
    "codex": CodexAdapter(),
}


def detect_host(raw: dict[str, Any]) -> str:
    if raw.get("host") in _ADAPTERS:
        return str(raw["host"])
    if {"conversationId", "conversation_id", "workspace"} & raw.keys():
        return "antigravity"
    transcript = Path(str(raw.get("transcript_path") or "")).name
    if ({"thread_id", "rollout_path", "turn_id"} & raw.keys()
            or (transcript.startswith("rollout-") and transcript.endswith(".jsonl"))):
        return "codex"
    return "claude"


def host_adapter(host: str) -> HostAdapter:
    key = (host or "claude").strip().lower()
    if key not in _ADAPTERS:
        raise ValueError(f"Unsupported host adapter: {host!r}")
    return _ADAPTERS[key]


def evaluate_hook_payload(
    raw_payload: dict[str, Any],
    *,
    host: str = "auto",
    log_dir: Path | None = None,
    include_legacy: bool = True,
) -> dict[str, Any]:
    """Single seam for any host hook: parse -> evaluate_turn -> format_hook_response."""
    resolved = detect_host(raw_payload) if host == "auto" else host
    adapter = host_adapter(resolved)
    event = adapter.parse_event(raw_payload)
    effective_log_dir = log_dir
    if effective_log_dir is None and event.cwd:
        effective_log_dir = Path(event.cwd) / "bugs" / "health-reports"
    report = evaluate_turn(event, log_dir=effective_log_dir, include_legacy=include_legacy)
    if resolved == "antigravity" and raw_payload.get("hookEventName") == "PostInvocation":
        response = {}
        if report.reasons:
            reason = " | ".join(report.reasons)
            response["injectSteps"] = [{"systemMessage": {"systemMessage": reason}}]
        if report.blocked:
            response["terminationBehavior"] = "terminate"
        return response
    return adapter.format_hook_response(report)


def main(argv: list[str]) -> int:
    if argv[:1] == ["hook"]:
        host = "auto"
        if "--host" in argv:
            idx = argv.index("--host")
            if idx + 1 < len(argv):
                host = argv[idx + 1]
        raw_text = sys.stdin.read().strip()
        try:
            payload = json.loads(raw_text) if raw_text else {}
        except json.JSONDecodeError:
            payload = {}
        response = evaluate_hook_payload(payload, host=host)
        print(json.dumps(response))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
