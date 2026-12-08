// One model, one way to change it. Views subscribe; nothing reloads the page.
export const q = s => document.querySelector(s);
export const node = (tag, cls, text, act) => {
  const e = document.createElement(act ? 'button' : tag);
  if (cls) e.className = cls;
  if (text !== undefined) e.textContent = text;
  if (act) { e.type = 'button'; e.onclick = act; }
  return e;
};
export const svgEl = (name, attrs = {}, text) => {
  const e = document.createElementNS('http://www.w3.org/2000/svg', name);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
  if (text !== undefined) e.textContent = text;
  return e;
};
export const slug = n => n.toLowerCase().replace(/[^\p{L}\p{N}_\s-]/gu, '').trim().replace(/\s+/g, '-');
export const store = { model: { runbooks: [], layout: { pos: {}, flow: [], shapes: [] }, docs: [] }, selected: '', book: '', doc: '', concept: '', online: true };
const listeners = [];
export const subscribe = fn => listeners.push(fn);
const setModel = m => { store.model = m; listeners.forEach(fn => fn()); };
export const runbook = key => store.model.runbooks.find(r => r.key === key);
export const methods = () => store.model.runbooks.flatMap(r => r.methods);
export const method = key => methods().find(m => m.key === key);
export const bookOf = key => runbook(key.split('--')[0]);
// a gate is hard when its code is complete; nothing here claims a hook runs it
export const gaps = m => m.recipe ? [[m.trigger, 'no trigger'], [/\b(stop|proceed)\s*\(/.test(m.recipe), 'no stop or proceed'], [/\b(hand_to|proceed)\s*\(\s*["']/.test(m.recipe), 'no named hand-off']].filter(([ok]) => !ok).map(x => x[1]) : ['no reciPY'];
export const tell = (text, confirm) => {
  const box = q('#msg');
  box.hidden = !text;
  box.replaceChildren(node('span', '', text || ''));
  if (confirm) box.append(node('span', '', 'Delete', () => { box.hidden = true; confirm(); }), node('span', '', 'Cancel', () => { box.hidden = true; }));
};
export const load = async () => {
  try {
    const r = await fetch('/model');
    store.online = !r.headers.get('x-from-cache');
    setModel(await r.json());
  } catch { store.online = false; }
  q('#offline').hidden = store.online;
};
// edits run one after another, each on the revisions the one before returned
let queue = Promise.resolve();
export const send = (list, then) => queue = queue.then(async () => {
  for (const [cmd, args = {}] of list) {
    const base = cmd === 'undo' || cmd === 'redo' ? {} : Object.fromEntries(store.model.runbooks.map(r => [r.file, r.rev]));
    let out;
    try { out = await (await fetch('/cmd', { method: 'POST', body: JSON.stringify({ cmd, args, base }) })).json(); }
    catch { tell('Not changed: the editor server is not running.'); return false; }
    setModel(out.model);
    if (!out.ok) { tell('Not changed: ' + out.reason); return false; }
  }
  tell('');
  if (then) then(); // only now does the model hold the new names
  return true;
});
