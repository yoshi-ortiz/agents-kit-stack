// Insertable blocks: drag one from the palette onto the board, or press it to drop it in the middle.
// Their words and wires are facts in context/blocks.csv; only where they sit belongs to the board.
import { svgEl, node, store } from './store.js';
import { paint } from './paint.js';

export const KINDS = [['entity', 'Entity'], ['noul', 'Noul'], ['runbook', 'Runbook'], ['spec', 'Spec'], ['gate', 'Gate']];
const W = 180, H = 64;
export const blockBoxes = new Map();

export const palette = (insert, preview) => {
  const box = node('div', 'palette');
  box.append(node('h3', '', 'insert'), ...KINDS.map(([kind, label]) => {
    const b = node('span', 'insert ' + kind, label, () => {});
    b.title = 'Drag onto the board, or press to add';
    b.onclick = e => { if (e.detail === 0) insert(kind); }; // keyboard
    b.onpointerdown = down => {
      if (down.button !== 0) return;
      down.preventDefault();
      const stop = new AbortController(), signal = stop.signal, far = e => Math.hypot(e.clientX - down.clientX, e.clientY - down.clientY) > 6;
      const done = () => { stop.abort(); preview(null); };
      addEventListener('pointermove', e => { if (far(e)) preview(kind, e); }, { signal });
      addEventListener('pointerup', up => { done(); insert(kind, far(up) ? up : null); }, { signal });
      addEventListener('pointercancel', done, { signal });
      addEventListener('keydown', e => { if (e.key === 'Escape') done(); }, { signal });
    };
    return b;
  }));
  return box;
};

export const outline = (kind, x, y, W = 180, h = H) => kind === 'gate' ? svgEl('path', { class: 'box', d: `M${x + 18},${y} H${x + W - 18} L${x + W},${y + h / 2} L${x + W - 18},${y + h} H${x + 18} L${x},${y + h / 2} Z` })
  : kind === 'spec' ? svgEl('path', { class: 'box', d: `M${x},${y} H${x + W - 16} L${x + W},${y + 16} V${y + h} H${x} Z` })
    : svgEl('rect', { class: 'box', x, y, width: W, height: h, rx: kind === 'noul' ? H / 2 : 10 });

// a block's own text under its name, wrapped to the card: what you wrote on the sketch stays readable on the board
const wrap = (text, width = 27, max = 4) => {
  const out = [];
  for (const word of String(text || '').split(/\s+/).filter(Boolean)) {
    if (out.length && (out.at(-1) + ' ' + word).length <= width) out[out.length - 1] += ' ' + word; else out.push(word);
  }
  return out.length > max ? [...out.slice(0, max - 1), out[max - 1].slice(0, width - 1) + '…'] : out;
};
const LINE = 12;
export const drawBlocks = (w, picked) => {
  blockBoxes.clear();
  const list = store.behaviors.blocks || [], { cards = {} } = store.model.layout;
  // a block you drop on a runbook card docks under it: drawn from where you put it, nothing written, no logic claimed
  const hosts = [...w.querySelectorAll('[data-r] .box')].map(el => el.getBBox()).map(r => ({ x: r.x, y: r.y, w: r.width, h: r.height, n: 0 }));
  list.forEach((b, i) => {
    let [x, y] = cards['block:' + b.id] || [1640, 540 + i * 90], wide = W, docked = false;
    const host = hosts.find(c => x < c.x + c.w && c.x < x + W && y < c.y + c.h && c.y < y + H);
    if (host) { x = host.x; y = host.y + host.h + 4 + host.n++ * (H + 4); wide = host.w; docked = true; }
    const lines = docked ? [] : wrap(b.text);
    blockBoxes.set(b.id, { x, y, w: wide, h: H + lines.length * LINE, title: b.name, docked, lines });
  });
  // wires between blocks are flow links: always on screen
  for (const b of list) {
    for (const to of (b.to || '').split(' ').filter(Boolean)) {
      const a = blockBoxes.get(b.id), pill = w.querySelector(`.pill[data-m="${CSS.escape(to)}"]`)?.getBBox(), t = blockBoxes.get(to) || (pill && { x: pill.x, y: pill.y, w: pill.width, h: pill.height });
      if (!t) continue;
      const x1 = a.x + a.w, y1 = a.y + a.h / 2, x2 = t.x, y2 = t.y + t.h / 2;
      w.append(svgEl('path', { class: 'edge', d: `M${x1},${y1} C${x1 + 70},${y1} ${x2 - 70},${y2} ${x2},${y2}` }), svgEl('polygon', { points: [x2, y2, x2 - 12, y2 - 7, x2 - 12, y2 + 7].join(','), fill: 'var(--acc)' }));
    }
  }
  for (const b of list) {
    const c = blockBoxes.get(b.id), g = svgEl('g', { class: `mc block ${b.kind}` + (b.text ? '' : ' sketch') + (picked === 'block:' + b.id ? ' picked' : ''), 'data-block': b.id, tabindex: 0, role: 'button', 'aria-label': `${b.kind} ${b.name}` });
    g.append(outline(b.kind, c.x, c.y, c.w, c.h), svgEl('text', { class: 'kind', x: c.x + 24, y: c.y + 22 }, b.kind + (c.docked ? ' · sketch, nothing runs it' : '')), svgEl('text', { class: 'name', x: c.x + 24, y: c.y + 46 }, b.name.length > 19 ? b.name.slice(0, 18) + '…' : b.name),
      ...c.lines.map((line, n) => svgEl('text', { class: 'detail', x: c.x + 24, y: c.y + 62 + n * LINE }, line)),
      svgEl('circle', { class: 'port', cx: c.x + c.w, cy: c.y + c.h / 2, r: 7, 'data-port': b.id }));
    w.append(paint(g, 'block:' + b.id));
  }
};
