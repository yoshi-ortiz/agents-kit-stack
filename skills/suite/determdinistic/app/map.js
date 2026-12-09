// The map: one drawing at every zoom. The camera moves only when you move it. Every gesture is one command.
import { q, node, svgEl, slug, store, method, runbook, send, tell } from './store.js';
import { drawLayer, loadLayer, planLayer, cards } from './layer.js';
import { openOn } from './panel.js';
import { drawBlocks, blockBoxes, outline } from './palette.js';
import { initTour, setStops, goStop } from './tour.js';
import { handles, placeHandles, resized, ask, wordsAt, showDot, state } from './direct.js';
import { paint } from './paint.js';
import { tidy } from './tidy.js';
import { drawPins } from './review.js';

const G = 20, W = 230, KMIN = .25, KMAX = 1.6;
const cam = { x: 0, y: 0, k: .6 };
// the camera survives a hot reload; a new tab starts fitted
let held = null;
try { held = JSON.parse(sessionStorage.getItem('runbooks-cam')); } catch {}
if (held) Object.assign(cam, held);
addEventListener('pagehide', () => { try { sessionStorage.setItem('runbooks-cam', JSON.stringify(cam)); } catch {} });
export const refreshLayer = () => loadLayer().then(changed => { if (!changed) return; if (!loaded) fitted = !!held; loaded = true; if (q('#app').dataset.mode === 'map') drawMap(); });
const picked = new Set();
let loaded = false, grownBy = new Map();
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
const view = () => { const r = svg().getBoundingClientRect(), edge = q('#toc').getBoundingClientRect(), x = edge.width && edge.right > r.left ? edge.right - r.left + 12 : 0; return { x, w: r.width - x - (q('#rail').offsetWidth || -12) - 12 - (q('#side').hidden ? 0 : 372), y: 56, h: r.height - 176 }; }; // y: below the tour bar
const shapes = () => store.model.layout.shapes;
const newId = p => p + Date.now().toString(36);
export const setTool = t => { tool = t; svg().dataset.tool = t; document.querySelectorAll('[data-tool]').forEach(b => b.tagName === 'BUTTON' && b.setAttribute('aria-pressed', b.dataset.tool === t)); };
// the camera flies to a box: a card on double-click, or a stop of the tour
const flyTo = (b, most = KMAX) => {
  const v = view();
  if (!b) return false;
  const k = Math.max(KMIN, Math.min(most, v.w / (b.w + 80), v.h / (b.h + 80))), to = { k, x: v.x + v.w / 2 - (b.x + b.w / 2) * k, y: v.y + v.h / 2 - (b.y + b.h / 2) * k };
  if (Math.abs(to.k - cam.k) < .02 && Math.abs(to.x - cam.x) < 8 && Math.abs(to.y - cam.y) < 8) return false;
  const from = { ...cam }, ms = matchMedia('(prefers-reduced-motion: reduce)').matches ? 1 : 260, t0 = performance.now();
  const step = now => { const t = Math.min(1, (now - t0) / ms), e = 1 - (1 - t) ** 3; for (const p of ['x', 'y', 'k']) cam[p] = from[p] + (to[p] - from[p]) * e; apply(); if (t < 1) flight = requestAnimationFrame(step); };
  cancelAnimationFrame(flight);
  flight = requestAnimationFrame(step);
  return true;
};
const focusOn = key => flyTo(boxes.get(key) || cards.get(key));
const fit = () => {
  const list = [...boxes.values(), ...cards.values(), ...blockBoxes.values()], v = view();
  if (!list.length || v.w <= 0) return false;
  const x0 = Math.min(...list.map(b => b.x)) - 220, x1 = Math.max(...list.map(b => b.x + b.w)) + 220, y0 = Math.min(...list.map(b => b.y)) - 90, y1 = Math.max(...list.map(b => b.y + b.h)) + 90;
  cam.k = Math.max(KMIN, Math.min(1, v.w / (x1 - x0), v.h / (y1 - y0)));
  cam.x = v.x + v.w / 2 - (x0 + x1) / 2 * cam.k; cam.y = v.y + v.h / 2 - (y0 + y1) / 2 * cam.k;
  apply();
  return true;
};
export const reveal = key => {
  const b = boxes.get(key) || cards.get(key), v = view();
  if (!b) return;
  const x = b.x * cam.k + cam.x, y = b.y * cam.k + cam.y;
  if (x < v.x || y < v.y || x + b.w * cam.k > v.x + v.w || y + b.h * cam.k > v.y + v.h) { cam.x = v.x + v.w / 2 - (b.x + b.w / 2) * cam.k; cam.y = v.y + v.h / 2 - (b.y + b.h / 2) * cam.k; apply(); }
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
// everything standing in a section: runbooks, derived cards, blocks, notes, drawings and smaller sections
const contents = s => {
  const box = { ...s, ...grownBy.get(s.id) }, held = b => inside(box, b.x + b.w / 2, b.y + b.h / 2);
  const middleOf = o => o.kind === 'ink' ? (([x, y]) => ({ x, y, w: 0, h: 0 }))(o.label.split(' ').map(Number)) : o;
  return { box, runbooks: [...boxes.values()].filter(held), cards: [...cards].filter(([, c]) => held(c)), blocks: [...blockBoxes].filter(([, b]) => held(b)),
    shapes: shapes().filter(o => o.id !== s.id && held(middleOf(o)) && (o.kind !== 'section' || o.w * o.h < box.w * box.h)) };
};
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
  const sections = layout.shapes.filter(s => s.kind === 'section'), grown = planLayer([...boxes.values()], sections);
  grownBy = grown;
  for (const s of sections) {
    const size = grown.get(s.id) || s;
    const g = svgEl('g', { class: 'sec' + (s.id === shape ? ' on' : ''), 'data-s': s.id });
    g.append(svgEl('rect', { class: 'area', x: s.x, y: s.y, width: size.w, height: size.h, rx: 20 }), svgEl('text', { x: s.x + 16, y: s.y + 26 }, s.label.toUpperCase() || 'SECTION'));
    g.append(...handles(s, size));
    paint(g, 'shape:' + s.id);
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
    g.append(svgEl('rect', { class: 'box', x: b.x, y: b.y, width: b.w, height: b.h, rx: 12 }), svgEl('text', { class: 'name', x: b.x + 14, y: b.y + 26 }, b.r.title + (openOn(b.k).length ? ` 💬${openOn(b.k).length}` : '')), svgEl('text', { class: 'plus', x: b.x + b.w - 18, y: b.y + 26, 'data-plus': b.k }, '+'));
    b.r.methods.forEach((m, i) => {
      const y = b.y + 38 + i * 24;
      g.append(svgEl('rect', { class: 'pill' + (m.key === store.selected ? ' on' : ''), x: b.x + 8, y, width: b.w - 16, height: 21, rx: 6, 'data-m': m.key }), svgEl('text', { class: 'sub', x: b.x + 16, y: y + 15 }, m.name.length > 26 ? m.name.slice(0, 25) + '…' : m.name));
    });
    g.addEventListener('keydown', e => { if (e.key === 'Enter') go('r:' + b.k); });
    w.append(paint(g, 'r:' + b.k));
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
      w.append(paint(g, 'shape:' + s.id));
    }
    if (s.kind === 'ink') w.append(paint(svgEl('polyline', { class: 'ink' + (s.id === shape ? ' on' : ''), points: s.label, 'data-s': s.id }), 'shape:' + s.id));
  }
  drawLayer(w, sections.map(s => ({ ...s, ...grown.get(s.id) })), key => go('n:' + key, { quiet: true }));
  if (!loaded) refreshLayer();
  drawBlocks(w, store.node);
  drawPins();
  const parts = sections.map(s => ({ name: s.label, box: { ...s, ...grown.get(s.id) } })).sort((a, b) => a.box.y - b.box.y);
  if (parts.length) {
    const all = parts.map(p => p.box), x = Math.min(...all.map(b => b.x)), y = Math.min(...all.map(b => b.y));
    setStops([{ name: 'Overview', box: { x, y, w: Math.max(...all.map(b => b.x + b.w)) - x, h: Math.max(...all.map(b => b.y + b.h)) - y } }, ...parts]);
  }
  const casts = store.behaviors.casts || [];
  if (q('#cast').length !== casts.length + 1) q('#cast').replaceChildren(new Option('Cast…', ''), ...casts.map(c => new Option(c, c)));
  drawToc();
  apply();
  if (!fitted && loaded) fitted = fit();
}
export const drawToc = () => {
  if (!boxes.size) measure();
  const sections = shapes().filter(s => s.kind === 'section').sort((a, b) => a.y - b.y), seen = new Set(), out = [];
  const list = (title, books) => { if (books.length) out.push(node('h3', '', title), ...books.map(r => node('span', 'item', r.title, () => go('r:' + r.key)))); };
  for (const s of sections) {
    const in_ = cardsIn(s).filter(b => !seen.has(b.k));
    in_.forEach(b => seen.add(b.k));
    list(s.label || 'section', in_.map(b => b.r));
    const own = [...cards].filter(([, c]) => c.home.toLowerCase() === s.label.toLowerCase());
    if (!in_.length && own.length) out.push(node('h3', '', s.label));
    out.push(...own.map(([key, c]) => node('span', 'item behavior', c.title, () => { go('map'); reveal(key); })));
  }
  list('other', store.model.runbooks.filter(r => !seen.has(r.key)));
  q('#toc').replaceChildren(...out);
};

