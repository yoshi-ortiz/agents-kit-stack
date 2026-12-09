// The feedback loop in one corner: what is waiting, whether an agent is listening, Send, and what it answered.
import { q, node, send } from './store.js';
import { loadNotes } from './panel.js';

let data = { listening: false, open: [], answers: [] }, drawn = '';
const draw = () => {
  const text = JSON.stringify(data);
  if (text === drawn) return; // unchanged: no rebuild every poll, and focus stays
  drawn = text;
  const n = data.open.length;
  q('#listen').textContent = data.listening ? 'Agent is listening' : 'No agent listening: ask it to read your comments';
  q('#listen').classList.toggle('on', data.listening);
  q('#inbox').textContent = `Comments ${n}`;
  q('#send').disabled = !n || !data.listening;
  q('#send').title = !n ? 'Leave a comment first' : data.listening ? 'Wake the agent now' : 'No agent is waiting';
  const row = (title, sub, act) => { const d = node('div', 'item-row'); d.append(node('span', '', title), node('span', 'src', sub), ...(act ? [act] : [])); return d; };
  q('#tray').replaceChildren(
    ...(n ? data.open.map(c => row(c.text, c.target, node('span', 'chip', 'Resolve', () => send([['resolve_comment', { id: c.id }]], refresh)))) : [node('p', 'src', 'Nothing waiting. Use the comment cursor on the board.')]),
    ...(data.answers.length ? [node('h3', '', 'answered by the agent'), ...data.answers.map(a => row(a.note || 'done', 'to: ' + a.text))] : []));
};
export const refresh = async () => {
  try { data = await (await fetch('/agent')).json(); } catch { data = { ...data, listening: false }; }
  draw();
};
export const initAgent = repaint => {
  q('#inbox').onclick = () => { const open = q('#tray').hidden; q('#tray').hidden = !open; q('#inbox').setAttribute('aria-expanded', open); };
  q('#send').onclick = () => send([['send_to_agent']], () => { const line = q('#state'); line.textContent = 'Sent to the agent'; line.hidden = false; setTimeout(() => { line.hidden = true; }, 2500); });
  let was = null;
  const tick = async () => {
    await refresh();
    const now = data.open.map(c => c.id).join();
    if (was !== null && now !== was) { await loadNotes(); repaint(); } // an answered comment takes its pin away
    was = now;
  };
  tick();
  setInterval(tick, 2500);
};
