// The context map: every word and rule, coloured by what can actually be shown for it. Read only.
import { q, node, svgEl, store } from './store.js';

const LEVELS = [['hooked', 'a hook runs its script'], ['observed', 'a program can see it'], ['written', 'words only'], ['broken', 'evidence missing from the code']];
const off = new Set();
let data = null;
export const concept = id => data?.concepts.find(c => c.id === id);
export const loadContext = async () => {
  try { data = await (await fetch('/context')).json(); } catch { data ||= null; }
  return data;
};
export async function drawContext(go) {
  const page = q('#concepts');
  if (!data) { page.replaceChildren(node('p', 'src', 'Loading')); if (!await loadContext()) return page.replaceChildren(node('p', 'src', 'Not available offline.')); }
  const head = node('div', 'levels');
  for (const [level, meaning] of LEVELS) {
    const n = data.concepts.filter(c => c.level === level).length;
    const b = node('span', 'level ' + level, `${n} ${level}`, () => { off.has(level) ? off.delete(level) : off.add(level); drawContext(go); });
    b.title = meaning;
    b.setAttribute('aria-pressed', !off.has(level));
    head.append(b);
  }
  const picked = concept(store.concept), near = new Set(picked ? [picked.id, ...picked.related, ...data.concepts.filter(c => c.related.includes(picked.id)).map(c => c.id)] : []);
  const board = node('div', 'cmap'), groups = {};
  for (const c of data.concepts) (groups[c.section] ||= []).push(c);
  for (const [section, list] of Object.entries(groups)) {
    const shown = list.filter(c => !off.has(c.level));
    if (!shown.length) continue;
    const column = node('section', 'cgroup');
    column.append(node('h3', '', `${section} ${shown.length}`));
    for (const c of shown) {
      const b = node('span', `concept ${c.level}` + (c.id === store.concept ? ' on' : '') + (picked && !near.has(c.id) ? ' far' : ''), c.kind === 'fence' ? c.name.replace(/^skills\//, '') : c.name, () => go('c:' + c.id));
      b.dataset.c = c.id;
      b.title = `${c.level}: ${c.definition || c.evidence || c.name}`;
      column.append(b);
    }
    board.append(column);
  }
  const lines = svgEl('svg', { id: 'clines', 'aria-hidden': 'true' });
  board.append(lines);
  const top = page.scrollTop;
  page.replaceChildren(node('h2', '', 'Context map'), node('p', 'src', `${data.concepts.length} words, roles, rules and gate fences. Hooks registered: ${data.hooks.join(', ') || 'none'}.`), head, board);
  page.scrollTop = top;
  if (!picked) return;
  const base = board.getBoundingClientRect(), at = id => board.querySelector(`[data-c="${CSS.escape(id)}"]`)?.getBoundingClientRect(), from = at(picked.id);
  lines.setAttribute('width', board.scrollWidth);
  lines.setAttribute('height', board.scrollHeight);
  for (const id of near) {
    const to = id !== picked.id && at(id);
    if (!to || !from) continue;
    const right = to.left > from.left, x1 = (right ? from.right : from.left) - base.left, x2 = (right ? to.left : to.right) - base.left;
    const y1 = from.top + from.height / 2 - base.top, y2 = to.top + to.height / 2 - base.top, bend = (right ? 1 : -1) * 60;
    lines.append(svgEl('path', { d: `M${x1},${y1} C${x1 + bend},${y1} ${x2 - bend},${y2} ${x2},${y2}` }));
  }
}
export function conceptPanel(go) {
  const c = concept(store.concept), part = (label, kids) => { const d = node('div', 'chips'); d.append(node('span', 'lab', label), ...(kids.length ? kids : [node('span', 'none', 'nothing')])); return d; };
  const meaning = { hooked: 'A registered hook runs the script named as evidence. That is not proof the hook covers this whole idea.', observed: 'The evidence exists in the code. Nothing stops a breach.', written: 'Words only. No program checks it.', broken: 'It claims evidence that is not in the code.' };
  return [node('h2', '', c.name), node('p', 'src', `${c.kind} · ${c.section}`), node('span', 'level ' + c.level, c.level), node('p', 'src', meaning[c.level]),
    c.definition ? node('p', '', c.definition) : null, c.avoid ? node('p', 'src', 'Avoid: ' + c.avoid) : null,
    part('evidence', c.evidence ? [node('span', 'code', c.evidence)] : []), c.note ? node('p', 'src', c.note) : null,
    part('related', c.related.map(concept).filter(Boolean).map(x => node('span', 'chip', x.name, () => go('c:' + x.id)))),
    part('named by', data.concepts.filter(x => x.related.includes(c.id)).map(x => node('span', 'chip', x.name, () => go('c:' + x.id)))),
    part('used in methods', c.used_in.map(k => node('span', 'chip', k.replace('--', ' / '), () => go('m:' + k)))),
    part('contracts', c.contracts.map(x => node('span', 'chip', x)))].filter(Boolean);
}
