// Before is your board as it is. After is the agent's proposed upgrade, to accept or throw away. And the comment cursor.
import { q, node, svgEl, store, send, load } from './store.js';
import { openOn, loadNotes, allNotes } from './panel.js';

// one state, one writer: 'edit' and 'comment' show your board (Before); 'after' shows the proposal, read only
let view = 'edit', ink = false, redraw = () => {}, reload = async () => {}, waiting = null, queue = Promise.resolve(), changed = new Set();
const world = () => q('#world');
const commenting = () => view === 'comment' || (view === 'after' && ink);
const at = e => new DOMPoint(e.clientX, e.clientY).matrixTransform(world().getScreenCTM().inverse());

// what differs between two boards, by the same keys the screen uses
const signature = (model, data) => {
  const out = new Map(), { layout } = model;
  for (const r of model.runbooks) out.set(r.key, JSON.stringify([r.title, r.methods.map(m => m.name), layout.pos[r.key]]));
  for (const b of data.behaviors) out.set(b.group, (out.get(b.group) || '') + b.outcome + b.group), out.set(b.id, b.outcome + (layout.cards[b.id] || ''));
  for (const [k, v] of Object.entries(layout.cards)) out.set(k, (out.get(k) || '') + v);
  for (const b of data.blocks || []) out.set('block:' + b.id, JSON.stringify([b, layout.cards['block:' + b.id]]));
  for (const s of layout.shapes) out.set('shape:' + s.id, JSON.stringify(s));
  return out;
};

const fresh = async preview => signature(await (await fetch(preview ? '/proposal/model' : '/model')).json(), await (await fetch(preview ? '/proposal/behaviors' : '/behaviors')).json());

const apply = async () => {
  const map = q('#map'), after = view === 'after', on = commenting();
  map.classList.toggle('commenting', on);
  map.classList.toggle('proposing', after && !!waiting);
  q('#note').setAttribute('aria-pressed', on);
  q('#review-hint').hidden = !after && !on;
  q('#review-hint').textContent = !after ? 'Comment cursor: click anything to tell the agent · Esc to edit again'
    : `${waiting ? waiting.stale ? `This proposal no longer fits your board (${waiting.stale}) · trash it and ask for a new one` : `Proposed: ${waiting.note} · tick keeps it, trash throws it away · your edits join it` : 'No upgrade waiting: this is your board'}${on ? ' · click anything to comment · Esc puts the cursor down' : ''}`;
  document.querySelector('[data-side=before]').setAttribute('aria-pressed', !after);
  document.querySelector('[data-side=after]').setAttribute('aria-pressed', after);
  q('#pin-input')?.remove();
  q('#ask-name')?.blur();
  q('#menu').hidden = true;
  world().querySelectorAll('.band, .chosen, .lit').forEach(el => el.classList.contains('band') ? el.remove() : el.classList.remove('chosen', 'lit'));
  const preview = after && !!waiting;
  if (preview === store.preview) return redraw();
  const mine = preview ? await fresh(false) : null;  // both sides straight from the server: the screen adds default places of its own, which are not a change
  store.preview = preview;
  await load();
  await reload();
  changed = preview ? new Set([...await fresh(true)].filter(([k, v]) => mine.get(k) !== v).map(([k]) => k)) : new Set();
  redraw();
};
const setView = next => {
  keep(); // a half-written comment is saved, whatever you switch to
  if (next !== 'after') ink = false;
  view = next;
  return queue = queue.then(apply).catch(e => console.error('view switch failed:', e?.message || e)); // one switch at a time, so a fast hand cannot mix two boards
};

