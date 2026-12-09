// Step-through navigation: the overview, then each section top to bottom. The camera flies, like slides on one canvas.
import { q, node } from './store.js';

let stops = [], at = 0, fly;
export const initTour = flyTo => {
  fly = flyTo;
  addEventListener('keydown', e => {
    if (q('#app').dataset.mode !== 'map' || e.metaKey || e.ctrlKey || e.target.closest?.('input,textarea,select')) return;
    const step = e.key === 'PageDown' || e.key === ']' ? 1 : e.key === 'PageUp' || e.key === '[' ? -1 : 0;
    if (step) { e.preventDefault(); goStop(at + step); }
  });
};
export const goStop = i => {
  if (!stops.length) return;
  at = (i + stops.length) % stops.length;
  fly(stops[at].box);
  draw();
};
const draw = () => {
  const bar = q('#tour'), button = (label, name, act) => { const b = node('span', '', label, act); b.setAttribute('aria-label', name); b.title = name; return b; };
  bar.replaceChildren(button('‹', 'Previous stop ([)', () => goStop(at - 1)),
    ...stops.map((s, i) => { const b = node('span', '', s.name, () => goStop(i)); b.setAttribute('aria-pressed', i === at); return b; }),
    button('›', 'Next stop (])', () => goStop(at + 1)));
};
export const setStops = list => { stops = list; at = Math.min(at, Math.max(0, list.length - 1)); draw(); };
