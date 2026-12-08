// The map: one drawing at every zoom. The camera moves only when you move it. Every gesture is one command.
import { q, node, svgEl, slug, store, method, runbook, send, tell } from './store.js';

const G = 20, W = 230, KMIN = .25, KMAX = 1.6;
const cam = { x: 0, y: 0, k: .6 };
const picked = new Set();
let boxes = new Map(), fitted = false, dragged = false, arrow = null, grid = true, go, tool = 'select', shape = '', space = false, flight = 0;
const svg = () => q('#canvas'), world = () => q('#world');
export const clearPicked = () => { picked.clear(); arrow = null; shape = ''; };
export const setGrid = on => {
  if (on === undefined) { try { grid = localStorage.getItem('runbooks-grid') !== 'off'; } catch {} } else grid = on;
  q('#gridrect').style.display = grid ? '' : 'none';
  q('#grid').setAttribute('aria-pressed', grid);
  try { localStorage.setItem('runbooks-grid', grid ? 'on' : 'off'); } catch {}
};
const snap = v => grid ? Math.round(v / G) * G : Math.round(v);
const apply = () => {
  const t = `translate(${cam.x},${cam.y}) scale(${cam.k})`;
  world().setAttribute('transform', t);
  q('#dots').setAttribute('patternTransform', t);
  q('#zpct').textContent = Math.round(cam.k * 100) + '%';
};
const zoomAt = (px, py, k) => { k = Math.max(KMIN, Math.min(KMAX, k)); cam.x = px - (px - cam.x) * k / cam.k; cam.y = py - (py - cam.y) * k / cam.k; cam.k = k; apply(); };
// the part of the board no panel covers: x is where it starts, w how wide it is
const view = () => { const r = svg().getBoundingClientRect(), edge = q('#toc').getBoundingClientRect(), x = edge.width && edge.right > r.left ? edge.right - r.left + 12 : 0; return { x, w: r.width - x - (q('#rail').offsetWidth || -12) - 12 - (q('#side').hidden ? 0 : 372), h: r.height - 120 }; };
const shapes = () => store.model.layout.shapes;
const newId = p => p + Date.now().toString(36);
const setTool = t => { tool = t; svg().dataset.tool = t; document.querySelectorAll('[data-tool]').forEach(b => b.tagName === 'BUTTON' && b.setAttribute('aria-pressed', b.dataset.tool === t)); };
// double-click: fly to one card; the only camera move that is not a drag or a pinch
const focusOn = key => {
  const b = boxes.get(key), v = view();
  if (!b) return false;
  const k = Math.min(KMAX, v.w / (b.w + 80), v.h / (b.h + 80)), to = { k, x: v.x + v.w / 2 - (b.x + b.w / 2) * k, y: v.h / 2 - (b.y + b.h / 2) * k };
  if (Math.abs(to.k - cam.k) < .02 && Math.abs(to.x - cam.x) < 8 && Math.abs(to.y - cam.y) < 8) return false;
  const from = { ...cam }, ms = matchMedia('(prefers-reduced-motion: reduce)').matches ? 1 : 260, t0 = performance.now();
  const step = now => { const t = Math.min(1, (now - t0) / ms), e = 1 - (1 - t) ** 3; for (const p of ['x', 'y', 'k']) cam[p] = from[p] + (to[p] - from[p]) * e; apply(); if (t < 1) flight = requestAnimationFrame(step); };
  cancelAnimationFrame(flight);
  flight = requestAnimationFrame(step);
  return true;
};
const fit = () => {
  const loop = store.model.layout.flow.map(k => boxes.get(k)).filter(Boolean), list = loop.length ? loop : [...boxes.values()], v = view();
  if (!list.length || v.w <= 0) return false;
  const x0 = Math.min(...list.map(b => b.x)) - 220, x1 = Math.max(...list.map(b => b.x + b.w)) + 220, y0 = Math.min(...list.map(b => b.y)) - 90, y1 = Math.max(...list.map(b => b.y + b.h)) + 90;
  cam.k = Math.max(KMIN, Math.min(1, v.w / (x1 - x0), v.h / (y1 - y0)));
  cam.x = v.x + v.w / 2 - (x0 + x1) / 2 * cam.k; cam.y = v.h / 2 - (y0 + y1) / 2 * cam.k;
  apply();
  return true;
};
export const reveal = key => {
  const b = boxes.get(key), v = view();
  if (!b) return;
  const x = b.x * cam.k + cam.x, y = b.y * cam.k + cam.y;
  if (x < v.x || y < 0 || x + b.w * cam.k > v.x + v.w || y + b.h * cam.k > v.h) { cam.x = v.x + v.w / 2 - (b.x + b.w / 2) * cam.k; cam.y = v.h / 2 - (b.y + b.h / 2) * cam.k; apply(); }
};
const toWorld = e => { const r = svg().getBoundingClientRect(); return { x: (e.clientX - r.left - cam.x) / cam.k, y: (e.clientY - r.top - cam.y) / cam.k }; };
const infinity = (p, n, half) => {
  const lobe = Math.abs(p.x - n.x) < 40, side = p.x < half ? -1 : 1, dir = n.x > p.x ? 1 : -1, k = lobe ? 200 : 260;
  const P0 = [lobe ? (side < 0 ? p.x : p.x + p.w) : (dir > 0 ? p.x + p.w : p.x), p.y + p.h / 2], P3 = [lobe ? (side < 0 ? n.x : n.x + n.w) : (dir > 0 ? n.x : n.x + n.w), n.y + n.h / 2];
  const P1 = [P0[0] + (lobe ? side : dir) * k, P0[1]], P2 = [P3[0] + (lobe ? side : -dir) * k, P3[1]], t = lobe ? .5 : .3, u = 1 - t, back = lobe ? side : -dir;
  const at = i => u * u * u * P0[i] + 3 * u * u * t * P1[i] + 3 * u * t * t * P2[i] + t * t * t * P3[i];
  return { d: `M${P0} C${P1} ${P2} ${P3}`, mid: [at(0), at(1)], head: [P3[0], P3[1], P3[0] + back * 16, P3[1] - 8, P3[0] + back * 16, P3[1] + 8] };
};
const inside = (s, x, y) => x >= s.x && x <= s.x + s.w && y >= s.y && y <= s.y + s.h;
const cardsIn = s => [...boxes.values()].filter(b => inside(s, b.x + b.w / 2, b.y + b.h / 2));
const pill = key => world().querySelector(`.pill[data-m="${CSS.escape(key)}"]`);