// the tick and the trash live on the After tab, and only while something waits
export const refreshProposal = async () => {
  let next = null;
  try { next = (await (await fetch('/proposal')).json()).pending; } catch { return; }
  const same = next?.ts === waiting?.ts && !!next?.stale === !!waiting?.stale;
  waiting = next;
  document.querySelectorAll('.decide').forEach(b => { b.hidden = !waiting; });
  q('#compare').classList.toggle('waiting', !!waiting);
  if (!same && view === 'after') setView('after');
};
const decide = name => {
  send([[name]], async () => {
    waiting = null;
    await setView('edit');
    await load();
    await reload();
    await refreshProposal();
    const line = q('#state');
    line.textContent = name === 'accept_proposal' ? 'Upgrade accepted · ⌘Z undoes it' : 'Upgrade thrown away';
    line.hidden = false;
    clearTimeout(line.timer);
    line.timer = setTimeout(() => { line.hidden = true; }, 3000);
  });
};

// what the pointer is on, in the same keys the panel and the agent use
const targetOf = (t, p) => {
  const near = sel => t.closest?.(sel);
  return t.dataset?.m || near('[data-b]')?.dataset.b || (near('[data-block]') && 'block:' + near('[data-block]').dataset.block) || near('[data-card]')?.dataset.card
    || near('[data-r]')?.dataset.r || (near('[data-s]') && 'shape:' + near('[data-s]').dataset.s) || around(p) || `at:${Math.round(p.x)},${Math.round(p.y)}`;
};
// empty space inside a section belongs to the section, so the comment travels with it
const around = p => {
  const hit = [...world().querySelectorAll('.sec[data-s]')].map(g => ({ id: g.dataset.s, b: g.querySelector('.area').getBBox() }))
    .filter(({ b }) => p.x >= b.x && p.x <= b.x + b.width && p.y >= b.y && p.y <= b.y + b.height).sort((a, c) => a.b.width * a.b.height - c.b.width * c.b.height)[0];
  return hit && 'shape:' + hit.id;
};

const TRASH = 'M4 7h16M9 7V4h6v3M6 7l1 13h10l1-13M10 11v6M14 11v6';
const bin = (label, act) => {
  const b = node('span', 'bin', '', act), icon = svgEl('svg', { viewBox: '0 0 24 24', 'aria-hidden': 'true' });
  icon.append(svgEl('path', { d: TRASH }));
  b.append(icon); b.title = label; b.setAttribute('aria-label', label);
  return b;
};
const after = async () => { await loadNotes(); redraw(); };
// what is typed is never thrown away: leaving the box saves it; only the trash or Escape discards
let pending = null;
const keep = () => { const p = pending; pending = null; p?.(); };

const remove = (c, row) => send([['resolve_comment', { id: c.id }]], async () => {
  row.remove();
  await after();
  const line = q('#state'), undo = node('span', 'chip', 'Undo', () => send([['restore_comment', { id: c.id }]], after));
  clearTimeout(line.timer);
  line.replaceChildren('Comment deleted ', undo); line.hidden = false; line.classList.add('act');
  line.timer = setTimeout(() => { line.hidden = true; line.classList.remove('act'); }, 6000);
});