const renameR = (k, x, y, words) => ask(x, y, runbook(k).title, v => send([['rename_runbook', { runbook: k, title: v }]]), words);
const renameM = (k, x, y, words) => ask(x, y, method(k).name, v => send([['rename_method', { method: k, name: v }]], () => go('m:' + k.split('--')[0] + '--' + slug(v))), words);
const addMethod = (k, x, y) => ask(x, y, '', v => send([['create_method', { runbook: k, name: v }]], () => go('m:' + k + '--' + slug(v))));
const addRunbook = (x, y, w) => ask(x, y, '', v => send([['create_runbook', { title: v }], ['place', { items: [{ runbook: slug(v), x: snap(w.x), y: snap(w.y) }] }]]));
const renameDerived = (key, x, y, words) => {
  const b = store.behaviors.behaviors.find(i => i.id === key);
  if (key.startsWith('role:')) {
    const role = store.behaviors.behaviors.find(i => i.id === key);
    return ask(x, y, cards.get(key).title, v => send([['edit_row', { table: 'team', key: role.role, field: 'label', value: v }]]), words);
  }
  if (!b) return ask(x, y, cards.get(key).title, v => send([['rename_group', { group: key, name: v }]], () => go('map')), words);
  const domain = key.startsWith('domain:');
  ask(x, y, b.outcome, v => send([['edit_row', { table: domain ? 'domains' : 'behaviors', key: domain ? b.outcome : b.id, field: domain ? 'craft' : 'outcome', value: v }]], () => go(domain ? 'n:domain:' + v : 'n:' + b.id, { quiet: true })), words);
};
const put = (s, extra = {}) => ['put_shape', { id: s.id, kind: s.kind, x: s.x, y: s.y, w: s.w, h: s.h, label: s.label, ...extra }];
const labelShape = (s, x, y, words) => ask(x, y, s.label, v => send([s.kind === 'section' ? ['rename_section', { id: s.id, label: v }] : put(s, { label: v })]), words);
// double-click: on a name it renames, anywhere else on a thing it zooms to it, again to come back
const zoom = box => { if (!flyTo(box)) goStop(0); };
// the box a handle drag would give: from what you see, and never cutting off the cards inside
const resizeTo = (one, h, dx, dy, middle) => {
  const seen = { ...one, ...grownBy.get(one.id) }, b = resized(seen, h, dx, dy, snap, middle);
  // the same rule the board draws by: a homed card that starts inside stretches the section to hold it, even one just swallowed
  const own = [...cards.values()].filter(c => c.home.toLowerCase() === one.label.toLowerCase());
  for (let grew = true; grew;) {
    grew = false;
    for (const c of own.filter(c => inside(b, c.x, c.y))) {
      const w = Math.max(b.w, c.x + c.w + 40 - b.x), h = Math.max(b.h, c.y + c.h + 40 - b.y);
      if (w > b.w || h > b.h) {
        if (middle) { b.x -= w - b.w; b.y -= h - b.h; } // stay symmetric: what one side gains, the other does too
        Object.assign(b, { w: middle ? 2 * w - b.w : w, h: middle ? 2 * h - b.h : h });
        grew = true;
      }
    }
  }
  return Object.fromEntries(Object.entries(b).map(([k, v]) => [k, Math.round(v)]));
};
const double = (t, x, y) => {
  const card = t.closest('[data-r]'), derived = t.closest('[data-card]'), block = t.closest('[data-block]')?.dataset.block, row = t.closest('[data-b]'), s = t.closest('[data-s]')?.dataset.s;
  const words = (scope, sel) => scope && wordsAt(scope, x, y, sel);
  if (t.dataset.m) return renameM(t.dataset.m, x, y, t.nextElementSibling);
  if (row) return renameDerived(row.dataset.b, x, y, row.querySelector('text'));
  if (card) { const w = words(card, '.name'); return w ? renameR(card.dataset.r, x, y, w) : zoom(boxes.get(card.dataset.r)); }
  if (derived) { const w = words(derived, '.name'), key = derived.dataset.card; return w ? renameDerived(key, x, y, w) : zoom(cards.get(key)); }
  if (block) { const w = words(t.closest('[data-block]'), '.name'); return w ? renameBlock(block, x, y, w) : zoom(blockBoxes.get(block)); }
  if (s) {
    const one = shapes().find(i => i.id === s), w = words(world().querySelector(`[data-s="${CSS.escape(s)}"]`), 'text');
    return one.kind === 'note' || w ? labelShape(one, x, y, w) : zoom(one);
  }
  // a section's inside lets the pointer through (so a drag there pans): find it by where you are
  const p = toWorld({ clientX: x, clientY: y }), around = shapes().filter(i => i.kind === 'section' && inside(i, p.x, p.y)).sort((a, b) => a.w * a.h - b.w * b.h)[0];
  around ? zoom(around) : goStop(0);
};
const moved = (s, dx, dy) => s.kind === 'ink' ? { label: s.label.split(' ').map((n, i) => Math.round(+n + (i % 2 ? dy : dx))).join(' ') } : { x: snap(s.x + dx), y: snap(s.y + dy) };
const deleteMethod = k => tell(`Delete the method ${method(k).name}? Undo brings it back.`, () => send([['delete_method', { method: k }]], () => go('map')));
const deleteBooks = list => tell(`Delete ${list.length} runbook file(s): ${list.join(', ')}? Undo brings them back.`, () => { clearPicked(); send(list.map(k => ['delete_runbook', { runbook: k }]), () => go('map')); });
const removeSelected = () => {
  if (store.node.startsWith('block:')) return send([['delete_row', { table: 'blocks', key: store.node.slice(6) }]], () => go('map'));
  if (shape) { const id = shape; shape = ''; return send([['delete_shape', { id }]]); }
  if (arrow) { const [a, b] = arrow; arrow = null; return send([['unlink', { method: a, to: b }]]); }
  if (picked.size) return deleteBooks([...picked]);
  if (store.selected) return deleteMethod(store.selected);
};
const cardItems = (keys, dx, dy) => keys.map(k => ({ runbook: k, x: snap(boxes.get(k).x + dx), y: snap(boxes.get(k).y + dy) }));
const placeCards = (keys, dx, dy) => send([['place', { items: cardItems(keys, dx, dy) }]]);

