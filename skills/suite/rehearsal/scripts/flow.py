#!/usr/bin/env python3
"""flow: the shared, stack-agnostic CLI of the Flow skill. Python 3.9+ standard library only.

Run from the project root (the folder holding .flow/config.toml) unless a command says otherwise.

  flow.py doctor [--stack NAME]                  what this machine and stack can do
  flow.py run JOURNEY [--rerun] [--appearance light|dark] [--no-build]
                                                 build the app, render the journey headless, gate it,
                                                 sheet + GIF, receipts (receipts.txt), verdict
  flow.py check JOURNEY                          spec <-> help <-> marks equivalence for the last run
  flow.py report JOURNEY                         write report.md + report.json for the last run
  flow.py approve JOURNEY                        copy the last run's frames to the goldens (the user's call)
  flow.py rate JOURNEY N "note"                  record the user's 1-5 rating of the last run's GIF
  flow.py tokens [--check]                       generate Swift, CSS and Rust constants from .flow/tokens.json
  flow.py diff A.png B.png [--out MASK] [--max PCT]
  flow.py sheet OUT.png IMG...                   contact sheet (legend printed, no fonts needed)
  flow.py gif OUT.gif IMG... [--hold S]...       looping GIF; one --hold per frame or one for all
  flow.py gate TREE.json [--png FRAME] [--platform macos|ios|web|windows] [--parts a,b]

Exit codes: 0 pass, 1 gate or check failed, 2 usage or environment error.
"""
import hashlib
import json
import os
import re
import shlex
import shutil
import struct
import subprocess
import sys
import time
import zlib
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent


def die(msg, code=2):
    print("✗ " + msg, file=sys.stderr)
    sys.exit(code)


# ---------------------------------------------------------------- TOML (subset)
# Python 3.9 has no tomllib. Manifests use a subset: [table], [a.b], key = "str" | 'str' | number |
# true/false | ["arr", …] | { k = "v", … } (one line). Comments with #.

def _toml_value(s):
    s = s.strip()
    if s.startswith('"') and s.endswith('"'):
        return json.loads(s)
    if s.startswith("'") and s.endswith("'"):
        return s[1:-1]
    if s in ("true", "false"):
        return s == "true"
    if s.startswith("[") and s.endswith("]"):
        return [_toml_value(x) for x in _split_top(s[1:-1]) if x.strip()]
    if s.startswith("{") and s.endswith("}"):
        out = {}
        for part in _split_top(s[1:-1]):
            if part.strip():
                k, v = part.split("=", 1)
                out[k.strip().strip('"')] = _toml_value(v)
        return out
    try:
        return float(s) if "." in s else int(s)
    except ValueError:
        die(f"manifest value not understood: {s}")


def _split_top(s):
    parts, depth, cur, quote = [], 0, "", None
    for ch in s:
        if quote:
            cur += ch
            if ch == quote:
                quote = None
            continue
        if ch in "\"'":
            quote = ch
        elif ch in "[{":
            depth += 1
        elif ch in "]}":
            depth -= 1
        elif ch == "," and depth == 0:
            parts.append(cur)
            cur = ""
            continue
        cur += ch
    parts.append(cur)
    return parts


def _strip_comment(line):
    quote, out = None, ""
    for ch in line:
        if quote:
            if ch == quote:
                quote = None
        elif ch in "\"'":
            quote = ch
        elif ch == "#":
            break
        out += ch
    return out.strip()


def load_toml(path):
    try:
        import tomllib  # Python 3.11+
        with open(path, "rb") as f:
            return tomllib.load(f)
    except ImportError:
        pass
    root, table = {}, None
    table = root
    pending = ""
    for raw in Path(path).read_text().splitlines():
        line = _strip_comment(raw)
        if pending:
            line, pending = pending + " " + line, ""
        if not line:
            continue
        if line.count("[") > line.count("]") and "=" in line:
            pending = line
            continue
        if line.startswith("[") and line.endswith("]") and "=" not in line:
            table = root
            for key in line[1:-1].strip().split("."):
                table = table.setdefault(key.strip().strip('"'), {})
            continue
        k, v = line.split("=", 1)
        table[k.strip().strip('"')] = _toml_value(v)
    return root


# ---------------------------------------------------------------- PNG (stdlib)

def png_read(path):
    """Returns (width, height, rgba bytearray). 8-bit, non-interlaced; color types 0, 2, 3, 4, 6."""
    data = Path(path).read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        die(f"not a PNG: {path}")
    pos, idat, plte, trns = 8, b"", None, None
    w = h = depth = ctype = interlace = None
    while pos < len(data):
        n, kind = struct.unpack(">I4s", data[pos:pos + 8])
        chunk = data[pos + 8:pos + 8 + n]
        pos += 12 + n
        if kind == b"IHDR":
            w, h, depth, ctype, _, _, interlace = struct.unpack(">IIBBBBB", chunk)
        elif kind == b"PLTE":
            plte = chunk
        elif kind == b"tRNS":
            trns = chunk
        elif kind == b"IDAT":
            idat += chunk
        elif kind == b"IEND":
            break
    if depth != 8 or interlace:
        die(f"{path}: only 8-bit non-interlaced PNGs are supported (got depth {depth}, interlace {interlace})")
    ch = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}.get(ctype)
    if ch is None:
        die(f"{path}: unsupported PNG color type {ctype}")
    raw = zlib.decompress(idat)
    stride = w * ch
    out = bytearray(stride * h)
    prev = bytearray(stride)
    i = 0
    for y in range(h):
        f = raw[i]
        line = bytearray(raw[i + 1:i + 1 + stride])
        i += 1 + stride
        if f == 1:
            for x in range(ch, stride):
                line[x] = (line[x] + line[x - ch]) & 255
        elif f == 2:
            for x in range(stride):
                line[x] = (line[x] + prev[x]) & 255
        elif f == 3:
            for x in range(stride):
                left = line[x - ch] if x >= ch else 0
                line[x] = (line[x] + ((left + prev[x]) >> 1)) & 255
        elif f == 4:
            for x in range(stride):
                a = line[x - ch] if x >= ch else 0
                b = prev[x]
                c = prev[x - ch] if x >= ch else 0
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pred = a if pa <= pb and pa <= pc else (b if pb <= pc else c)
                line[x] = (line[x] + pred) & 255
        out[y * stride:(y + 1) * stride] = line
        prev = line
    if ch == 4:
        return w, h, out
    rgba = bytearray(w * h * 4)
    for p in range(w * h):
        if ctype == 2:
            r, g, b = out[p * 3:p * 3 + 3]
            a = 255
        elif ctype == 0:
            r = g = b = out[p]
            a = 255
        elif ctype == 4:
            r = g = b = out[p * 2]
            a = out[p * 2 + 1]
        else:
            idx = out[p]
            r, g, b = plte[idx * 3:idx * 3 + 3]
            a = trns[idx] if trns and idx < len(trns) else 255
        rgba[p * 4:p * 4 + 4] = bytes((r, g, b, a))
    return w, h, rgba