const measure = () => {
  const { runbooks, layout } = store.model, placed = [], right = Math.max(0, ...Object.values(layout.pos).map(p => p[0])) + 300;
  let spare = 60;
  boxes = new Map();
  runbooks.map(r => {
    const p = layout.pos[r.key] || [right, spare], h = 48 + r.methods.length * 24;
    if (!layout.pos[r.key]) spare += h + 30;
    return { r, k: r.key, x: p[0], y: p[1], w: W, h, free: !layout.pos[r.key] };
  }).sort((a, b) => a.free - b.free || a.y - b.y).forEach(b => {
    let hit;
    while (b.free && (hit = placed.find(o => b.x < o.x + o.w + 20 && o.x < b.x + b.w + 20 && b.y < o.y + o.h + 24 && o.y < b.y + b.h + 24))) b.y = hit.y + hit.h + 24;
    placed.push(b);
    boxes.set(b.k, b);
  });
};
export function drawMap() {
  const { layout } = store.model;
  measure();
  const w = world();
  w.replaceChildren();
  for (const s of layout.shapes.filter(s => s.kind === 'section')) {
    const g = svgEl('g', { class: 'sec' + (s.id === shape ? ' on' : ''), 'data-s': s.id });
    g.append(svgEl('rect', { class: 'area', x: s.x, y: s.y, width: s.w, height: s.h, rx: 20 }), svgEl('text', { x: s.x + 16, y: s.y + 26 }, s.label.toUpperCase() || 'SECTION'));
    if (s.id === shape) g.append(svgEl('circle', { class: 'grip', cx: s.x + s.w, cy: s.y + s.h, r: 9, 'data-grip': s.id }));
    w.append(g);
  }
  const xs = layout.flow.map(k => boxes.get(k)).filter(Boolean).map(b => b.x), half = (Math.min(...xs) + Math.max(...xs)) / 2;
  layout.flow.forEach((k, i) => {
    const a = boxes.get(k), b = boxes.get(layout.flow[(i + 1) % layout.flow.length]);
    if (!a || !b) return;
    const ok = a.r.methods.some(m => m.links.some(t => t.startsWith(b.k + '--'))), f = infinity(a, b, half), [cx, cy] = f.mid, first = b.r.methods[0];
    w.append(svgEl('path', { class: 'edge' + (ok ? '' : ' missing'), d: f.d }), svgEl('polygon', { points: f.head.join(','), fill: 'var(--acc)' }));
    const g = svgEl('g', { class: 'gate', role: 'button', tabindex: 0, 'aria-label': 'Gate into ' + b.k });
    g.append(svgEl('title', {}, (ok ? 'Hand-off' : 'No hand-off written') + ' into ' + b.r.title), svgEl('path', { d: `M${cx},${cy - 18}l18,18l-18,18l-18,-18z` }), svgEl('text', { x: cx, y: cy + 6, 'text-anchor': 'middle' }, ok ? '→' : '?'));
    if (first) g.addEventListener('click', () => go('m:' + first.key));
    w.append(g);
  });
  for (const b of boxes.values()) {
    const g = svgEl('g', { class: 'mc' + (picked.has(b.k) ? ' picked' : ''), role: 'button', tabindex: 0, 'aria-label': 'Open ' + b.r.title, 'data-r': b.k });
    g.append(svgEl('rect', { class: 'box', x: b.x, y: b.y, width: b.w, height: b.h, rx: 12 }), svgEl('text', { class: 'name', x: b.x + 14, y: b.y + 26 }, b.r.title), svgEl('text', { class: 'plus', x: b.x + b.w - 18, y: b.y + 26, 'data-plus': b.k }, '+'));
    b.r.methods.forEach((m, i) => {
      const y = b.y + 38 + i * 24;
      g.append(svgEl('rect', { class: 'pill' + (m.key === store.selected ? ' on' : ''), x: b.x + 8, y, width: b.w - 16, height: 21, rx: 6, 'data-m': m.key }), svgEl('text', { class: 'sub', x: b.x + 16, y: y + 15 }, m.name.length > 26 ? m.name.slice(0, 25) + '…' : m.name));
    });
    g.addEventListener('keydown', e => { if (e.key === 'Enter') go('r:' + b.k); });
    w.append(g);
  }
  const from = store.selected && pill(store.selected);
  if (from) {
    const a = from.getBBox();
    for (const to of method(store.selected).links) {
      const t = pill(to);
      if (!t) continue;
      const b = t.getBBox(), on = arrow && arrow[0] === store.selected && arrow[1] === to, y = b.y + b.height / 2;
      const line = svgEl('path', { class: 'hand' + (on ? ' on' : ''), d: `M${a.x + a.width},${a.y + a.height / 2} C${a.x + a.width + 90},${a.y} ${b.x - 90},${y} ${b.x},${y}` });
      line.addEventListener('click', e => { e.stopPropagation(); arrow = [store.selected, to]; drawMap(); });
      w.append(line, svgEl('circle', { class: 'hand-head', cx: b.x, cy: y, r: on ? 9 : 5, ...(on ? { 'data-head': 1 } : {}) }));
    }
    w.append(svgEl('circle', { class: 'link-dot', cx: a.x + a.width, cy: a.y + a.height / 2, r: 8, 'data-link': store.selected }));
  }
  for (const s of layout.shapes) {
    if (s.kind === 'note') {
      const g = svgEl('g', { class: 'note' + (s.id === shape ? ' on' : ''), 'data-s': s.id });
      g.append(svgEl('rect', { x: s.x, y: s.y, width: s.w, height: s.h, rx: 6 }));
      (s.label.match(/.{1,20}(\s|$)|\S+?(\s|$)/g) || []).slice(0, 7).forEach((line, i) => g.append(svgEl('text', { x: s.x + 12, y: s.y + 24 + i * 18 }, line)));
      w.append(g);
    }
    if (s.kind === 'ink') w.append(svgEl('polyline', { class: 'ink' + (s.id === shape ? ' on' : ''), points: s.label, 'data-s': s.id }));
  }
  drawToc();
  apply();
  if (!fitted) fitted = fit();
}
export const drawToc = () => {
  if (!boxes.size) measure();
  const sections = shapes().filter(s => s.kind === 'section'), seen = new Set(), out = [];
  const list = (title, books) => { if (books.length) out.push(node('h3', '', title), ...books.map(r => node('span', 'item', r.title, () => go('r:' + r.key)))); };
  for (const s of sections) { const in_ = cardsIn(s).filter(b => !seen.has(b.k)); in_.forEach(b => seen.add(b.k)); list(s.label || 'section', in_.map(b => b.r)); }
  list('other', store.model.runbooks.filter(r => !seen.has(r.key)));
  q('#toc').replaceChildren(...out);
};