// while a block is dragged in: its shape on the board where it will land, or a chip that says it cannot land here
export const ghostBlock = (kind, e) => {
  world().querySelector('.ghost')?.remove();
  q('.chip-ghost')?.remove();
  if (!kind) return state('');
  const over = document.elementFromPoint(e.clientX, e.clientY)?.closest('#canvas');
  if (!over) {
    const chip = node('div', 'chip-ghost', kind);
    chip.style.left = e.clientX + 12 + 'px'; chip.style.top = e.clientY + 12 + 'px';
    document.body.append(chip);
    return state('Drop it on the board');
  }
  const { x, y } = toWorld(e), g = svgEl('g', { class: 'ghost mc block ' + kind });
  g.append(kind === 'runbook' ? svgEl('rect', { class: 'box', x, y, width: W, height: 48, rx: 12 }) : outline(kind, x, y), svgEl('text', { class: 'name', x: x + 24, y: y + 32 }, 'New ' + kind));
  world().append(g);
  state('Release to insert · Escape cancels');
};

// a new block lands where it was dropped, or in the middle of what you see
export const insertBlock = (kind, at) => {
  const r = svg().getBoundingClientRect(), v = view();
  if (at && !document.elementFromPoint(at.clientX, at.clientY)?.closest('#canvas')) return;
  const p = toWorld(at || { clientX: r.left + v.x + v.w / 2, clientY: r.top + v.h / 2 });
  if (kind === 'runbook') return addRunbook(at ? at.clientX : r.left + v.x + v.w / 2, at ? at.clientY : r.top + v.h / 2, p);
  const id = newId('b');
  send([['add_block', { id, kind, x: snap(p.x), y: snap(p.y) }]], () => go('n:block:' + id, { quiet: true }));
};
const renameBlock = (id, x, y, words) => ask(x, y, store.behaviors.blocks.find(b => b.id === id).name, v => send([['edit_row', { table: 'blocks', key: id, field: 'name', value: v }]]), words);

