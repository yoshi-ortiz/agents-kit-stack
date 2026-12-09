// "You sketch, it accommodates": your sections stay in your order and place, your items in theirs. Only edges are
// aligned to the grid, each section fits what it holds, and overlaps are pushed apart. One command, so one Undo.
import { store, send } from './store.js';

const PAD = 40, GAP = 40, HEAD = 56, G = 20;
const snap = v => Math.round(v / G) * G;
const over = (a, b) => a.x < b.x + b.w + GAP && b.x < a.x + a.w + GAP && a.y < b.y + b.h + GAP && b.y < a.y + a.h + GAP;
// keep reading order; push each later box the shortest way (right or down) out of the ones already settled
const separate = boxes => {
  const done = [];
  for (const b of [...boxes].sort((a, c) => a.y - c.y || a.x - c.x)) {
    for (let hit = done.find(o => over(o, b)); hit; hit = done.find(o => over(o, b))) {
      const right = snap(hit.x + hit.w + GAP) - b.x, down = snap(hit.y + hit.h + GAP) - b.y;
      right < down ? b.x += Math.max(G, right) : b.y += Math.max(G, down);
    }
    done.push(b);
  }
};

export const tidy = (items, then) => {
  const sections = store.model.layout.shapes.filter(s => s.kind === 'section').map(s => ({ id: s.id, label: s.label, x: s.x, y: s.y, w: s.w, h: s.h, area: s.w * s.h, kids: [] }));
  const middle = b => [b.x + b.w / 2, b.y + b.h / 2];
  const within = (s, b) => { const [x, y] = middle(b); return x >= s.x && x <= s.x + s.w && y >= s.y && y <= s.y + s.h; };
  const smallest = list => list.sort((a, b) => a.area - b.area)[0];
  // the tree you drew: a section inside a bigger one belongs to it, a card to the smallest section around it
  for (const s of sections) s.parent = smallest(sections.filter(o => o.area > s.area && within(o, s)));
  const top = sections.filter(s => !s.parent), loose = [];
  for (const s of sections) s.parent?.kids.push(s);
  for (const item of items) {
    const placed = item.runbook || store.model.layout.cards?.[item.key];
    const home = !placed && item.home && sections.find(s => s.label.toLowerCase() === item.home.toLowerCase());
    const to = home || smallest(sections.filter(s => within(s, item)));
    if (to) to.kids.push({ ...item }); else loose.push(item);
  }
  // inside out: what a section holds is neatened first, then it is sized around it
  const fit = s => {
    for (const k of s.kids) if (k.kids) fit(k);
    for (const k of s.kids) { k.dx = Math.max(PAD, snap(k.x - s.x)); k.dy = Math.max(HEAD, snap(k.y - s.y)); }
    if (!s.kids.length) return;
    const rel = s.kids.map(k => ({ k, x: k.dx, y: k.dy, w: k.w, h: k.h }));
    separate(rel);
    const ox = Math.min(...rel.map(r => r.x)) - PAD, oy = Math.min(...rel.map(r => r.y)) - HEAD;
    for (const r of rel) { r.k.dx = r.x - ox; r.k.dy = r.y - oy; }
    s.w = snap(Math.max(...rel.map(r => r.x - ox + r.w)) + PAD);
    s.h = snap(Math.max(...rel.map(r => r.y - oy + r.h)) + PAD);
  };
  for (const s of top) { fit(s); s.x = snap(s.x); s.y = snap(s.y); }
  separate(top);
  const boxes = [], flat = [];
  const settle = s => {
    boxes.push({ id: s.id, x: s.x, y: s.y, w: snap(s.w), h: snap(s.h) });
    for (const k of s.kids) {
      k.x = s.x + k.dx; k.y = s.y + k.dy;
      k.kids ? settle(k) : flat.push(k);
    }
  };
  top.forEach(settle);
  const all = [...flat, ...loose.map(i => ({ ...i, x: snap(i.x), y: snap(i.y) }))];
  send([['arrange', { sections: boxes, runbooks: all.filter(i => i.runbook).map(i => ({ runbook: i.key, x: i.x, y: i.y })), cards: all.filter(i => !i.runbook).map(i => ({ card: i.key, x: i.x, y: i.y })) }]], then);
};