// one inline field for every rename and create
const ask = (x, y, value, done) => {
  const i = document.createElement('input'), r = q('#map').getBoundingClientRect();
  i.id = 'ask-name'; i.value = value; i.setAttribute('aria-label', 'Name');
  i.style.left = Math.max(8, x - r.left) + 'px'; i.style.top = Math.max(8, y - r.top) + 'px';
  let over = false;
  const end = ok => { if (over) return; over = true; const v = i.value.trim(); i.remove(); if (ok && v && v !== value) done(v); };
  i.onkeydown = e => { e.stopPropagation(); if (e.key === 'Enter') end(true); if (e.key === 'Escape') end(false); };
  i.onblur = () => end(false);
  q('#map').append(i); i.focus(); i.select();
};
const renameR = (k, x, y) => ask(x, y, runbook(k).title, v => send([['rename_runbook', { runbook: k, title: v }]]));
const renameM = (k, x, y) => ask(x, y, method(k).name, v => send([['rename_method', { method: k, name: v }]], () => go('m:' + k.split('--')[0] + '--' + slug(v))));
const addMethod = (k, x, y) => ask(x, y, '', v => send([['create_method', { runbook: k, name: v }]], () => go('m:' + k + '--' + slug(v))));
const addRunbook = (x, y, w) => ask(x, y, '', v => send([['create_runbook', { title: v }], ['place', { items: [{ runbook: slug(v), x: snap(w.x), y: snap(w.y) }] }]]));
const put = (s, extra = {}) => ['put_shape', { id: s.id, kind: s.kind, x: s.x, y: s.y, w: s.w, h: s.h, label: s.label, ...extra }];
const labelShape = (s, x, y) => ask(x, y, s.label, v => send([put(s, { label: v })]));
const moved = (s, dx, dy) => s.kind === 'ink' ? { label: s.label.split(' ').map((n, i) => Math.round(+n + (i % 2 ? dy : dx))).join(' ') } : { x: snap(s.x + dx), y: snap(s.y + dy) };
const deleteMethod = k => tell(`Delete the method ${method(k).name}? Undo brings it back.`, () => send([['delete_method', { method: k }]], () => go('map')));
const deleteBooks = list => tell(`Delete ${list.length} runbook file(s): ${list.join(', ')}? Undo brings them back.`, () => { clearPicked(); send(list.map(k => ['delete_runbook', { runbook: k }]), () => go('map')); });
const removeSelected = () => {
  if (shape) { const id = shape; shape = ''; return send([['delete_shape', { id }]]); }
  if (arrow) { const [a, b] = arrow; arrow = null; return send([['unlink', { method: a, to: b }]]); }
  if (picked.size) return deleteBooks([...picked]);
  if (store.selected) return deleteMethod(store.selected);
};
const cardItems = (keys, dx, dy) => keys.map(k => ({ runbook: k, x: snap(boxes.get(k).x + dx), y: snap(boxes.get(k).y + dy) }));
const placeCards = (keys, dx, dy) => send([['place', { items: cardItems(keys, dx, dy) }]]);

