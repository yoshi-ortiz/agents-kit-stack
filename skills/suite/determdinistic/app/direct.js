// Direct manipulation on the map: resize handles, the live name box, the connect dot and the status line.
import { q, node, svgEl, store } from './store.js';

export const HANDLES = ['nw', 'n', 'ne', 'e', 'se', 's', 'sw', 'w'];
const corner = (h, b) => ({ x: b.x + (h.includes('w') ? 0 : h.includes('e') ? b.w : b.w / 2) - 7, y: b.y + (h.includes('n') ? 0 : h.includes('s') ? b.h : b.h / 2) - 7 });
export const handles = (s, size) => HANDLES.map(h => svgEl('rect', { class: 'handle ' + h, ...corner(h, { ...s, w: size.w, h: size.h }), width: 14, height: 14, rx: 3, 'data-h': h, 'data-grip': s.id }));
export const placeHandles = (g, b) => g.querySelectorAll('.handle').forEach(r => { for (const [k, v] of Object.entries(corner(r.dataset.h, b))) r.setAttribute(k, v); });
// the new box when handle h is dragged by dx, dy; the opposite side stays put, or with `middle` (Alt) mirrors it
export const resized = (s, h, dx, dy, snap, middle) => {
  const axis = (at, size, low, high, d, min) => {
    if (!h.includes(low) && !h.includes(high)) return [at, size];
    const grow = h.includes(high) ? d : -d;
    const next = Math.max(min, snap(size + grow * (middle ? 2 : 1)));
    return [middle ? at - (next - size) / 2 : h.includes(low) ? at + size - next : at, next];
  };
  const [x, w] = axis(s.x, s.w, 'w', 'e', dx, 120), [y, tall] = axis(s.y, s.h, 'n', 's', dy, 80);
  return { x, y, w, h: tall };
};

export const state = (text, ms) => {
  const line = q('#state');
  clearTimeout(line.timer);
  line.textContent = text;
  line.hidden = !text;
  if (ms) line.timer = setTimeout(() => { line.hidden = true; }, ms);
};

// one name box, laid over the words it renames; the words change as you type
export const ask = (x, y, value, done, words) => {
  const i = document.createElement('input'), r = q('#map').getBoundingClientRect(), before = words?.textContent;
  i.id = 'ask-name'; i.value = value; i.setAttribute('aria-label', 'Name');
  const at = words?.getBoundingClientRect();
  i.style.left = Math.max(8, (at ? at.left - 6 : x) - r.left) + 'px';
  i.style.top = Math.max(8, (at ? at.top - 6 : y) - r.top) + 'px';
  if (at) i.style.minWidth = Math.max(180, at.width + 40) + 'px';
  let over = false;
  const end = ok => {
    if (over) return;
    over = true;
    const v = i.value.trim();
    i.remove();
    if (ok && v && v !== value) return done(v);
    if (words) words.textContent = before;
    state('');
  };
  i.oninput = () => { if (words) words.textContent = i.value; };
  i.onkeydown = e => {
    e.stopPropagation();
    if (e.key === 'Enter' && !e.isComposing && e.keyCode !== 229) end(true); // an input method's own Enter is not ours
    if (e.key === 'Escape') end(false);
  };
  i.onblur = () => end(true);
  q('#map').append(i); i.focus(); i.select();
  state('Renaming: Enter saves, Escape cancels');
};

// the drawn words under the pointer; labels do not take pointer events, so ask the geometry
export const wordsAt = (world, x, y, selector) => [...world.querySelectorAll(selector)].find(t => {
  const b = t.getBoundingClientRect();
  return x >= b.left - 6 && x <= b.right + 6 && y >= b.top - 5 && y <= b.bottom + 5;
});

// a dot on whatever can start a link, while the pointer is on it
export const showDot = (world, target) => {
  if (target?.closest?.('.dot')) return;
  const m = target?.dataset?.m, b = target?.closest?.('[data-b]')?.dataset.b, pill = m ? target : b ? target.closest('[data-b]').querySelector('.pill') : null;
  world.querySelector('.dot')?.remove();
  if (!pill || (b && (b.includes(':') || !store.behaviors.behaviors.some(x => x.id === b)))) return;
  const box = pill.getBBox();
  world.append(svgEl('circle', { class: 'dot', cx: m ? box.x + box.width : box.x, cy: box.y + box.height / 2, r: 9, ...(m ? { 'data-link': m } : { 'data-bindfrom': b }) }));
};