export function initMap(navigate) {
  go = navigate;
  initTour(box => flyTo(box, 1));
  const map = q('#map'), menu = q('#menu');
  let act = null, last = { x: 0, y: 0, t: 0 };
  const under = (x, y) => document.elementsFromPoint(x, y).find(el => el.closest('#world, #canvas'));
  addEventListener('pointerdown', e => {
    if (!e.target.closest?.('#side') || Date.now() - last.t > 450 || Math.hypot(e.clientX - last.x, e.clientY - last.y) > 6) return;
    e.preventDefault();
    e.stopPropagation();
    last = { x: 0, y: 0, t: 0 };
    const t = under(e.clientX, e.clientY);
    if (t) double(t, e.clientX, e.clientY);
  }, true);
  const end = () => { act = null; svg().classList.remove('busy'); world().querySelector('.drag')?.remove(); world().querySelectorAll('.target').forEach(x => x.classList.remove('target')); };
  addEventListener('pointercancel', () => { if (act) { end(); drawMap(); } });
  world().addEventListener('pointerover', e => { if (!act) showDot(world(), e.target); });
  q('#grid').onclick = () => setGrid(!grid);
  q('#home').onclick = fit;
  q('#tidy').onclick = () => {
    const items = [...[...boxes.values()].map(b => ({ key: b.k, x: b.x, y: b.y, w: b.w, h: b.h, runbook: true })),
      ...[...cards].map(([key, c]) => ({ key, x: c.x, y: c.y, w: c.w, h: c.h, home: c.home, role: !!c.role, main: c.role?.place === 'main' })),
      ...[...blockBoxes].map(([id, b]) => ({ key: 'block:' + id, x: b.x, y: b.y, w: b.w, h: b.h }))];
    tidy(items, () => goStop(0));
  };
  q('#cast').onchange = e => { if (e.target.value) send([['apply_cast', { cast: e.target.value }]]); e.target.value = ''; };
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
    else if (t.dataset.grip) kind = 'grip';
    else if (t.dataset.bindfrom) kind = 'bind';
    else if (t.dataset.port) kind = 'wire';
    else if (t.closest('[data-block]')) kind = 'block';
    else if (t.closest('[data-b]')) kind = 'bind';
    else if (t.closest('[data-card]')) kind = 'derived';
    else kind = t.dataset.grip ? 'grip' : t.dataset.link ? 'link' : t.dataset.head ? 'head' : t.dataset.m ? 'row' : card ? 'card' : s ? 'shape' : t.closest('.gate,.hand') ? null : e.shiftKey ? 'box' : 'pan';
    if (!kind) return;
    dragged = false;
    act = { kind, x: e.clientX, y: e.clientY, cx: cam.x, cy: cam.y, w: toWorld(e), key: card?.dataset.r, t, h: t.dataset.h, b: t.dataset.bindfrom || t.closest('[data-b]')?.dataset.b, d: t.closest('[data-card]')?.dataset.card, k: t.dataset.port || t.closest('[data-block]')?.dataset.block, m: t.dataset.m || t.dataset.link, s: t.dataset.grip || s, shift: e.shiftKey, points: [] };
  });
  addEventListener('pointermove', e => {
    if (!act || (!dragged && Math.hypot(e.clientX - act.x, e.clientY - act.y) < 4)) return;
    dragged = true;
    svg().classList.add('busy');
    state({ grip: e.altKey ? 'Resizing from the middle' : 'Resizing · hold ⌥ for both sides', link: 'Connect: drop on a method', wire: 'Connect: drop on a block or method', bind: 'Link: drop on a method', card: 'Moving', block: 'Moving', derived: 'Moving', shape: 'Moving', row: 'Moving the method: drop on a runbook', pan: 'Panning' }[act.kind] || 'Drawing');
    if (act.kind === 'link' || act.kind === 'wire' || act.kind === 'bind') {
      world().querySelectorAll('.target').forEach(x => x.classList.remove('target'));
      const hit = document.elementFromPoint(e.clientX, e.clientY);
      (hit?.dataset?.m ? hit : act.kind === 'wire' ? hit?.closest?.('[data-block]') : null)?.classList.add('target');
    }
    if (act.kind === 'pan') { cam.x = act.cx + e.clientX - act.x; cam.y = act.cy + e.clientY - act.y; return apply(); }
    const p = toWorld(e), dx = p.x - act.w.x, dy = p.y - act.w.y;
    const nudge = sel => world().querySelector(sel)?.setAttribute('transform', `translate(${dx},${dy})`);
    if (act.kind === 'card') return (picked.has(act.key) ? [...picked] : [act.key]).forEach(k => nudge(`[data-r="${CSS.escape(k)}"]`));
    if (act.kind === 'shape') {
      const one = shapes().find(x => x.id === act.s);
      if (one.kind === 'section') {
        const own = contents(one), esc = CSS.escape;
        own.runbooks.forEach(b => nudge(`[data-r="${esc(b.k)}"]`));
        own.cards.forEach(([key]) => nudge(`[data-card="${esc(key)}"]`));
        own.blocks.forEach(([id]) => nudge(`[data-block="${esc(id)}"]`));
        own.shapes.forEach(o => nudge(`[data-s="${esc(o.id)}"]`));
      }
      return nudge(`[data-s="${CSS.escape(act.s)}"]`);
    }
    if (act.kind === 'drop') return;
    if (act.kind === 'grip') {
      const b = resizeTo(shapes().find(x => x.id === act.s), act.h, dx, dy, e.altKey), g = world().querySelector(`.sec[data-s="${CSS.escape(act.s)}"]`);
      for (const [k, v] of [['x', b.x], ['y', b.y], ['width', b.w], ['height', b.h]]) g.querySelector('.area').setAttribute(k, v);
      g.querySelector('text').setAttribute('x', b.x + 16);
      g.querySelector('text').setAttribute('y', b.y + 26);
      return placeHandles(g, b);
    }
    if (act.kind === 'block') return nudge(`[data-block="${CSS.escape(act.k)}"]`);
    if (act.kind === 'derived') return nudge(`[data-card="${CSS.escape(act.d)}"]`);
    let line = world().querySelector('.drag');
    if (act.kind === 'ink') {
      if (!act.points.length) act.points.push([act.w.x, act.w.y]);
      const last = act.points.at(-1);
      if (Math.hypot(p.x - last[0], p.y - last[1]) > 4) act.points.push([p.x, p.y]);
      if (!line) { line = svgEl('polyline', { class: 'drag' }); world().append(line); }
      return line.setAttribute('points', act.points.map(x => x.join(',')).join(' '));
    }
    const rect = act.kind === 'box' || act.kind === 'draw';
    if (!line) { line = svgEl(rect ? 'rect' : 'path', { class: 'drag' }); world().append(line); }
    let attrs;
    if (rect) attrs = { x: Math.min(act.w.x, p.x), y: Math.min(act.w.y, p.y), width: Math.abs(p.x - act.w.x), height: Math.abs(p.y - act.w.y) };
    else attrs = { d: `M${act.w.x},${act.w.y} C${act.w.x + 70},${act.w.y} ${p.x - 70},${p.y} ${p.x},${p.y}` };
    for (const [k, v] of Object.entries(attrs)) line.setAttribute(k, v);
  });
  addEventListener('pointerup', e => {
    const a = act;
    if (!a) return;
    end();
    state('');
    const p = toWorld(e), dx = p.x - a.w.x, dy = p.y - a.w.y, one = a.s && shapes().find(x => x.id === a.s);
    if (a.kind === 'drop') {
      const was = tool;
      setTool('select');
      if (was === 'runbook') return addRunbook(e.clientX, e.clientY, p);
      return ask(e.clientX, e.clientY, '', v => send([['put_shape', { id: newId('n'), kind: 'note', x: snap(p.x), y: snap(p.y), w: 180, h: 140, label: v }]]));
    }
    if (!dragged) {
      const now = Date.now(), twice = tool === 'select' && now - last.t < 450 && Math.hypot(e.clientX - last.x, e.clientY - last.y) < 6;
      last = twice ? { x: 0, y: 0, t: 0 } : { x: e.clientX, y: e.clientY, t: now };
      if (twice) return double(a.t.isConnected ? a.t : under(e.clientX, e.clientY) || a.t, e.clientX, e.clientY);
      if (a.kind === 'block') { clearPicked(); return go('n:block:' + a.k, { quiet: true }); }
      if (a.kind === 'bind' || a.kind === 'derived') { clearPicked(); return go('n:' + (a.kind === 'bind' ? a.b : a.d), { quiet: true }); }
      const id = a.kind === 'row' ? a.m : a.key;
      if (a.kind === 'pan' && tool === 'select') { if (shape || picked.size || store.selected || store.book || store.doc || store.node) { clearPicked(); go('map'); } return; }
      if (a.kind === 'shape') { clearPicked(); shape = a.s; return go('n:shape:' + a.s, { quiet: true }); }
      if (a.kind !== 'row' && a.kind !== 'card') return;
      if (a.shift) { picked.has(a.key) ? picked.delete(a.key) : picked.add(a.key); return drawMap(); }
      clearPicked();
      if (a.kind === 'card') picked.add(a.key);
      return go(a.kind === 'row' ? 'm:' + id : 'r:' + id, { quiet: true });
    }
    const under = document.elementFromPoint(e.clientX, e.clientY), to = under?.dataset?.m, book = under?.closest?.('[data-r]')?.dataset.r;
    if (a.kind === 'block') {
      const c = blockBoxes.get(a.k), x = snap(c.x + dx), y = snap(c.y + dy), host = c.docked ? null : [...boxes.values()].find(b => x < b.x + b.w && b.x < x + c.w && y < b.y + b.h && b.y < y + c.h);
      if (!host) send([['place_card', { card: 'block:' + a.k, x, y }]]);
      else {
        // a sketch dropped on a module upgrades into one of its methods: the name, and the text as its first words; Undo gives the block back
        const text = store.behaviors.blocks.find(b => b.id === a.k)?.text || '', name = c.title;
        send([['create_method', { runbook: host.k, name }], ...(text ? [['set_section', { method: host.k + '--' + slug(name), kind: 'text', value: text }]] : []), ['delete_row', { table: 'blocks', key: a.k }]],
          () => { go('m:' + host.k + '--' + slug(name)); state(`${name} is now a method of ${runbook(host.k).title} · ⌘Z gives the block back`, 4000); });
      }
    }
    if (a.kind === 'wire') { const other = under?.closest?.('[data-block]')?.dataset.block || to; if (other && other !== a.k) send([['wire', { id: a.k, to: other }]]); }
    if (a.kind === 'derived') { const c = cards.get(a.d); send([['place_card', { card: a.d, x: snap(c.x + dx), y: snap(c.y + dy) }]]); }
    if (a.kind === 'bind' && to) { if (store.behaviors.behaviors.find(x => x.id === a.b)?.sensor && !a.b.includes(':')) send([['set_behavior', { id: a.b, field: 'method', value: to }]]); else tell('Not changed: domains and roles are derived; they have no editable edge.'); }
    if (a.kind === 'card') placeCards(picked.has(a.key) ? [...picked] : [a.key], dx, dy);
    if (a.kind === 'shape') {
      if (one.kind !== 'section') send([put(one, moved(one, dx, dy))]);
      else {
        const own = contents(one), to = moved(one, dx, dy), mx = to.x - one.x, my = to.y - one.y, at = (key, b) => ({ card: key, x: Math.round(b.x + mx), y: Math.round(b.y + my) });
        const step = o => ({ id: o.id, kind: o.kind, x: o.x, y: o.y, w: o.w, h: o.h, label: o.label, ...(o.kind === 'ink' ? { label: o.label.split(' ').map((n, i) => Math.round(+n + (i % 2 ? my : mx))).join(' ') } : { x: o.x + mx, y: o.y + my }) });
        send([['arrange', { sections: [{ id: one.id, x: to.x, y: to.y, w: Math.round(own.box.w), h: Math.round(own.box.h) }],
          runbooks: own.runbooks.map(b => ({ runbook: b.k, x: Math.round(b.x + mx), y: Math.round(b.y + my) })),
          cards: [...own.cards.map(([key, c]) => at(key, c)), ...own.blocks.map(([id, b]) => at('block:' + id, b))], shapes: own.shapes.map(step) }]]);
      }
    }
    if (a.kind === 'grip') {
      // cards sitting inside are pinned where they are, or a new width would shift them
      const pins = [...cards].filter(([, c]) => c.home.toLowerCase() === one.label.toLowerCase()).map(([card, c]) => ({ card, x: Math.round(c.x), y: Math.round(c.y) }));
      send([['resize_section', { id: one.id, ...resizeTo(one, a.h, dx, dy, e.altKey), pins }]]);
    }
    if ((a.kind === 'link' || a.kind === 'bind') && !to) state('Not connected: drop it on a method', 2500);
    if (a.kind === 'wire' && !to && !under?.closest?.('[data-block]')) state('Not connected: drop it on a block or a method', 2500);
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
  map.addEventListener('contextmenu', e => {
    const derived = e.target.closest('[data-card]'), card = e.target.closest('[data-r]');
    if (!card && !derived) return;
    e.preventDefault();
    if (derived) {
      const key = e.target.closest('[data-b]')?.dataset.b || derived.dataset.card, box = map.getBoundingClientRect();
      menu.replaceChildren(...[['Edit and comment', () => go('n:' + key, { quiet: true })], ['Zoom to', () => focusOn(derived.dataset.card)], ['Reset position', () => send([['place_card', { card: derived.dataset.card, x: null }]])]]
        .map(([t, f]) => node('span', 'item', t, () => { menu.hidden = true; f(); })));
      menu.style.left = e.clientX - box.left + 'px'; menu.style.top = e.clientY - box.top + 'px';
      return void (menu.hidden = false);
    }
    const k = card.dataset.r, m = e.target.dataset.m, r = map.getBoundingClientRect(), x = e.clientX, y = e.clientY;
    const items = m ? [['Rename', () => renameM(m, x, y)], ['Delete', () => deleteMethod(m)]]
      : [['Rename', () => renameR(k, x, y)], ['Add method', () => addMethod(k, x, y)], ['Reset position', () => send([['place', { items: [{ runbook: k, x: null }] }]])], ['Delete', () => deleteBooks([k])]];
    menu.replaceChildren(...items.map(([t, f]) => node('span', 'item', t, () => { menu.hidden = true; f(); })));
    menu.style.left = x - r.left + 'px'; menu.style.top = y - r.top + 'px'; menu.hidden = false;
  });
  addEventListener('keyup', e => { if (e.code === 'Space') space = false; });
  addEventListener('keydown', e => {
    if (q('#app').dataset.mode !== 'map' || (e.target.closest && e.target.closest('input,textarea'))) return;
    if (e.key === 'Escape') { if (act) { end(); state('Cancelled', 1500); } clearPicked(); setTool('select'); menu.hidden = true; tell(''); go('map'); }
    const pick = !e.metaKey && !e.ctrlKey && { v: 'select', h: 'hand', s: 'section', r: 'runbook', c: 'connect', n: 'note', p: 'pen' }[e.key.toLowerCase()];
    if (pick) setTool(pick);
    if (e.code === 'Space') { e.preventDefault(); space = true; }
    if (e.key === 'Delete' || e.key === 'Backspace') { e.preventDefault(); removeSelected(); }
    if (e.key === 'F2') { const r = svg().getBoundingClientRect(); if (store.selected) renameM(store.selected, r.left + 80, r.top + 80); else if (picked.size === 1) renameR([...picked][0], r.left + 80, r.top + 80); }
    const d = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.key];
    if (d && picked.size) { e.preventDefault(); placeCards([...picked], d[0] * G, d[1] * G); }
  });
}
