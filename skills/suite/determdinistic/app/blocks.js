// Blockly, loaded only when this tab is opened. Each block action is one of the same commands.
import { q, store, send, method, methods, slug, tell } from './store.js';

let ws, loading, drawing = false, drawn = '';
const script = src => new Promise((ok, no) => { const s = document.createElement('script'); s.src = src; s.onload = ok; s.onerror = no; document.head.append(s); });
const targets = () => { const list = methods().map(m => [m.name, m.key]); return list.length ? list : [['none', '']]; };
const define = () => Blockly.defineBlocksWithJsonArray([
  { type: 'runbook', message0: '%1', args0: [{ type: 'field_input', name: 'T', text: 'Runbook' }], message1: '%1', args1: [{ type: 'input_statement', name: 'M', check: 'method' }], colour: 220 },
  { type: 'method', message0: '%1', args0: [{ type: 'field_input', name: 'N', text: 'New method' }], message1: 'when %1', args1: [{ type: 'field_input', name: 'TRIGGER', text: '' }], message2: 'done %1', args2: [{ type: 'field_input', name: 'DONE', text: '' }], message3: '%1', args3: [{ type: 'input_statement', name: 'L', check: 'handoff' }], previousStatement: 'method', nextStatement: 'method', colour: 200 },
  { type: 'handoff', message0: 'hands off to %1', args0: [{ type: 'field_dropdown', name: 'TO', options: targets }], previousStatement: 'handoff', nextStatement: 'handoff', colour: 20 },
]);
const chain = list => list.reduceRight((next, b) => next ? { ...b, next: { block: next } } : b, null);
const state = () => {
  let x = 20, y = 20, tall = 0;
  return { blocks: { languageVersion: 0, blocks: store.model.runbooks.map((r, i) => {
    const kids = r.methods.map(m => ({ type: 'method', id: m.key, fields: { N: m.name, TRIGGER: m.trigger, DONE: m.done }, collapsed: false,
      ...(m.links.length ? { inputs: { L: { block: chain(m.links.map(t => ({ type: 'handoff', id: m.key + '>' + t, fields: { TO: t } }))) } } } : {}) }));
    const out = { type: 'runbook', id: r.key, x, y, deletable: false, fields: { T: r.title }, ...(kids.length ? { inputs: { M: { block: chain(kids) } } } : {}) };
    tall = Math.max(tall, 90 + r.methods.reduce((n, m) => n + 130 + m.links.length * 40, 0));
    x += 520;
    if (i % 3 === 2) { x = 20; y += tall + 40; tall = 0; }
    return out;
  }) } };
};
const methodAbove = b => { let p = b; while (p && p.type !== 'method') p = p.getSurroundParent(); return p; };
const redraw = () => { drawn = ''; showBlocks(); };
const onEvent = (go) => e => {
  if (drawing || e.isUiEvent && e.type !== Blockly.Events.CLICK) return;
  const E = Blockly.Events;
  if (e.type === E.CLICK) { const b = e.blockId && ws.getBlockById(e.blockId); if (b && b.type === 'method' && method(b.id)) go('m:' + b.id); return; }
  const b = e.blockId && ws.getBlockById(e.blockId);
  const run = list => send(list).then(redraw);
  if (e.type === E.BLOCK_CHANGE && b) {
    if (e.name === 'T') return run([['rename_runbook', { runbook: b.id, title: e.newValue }]]);
    if (e.name === 'N') return run([['rename_method', { method: b.id, name: e.newValue }]]);
    if (e.name === 'TRIGGER' || e.name === 'DONE') return run([['set_noul', { method: b.id, field: e.name === 'DONE' ? 'Done when' : 'Trigger', value: e.newValue }]]);
    if (e.name === 'TO') { const m = methodAbove(b); if (m) return run([['retarget', { method: m.id, old: e.oldValue, to: e.newValue }]]); }
  }
  if (e.type === E.BLOCK_DELETE) {
    if (e.oldJson.type === 'method' && method(e.blockId)) return run(e.ids.filter(id => method(id)).map(id => ['delete_method', { method: id }]));
    if (e.blockId.includes('>')) { const [m, to] = e.blockId.split('>'); return run([['unlink', { method: m, to }]]); }
  }
  if (e.type === E.BLOCK_MOVE && b && (e.reason || []).some(r => r === 'connect' || r === 'disconnect' || r === 'drag')) {
    const parent = b.getParent(), root = b.getSurroundParent();
    if (b.type === 'handoff') { const m = methodAbove(b); if (m && method(m.id) && !method(m.id).links.includes(b.getFieldValue('TO'))) return run([['link', { method: m.id, to: b.getFieldValue('TO') }]]); return; }
    if (b.type !== 'method' || !parent || !root || root.type !== 'runbook') return; // a block left loose waits until it is attached
    const after = parent.type === 'method' ? parent.id : '';
    if (!method(b.id)) {
      const name = b.getFieldValue('N');
      return run([['create_method', { runbook: root.id, name }], ['move_method', { method: root.id + '--' + slug(name), runbook: root.id, after }]]);
    }
    return run([['move_method', { method: b.id, runbook: root.id, after }]]);
  }
};
export async function showBlocks(go) {
  try {
    loading ||= script('/blockly/blockly_compressed.js').then(() => script('/blockly/msg_en.js')).then(define);
    await loading;
  } catch { loading = null; return tell('Blockly could not load.'); }
  if (!ws) {
    ws = Blockly.inject(q('#blocks'), { renderer: 'zelos', sounds: false, move: { scrollbars: true, drag: true, wheel: true }, zoom: { wheel: false, pinch: true, controls: true, startScale: .75 },
      toolbox: { kind: 'flyoutToolbox', contents: [{ kind: 'block', type: 'method' }, { kind: 'block', type: 'handoff' }] } });
    ws.addChangeListener(onEvent(go));
  }
  Blockly.svgResize(ws);
  const next = JSON.stringify(store.model.runbooks);
  if (next === drawn) return;
  drawn = next;
  const at = { x: ws.scrollX, y: ws.scrollY, first: !ws.getAllBlocks(false).length };
  drawing = true;
  Blockly.Events.disable();
  Blockly.serialization.workspaces.load(state(), ws);
  Blockly.Events.enable();
  if (!at.first) ws.scroll(at.x, at.y);
  setTimeout(() => { drawing = false; }, 80);
}
