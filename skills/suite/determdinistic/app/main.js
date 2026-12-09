// The workbench: routing with Back and Forward, the building blocks, the audit, live updates and offline.
import { q, node, store, subscribe, load, send, method, methods, runbook, bookOf, gaps, onRefresh } from './store.js';
import { initMap, drawMap, drawToc, reveal, setGrid, clearPicked, refreshLayer, insertBlock, ghostBlock } from './map.js';
import { palette } from './palette.js';
import { initReview } from './review.js';
import { initAgent } from './agent.js';
import { drawInspector } from './inspector.js';
import { drawPanel } from './panel.js';
import { showBlocks } from './blocks.js';
import { drawBehaviors } from './behaviors.js';
import { drawContext, loadContext, concept } from './context.js';

const app = q('#app');
let canvas = 'map';
const here = () => decodeURIComponent(location.hash.slice(1));
const show = (h, was, quiet) => {
  const isM = h.startsWith('m:') && method(h.slice(2)), isR = h.startsWith('r:') && runbook(h.slice(2));
  const isD = h.startsWith('d:') && store.model.docs.some(d => d.path === h.slice(2));
  store.doc = isD ? h.slice(2) : '';
  const isC = h.startsWith('c:') && h.slice(2);
  store.concept = isC || '';
  store.node = h.startsWith('n:') ? h.slice(2) : '';
  const mode = store.node ? 'map' : h === 'behaviors' ? 'behaviors' : h === 'context' || isC ? 'context' : h === 'blocks' ? 'blocks' : h === 'map' ? 'map' : isM || isR || isD ? (was && was !== 'context' ? was : canvas === 'context' ? 'map' : canvas) : 'report';
  app.dataset.mode = mode;
  if (mode !== 'report' && mode !== 'behaviors') canvas = mode;
  store.selected = isM ? isM.key : '';
  store.book = isR ? isR.key : '';
  const book = isM ? bookOf(isM.key) : isR;
  q('#crumbs').replaceChildren(...[book && node('span', 'crumb', book.title, () => go('r:' + book.key)), isM && node('span', 'sep', '/'), isM && node('span', 'crumb', isM.name, () => go(h))].filter(Boolean));
  document.querySelectorAll('[data-go]').forEach(x => x.toggleAttribute('aria-current', x.dataset.go === (mode === 'report' ? '' : mode)));
  render();
  if (mode === 'map' && book && !quiet) reveal(book.key); // a click on the board never moves the camera
};
export const go = (h, opts = {}) => {
  const moved = here() !== h;
  show(h, undefined, opts.quiet);
  if (moved) history.pushState({ mode: app.dataset.mode }, '', h ? '#' + encodeURIComponent(h) : location.pathname);
};

const group = (title, kids, open) => { const d = node('details', 'group'); d.append(node('summary', '', title), ...kids); d.open = !!open; return d; };
const item = (label, to, title) => { const b = node('span', 'item', label, to ? () => go(to) : null); b.title = title || label; return b; };
const docsOf = kind => store.model.docs.filter(d => d.kind === kind);
const blockGroups = () => {
  const all = methods(), nouls = [['Trigger', 'trigger'], ['Done when', 'done']];
  const hard = all.filter(m => !gaps(m).length), open = all.filter(m => gaps(m).length);
  return [
    group('Nouls ' + (all.filter(m => m.trigger).length + all.filter(m => m.done).length), nouls.map(([t, k]) => group(t, all.filter(m => m[k]).map(m => item(m[k], 'm:' + m.key, m.name + ': ' + m[k]))))),
    group('Skills ' + docsOf('skill').length, docsOf('skill').map(d => item(d.name, 'd:' + d.path, d.path))),
    group('Specs ' + docsOf('spec').length, docsOf('spec').map(d => item(d.name, 'd:' + d.path, d.path))),
    group('Runbooks ' + store.model.runbooks.length, store.model.runbooks.map(r => item(r.title, 'r:' + r.key))),
    group('Gates ' + all.length, [group('Hard ' + hard.length, hard.map(m => item(m.name, 'm:' + m.key))), group('Incomplete ' + open.length, open.map(m => item(m.name, 'm:' + m.key, gaps(m).join(', '))))]),
  ];
};
const drawRail = () => {
  q('#rail').replaceChildren(palette(insertBlock, ghostBlock));
};
const report = () => {
  const rows = methods().map(m => ({ m, g: gaps(m), score: !m.trigger + !m.done + (gaps(m).length > 0) + !m.links.length })).sort((a, b) => b.score - a.score);
  const table = document.createElement('table');
  const tr = (cells, tag = 'td') => { const r = table.insertRow(); cells.forEach(c => { const x = document.createElement(tag); x.append(c); r.append(x); }); };
  const mark = (ok, no) => node('span', ok ? 'yes' : 'no', ok ? '✓' : no);
  tr(['Method', 'Runbook', 'Trigger', 'Done when', 'Gate', 'Hand-off'], 'th');
  rows.forEach(({ m, g }) => tr([node('span', '', m.name, () => go('m:' + m.key)), bookOf(m.key).title, mark(m.trigger, 'missing'), mark(m.done, 'missing'), mark(!g.length, g.join(', ')), mark(m.links.length, 'none')]));
  const totals = node('div', 'totals');
  [[store.model.runbooks.length, 'runbooks'], [rows.length, 'methods'], [rows.reduce((n, r) => n + r.m.links.length, 0), 'hand-offs'], [rows.filter(r => r.score).length, 'methods with a gap']].forEach(([n, l]) => { const d = node('div', ''); d.append(node('b', '', String(n)), node('span', '', l)); totals.append(d); });
  const was = q('#report details');
  q('#report').replaceChildren(node('h2', '', 'Spec audit'), totals, group('Building blocks overview', blockGroups(), was && was.open),
    node('p', 'src', `${rows.filter(r => !r.score).length} of ${rows.length} methods pass all four checks. ${rows.filter(r => !r.g.length).length} gates are complete; none is run by a hook.`), table);
};
const render = () => {
  drawRail();
  drawToc();
  q('#undo').disabled = !store.model.undo;
  q('#redo').disabled = !store.model.redo;
  const mode = app.dataset.mode;
  q('#side').hidden = !(store.selected || store.book || store.doc || store.node || (store.concept && concept(store.concept))) || mode === 'report';
  app.classList.toggle('inspecting', !q('#side').hidden);
  if (mode === 'behaviors') { q('#side').hidden = true; drawBehaviors(); }
  else q('#behaviors').dataset.seen = '';
  if (mode === 'report') report();
  if (mode === 'map') drawMap();
  if (mode === 'blocks') showBlocks(go);
  if (mode === 'context') drawContext(go).then(() => { if (store.concept && q('#side').hidden && concept(store.concept)) render(); });
  if (!store.node) drawInspector(go);
  drawPanel(go);
};

