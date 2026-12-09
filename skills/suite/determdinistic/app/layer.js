// The behavior layer on the map: derived from /behaviors on every change, drawn inside its home section (Kit or Fix).
// Homes come from context/architecture.csv. Nothing here is saved to the board; a section moved takes its behaviors along.
import { svgEl, store } from './store.js';
import { openOn, loadNotes } from './panel.js';
import { paint } from './paint.js';

// the spine is the sections themselves, by id, so renaming one keeps the flow
const W = 230, GAP = 40, SPINE = ['sec-rails', 'sec-team', 'sec-loop', 'sec-pit-stop'];
const height = rows => 48 + rows * 24;
const lines = rows => rows.length + new Set(rows.map(r => r.head).filter(Boolean)).size; // a header takes a line too
let list = [], seen = '', hot = null;
export const cards = new Map(); // group -> {x, y, w, h, home}

// resolves true only when something changed, so an unchanged server costs no redraw
export const loadLayer = async () => {
  try {
    await loadNotes();
    const preview = store.preview, data = await (await fetch(preview ? '/proposal/behaviors' : '/behaviors')).json();
    if (preview !== store.preview) return false;
    const text = JSON.stringify(data) + JSON.stringify(await (await fetch('/comments')).json());
    store.behaviors = data;
    if (text === seen) return false;
    seen = text; list = data.behaviors;
    return true;
  } catch { return false; }
};

const byId = id => list.find(b => b.id === id);
// the name you gave it; the glossary name without its aside otherwise
const shown = r => r.outcome === r.role ? r.outcome.replace(/ \(.*\)/, '') : r.outcome;

// where every card goes, and how far each home section must stretch to hold them
export const planLayer = (boxes, sections) => {
  cards.clear();
  const grown = new Map(), next = new Map();
  let spare = Math.max(0, ...boxes.map(b => b.x + b.w), ...sections.map(s => s.x + s.w)) + 220;
  const sectionOf = home => sections.find(x => x.label.toLowerCase() === home.toLowerCase());
  // a section holds its cards where they really are: your place wins over the computed one
  const keep = (s, c, key) => {
    const moved = store.model.layout.cards?.[key];
    if (moved) [c.x, c.y] = moved;
    if (!s || (moved && (c.x < s.x || c.y < s.y || c.x > s.x + s.w || c.y > s.y + s.h))) return; // dragged out: it no longer stretches it
    const g = grown.get(s.id) || { w: s.w, h: s.h };
    grown.set(s.id, { w: Math.max(g.w, c.x + c.w + GAP - s.x), h: Math.max(g.h, c.y + c.h + GAP - s.y) });
  };
  // the team is a tree: who is under whom runs downwards, the coach and the counselor sit beside
  const roles = list.filter(b => b.group === 'Team' && b.place), ruled = new Set(roles.flatMap(r => r.rules)), team = roles[0]?.home ? sectionOf(roles[0].home) : null, at = team || { x: spare, y: 0, w: 1150 };
  const mid = at.x + at.w / 2 - W / 2;
  let y = at.y + 48;
  for (const role of roles.filter(r => r.place === 'main')) {
    const rules = role.rules.map(byId).filter(Boolean), card = { x: mid, y, w: W, h: height(rules.length), home: role.home, title: shown(role), rows: rules, role };
    cards.set(role.id, card);
    keep(team, card, role.id);
    y += card.h + GAP;
  }
  for (const role of roles.filter(r => r.place !== 'main')) {
    const boss = cards.get('role:' + (role.under || 'CEO'));
    if (!boss) continue;
    const card = { x: mid + (role.place === 'left' ? -1 : 1) * (W + 3 * GAP), y: boss.y, w: W, h: height(0), home: role.home, title: shown(role), rows: [], role };
    cards.set(role.id, card);
    keep(team, card, role.id);
  }
  for (const b of list) {
    if (!b.home || b.group === 'Team' || ruled.has(b.id) || cards.has(b.group)) continue;
    const s = sectionOf(b.home), rows = list.filter(x => x.group === b.group).sort((a, c) => (a.head || '').localeCompare(c.head || ''));
    const to = next.get(b.home) || (s ? { x: s.x + s.w, y: s.y + GAP } : { x: spare, y: 0 });
    const card = { x: to.x, y: to.y, w: W, h: height(lines(rows)), home: b.home, title: b.group.replace('Fix pits: ', ''), rows };
    cards.set(b.group, card);
    next.set(b.home, { x: to.x + W + GAP, y: to.y });
    if (!s) spare = to.x + W + GAP;
    keep(s, card, b.group);
  }
  return grown;
};

