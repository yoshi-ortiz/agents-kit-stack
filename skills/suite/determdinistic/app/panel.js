// The side panel for anything on the map: edit its fields (each change is one command) and leave tagged comments.
import { q, node, store, method, methods, bookOf, send } from './store.js';
import { colorPanel } from './paint.js';

let notes = [];
export const openOn = target => notes.filter(c => c.target === target);
export const allNotes = () => notes;
export const loadNotes = async () => { try { notes = await (await fetch('/comments')).json(); } catch {} };

const field = (label, value, save, options) => {
  const wrap = node('label', 'field'), i = document.createElement(options ? 'select' : 'input');
  if (options) i.append(...options.map(([v, t]) => new Option(t, v)));
  i.value = value;
  i.onchange = () => save(i.value);
  wrap.append(node('span', 'lab', label), i);
  return wrap;
};

const comments = (target, redraw) => {
  const box = node('div', 'notes'), input = document.createElement('input');
  input.placeholder = 'Comment. Add #agent to send it to the agent';
  input.setAttribute('aria-label', 'New comment on ' + target);
  const post = (cmd, args) => send([[cmd, args]], async () => { await loadNotes(); redraw(); });
  const submit = () => { const text = input.value.trim(); if (!text) return; input.value = ''; input.blur(); post('comment', { target, text }); };
  input.onkeydown = e => { if (e.key === 'Enter') submit(); };
  box.append(node('span', 'lab', 'comments'), ...openOn(target).map(c => {
    const line = node('div', 'note-line');
    line.append(node('span', '', `${c.text} · ${c.author}`), node('span', 'chip', 'Resolve', () => post('resolve_comment', { id: c.id })));
    return line;
  }), input, node('span', 'chip', 'Add comment', submit));
  return box;
};

// what a map key is, and which table row holds its words
const parts = (key, redraw) => {
  const rows = store.behaviors.behaviors, edit = (table, row, name) => value => send([['edit_row', { table, key: row, field: name, value }]], redraw);
  if (key.startsWith('block:')) {
    const one = (store.behaviors.blocks || []).find(x => 'block:' + x.id === key);
    if (!one) return [node('p', 'src', 'This block was removed.')];
    const f = (label, name, options) => field(label, one[name], value => send([['edit_row', { table: 'blocks', key: one.id, field: name, value }]], redraw), options);
    const name = id => store.behaviors.blocks.find(x => x.id === id)?.name || id;
    return [node('h2', '', one.name), node('p', 'src', one.kind + ' · drag its dot onto a block or method to connect'), f('name', 'name'), f('kind', 'kind', ['entity', 'noul', 'spec', 'gate'].map(k => [k, k])), f(one.kind === 'gate' ? 'condition' : 'text', 'text'),
      ...one.to.split(' ').filter(Boolean).map(to => node('span', 'chip', 'Disconnect ' + name(to), () => send([['wire', { id: one.id, to }]], redraw))),
      node('span', 'chip', 'Delete (Undo brings it back)', () => send([['delete_row', { table: 'blocks', key: one.id }]], () => redraw('map')))];
  }
  const b = rows.find(x => x.id === key);
  if (!b) {
    const own = rows.filter(x => x.group === key);
    const head = [node('h2', '', key.replace('Fix pits: ', '')), ...own.map(x => node('span', 'part', x.outcome.replace(/_/g, ' '), () => redraw('n:' + x.id)))];
    if (!own.length) return head;
    const table = own[0].id.startsWith('domain:') ? 'domains' : 'behaviors', what = table === 'domains' ? 'craft' : 'behavior id';
    const add = field('add a ' + what + ' (Enter)', '', value => value.trim() && send([['add_row', { table, key: value.trim(), group: key }]], () => redraw('n:' + (table === 'domains' ? 'domain:' : '') + value.trim())));
    return [...head, add];
  }
  const head = [node('h2', '', b.outcome.replace(/_/g, ' ')), node('span', 'level ' + b.level, b.level), node('p', 'src', `${b.outcome} :- ${b.when}, ${b.then}.`)];
  const remove = table => node('span', 'chip', 'Delete (Undo brings it back)', () => send([['delete_row', { table, key: table === 'domains' ? b.outcome : b.id }]], () => redraw('map')));
  if (key.startsWith('domain:')) {
    const f = (label, name, value) => field(label, value, edit('domains', b.outcome, name));
    return [...head, f('sector', 'sector', b.group), f('craft', 'craft', b.outcome), f('repo files that mark it', 'convention', b.convention), f('stack manifests', 'manifests', b.manifests),
      node('p', 'src', b.repos.length ? 'Repos: ' + b.repos.join(', ') : 'No local repo matches.'), remove('domains')];
  }
  if (key.startsWith('role:')) {
    const f = (label, name, value, options) => field(label, value, edit('team', b.role, name), options);
    return [...head, f('name', 'label', b.outcome), f('under', 'under', b.under, [['', 'nobody'], ...rows.filter(x => x.place).map(x => [x.role, x.outcome])]),
      f('place', 'place', b.place, [['main', 'in the chain'], ['left', 'beside, left'], ['right', 'beside, right']]), f('babysitting rules (ids)', 'rules', b.rules.join(' '))];
  }
  const f = (label, name, options) => field(label, b[name], edit('behaviors', b.id, name), options);
  return [...head, f('outcome', 'outcome'), f('when', 'when'), f('then', 'then'),
    f('method', 'method', [['', 'not linked'], ...methods().map(m => [m.key, `${bookOf(m.key).title} / ${m.name}`])]),
    node('p', 'src', b.sensor || 'no sensor'), node('p', 'src', b.seen ? `last log ${b.seen.at} (${b.seen.rows})` : 'never logged'), remove('behaviors')];
};

// what on the board a panel key paints
const paintKey = key => key.startsWith('shape:') || key.startsWith('block:') ? key : key.startsWith('domain:') || (!key.startsWith('role:') && store.behaviors.behaviors.some(b => b.id === key)) ? '' : 'card:' + key;

export function drawPanel(go) {
  const side = q('#side'), redraw = to => typeof to === 'string' ? go(to) : go(location.hash ? decodeURIComponent(location.hash.slice(1)) : 'map');
  // never rebuild under the cursor: a redraw while you type would throw the text away
  if (side.contains(document.activeElement) && /INPUT|SELECT|TEXTAREA/.test(document.activeElement.tagName)) return;
  side.querySelector('.notes')?.remove();
  side.querySelector('.paint')?.remove();
  if (store.node.startsWith('shape:')) {
    const s = store.model.layout.shapes.find(x => 'shape:' + x.id === store.node);
    side.dataset.key = '';
    return side.replaceChildren(...(s ? [node('h2', '', s.kind === 'ink' ? 'Drawing' : s.label || s.kind), node('p', 'src', s.kind), colorPanel(store.node, redraw)] : []));
  }
  if (store.node) {
    side.dataset.key = '';
    side.replaceChildren(...parts(store.node, redraw), ...(paintKey(store.node) ? [colorPanel(paintKey(store.node), redraw)] : []), comments(store.node, redraw));
  } else {
    const target = store.selected && method(store.selected) ? store.selected : store.book;
    if (store.book) side.append(colorPanel('r:' + store.book, redraw));
    if (target) side.append(comments(target, redraw));
  }
}
