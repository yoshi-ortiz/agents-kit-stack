// The selected method: nouls lead in and out, one box holds prose, CSV or reciPY. Typed text survives outside changes.
import { q, node, store, method, methods, runbook, bookOf, gaps, send } from './store.js';
import { concept, conceptPanel } from './context.js';

const MODES = [['text', 'Prose'], ['prompt', 'CSV'], ['recipe', 'reciPY']];
let mode = 'text', draft = null; // {key, mode, was, value}

export function drawInspector(go) {
  const side = q('#side'), m = store.selected && method(store.selected);
  if (!m && store.concept && concept(store.concept)) { side.dataset.key = ''; return side.replaceChildren(...conceptPanel(go)); }
  if (!m && store.doc) {
    if (side.dataset.key === store.doc) return;
    side.dataset.key = store.doc;
    const body = node('pre', '', 'Loading'), path = store.doc;
    body.id = 'doc';
    side.replaceChildren(node('h2', '', path.split('/').pop()), node('p', 'src', path + ' · read only here'), body);
    fetch('/doc?path=' + encodeURIComponent(path)).then(r => r.text()).then(t => { body.textContent = t; }, () => { body.textContent = 'Not available offline.'; });
    return;
  }
  if (!m) {
    const r = store.book && runbook(store.book);
    side.dataset.key = '';
    if (!r) return side.replaceChildren();
    return side.replaceChildren(node('h2', '', r.title), node('p', 'src', r.file), node('span', 'lab', r.methods.length ? 'methods' : 'no methods yet'),
      ...r.methods.map(x => node('span', 'part', x.name, () => go('m:' + x.key))));
  }
  if (draft && (draft.key !== m.key || draft.mode !== mode)) draft = null;
  if (side.contains(document.activeElement) && document.activeElement.tagName === 'TEXTAREA' && side.dataset.key === m.key && !draft) return;
  const typing = side.contains(document.activeElement) && document.activeElement.id === 'prompt' ? document.activeElement.selectionStart : null;
  side.dataset.key = m.key;
  const chips = (label, list) => {
    const d = node('div', 'chips');
    d.append(node('span', 'lab', label), ...(list.length ? list.map(x => node('span', 'chip', x.name, () => go('m:' + x.key))) : [node('span', 'none', 'nothing written')]));
    return d;
  };
  const noul = (label, key) => {
    const wrap = node('div', '');
    const card = node('div', 'part', undefined, () => {
      const area = node('textarea', 'noul');
      area.value = m[key]; area.setAttribute('aria-label', label);
      const ok = node('span', '', 'Save', () => send([['set_noul', { method: m.key, field: label, value: area.value.replace(/\n/g, ' ') }]]));
      area.onkeydown = e => { if (e.key === 'Enter') { e.preventDefault(); ok.click(); } if (e.key === 'Escape') { e.stopPropagation(); area.blur(); drawInspector(go); } };
      wrap.replaceChildren(node('span', 'lab', label), area, ok);
      area.focus();
    });
    card.append(node('span', 'lab', label), node('span', 'say', m[key] || 'missing'));
    wrap.append(card);
    return wrap;
  };
  const bar = node('div', 'modebar');
  for (const [k, label] of MODES) {
    const b = node('span', '', label, () => { if (draft) { note.textContent = 'Save or undo your text before switching.'; return; } mode = k; drawInspector(go); });
    b.setAttribute('aria-pressed', k === mode);
    bar.append(b);
  }
  const box = node('textarea', ''), note = node('p', 'src', 'Save writes the runbook file.');
  box.id = 'prompt'; box.spellcheck = false; box.setAttribute('aria-label', 'Prompt');
  box.value = draft ? draft.value : m[mode];
  const save = node('span', '', 'Save', async () => { const value = box.value; draft = null; if (!await send([['set_section', { method: m.key, kind: mode, value }]])) { draft = { key: m.key, mode, was: m[mode], value }; drawInspector(go); } });
  save.disabled = !draft;
  box.oninput = () => { draft = box.value === m[mode] ? null : { key: m.key, mode, was: draft ? draft.was : m[mode], value: box.value }; save.disabled = !draft; };
  const open = gaps(m);
  const conflict = draft && draft.was !== m[mode] ? node('div', '') : null;
  if (conflict) {
    conflict.id = 'conflict';
    conflict.append(node('p', '', 'The file changed while you were typing. Save overwrites it.'), node('span', '', 'Take the file version', () => { draft = null; drawInspector(go); }));
  }
  side.replaceChildren(...[node('h2', '', m.name), node('p', 'src', bookOf(m.key).file), chips('comes from', methods().filter(x => x.links.includes(m.key))), noul('Trigger', 'trigger'), conflict, bar, box, save, note,
    node('p', open.length ? 'no' : 'yes', open.length ? 'Gate incomplete: ' + open.join(', ') : 'Gate complete, not run by a hook.'), noul('Done when', 'done'), chips('hands to', m.links.map(method).filter(Boolean))].filter(Boolean));
  if (typing !== null) { box.focus(); box.setSelectionRange(typing, typing); }
}