const write = (target, e, spot, also = []) => {
  keep();
  q('#pin-input')?.remove();
  const box = node('div', ''), input = document.createElement('input'), map = q('#map').getBoundingClientRect(), field = node('div', 'line');
  box.id = 'pin-input';
  box.style.left = Math.max(8, Math.min(e.clientX - map.left + 8, map.width - 340)) + 'px';
  box.style.top = Math.min(e.clientY - map.top + 8, map.height - 180) + 'px';
  input.placeholder = 'Tell the agent… saved when you click away';
  input.setAttribute('aria-label', 'Comment on ' + target);
  const close = () => { pending = null; box.remove(); mark([]); };
  const post = () => {
    const text = input.value.trim();
    close();
    if (text) send([['comment', { target, at: spot, also, text: /(^|\s)#\w/.test(text) ? text : text + ' #agent' }]], after);
  };
  input.oninput = () => { pending = input.value.trim() ? post : null; };
  input.onkeydown = ev => {
    ev.stopPropagation();
    if (ev.key === 'Enter' && !ev.isComposing && ev.keyCode !== 229) post();
    if (ev.key === 'Escape') close();
  };
  box.addEventListener('focusout', ev => { if (!box.contains(ev.relatedTarget) && pending) keep(); });
  field.append(input, bin('Discard this draft', close));
  box.append(node('span', 'src', also.length ? `${also.length + 1} objects: ${[target, ...also].join(', ')}` : target), ...openOn(target).map(c => { const row = node('div', 'line'); row.append(node('span', '', c.text), bin('Delete comment', () => remove(c, row))); return row; }), field);
  q('#map').append(box);
  input.focus();
  mark([target, ...also, ...openOn(target).flatMap(c => c.also || [])]);
};

// outline what a comment is, or would be, about
const mark = keys => {
  world().querySelectorAll('.chosen').forEach(x => x.classList.remove('chosen'));
  for (const key of keys) elementOf(key)?.classList.add('chosen');
};
// the whole objects a box can take, by the key each is commented under
const OBJECTS = '[data-r] .box, [data-card] .box, [data-block] .box';
const keyOf = el => el.closest('[data-block]') ? 'block:' + el.closest('[data-block]').dataset.block : el.closest('[data-card]')?.dataset.card || el.closest('[data-r]').dataset.r;

// a numbered pin where you left it; it travels with the thing it is on
export const drawPins = () => {
  const w = world(), spots = new Map();
  for (const key of changed) elementOf(key.replace(/^card:/, ''))?.classList.add('changed');
  for (const c of allNotes()) spots.set(c.target, [...(spots.get(c.target) || []), c]);
  for (const [target, list] of spots) {
    const el = elementOf(target);
    const free = target.startsWith('at:') && target.slice(3).split(',').map(Number);
    if (!el && !free) continue;
    const box = el?.getBBox(), at = list.at(-1).at;
    const x = free ? free[0] : box.x + (at ? at[0] : box.width), y = free ? free[1] : box.y + (at ? at[1] : 0);
    const pin = svgEl('g', { class: 'pin', 'data-pin': target });
    pin.append(svgEl('title', {}, list.map(c => c.text).join('\n')), svgEl('path', { d: `M${x},${y} v-16 a13,13 0 1 1 13,16 z` }), svgEl('text', { x: x + 13, y: y - 11 }, list.length));
    const trash = svgEl('g', { class: 'pin-bin', 'data-bin': target, role: 'button', 'aria-label': 'Delete comment' });
    trash.append(svgEl('title', {}, list.length > 1 ? 'Choose which to delete' : 'Delete this comment'), svgEl('rect', { x: x + 30, y: y - 30, width: 28, height: 28, rx: 8 }), svgEl('path', { d: TRASH, transform: `translate(${x + 33},${y - 27}) scale(.92)` }));
    pin.append(svgEl('rect', { class: 'bridge', x: x + 24, y: y - 30, width: 8, height: 28 }), trash); // no gap to fall into on the way
    w.append(pin);
  }
};
const elementOf = target => {
  const esc = CSS.escape(target.replace(/^(block|shape):/, ''));
  return world().querySelector(`.pill[data-m="${esc}"], [data-b="${esc}"] .pill, [data-block="${esc}"] .box, [data-card="${esc}"] .box, [data-r="${esc}"] .box, [data-s="${esc}"] > text`);
};
// the press, measured from the thing's own corner
const spotOn = (target, p) => {
  const box = elementOf(target)?.getBBox();
  return box ? [p.x - box.x, p.y - box.y] : undefined;
};

export const initReview = (go, repaint, refreshBoard) => {
  redraw = repaint;
  reload = refreshBoard;
  document.querySelectorAll('#compare [data-side]').forEach(b => { b.onclick = () => { go('map'); setView(b.dataset.side === 'after' ? 'after' : 'edit'); }; });
  q('#accept').onclick = () => decide('accept_proposal');
  q('#reject').onclick = () => decide('reject_proposal');
  q('#note').onclick = () => { go('map'); if (view === 'after') { ink = !ink; setView('after'); } else setView(view === 'edit' ? 'comment' : 'edit'); };  // the cursor is for the map: from any other tab it goes there first
  // leaving the map leaves the view, so you never come back to a half state
  new MutationObserver(() => { if (q('#app').dataset.mode !== 'map' && view !== 'edit') setView('edit'); }).observe(q('#app'), { attributeFilter: ['data-mode'] });
  // Escape puts the Comment cursor down, in Before and in After
  addEventListener('keydown', e => {
    if (e.key !== 'Escape' || !commenting() || e.target.closest?.('input,textarea,select') || q('#pin-input')) return;
    if (view === 'after') { ink = false; setView('after'); } else setView('edit');
  });
  refreshProposal();
  setInterval(refreshProposal, 2500);
  // a pin opens its comments in either mode; in comment mode a press picks one thing, a drag boxes several
  q('#canvas').addEventListener('pointerdown', e => {
    const bin = e.target.closest('[data-bin]')?.dataset.bin, pin = e.target.closest('[data-pin]')?.dataset.pin;
    if (e.button !== 0 || (!commenting() && !pin)) return;
    e.stopPropagation();
    e.preventDefault();
    if (bin && openOn(bin).length === 1) return remove(openOn(bin)[0], node('div', ''));
    if (pin) return write(pin, e, openOn(pin).at(-1)?.at);
    const start = at(e), target = targetOf(e.target, start), stop = new AbortController(), signal = stop.signal;
    // measured once: the board does not change while a box is being drawn
    const objects = [...world().querySelectorAll(OBJECTS)].map(el => { const b = el.getBBox(); return { key: keyOf(el), x: b.x + b.width / 2, y: b.y + b.height / 2, top: b.y, right: b.x + b.width, el }; });
    let band = null, picked = [], frame = 0, last = null;
    const draw = () => {
      frame = 0;
      const p = at(last), box = { x: Math.min(start.x, p.x), y: Math.min(start.y, p.y), width: Math.abs(p.x - start.x), height: Math.abs(p.y - start.y) };
      if (!band) { band = svgEl('rect', { class: 'band' }); world().append(band); }
      for (const [k, v] of Object.entries(box)) band.setAttribute(k, v);
      picked = objects.filter(o => o.x >= box.x && o.x <= box.x + box.width && o.y >= box.y && o.y <= box.y + box.height);
      objects.forEach(o => o.el.classList.toggle('chosen', picked.includes(o)));
    };
    addEventListener('pointermove', m => {
      if (!band && Math.hypot(m.clientX - e.clientX, m.clientY - e.clientY) < 5) return;
      last = m;
      frame ||= requestAnimationFrame(draw);
    }, { signal });
    addEventListener('pointerup', up => {
      stop.abort();
      cancelAnimationFrame(frame);
      if (last) { last = up; draw(); }
      band?.remove();
      if (!picked.length) return write(target, e, spotOn(target, start));
      const [first, ...rest] = picked.sort((a, b) => a.top - b.top || b.right - a.right);
      write(first.key, up, spotOn(first.key, { x: first.right, y: first.top }), rest.map(o => o.key));
    }, { signal });
    addEventListener('keydown', k => { if (k.key === 'Escape') { stop.abort(); band?.remove(); mark([]); } }, { signal });
  }, true);
  // what a press would comment on lights up under the pointer
  let lit = null;
  q('#canvas').addEventListener('pointerover', e => {
    lit?.classList.remove('lit');
    lit = commenting() ? elementOf(targetOf(e.target, at(e))) : null;
    lit?.classList.add('lit');
  });
  addEventListener('pagehide', keep);
  addEventListener('keydown', e => {
    if (e.target.closest?.('input,textarea,select') || e.metaKey || e.ctrlKey || q('#app').dataset.mode !== 'map') return;
    if (e.key.toLowerCase() === 'm') setView(view === 'edit' ? 'comment' : 'edit');
    else if (view === 'comment' && (e.key === 'Escape' || e.key.toLowerCase() === 'v')) setView('edit');
  });
};
