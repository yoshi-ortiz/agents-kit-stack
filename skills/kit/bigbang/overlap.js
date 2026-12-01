// overlap: the layout half of a `kind: ui` receipt. Run it in the page at each width the receipt shows (Chrome
// DevTools MCP `evaluate_script`, Playwright `page.evaluate`, or a pasted console line), then save what it returns
// as receipts/<id>/layout.txt. The splendor gate reads `overlaps: 0` there; a screenshot alone proves nothing about
// a badge in a stray box, a menu covering a time, or a detail line spilling onto the next row.
//
//   overlaps()                       rows are li, [role=row], [role=listitem] and tr
//   overlaps(".session-row, li")     a project's own row selector
function overlaps(rowSelector = "li, [role=row], [role=listitem], tr") {
  const ATOMIC = "button, a, img, svg, input, select, textarea, [role=button], [role=img]";
  const shown = (el) => {
    const s = getComputedStyle(el);
    const r = el.getBoundingClientRect();
    return r.width > 0 && r.height > 0 && s.visibility !== "hidden" && s.display !== "none" && Number(s.opacity) > 0;
  };
  // What is painted, not the layout box: a focus ring (outline + offset) or an outer shadow draws past the box and
  // crosses a neighbour while the boxes themselves never touch (MVP0a-22: the ring crossed the "…" and the detail).
  const painted = (el) => {
    const r = el.getBoundingClientRect();
    const s = getComputedStyle(el);
    let grow = s.outlineStyle !== "none" ? Math.max(0, parseFloat(s.outlineWidth) + parseFloat(s.outlineOffset)) : 0;
    for (const shadow of s.boxShadow === "none" ? [] : s.boxShadow.split(/,(?![^(]*\))/)) {
      if (/inset/.test(shadow)) continue;
      const [x = 0, y = 0, blur = 0, spread = 0] = (shadow.replace(/rgba?\([^)]*\)/, "").match(/-?[\d.]+px/g) || []).map(parseFloat);
      grow = Math.max(grow, spread + blur / 2 + Math.max(Math.abs(x), Math.abs(y)));
    }
    return { left: r.left - grow, right: r.right + grow, top: r.top - grow, bottom: r.bottom + grow };
  };
  const box = (el) => {
    if (el.matches(ATOMIC) || el.children.length) return painted(el);
    const range = document.createRange(); // text: the glyphs, not the block it sits in
    range.selectNodeContents(el);
    return range.getBoundingClientRect();
  };
  const inside = (a, b) => a.left >= b.left && a.right <= b.right && a.top >= b.top && a.bottom <= b.bottom;
  const glyphs = (el) => { // the outer control's text: what an action placed over it must not cover
    const range = document.createRange();
    range.selectNodeContents(el);
    return [...range.getClientRects()].filter((r) => r.width && r.height);
  };
  const clash = (a, b) => { // an action laid over a wider control by design only clashes with that control's text
    const [pa, pb] = [box(a), box(b)];
    if (inside(pb, pa)) return glyphs(a).some((g) => area(g, pb) > 1);
    if (inside(pa, pb)) return glyphs(b).some((g) => area(g, pa) > 1);
    return area(pa, pb) > 1;
  };
  const area = (a, b) => Math.max(0, Math.min(a.right, b.right) - Math.max(a.left, b.left))
    * Math.max(0, Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top));
  const name = (el) => (el.getAttribute("aria-label") || el.innerText || el.textContent || el.tagName).trim().replace(/\s+/g, " ").slice(0, 40);
  const rows = [...document.querySelectorAll(rowSelector)].filter(shown);
  const found = [];
  for (const row of rows) {
    const parts = [...row.querySelectorAll("*")].filter((el) => el.closest(rowSelector) === row && shown(el)
      && (el.matches(ATOMIC) || (!el.children.length && el.textContent.trim()))
      && !(el.parentElement && el.parentElement.closest(ATOMIC) && row.contains(el.parentElement.closest(ATOMIC))));
    for (let i = 0; i < parts.length; i++) {
      for (let j = i + 1; j < parts.length; j++) {
        if (parts[i].contains(parts[j]) || parts[j].contains(parts[i])) continue;
        if (clash(parts[i], parts[j])) found.push(`${name(row)}: "${name(parts[i])}" × "${name(parts[j])}"`);
      }
      for (const other of rows) { // an absolutely placed part spilling onto a neighbour row
        if (other === row || other.contains(row) || row.contains(other)) continue;
        if (area(box(parts[i]), other.getBoundingClientRect()) > 1 && !other.contains(parts[i])) {
          found.push(`${name(row)}: "${name(parts[i])}" × row "${name(other)}"`);
        }
      }
    }
  }
  for (let i = 0; i < rows.length; i++) { // a row spilling onto a row that is neither its parent nor its child
    for (let j = i + 1; j < rows.length; j++) {
      if (rows[i].contains(rows[j]) || rows[j].contains(rows[i])) continue;
      if (area(rows[i].getBoundingClientRect(), rows[j].getBoundingClientRect()) > 1) {
        found.push(`row "${name(rows[i])}" × row "${name(rows[j])}"`);
      }
    }
  }
  return [`overlaps: ${found.length} · rows ${rows.length} · width ${innerWidth}`, ...found.map((f) => `- ${f}`)].join("\n");
}