// the agentic flow, always on screen: Kit sets up the team, the team runs the loop, Fix repairs it; inside the team, who runs whom
const wires = (w, sections) => {
  // `down` says the curve leaves and arrives vertically; the head points the way it travels, whichever that is
  const arrow = (x1, y1, x2, y2, label, down = Math.abs(y2 - y1) > Math.abs(x2 - x1)) => {
    const back = down ? (y2 >= y1 ? -12 : 12) : (x2 >= x1 ? -12 : 12), head = down ? [x2 - 7, y2 + back, x2 + 7, y2 + back] : [x2 + back, y2 - 7, x2 + back, y2 + 7];
    const bend = down ? `C${x1},${(y1 + y2) / 2} ${x2},${(y1 + y2) / 2}` : `C${(x1 + x2) / 2},${y1} ${(x1 + x2) / 2},${y2}`;
    w.append(svgEl('path', { class: 'edge', d: `M${x1},${y1} ${bend} ${x2},${y2}` }), svgEl('polygon', { points: [x2, y2, ...head].join(','), fill: 'var(--acc)' }));
    if (label) w.append(svgEl('text', { class: 'step', x: (x1 + x2) / 2 + 10, y: (y1 + y2) / 2 + 4 }, label));
  };
  // from the side of one card that faces the other, wherever you put them
  const join = (a, b, label) => {
    if (b.y >= a.y + a.h) return arrow(a.x + a.w / 2, a.y + a.h, b.x + b.w / 2, b.y, label, true);
    if (a.y >= b.y + b.h) return arrow(a.x + a.w / 2, a.y, b.x + b.w / 2, b.y + b.h, label, true);
    const right = b.x > a.x;
    arrow(right ? a.x + a.w : a.x, a.y + 16, right ? b.x : b.x + b.w, b.y + 16, label, false);
  };
  const spine = SPINE.map(id => sections.find(s => s.id === id));
  const team = spine[1];
  ['sets up', 'runs', 'breaks go to'].forEach((label, i) => {
    const a = spine[i], b = spine[i + 1];
    if (!a || !b || !team) return;
    const x = team.x + team.w / 2;
    if (b.y > a.y + a.h) arrow(x, a.y + a.h, x, b.y, label);
  });
  for (const c of cards.values()) {
    if (!c.role) continue;
    const boss = c.role.under && cards.get('role:' + c.role.under);
    if (c.role.place === 'main' && boss) join(boss, c, 'leads');
    if (c.role.place === 'right' && boss) join(c, boss, '');
    if (c.role.place === 'left') { const ceo = cards.get('role:CEO'); if (ceo && ceo !== c) join(c, ceo, ''); }
  }
};

export const drawLayer = (w, sections, open) => {
  wires(w, sections);
  const row = (c, b, i) => {
    const n = openOn(b.id).length, at = c.y + 38 + i * 24, label = b.outcome.replace(/_/g, ' ') + (b.repos?.length ? ` · ${b.repos.length}` : '') + (n ? ` 💬${n}` : '');
    const told = [`${b.level}: ${b.outcome} :- ${b.when}, ${b.then}.`, b.repos?.length ? 'repos: ' + b.repos.join(', ') : '', b.sensor, b.repos ? '' : b.seen ? `last log ${b.seen.at} (${b.seen.rows})` : 'never logged', b.method ? 'bound to ' + b.method : ''].filter(Boolean).join('\n');
    const g = svgEl('g', { class: 'row ' + b.level, role: 'button', tabindex: 0, 'data-b': b.id, 'aria-label': told });
    g.append(svgEl('title', {}, told), svgEl('rect', { class: 'pill', x: c.x + 8, y: at, width: W - 16, height: 21, rx: 6 }), svgEl('circle', { cx: c.x + 19, cy: at + 10.5, r: 4 }),
      svgEl('text', { class: 'sub', x: c.x + 30, y: at + 15 }, label.length > 30 ? label.slice(0, 29) + '…' : label));
    g.addEventListener('keydown', e => { if (e.key === 'Enter') open(b.id); });
    return g;
  };
  for (const [key, c] of cards) {
    const card = svgEl('g', { class: 'mc beh' + (c.role ? ' role ' + c.role.level : '') + (store.node === key ? ' picked' : ''), 'data-card': key, tabindex: 0, role: 'button', 'aria-label': 'Edit ' + c.title }), n = openOn(key).length;
    card.append(svgEl('rect', { class: 'box', x: c.x, y: c.y, width: c.w, height: c.h, rx: 12 }), svgEl('text', { class: 'name', x: c.x + 14, y: c.y + 26 }, c.title + (n ? ` 💬${n}` : '')));
    card.addEventListener('keydown', e => { if (e.key === 'Enter' && e.target === card) open(key); });
    if (c.role) card.append(svgEl('title', {}, `${c.role.level}: ${c.title}${c.role.sensor ? '\n' + c.role.sensor : '\nnothing checks this role'}`));
    let line = 0, head = '';
    for (const b of c.rows) {
      if (b.head && b.head !== head) { head = b.head; card.append(svgEl('text', { class: 'group-head', x: c.x + 12, y: c.y + 38 + line++ * 24 + 17 }, head.toUpperCase())); }
      card.append(row(c, b, line++));
    }
    w.append(paint(card, 'card:' + key));
  }
  hot = null;
  w.onpointerover = w.onfocusin = e => point(w, e.target);
  w.onpointerleave = w.onfocusout = () => point(w, null);
};

// a link is on screen only while one of its two ends is under the pointer or has focus
const point = (w, target) => {
  const b = target?.closest?.('[data-b]')?.dataset.b, m = target?.dataset?.m, next = b ? 'b:' + b : m ? 'm:' + m : null;
  if (next === hot) return;
  hot = next;
  w.querySelectorAll('.bind').forEach(x => x.remove());
  for (const one of list.filter(x => x.method && (x.id === b || x.method === m))) {
    const from = w.querySelector(`[data-b="${CSS.escape(one.id)}"] .pill`), to = w.querySelector(`.pill[data-m="${CSS.escape(one.method)}"]`);
    if (!from || !to) continue;
    const a = from.getBBox(), t = to.getBBox(), y1 = a.y + a.height / 2, y2 = t.y + t.height / 2;
    w.append(svgEl('path', { class: 'bind', d: `M${a.x},${y1} C${a.x - 120},${y1} ${t.x + t.width + 120},${y2} ${t.x + t.width},${y2}` }));
  }
};