export function initMap(navigate) {
  go = navigate;
  const map = q('#map'), menu = q('#menu');
  let act = null, last = { k: '', t: 0 };
  q('#grid').onclick = () => setGrid(!grid);
  q('#home').onclick = fit;
  q('#zin').onclick = () => zoomAt(view().x + view().w / 2, view().h / 2, cam.k * 1.25);
  q('#zout').onclick = () => zoomAt(view().x + view().w / 2, view().h / 2, cam.k / 1.25);
  svg().addEventListener('wheel', e => {
    e.preventDefault();
    const r = svg().getBoundingClientRect();
    if (e.ctrlKey || e.metaKey) zoomAt(e.clientX - r.left, e.clientY - r.top, cam.k * Math.exp(-Math.max(-25, Math.min(25, e.deltaY)) * .008));
    else { cam.x -= e.deltaX; cam.y -= e.deltaY; apply(); }
  }, { passive: false });
  document.querySelectorAll('#tools [data-tool]').forEach(b => { b.onclick = () => setTool(b.dataset.tool); });
  setTool('select');
  svg().addEventListener('pointerdown', e => {
    menu.hidden = true;
    cancelAnimationFrame(flight);
    if (e.button !== 0 || e.target.dataset.plus) return;
    const t = e.target, card = t.closest('[data-r]'), s = t.closest('[data-s]')?.dataset.s;
    let kind;
    if (space || tool === 'hand') kind = 'pan';
    else if (tool === 'section') kind = 'draw';
    else if (tool === 'pen') kind = 'ink';
    else if (tool === 'note' || tool === 'runbook') kind = 'drop';
    else if (tool === 'connect') kind = t.dataset.m ? 'link' : 'pan';
    else kind = t.dataset.grip ? 'grip' : t.dataset.link ? 'link' : t.dataset.head ? 'head' : t.dataset.m ? 'row' : card ? 'card' : s ? 'shape' : t.closest('.gate,.hand') ? null : e.shiftKey ? 'box' : 'pan';
    if (!kind) return;
    dragged = false;
    act = { kind, x: e.clientX, y: e.clientY, cx: cam.x, cy: cam.y, w: toWorld(e), key: card?.dataset.r, m: t.dataset.m || t.dataset.link, s: t.dataset.grip || s, shift: e.shiftKey, points: [] };
  });
  addEventListener('pointermove', e => {
    if (!act || (!dragged && Math.hypot(e.clientX - act.x, e.clientY - act.y) < 4)) return;
    dragged = true;
    if (act.kind === 'pan') { cam.x = act.cx + e.clientX - act.x; cam.y = act.cy + e.clientY - act.y; return apply(); }
    const p = toWorld(e), dx = p.x - act.w.x, dy = p.y - act.w.y;
    const nudge = sel => world().querySelector(sel)?.setAttribute('transform', `translate(${dx},${dy})`);
    if (act.kind === 'card') return (picked.has(act.key) ? [...picked] : [act.key]).forEach(k => nudge(`[data-r="${CSS.escape(k)}"]`));
    if (act.kind === 'shape') {
      const one = shapes().find(x => x.id === act.s);
      if (one.kind === 'section') cardsIn(one).forEach(b => nudge(`[data-r="${CSS.escape(b.k)}"]`));
      return nudge(`[data-s="${CSS.escape(act.s)}"]`);
    }
    if (act.kind === 'drop') return;
    let line = world().querySelector('.drag');
    if (act.kind === 'ink') {
      if (!act.points.length) act.points.push([act.w.x, act.w.y]);
      const last = act.points.at(-1);
      if (Math.hypot(p.x - last[0], p.y - last[1]) > 4) act.points.push([p.x, p.y]);
      if (!line) { line = svgEl('polyline', { class: 'drag' }); world().append(line); }
      return line.setAttribute('points', act.points.map(x => x.join(',')).join(' '));
    }
    const rect = act.kind === 'box' || act.kind === 'draw' || act.kind === 'grip';
    if (!line) { line = svgEl(rect ? 'rect' : 'line', { class: 'drag' }); world().append(line); }
    const from = act.kind === 'grip' ? shapes().find(x => x.id === act.s) : act.w;
    const attrs = rect ? { x: Math.min(from.x, p.x), y: Math.min(from.y, p.y), width: Math.abs(p.x - from.x), height: Math.abs(p.y - from.y) } : { x1: act.w.x, y1: act.w.y, x2: p.x, y2: p.y };
    for (const [k, v] of Object.entries(attrs)) line.setAttribute(k, v);
  });
  addEventListener('pointerup', e => {
    const a = act;
    act = null;
    if (!a) return;
    world().querySelector('.drag')?.remove();
    const p = toWorld(e), dx = p.x - a.w.x, dy = p.y - a.w.y, one = a.s && shapes().find(x => x.id === a.s);
    if (a.kind === 'drop') {
      const was = tool;
      setTool('select');
      if (was === 'runbook') return addRunbook(e.clientX, e.clientY, p);
      return ask(e.clientX, e.clientY, '', v => send([['put_shape', { id: newId('n'), kind: 'note', x: snap(p.x), y: snap(p.y), w: 180, h: 140, label: v }]]));
    }
    if (!dragged) {
      const id = a.kind === 'row' ? a.m : a.kind === 'card' ? a.key : a.kind === 'shape' ? a.s : '', now = Date.now(), twice = id && last.k === id && now - last.t < 450;
      last = twice ? { k: '', t: 0 } : { k: id, t: now };
      if (a.kind === 'pan' && tool === 'select') { if (shape || picked.size || store.selected || store.book || store.doc) { clearPicked(); go('map'); } return; }
      if (a.kind === 'shape') { if (twice) return labelShape(one, e.clientX, e.clientY); clearPicked(); shape = a.s; return go('map'); }
      if (a.kind !== 'row' && a.kind !== 'card') return;
      if (a.shift) { picked.has(a.key) ? picked.delete(a.key) : picked.add(a.key); return drawMap(); }
      clearPicked();
      if (a.kind === 'card') picked.add(a.key);
      go(a.kind === 'row' ? 'm:' + id : 'r:' + id, { quiet: true });
      // double-click zooms to the card; double-click again, once there, renames
      if (twice && !focusOn(a.kind === 'row' ? id.split('--')[0] : id)) a.kind === 'row' ? renameM(id, e.clientX, e.clientY) : renameR(id, e.clientX, e.clientY);
      return;
    }
    const under = document.elementFromPoint(e.clientX, e.clientY), to = under?.dataset?.m, book = under?.closest?.('[data-r]')?.dataset.r;
    if (a.kind === 'card') placeCards(picked.has(a.key) ? [...picked] : [a.key], dx, dy);
    if (a.kind === 'shape') {
      const cards = one.kind === 'section' ? cardsIn(one).map(b => b.k) : [];
      send([put(one, moved(one, dx, dy)), ...(cards.length ? [['place', { items: cardItems(cards, dx, dy) }]] : [])]);
    }
    if (a.kind === 'grip') send([put(one, { w: Math.max(120, snap(p.x - one.x)), h: Math.max(80, snap(p.y - one.y)) })]);
    if (a.kind === 'draw') {
      setTool('select');
      const w = snap(Math.abs(dx)), h = snap(Math.abs(dy));
      if (w >= 80 && h >= 60) send([['put_shape', { id: newId('s'), kind: 'section', x: snap(Math.min(a.w.x, p.x)), y: snap(Math.min(a.w.y, p.y)), w, h, label: 'Section' }]]);
    }
    if (a.kind === 'ink' && a.points.length > 1) {
      const step = Math.ceil(a.points.length / 400);
      send([['put_shape', { id: newId('i'), kind: 'ink', x: 0, y: 0, label: a.points.filter((_, i) => i % step === 0).map(([x, y]) => Math.round(x) + ' ' + Math.round(y)).join(' ') }]]);
    }
    if (a.kind === 'row' && book && to !== a.m) {
      const others = runbook(book).methods.map(m => m.key).filter(k => k !== a.m), title = !to && p.y < boxes.get(book).y + 36;
      send([['move_method', { method: a.m, runbook: book, after: to || (title ? '' : others.at(-1) || '') }]], () => go('m:' + book + '--' + a.m.split('--')[1]));
    }
    if (a.kind === 'link') { if (tool === 'connect') setTool('select'); if (to && to !== a.m) send([['link', { method: a.m, to }]]); }
    if (a.kind === 'head' && to && arrow && to !== arrow[1]) { send([['retarget', { method: arrow[0], old: arrow[1], to }]]); arrow = null; }
    if (a.kind === 'box') {
      picked.clear();
      for (const [k, b] of boxes) if (b.x < Math.max(a.w.x, p.x) && b.x + b.w > Math.min(a.w.x, p.x) && b.y < Math.max(a.w.y, p.y) && b.y + b.h > Math.min(a.w.y, p.y)) picked.add(k);
      drawMap();
    }
  });
  svg().addEventListener('click', e => { if (e.target.dataset.plus) addMethod(e.target.dataset.plus, e.clientX, e.clientY); });
  svg().addEventListener('dblclick', e => { if (tool === 'select' && !e.target.closest('[data-r],[data-s],.gate,.hand')) addRunbook(e.clientX, e.clientY, toWorld(e)); });
  map.addEventListener('contextmenu', e => {
    const card = e.target.closest('[data-r]');
    if (!card) return;
    e.preventDefault();
    const k = card.dataset.r, m = e.target.dataset.m, r = map.getBoundingClientRect(), x = e.clientX, y = e.clientY;
    const items = m ? [['Rename', () => renameM(m, x, y)], ['Delete', () => deleteMethod(m)]]
      : [['Rename', () => renameR(k, x, y)], ['Add method', () => addMethod(k, x, y)], ['Reset position', () => send([['place', { items: [{ runbook: k, x: null }] }]])], ['Delete', () => deleteBooks([k])]];
    menu.replaceChildren(...items.map(([t, f]) => node('span', 'item', t, () => { menu.hidden = true; f(); })));
    menu.style.left = x - r.left + 'px'; menu.style.top = y - r.top + 'px'; menu.hidden = false;
  });
  addEventListener('keyup', e => { if (e.code === 'Space') space = false; });
  addEventListener('keydown', e => {
    if (q('#app').dataset.mode !== 'map' || (e.target.closest && e.target.closest('input,textarea'))) return;
    if (e.key === 'Escape') { clearPicked(); setTool('select'); menu.hidden = true; tell(''); go('map'); }
    const pick = !e.metaKey && !e.ctrlKey && { v: 'select', h: 'hand', s: 'section', r: 'runbook', c: 'connect', n: 'note', p: 'pen' }[e.key.toLowerCase()];
    if (pick) setTool(pick);
    if (e.code === 'Space') { e.preventDefault(); space = true; }
    if (e.key === 'Delete' || e.key === 'Backspace') { e.preventDefault(); removeSelected(); }
    if (e.key === 'F2') { const r = svg().getBoundingClientRect(); if (store.selected) renameM(store.selected, r.left + 80, r.top + 80); else if (picked.size === 1) renameR([...picked][0], r.left + 80, r.top + 80); }
    const d = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.key];
    if (d && picked.size) { e.preventDefault(); placeCards([...picked], d[0] * G, d[1] * G); }
  });
}
