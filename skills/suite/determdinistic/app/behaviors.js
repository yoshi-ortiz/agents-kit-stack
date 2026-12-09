// Behaviors: each core outcome as a rule, with its evidence level and last sighting. Words and the bound method are editable.
import { q, node, store, send, methods, bookOf } from './store.js';

const edit = (b, field, size) => {
  const i = document.createElement('input');
  i.value = b[field]; i.size = size; i.setAttribute('aria-label', `${field} of ${b.outcome}`);
  i.onchange = () => send([['set_behavior', { id: b.id, field, value: i.value }]], drawBehaviors).then(ok => { if (!ok) i.value = b[field]; });
  return i;
};
const bound = b => {
  const s = document.createElement('select');
  s.setAttribute('aria-label', 'Method of ' + b.outcome);
  s.append(new Option('not linked', ''), ...methods().map(m => new Option(`${bookOf(m.key).title} / ${m.name}`, m.key)));
  s.value = b.method;
  s.onchange = () => send([['set_behavior', { id: b.id, field: 'method', value: s.value }]], drawBehaviors);
  return s;
};

export async function drawBehaviors() {
  const page = q('#behaviors');
  let data;
  try { data = await (await fetch('/behaviors')).json(); } catch { return page.replaceChildren(node('p', 'src', 'Not available offline.')); }
  const text = JSON.stringify(data) + methods().map(m => m.key).join();
  if (page.dataset.seen === text) return; // unchanged: keep focus, caret and scroll
  page.dataset.seen = text;
  store.behaviors = data;
  const top = page.scrollTop, head = node('div', 'levels');
  for (const level of ['hooked', 'observed', 'written', 'broken']) head.append(node('span', 'level ' + level, `${data.behaviors.filter(b => b.level === level).length} ${level}`));
  const groups = {};
  for (const b of data.behaviors) (groups[b.group] ||= []).push(b);
  const parts = Object.entries(groups).flatMap(([name, list]) => {
    const table = document.createElement('table');
    for (const b of list) {
      const row = table.insertRow(), rule = node('code', '');
      const own = b.method !== undefined;
      if (own) rule.append(edit(b, 'outcome', 28), ' :- ', edit(b, 'when', 34), ', ', edit(b, 'then', 28), '.');
      else rule.textContent = `${b.outcome} :- ${b.when}, ${b.then}.`;
      const seen = b.seen ? `${b.seen.at} (${b.seen.rows})` : b.log ? 'never' : 'no log';
      for (const cell of [node('span', 'level ' + b.level, b.level), rule, node('span', b.seen ? 'yes' : 'no', seen), own ? bound(b) : node('span', 'src', 'derived')]) row.insertCell().append(cell);
      row.title = [b.note, b.sensor, b.log].filter(Boolean).join('\n');
    }
    return [node('h3', '', name), table];
  });
  page.replaceChildren(node('h2', '', 'Behaviors'), node('p', 'src', 'outcome :- when, then. Evidence, rule, last log write, bound method.'), head, ...parts);
  page.scrollTop = top;
}