def png_write(path, w, h, rgba):
    def chunk(kind, body):
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body) & 0xFFFFFFFF)
    stride = w * 4
    raw = b"".join(b"\x00" + bytes(rgba[y * stride:(y + 1) * stride]) for y in range(h))
    Path(path).write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
                           + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


# ---------------------------------------------------------------- image checks

def blank(path):
    """A frame that is one color (within 6 per channel) over 99.5% of its pixels rendered nothing."""
    w, h, px = png_read(path)
    r0, g0, b0 = px[0], px[1], px[2]
    same = sum(1 for i in range(0, len(px), 16)  # every 4th pixel is plenty for this question
               if abs(px[i] - r0) <= 6 and abs(px[i + 1] - g0) <= 6 and abs(px[i + 2] - b0) <= 6)
    return same / max(1, len(px) // 16) > 0.995


def diff(a, b, out=None, tolerance=8):
    """Percent of pixels differing by more than `tolerance` in any channel, and the mean absolute error."""
    wa, ha, pa = png_read(a)
    wb, hb, pb = png_read(b)
    if (wa, ha) != (wb, hb):
        return None, None, f"{b} is {wb}x{hb}, reference is {wa}x{ha}"
    changed, err = 0, 0
    mask = bytearray(pa) if out else None
    for i in range(0, len(pa), 4):
        d = max(abs(pa[i] - pb[i]), abs(pa[i + 1] - pb[i + 1]), abs(pa[i + 2] - pb[i + 2]), abs(pa[i + 3] - pb[i + 3]))
        err += abs(pa[i] - pb[i]) + abs(pa[i + 1] - pb[i + 1]) + abs(pa[i + 2] - pb[i + 2])
        if d > tolerance:
            changed += 1
            if mask is not None:
                mask[i:i + 4] = b"\xff\x00\x40\xff"
        elif mask is not None:
            for k in range(3):
                mask[i + k] = pa[i + k] // 4 + 191
    if mask is not None:
        png_write(out, wa, ha, mask)
    n = wa * ha
    return changed / n * 100, err / (n * 3), None


def scaled(w, h, px, target_w):
    """Nearest-neighbour downscale to target_w (never up)."""
    if w <= target_w:
        return w, h, px
    tw, th = target_w, max(1, round(h * target_w / w))
    out = bytearray(tw * th * 4)
    for y in range(th):
        sy = y * h // th
        for x in range(tw):
            sx = x * w // tw
            out[(y * tw + x) * 4:(y * tw + x) * 4 + 4] = px[(sy * w + sx) * 4:(sy * w + sx) * 4 + 4]
    return tw, th, out


def sheet(out, paths, cols=2, cell=900, gutter=16):
    imgs = [scaled(*png_read(p), cell) for p in paths]
    rows = (len(imgs) + cols - 1) // cols
    row_h = [max(im[1] for im in imgs[r * cols:(r + 1) * cols]) for r in range(rows)]
    W = min(cols, len(imgs)) * (cell + gutter) + gutter
    H = sum(row_h) + gutter * (rows + 1)
    canvas = bytearray(b"\x80\x80\x80\xff" * (W * H))
    y0 = gutter
    for r in range(rows):
        for c in range(cols):
            i = r * cols + c
            if i >= len(imgs):
                break
            w, h, px = imgs[i]
            x0 = gutter + c * (cell + gutter)
            for y in range(h):
                canvas[((y0 + y) * W + x0) * 4:((y0 + y) * W + x0 + w) * 4] = px[y * w * 4:(y + 1) * w * 4]
        y0 += row_h[r] + gutter
    png_write(out, W, H, canvas)
    for i, p in enumerate(paths):
        print(f"  {i + 1:>2}  row {i // cols + 1} col {i % cols + 1}  {p}")


# ---------------------------------------------------------------- GIF (stdlib)

def _palette(frames):
    """One global palette: the 256 most frequent 5-bit colors across all frames, and a lookup from every
    5-bit color to its nearest palette entry. UI frames are dominated by few flat colors, so this keeps
    them exact and only shades gradients."""
    counts = {}
    for w, h, px in frames:
        for i in range(0, len(px), 4):
            k = ((px[i] >> 3) << 10) | ((px[i + 1] >> 3) << 5) | (px[i + 2] >> 3)
            counts[k] = counts.get(k, 0) + 1
    top = sorted(counts, key=counts.get, reverse=True)[:256]
    pal = [((k >> 10) << 3 | 4, ((k >> 5) & 31) << 3 | 4, (k & 31) << 3 | 4) for k in top]
    lookup = {}
    for k in counts:
        r, g, b = (k >> 10) << 3, ((k >> 5) & 31) << 3, (k & 31) << 3
        lookup[k] = min(range(len(pal)), key=lambda j: (pal[j][0] - r) ** 2 + (pal[j][1] - g) ** 2 + (pal[j][2] - b) ** 2)
    while len(pal) < 256:
        pal.append((0, 0, 0))
    return pal, lookup


def _lzw(indices, min_code=8):
    clear, end = 1 << min_code, (1 << min_code) + 1
    out, bits, nbits = bytearray(), 0, 0
    size = min_code + 1

    def emit(code):
        nonlocal bits, nbits
        bits |= code << nbits
        nbits += size
        while nbits >= 8:
            out.append(bits & 255)
            bits >>= 8
            nbits -= 8

    table = {(i,): i for i in range(clear)}
    nxt = end + 1
    emit(clear)
    cur = ()
    for idx in indices:
        cand = cur + (idx,)
        if cand in table:
            cur = cand
            continue
        emit(table[cur])
        if nxt < 4096:
            table[cand] = nxt
            if nxt == (1 << size) and size < 12:
                size += 1
            nxt += 1
        else:
            emit(clear)
            table = {(i,): i for i in range(clear)}
            nxt, size = end + 1, min_code + 1
        cur = (idx,)
    if cur:
        emit(table[cur])
    emit(end)
    if nbits:
        out.append(bits & 255)
    return bytes(out)


def gif(out, paths, holds):
    frames = [png_read(p) for p in paths]
    W = max(f[0] for f in frames)
    H = max(f[1] for f in frames)
    pal, lookup = _palette(frames)
    buf = bytearray(b"GIF89a" + struct.pack("<HHBBB", W, H, 0xF7, 0, 0))
    for r, g, b in pal:
        buf += bytes((r, g, b))
    buf += b"\x21\xff\x0bNETSCAPE2.0\x03\x01\x00\x00\x00"  # loop forever
    for (w, h, px), hold in zip(frames, holds):
        idx = [lookup[((px[i] >> 3) << 10) | ((px[i + 1] >> 3) << 5) | (px[i + 2] >> 3)] for i in range(0, len(px), 4)]
        delay = max(2, round(hold * 100))
        buf += b"\x21\xf9\x04\x04" + struct.pack("<H", delay) + b"\x00\x00"
        buf += b"\x2c" + struct.pack("<HHHHB", (W - w) // 2, (H - h) // 2, w, h, 0)
        data = _lzw(idx)
        buf += b"\x08"
        for i in range(0, len(data), 255):
            block = data[i:i + 255]
            buf += bytes((len(block),)) + block
        buf += b"\x00"
    buf += b"\x3b"
    Path(out).write_bytes(buf)


# ---------------------------------------------------------------- tree gate

# Minimum control sizes by platform, in points (CSS px on the web). Each is a documented number:
# Apple HIG Accessibility (macOS 20 pt minimum, iOS 28 pt minimum), WCAG 2.2 SC 2.5.8 (24 CSS px),
# Windows design guidance (40 epx). See references/gate-lines.md.
MIN_TARGET = {"macos": 20, "ios": 28, "web": 24, "windows": 40}
INTERACTIVE = {"button", "checkbox", "radiobutton", "switch", "combobox", "menubutton", "textfield",
               "slider", "link", "disclosure", "incrementor", "colorwell", "tab"}
WINDOW_CHROME = {"close", "minimize", "zoom", "fullscreen"}


def _rect(n):
    b = n.get("bounds")
    if not b or b.get("width", 0) <= 0 or b.get("height", 0) <= 0:
        return None
    return b["x"], b["y"], b["x"] + b["width"], b["y"] + b["height"]


def _label(n):
    what = ("part:" + n["part"]) if n.get("part") else n.get("name") or n.get("description") or n.get("value") or "(no label)"
    return f'{n.get("role", "?")} "{what}"'


def _has_text(n):
    if n.get("name") or n.get("description"):
        return True
    return any(_has_text(c) for c in n.get("children", []))


def _luminance(r, g, b):
    def lin(c):
        c /= 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def _contrast(png, scale, rect):
    """WCAG contrast of the text box: background = its most common color, foreground = the pixel in the box
    farthest in luminance from it. Approximates what a person reads; anti-aliasing only lowers it."""
    w, h, px = png
    x0, y0, x1, y1 = (int(v * scale) for v in rect)
    counts, lums = {}, []
    for y in range(max(0, y0), min(h, y1)):
        for x in range(max(0, x0), min(w, x1)):
            i = (y * w + x) * 4
            c = (px[i], px[i + 1], px[i + 2])
            counts[c] = counts.get(c, 0) + 1
    if not counts:
        return None
    bg = max(counts, key=counts.get)
    lb = _luminance(*bg)
    fg = max(counts, key=lambda c: abs(_luminance(*c) - lb))
    lf = _luminance(*fg)
    hi, lo = max(lb, lf), min(lb, lf)
    return (hi + 0.05) / (lo + 0.05)


def gate_tree(tree_path, png_path=None, platform="macos", parts=(), inset=8.0):
    tree = json.loads(Path(tree_path).read_text())
    roots = tree["nodes"] if isinstance(tree, dict) else tree
    scale = tree.get("scale", 2) if isinstance(tree, dict) else 2
    png = png_read(png_path) if png_path else None
    min_target = MIN_TARGET.get(platform, 20)
    lines, seen_parts = [], set()

    def walk(n, frame, clipped):
        if n.get("part"):
            seen_parts.add(n["part"])
        r = _rect(n)
        role = n.get("role", "")
        if r and frame and not clipped and role not in ("window", "popover"):
            if r[0] < frame[0] - 1 or r[1] < frame[1] - 1 or r[2] > frame[2] + 1 or r[3] > frame[3] + 1:
                lines.append(f"cut by the window: {_label(n)}")
        if role in INTERACTIVE and r and n.get("subrole") not in WINDOW_CHROME:
            if not _has_text(n) and not n.get("part"):
                lines.append(f"unlabeled control: {_label(n)}")
            # Both sides under the minimum: a labeled checkbox 16 tall but 128 wide is clickable along its
            # label, which is how AppKit draws its own standard controls.
            if r[2] - r[0] < min_target and r[3] - r[1] < min_target:
                lines.append(f"tiny target: {_label(n)} is {int(r[2] - r[0])}x{int(r[3] - r[1])}, under {min_target} ({platform})")
        if role in ("statictext", "text", "label") and r and frame and not clipped:
            edge = min(r[0] - frame[0], frame[2] - r[2])
            if 0 <= edge < inset:
                lines.append(f"tight inset: {_label(n)} {int(edge)}pt from the window edge")
            if png:
                ratio = _contrast(png, scale, r)
                large = (r[3] - r[1]) >= 24  # about 18 pt type and up; WCAG 2.2 "large scale text"
                need = 3.0 if large else 4.5
                if ratio is not None and ratio < need:
                    lines.append(f"contrast: {_label(n)} is {ratio:.2f}:1, under {need}:1")
        kids = n.get("children", [])
        controls = [c for c in kids if c.get("role") in INTERACTIVE and _rect(c) and c.get("subrole") not in WINDOW_CHROME]
        for i, a in enumerate(controls):
            for b in controls[i + 1:]:
                ra, rb = _rect(a), _rect(b)
                ox, oy = min(ra[2], rb[2]) - max(ra[0], rb[0]), min(ra[3], rb[3]) - max(ra[1], rb[1])
                if ox > 2 and oy > 2:
                    lines.append(f"overlap: {_label(a)} and {_label(b)}")
        is_frame = role in ("window", "popover", "sheet", "dialog")
        for c in kids:
            walk(c, r if is_frame and r else frame, (clipped and not is_frame) or role in ("scrollarea", "menu"))

    for root in roots:
        walk(root, _rect(root), False)
    for p in parts:
        if p and p not in seen_parts:
            lines.append(f"part missing: {p}")
    return list(dict.fromkeys(lines))


# ---------------------------------------------------------------- project and stacks

def project():
    cfg = Path(".flow/config.toml")
    if not cfg.exists():
        die("no .flow/config.toml here; run from the project root, or follow runbooks/init.md")
    conf = load_toml(cfg)
    stack = conf.get("project", {}).get("stack")
    if not stack:
        die(".flow/config.toml needs [project] stack = \"swift\" | \"rust-accesskit\" | \"web\" | \"agent-desktop\"")
    return conf, stack, stack_manifest(stack)


def stack_manifest(stack):
    path = SKILL / "stacks" / stack / "manifest.toml"
    if not path.exists():
        die(f"no stack named {stack} (expected {path})")
    return load_toml(path)


def merged(manifest, conf, section):
    out = dict(manifest.get(section, {}))
    out.update(conf.get(section, {}))
    return out


def fill(template, values):
    return re.sub(r"\{(\w+)\}", lambda m: str(values.get(m.group(1), m.group(0))), template)


# ---------------------------------------------------------------- doctor

def _registered_mcp():
    names = set()
    for f in (Path.home() / ".claude.json", Path(".mcp.json")):
        try:
            data = json.loads(f.read_text())
        except (OSError, ValueError):
            continue
        stack = [data]
        while stack:
            d = stack.pop()
            if isinstance(d, dict):
                servers = d.get("mcpServers")
                if isinstance(servers, dict):
                    for k, v in servers.items():
                        names.add((k, json.dumps(v)))
                stack.extend(v for v in d.values() if isinstance(v, (dict, list)))
            elif isinstance(d, list):
                stack.extend(d)
    return names


def doctor(stack=None):
    if stack:
        conf, manifest = {}, stack_manifest(stack)
    else:
        conf, stack, manifest = project()
    print(f"flow doctor: stack {stack}")
    missing = 0
    for name, tool in manifest.get("tools", {}).items():
        need = tool.get("need", "optional")
        try:
            ok = subprocess.run(tool["probe"], shell=True, capture_output=True, timeout=15).returncode == 0
        except subprocess.TimeoutExpired:
            ok = False
        mark = "✓" if ok else ("✗" if need == "required" else "·")
        print(f"  {mark} {name:<16} {need:<9} for {', '.join(tool.get('for', []))}")
        if not ok:
            missing += need == "required"
            if tool.get("install"):
                print(f"      install: {tool['install']}")
    registered = _registered_mcp()
    for name, server in manifest.get("mcp", {}).items():
        hits = [cfg for (k, cfg) in registered if k == name]
        stale = [c for c in hits if server.get("stale_if") and server["stale_if"] in c]
        mark = "✓" if hits and not stale else "·"
        state = "registered" if hits else "not registered"
        if stale:
            state = f"registered but stale ({server['stale_if']})"
        print(f"  {mark} mcp {name:<12} {state}; tools: {', '.join(server.get('tools', []))}")
        if (not hits or stale) and server.get("register"):
            print(f"      register: {server['register']}")
    order = manifest.get("docs", {}).get("order", [])
    if order:
        print("  docs order: " + " → ".join(order))
    caps = manifest.get("capabilities", {})
    if caps:
        print("  capabilities: " + ", ".join(f"{k}={'yes' if v else 'no'}" for k, v in caps.items()))
    if missing:
        print(f"doctor: {missing} required tool(s) missing")
        return 1
    print("doctor: ready")
    return 0



# ---------------------------------------------------------------- cursor overlay (GIF only)

# A macOS-style arrow, in points, tip at (0, 0). Drawn black with a white outline, at the frame's scale.
_ARROW = [(0, 0), (0, 17), (4, 13), (7, 20), (10, 19), (7, 12), (12, 12)]


def _inside(x, y, poly):
    hit = False
    j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            hit = not hit
        j = i
    return hit


def with_cursor(src, rect, out, scale=2):
    """Copies frame `src` to `out` with a press ring around and an arrow at the center of `rect`
    (points, from the stage's top-left). Only GIF frames get this; gated frames stay clean."""
    w, h, px = png_read(src)
    px = bytearray(px)
    cx, cy = (rect[0] + rect[2] / 2) * scale, (rect[1] + rect[3] / 2) * scale
    ring = 11 * scale

    def put(x, y, rgb, a=1.0):
        if 0 <= x < w and 0 <= y < h:
            i = (y * w + x) * 4
            for k in range(3):
                px[i + k] = round(px[i + k] * (1 - a) + rgb[k] * a)

    for y in range(int(cy - ring - 3), int(cy + ring + 4)):
        for x in range(int(cx - ring - 3), int(cx + ring + 4)):
            d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
            if abs(d - ring) <= scale * 0.75:  # a thin ring, so the label under it stays readable
                put(x, y, (0, 0, 0), 0.45)
    outline = [(px_ * 1.0, py_ * 1.0) for px_, py_ in _ARROW]
    for y in range(int(cy) - 2 * scale, int(cy) + 22 * scale):
        for x in range(int(cx) - 2 * scale, int(cx) + 14 * scale):
            ux, uy = (x - cx) / scale, (y - cy) / scale
            if _inside(ux, uy, outline):
                put(x, y, (0, 0, 0))
            elif any(_inside(ux + dx, uy + dy, outline) for dx, dy in ((1.2, 0), (-1.2, 0), (0, 1.2), (0, -1.2))):
                put(x, y, (255, 255, 255))
    png_write(out, w, h, px)


# ---------------------------------------------------------------- briefs

def brief(surface):
    """`.flow/briefs/<surface>.md`: the screen's job, primary action, required states and sizes,
    and patterns to reject. Returns the `## States` and `## Sizes` bullet lists."""
    path = Path(".flow/briefs") / f"{surface}.md"
    if not path.exists():
        return None
    sections, current = {}, None
    for line in path.read_text().splitlines():
        if line.startswith("## "):
            current = line[3:].strip().lower()
            sections[current] = []
        elif current and line.strip().startswith("- "):
            sections[current].append(line.strip()[2:].split("#")[0].split(":")[0].strip())
    return {"states": sections.get("states", []), "sizes": sections.get("sizes", [])}


# ---------------------------------------------------------------- design tokens (W3C DTCG)

def _token_leaves(node, path=()):
    if isinstance(node, dict) and "$value" in node:
        yield path, node
        return
    if isinstance(node, dict):
        inherited = node.get("$type")
        for k, v in node.items():
            if k.startswith("$"):
                continue
            if isinstance(v, dict) and inherited and "$type" not in v and "$value" in v:
                v = dict(v, **{"$type": inherited})
            yield from _token_leaves(v, path + (k,))


def _hex(value):
    if isinstance(value, str):
        return value.lstrip("#")[:6].lower()
    if isinstance(value, dict):
        if value.get("hex"):
            return value["hex"].lstrip("#")[:6].lower()
        comps = value.get("components", [0, 0, 0])
        return "".join(f"{round(c * 255):02x}" for c in comps[:3])
    die(f"unsupported color token value {value!r}")


def _points(value):
    if isinstance(value, dict):
        return float(value["value"])
    if isinstance(value, str):
        return float(re.sub(r"[a-z%]+$", "", value))
    return float(value)


def _camel(path):
    words = [w for p in path for w in re.split(r"[-_.\s]+", p) if w]
    return words[0].lower() + "".join(w[:1].upper() + w[1:] for w in words[1:])


def generate_tokens(src):
    tree = json.loads(Path(src).read_text())
    colors, dims = [], []
    for path, leaf in _token_leaves(tree):
        kind = leaf.get("$type")
        if kind == "color":
            colors.append((path, _hex(leaf["$value"])))
        elif kind in ("dimension", "number"):
            dims.append((path, _points(leaf["$value"])))
    head = f"generated by flow.py tokens from {src}; edit the JSON, not this file"
    swift = [f"// {head}", "import SwiftUI", "", "enum FlowTokens {"]
    swift += [f"    static let {_camel(p)} = Color(red: {int(h[0:2], 16) / 255:.4f}, green: {int(h[2:4], 16) / 255:.4f}, "
              f"blue: {int(h[4:6], 16) / 255:.4f})" for p, h in colors]
    swift += [f"    static let {_camel(p)}: CGFloat = {v:g}" for p, v in dims]
    swift += ["}", ""]
    css = [f"/* {head} */", ":root {"]
    css += [f"  --{'-'.join(p)}: #{h};" for p, h in colors] + [f"  --{'-'.join(p)}: {v:g}px;" for p, v in dims]
    css += ["}", ""]
    rust = [f"// {head}", "#![allow(dead_code)]", ""]
    const = lambda p: "_".join(w for part in p for w in re.split(r"[-_.\s]+", part) if w).upper()
    rust += [f"pub const {const(p)}: [u8; 3] = [{int(h[0:2], 16)}, {int(h[2:4], 16)}, {int(h[4:6], 16)}];" for p, h in colors]
    rust += [f"pub const {const(p)}: f32 = {float(v)!r};" for p, v in dims]
    rust.append("")
    return {"swift": "\n".join(swift), "css": "\n".join(css), "rust": "\n".join(rust)}


def cmd_tokens(check=False):
    conf = load_toml(".flow/config.toml") if Path(".flow/config.toml").exists() else {}
    t = conf.get("tokens", {})
    src = t.get("source", ".flow/tokens.json")
    if not Path(src).exists():
        die(f"no tokens at {src}; set [tokens] source in .flow/config.toml")
    gen = generate_tokens(src)
    lines = []
    for kind in ("swift", "css", "rust"):
        dest = t.get(kind)
        if not dest:
            continue
        if check:
            if not Path(dest).exists() or Path(dest).read_text() != gen[kind]:
                lines.append(f"tokens drift: {dest} does not match {src}; run `flow.py tokens`")
        else:
            Path(dest).parent.mkdir(parents=True, exist_ok=True)
            Path(dest).write_text(gen[kind])
            print(f"tokens: {dest}")
    for l in lines:
        print("  " + l)
    return lines


# ---------------------------------------------------------------- journeys

def parse_journey(path):
    beats, story, stage, marks = [], None, None, []
    for n, raw in enumerate(Path(path).read_text().splitlines(), 1):
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        verb, _, rest = line.partition(" ")
        if verb == "story":
            story = rest.strip()
        elif verb == "stage":
            stage = rest.split()
        elif verb == "mark":
            marks.append(rest.strip())
        beats.append((n, verb, rest.strip()))
    return {"beats": beats, "story": story, "stage": stage, "marks": marks}


def run_dir(journey):
    return Path(os.environ.get("FLOW_RUNS", "build/flow")) / journey


def render(conf, stack, manifest, journey, out, appearance):
    jpath = Path(".flow/journeys") / f"{journey}.journey"
    if not jpath.exists():
        die(f"no journey {jpath}")
    spec = merged(manifest, conf, "journey")
    if "command" not in spec:
        die(f"stack {stack} has no [journey] command; set one in .flow/config.toml")
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    env = dict(os.environ)
    env.update({"FLOW_JOURNEY": str(jpath.resolve()), "FLOW_OUT": str(out.resolve()), "FLOW_APPEARANCE": appearance})
    env.update({k: str(v) for k, v in merged(manifest, conf, "freeze").items() if k.isupper()})
    t0 = time.time()
    proc = subprocess.run(fill(spec["command"], {"journey": jpath, "out": out, "appearance": appearance}),
                          shell=True, env=env, capture_output=True, text=True, timeout=spec.get("timeout", 300))
    (out / "app.log").write_text(proc.stdout + proc.stderr)
    if proc.returncode != 0:
        print(f"✗ journey runner exited {proc.returncode} (log: {out / 'app.log'})")
        print("\n".join(proc.stderr.strip().splitlines()[-8:]))
        return None
    return time.time() - t0


def build(conf, manifest):
    """Runs the project's [build] command. Returns (command, exit code, seconds, last error lines)."""
    cmd = merged(manifest, conf, "build").get("command")
    if not cmd:
        die("no [build] command in .flow/config.toml: Flow builds the app before every run")
    t0 = time.time()
    proc = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    log = proc.stdout + proc.stderr
    Path("build/flow").mkdir(parents=True, exist_ok=True)
    Path("build/flow/build.log").write_text(log)
    errors = [l for l in log.splitlines() if "error:" in l][:8]
    return cmd, proc.returncode, time.time() - t0, errors


def receipts(out, journey, built, binary, frames, rerun_state, verdict, faults):
    """What was actually run and made, so a report can be checked rather than believed."""
    cmd, code, secs, _ = built
    lines = [f"receipts for {journey}",
             f"  build: `{cmd}` exit {code} in {secs:.1f}s (log build/flow/build.log)" if code is not None
             else "  build: skipped (--no-build)",
             f"  binary: {binary} modified {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(binary.stat().st_mtime))}"
             if binary.exists() else f"  binary: {binary} (not a file)",
             f"  frames: {len(frames)} in {out}"]
    lines += [f"    {f.name} sha256 {sha256(f)[:12]}" for f in frames]
    lines += [f"  sheet: {out / 'sheet.png'}", f"  gif: {out / (journey + '.gif')} sha256 {sha256(out / (journey + '.gif'))[:12]}",
              f"  rerun: {rerun_state}", f"  verdict: {verdict}"]
    lines += [f"    {f}" for f in faults]
    (out / "receipts.txt").write_text("\n".join(lines) + "\n")
    return lines


def cmd_run(journey, rerun=False, appearance="light", no_build=False):
    conf, stack, manifest = project()
    out = run_dir(journey)
    built = (None, None, 0.0, [])
    if not no_build:
        built = build(conf, manifest)
        if built[1] != 0:
            print(f"✗ build failed: `{built[0]}` exit {built[1]} (log build/flow/build.log)")
            for e in built[3]:
                print("  " + e)
            print("rehearsal failed: build")
            return 1
    binary = Path((shlex.split(merged(manifest, conf, "journey").get("command", "")) or ["."])[0])
    secs = render(conf, stack, manifest, journey, out, appearance)
    if secs is None:
        print("rehearsal failed: the journey did not render")
        return 1
    beats = json.loads((out / "beats.json").read_text()) if (out / "beats.json").exists() else []
    frames = [out / b["frame"] for b in beats if b.get("frame")]
    if not frames:
        print("rehearsal failed: the journey wrote no frames (beats.json missing or empty)")
        return 1
    platform = merged(manifest, conf, "stack").get("platform", "macos")
    inset = float(merged(manifest, conf, "gate").get("inset", 8))
    j = parse_journey(Path(".flow/journeys") / f"{journey}.journey")
    parts = sorted({r.split("part:", 1)[1].split()[0] for _, v, r in j["beats"] if "part:" in r})
    faults, manual = [], []
    accept = set()
    if Path(".flow/accept.txt").exists():
        accept = {l.split("#")[0].strip() for l in Path(".flow/accept.txt").read_text().splitlines() if l.split("#")[0].strip()}
    for b in beats:
        if not b.get("frame"):
            continue
        frame = out / b["frame"]
        name = Path(b["frame"]).stem
        if blank(frame):
            faults.append(f"blank shot: {b['frame']}")
        tree = out / (name + ".tree.json")
        if tree.exists():
            for line in gate_tree(tree, frame, platform, parts if b is beats[-1] else (), inset):
                if line not in accept:
                    faults.append(f"{line} [{name}]")
        golden = Path(".flow/golden") / journey / b["frame"]
        if golden.exists():
            pct, mae, err = diff(golden, frame, out / (name + ".diff.png"))
            budget = float(merged(manifest, conf, "gate").get("diff_max", 0.5))
            if err:
                faults.append(f"diff: {err}")
            elif pct > budget:
                faults.append(f"diff: {b['frame']} differs from golden by {pct:.2f}% (mean error {mae:.1f}), mask {name}.diff.png")
        else:
            manual.append(f"no golden for {b['frame']}: judge it, then the user runs `flow.py approve {journey}`")
    # References: `reference <png>` after a shot is the design that frame is held against.
    last_frame = None
    port_max = merged(manifest, conf, "gate").get("port_drift_max")
    for b in beats:
        if b.get("frame"):
            last_frame = b
        elif b.get("verb") == "reference" and last_frame:
            ref = Path(b.get("arg", ""))
            if ref.suffix == ".png" and ref.exists():
                pct, mae, err = diff(ref, out / last_frame["frame"], out / (Path(last_frame["frame"]).stem + ".port.png"))
                if err:
                    faults.append(f"port drift: {err}")
                elif port_max is not None and pct > float(port_max):
                    faults.append(f"port drift: {last_frame['frame']} differs from {ref} by {pct:.2f}%, over {port_max}%")
                else:
                    manual.append(f"port drift {pct:.2f}% (mean error {mae:.1f}) for {last_frame['frame']} against {ref}: judge it side by side")
            else:
                manual.append(f"reference {b.get('arg')} for {last_frame['frame']}: compare by eye")
    # Briefs: every state and size a surface's brief requires has a frame.
    for surface in sorted({b["surface"] for b in beats if b.get("surface")}):
        req = brief(surface)
        if req is None:
            manual.append(f"no brief for {surface} (.flow/briefs/{surface}.md): states and sizes unchecked")
            continue
        shot_states = {b.get("state") for b in beats if b.get("surface") == surface}
        shot_sizes = {b.get("size") for b in beats if b.get("surface") == surface}
        faults += [f"state unshot: {surface} {st}" for st in req["states"] if st not in shot_states]
        faults += [f"size unshot: {surface} {sz}" for sz in req["sizes"] if sz.split()[0] not in shot_sizes]
    if conf.get("tokens", {}).get("source"):
        faults += cmd_tokens(check=True)
    for b in beats:
        if b.get("refused"):
            manual.append(f"{b['refused']} (line {b.get('line')}) not checked headless")
        if b.get("missing"):
            faults.append(f"missing: {b['missing']} (expect, line {b.get('line')})")
    rerun_state = "not run (add --rerun)"
    if rerun:
        rerun_state = "byte-identical"
        again = out.parent / (journey + ".rerun")
        if render(conf, stack, manifest, journey, again, appearance) is None:
            faults.append("nondeterministic: the rerun failed to render")
        else:
            for f in frames:
                g = again / f.name
                if not g.exists() or sha256(f) != sha256(g):
                    faults.append(f"nondeterministic: {f.name} changed between two renders")
                    rerun_state = "frames changed"
            shutil.rmtree(again)
    # The GIF shows where each press lands: before the frame a press produced, the frame before it
    # again with the cursor and a press ring over the target. Gated frames and the sheet stay clean.
    gif_frames, gif_holds, prev, press = [], [], None, None
    for b in beats:
        if b.get("verb") == "press" and b.get("rect"):
            press = b
        elif b.get("frame"):
            if press and prev:
                cur = out / (Path(prev["frame"]).stem + ".cursor.png")
                with_cursor(out / prev["frame"], press["rect"], cur)
                gif_frames.append(str(cur))
                gif_holds.append(0.7)
            gif_frames.append(str(out / b["frame"]))
            gif_holds.append(float(b.get("hold", 1.0)))
            prev, press = b, None
    sheet(out / "sheet.png", [str(f) for f in frames])
    gif(out / f"{journey}.gif", gif_frames, gif_holds)
    (out / "gate.txt").write_text("\n".join(faults) + ("\n" if faults else ""))
    (out / "manual.txt").write_text("\n".join(manual) + ("\n" if manual else ""))
    print(f"frames: {len(frames)} in {secs:.1f}s · sheet {out / 'sheet.png'} · gif {out / (journey + '.gif')}")
    for f in faults:
        print("  " + f)
    for m in manual:
        print("  manual: " + m)
    verdict = f"rehearsal failed: {len(faults)} line(s)" if faults else "rehearsal passed"
    print()
    print("\n".join(receipts(out, journey, built, binary, frames, rerun_state, verdict, [])))
    print(verdict)
    return 1 if faults else 0


# ---------------------------------------------------------------- spec <-> help <-> marks

TAG = re.compile(r"\{#(S-\d{3}\.\d+)\}")


def criteria(story):
    found = {}
    for md in sorted(Path(".").rglob("*.md")):
        if any(part in (".git", "node_modules", "build", ".build") for part in md.parts):
            continue
        for n, line in enumerate(md.read_text(errors="ignore").splitlines(), 1):
            for cid in TAG.findall(line):
                if cid.startswith(story + "."):
                    found[cid] = {"text": TAG.sub("", line).strip(" -0123456789."), "where": f"{md}:{n}"}
    return found


def cmd_check(journey, quiet=False):
    conf, stack, manifest = project()
    out = run_dir(journey)
    j = parse_journey(Path(".flow/journeys") / f"{journey}.journey")
    if not j["story"]:
        die(f"{journey}.journey needs a `story S-NNN` line")
    crit = criteria(j["story"])
    beats = json.loads((out / "beats.json").read_text()) if (out / "beats.json").exists() else []
    marked = [b["mark"] for b in beats if b.get("mark") and b.get("frame")]
    help_path = out / "help.json"
    articles = json.loads(help_path.read_text()) if help_path.exists() else []
    article = next((a for a in articles if a.get("story") == j["story"]), None)
    steps = article.get("steps", []) if article else []
    lines = []
    for cid in crit:
        if cid not in marked:
            lines.append(f"unshot: {cid} has no marked frame ({crit[cid]['where']})")
        if not any(s.get("criterion") == cid for s in steps):
            lines.append(f"undocumented: {cid} has no help step")
    for s in steps:
        if s.get("criterion") not in crit:
            lines.append(f"orphan step: \"{s.get('text', '')[:60]}\" maps to {s.get('criterion') or 'no criterion'}")
    step_order = [s["criterion"] for s in steps if s.get("criterion") in marked]
    mark_order = [m for m in marked if m in step_order]
    if step_order != mark_order:
        lines.append(f"order: help steps {step_order} do not follow the journey's marks {mark_order}")
    gif_path = out / f"{journey}.gif"
    if article and gif_path.exists():
        shipped = Path(article.get("gif_path", ""))
        if not shipped.exists() or sha256(shipped) != sha256(gif_path):
            lines.append(f"stale gif: the article ships {shipped or 'no GIF'}, not this run's GIF")
    if not article:
        lines.append(f"undocumented: no help article exported for {j['story']} (help.json)")
    (out / "check.txt").write_text("\n".join(lines) + ("\n" if lines else ""))
    if not quiet:
        for l in lines:
            print("  " + l)
        print("check passed" if not lines else f"check failed: {len(lines)} line(s)")
    return (1 if lines else 0), crit, beats, steps, lines


def cmd_report(journey):
    code, crit, beats, steps, check_lines = cmd_check(journey, quiet=True)
    out = run_dir(journey)
    gate_lines = (out / "gate.txt").read_text().splitlines() if (out / "gate.txt").exists() else []
    manual = (out / "manual.txt").read_text().splitlines() if (out / "manual.txt").exists() else []
    gif_path = out / f"{journey}.gif"
    ratings = json.loads(Path(".flow/ratings.json").read_text()) if Path(".flow/ratings.json").exists() else {}
    rating = ratings.get(journey)
    gif_hash = sha256(gif_path) if gif_path.exists() else None
    if rating and rating.get("gif_sha256") != gif_hash:
        rating = None  # a rating belongs to the exact GIF it was given for
    rows = []
    for cid, c in crit.items():
        frames = [b["frame"] for b in beats if b.get("mark") == cid and b.get("frame")]
        step = next((s.get("text") for s in steps if s.get("criterion") == cid), None)
        gl = [g for g in gate_lines if any(f"[{Path(f).stem}]" in g for f in frames)]
        verdict = "unshot" if not frames else "undocumented" if not step else "gap" if gl else "met"
        rows.append({"id": cid, "spec_text": c["text"], "where": c["where"], "frames": frames,
                     "help_step": step, "gate_lines": gl, "verdict": verdict})
    report = {"journey": journey, "rows": rows, "check": check_lines, "gate": gate_lines, "unchecked": manual,
              "gif": str(gif_path), "gif_sha256": gif_hash, "rating": rating}
    (out / "report.json").write_text(json.dumps(report, indent=2))
    md = [f"# Spec vs shot: {journey}", "",
          "| Criterion | Spec | Frame | Help step | Gate | Verdict |", "| --- | --- | --- | --- | --- | --- |"]
    for r in rows:
        frame = ", ".join(f"![{f}]({f})" for f in r["frames"]) or "none"
        md.append(f"| {r['id']} | {r['spec_text']} | {frame} | {r['help_step'] or 'none'} | "
                  f"{'; '.join(r['gate_lines']) or 'clean'} | {r['verdict']} |")
    md += ["", f"![journey]({gif_path.name})", "",
           f"Rating: {rating['stars']}/5 ({rating.get('note', '')})" if rating else "Rating: not rated for this GIF",
           "", "Unchecked:"] + [f"- {m}" for m in manual or ["nothing"]]
    if check_lines:
        md += ["", "Equivalence:"] + [f"- {l}" for l in check_lines]
    (out / "report.md").write_text("\n".join(md) + "\n")
    print(f"report: {out / 'report.md'}")
    met = sum(r["verdict"] == "met" for r in rows)
    print(f"{met}/{len(rows)} criteria met")
    return 0 if rows and met == len(rows) and not check_lines else 1


def cmd_approve(journey):
    out = run_dir(journey)
    beats = json.loads((out / "beats.json").read_text())
    dest = Path(".flow/golden") / journey
    dest.mkdir(parents=True, exist_ok=True)
    for b in beats:
        if b.get("frame"):
            shutil.copy2(out / b["frame"], dest / b["frame"])
            print(f"golden: {dest / b['frame']}")
    return 0


def cmd_rate(journey, stars, note):
    if not 1 <= stars <= 5:
        die("a rating is 1 to 5")
    gif_path = run_dir(journey) / f"{journey}.gif"
    if not gif_path.exists():
        die(f"no GIF at {gif_path}; run the journey first")
    path = Path(".flow/ratings.json")
    data = json.loads(path.read_text()) if path.exists() else {}
    data[journey] = {"stars": stars, "note": note, "gif_sha256": sha256(gif_path),
                     "rated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n")
    print(f"rated {journey} {stars}/5 on {data[journey]['gif_sha256'][:12]}")
    return 0


# ---------------------------------------------------------------- main

def main(argv):
    if not argv or argv[0] in ("-h", "--help", "help"):
        print(__doc__)
        return 0
    cmd, args = argv[0], argv[1:]

    def opt(name, default=None):
        if name in args:
            i = args.index(name)
            val = args[i + 1]
            del args[i:i + 2]
            return val
        return default

    def flag(name):
        if name in args:
            args.remove(name)
            return True
        return False

    if cmd == "tokens":
        return 1 if cmd_tokens(flag("--check")) else 0
    if cmd == "doctor":
        return doctor(opt("--stack"))
    if cmd == "run":
        rerun = flag("--rerun")
        no_build = flag("--no-build")
        appearance = opt("--appearance", "light")
        return cmd_run(args[0], rerun, appearance, no_build) if args else die("usage: flow.py run JOURNEY")
    if cmd == "check":
        return cmd_check(args[0])[0] if args else die("usage: flow.py check JOURNEY")
    if cmd == "report":
        return cmd_report(args[0]) if args else die("usage: flow.py report JOURNEY")
    if cmd == "approve":
        return cmd_approve(args[0]) if args else die("usage: flow.py approve JOURNEY")
    if cmd == "rate":
        if len(args) < 2:
            die('usage: flow.py rate JOURNEY 1-5 "note"')
        return cmd_rate(args[0], int(args[1]), " ".join(args[2:]))
    if cmd == "diff":
        out, budget = opt("--out"), float(opt("--max", "0.5"))
        pct, mae, err = diff(args[0], args[1], out)
        if err:
            print("diff: " + err)
            return 1
        print(f"{'diff' if pct > budget else 'same'}: {pct:.2f}% of pixels differ, mean error {mae:.2f}")
        return 1 if pct > budget else 0
    if cmd == "sheet":
        sheet(args[0], args[1:])
        return 0
    if cmd == "gif":
        holds = []
        while "--hold" in args:
            holds.append(float(opt("--hold")))
        frames = args[1:]
        holds = holds * len(frames) if len(holds) == 1 else (holds or [1.0] * len(frames))
        gif(args[0], frames, holds)
        return 0
    if cmd == "gate":
        png, platform, parts = opt("--png"), opt("--platform", "macos"), opt("--parts", "")
        lines = gate_tree(args[0], png, platform, [p for p in parts.split(",") if p])
        for l in lines:
            print(l)
        return 1 if lines else 0
    die(f"unknown command {cmd}; see flow.py --help")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]) or 0)