q('#back').onclick = () => history.back();
q('#fwd').onclick = () => history.forward();
document.querySelectorAll('[data-go]').forEach(x => { x.onclick = () => go(x.dataset.go); });
addEventListener('popstate', e => show(here(), e.state && e.state.mode));
q('#undo').onclick = () => send([['undo']]);
q('#redo').onclick = () => send([['redo']]);
const find = q('#find');
find.addEventListener('input', () => find.setCustomValidity(''));
find.addEventListener('keydown', e => {
  const t = find.value.trim().toLowerCase();
  if (e.key !== 'Enter' || !t) return;
  const r = store.model.runbooks.find(x => x.title.toLowerCase().includes(t)), m = methods().find(x => x.name.toLowerCase().includes(t));
  find.setCustomValidity(r || m ? '' : 'Nothing matches');
  if (!r && !m) return find.reportValidity();
  go(r ? 'r:' + r.key : 'm:' + m.key);
});
addEventListener('keydown', e => {
  if (e.target.closest && e.target.closest('input,textarea')) return;
  const k = e.key.toLowerCase();
  if ((e.metaKey || e.ctrlKey) && k === 'z') { e.preventDefault(); send([[e.shiftKey ? 'redo' : 'undo']]); }
  if ((e.metaKey || e.ctrlKey) && k === 'k') { e.preventDefault(); find.focus(); }
});
const themes = ['light', 'dark'];
const theme = t => { document.documentElement.dataset.theme = t; q('#theme').textContent = 'Theme: ' + t; try { localStorage.setItem('runbooks-theme', t); } catch {} };
// your system's choice until you pick one
let saved = matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
try { saved = localStorage.getItem('runbooks-theme') || saved; } catch {}
theme(themes.includes(saved) ? saved : 'light');
q('#theme').onclick = () => theme(themes[(themes.indexOf(document.documentElement.dataset.theme) + 1) % 2]);

// Cmd+\ or Shift+\: sidebars as tall as their content, or full height
const compact = on => { app.classList.toggle('compact', on); dispatchEvent(new Event('resize')); try { localStorage.setItem('runbooks-compact', on ? 'on' : 'off'); } catch {} };
try { compact(localStorage.getItem('runbooks-compact') === 'on'); } catch {}
addEventListener('keydown', e => {
  if (e.code !== 'Backslash' || !(e.metaKey || e.ctrlKey || e.shiftKey) || (e.shiftKey && !e.metaKey && !e.ctrlKey && e.target.closest?.('input,textarea'))) return;
  e.preventDefault();
  compact(!app.classList.contains('compact'));
});

initMap(go);
initReview(go, () => drawMap(), refreshLayer);
initAgent(() => drawMap());
onRefresh(refreshLayer);
setGrid();
subscribe(() => {
  if (store.selected && !method(store.selected)) { store.selected = ''; clearPicked(); }
  if (store.book && !runbook(store.book)) store.book = '';
  render();
});
await load();
show(here());
// the server pushes a change and the page redraws in place; live.js reloads it when its own code changes
let seen;
new EventSource('/events').onmessage = e => {
  const now = JSON.parse(e.data);
  const was = seen;
  seen = now;
  if (!was) return;
  if (now.data !== was.data) { loadContext(); load(); }
  if (now.behaviors !== was.behaviors || now.data !== was.data) refreshLayer().then(() => { if (app.dataset.mode === 'behaviors') drawBehaviors(); });
};
if ('serviceWorker' in navigator) navigator.serviceWorker.register('/sw.js');
