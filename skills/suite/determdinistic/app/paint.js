// Color, the way a design tool does it: styles are named colors shared by everything that uses them; a free color is one object's own.
// All of it is how the board looks: .harness/styles.csv and the layout file, never the graph agents read.
import { node, store, send } from './store.js';

const HEX = /^#[0-9a-f]{6}$/i;
const styles = () => store.model.layout.styles || {};
export const colorOf = key => { const v = store.model.layout.colors?.[key]; return v ? (HEX.test(v) ? v : styles()[v]) : undefined; };
export const paint = (element, key) => {
  const c = colorOf(key);
  if (c) { element.classList.add('painted'); element.style.setProperty('--c', c); }
  return element;
};

const picker = (label, value, pick) => {
  const i = document.createElement('input');
  i.type = 'color'; i.value = value; i.setAttribute('aria-label', label); i.title = label;
  i.onchange = () => pick(i.value);
  return i;
};

export const colorPanel = (key, redraw) => {
  const box = node('div', 'paint'), used = store.model.layout.colors?.[key] || '', all = styles();
  const set = value => send([['set_color', { target: key, value }]], redraw);
  const swatches = node('div', 'swatches');
  for (const [name, value] of Object.entries(all)) {
    const b = node('span', 'swatch', '', () => set(name));
    b.style.setProperty('--c', value); b.title = name; b.setAttribute('aria-label', 'Style ' + name); b.setAttribute('aria-pressed', used === name);
    swatches.append(b);
  }
  const free = node('div', 'free'), hex = document.createElement('input'), now = colorOf(key) || '#64748b';
  hex.value = HEX.test(used) ? used : ''; hex.placeholder = '#rrggbb'; hex.size = 8; hex.setAttribute('aria-label', 'Hex color');
  hex.onchange = () => { const v = hex.value.trim().replace(/^(?!#)/, '#'); if (HEX.test(v)) set(v.toLowerCase()); else hex.value = ''; };
  free.append(picker('Free color', now, set), hex);
  if ('EyeDropper' in window) free.append(node('span', 'chip', 'Pick from screen', async () => { try { set((await new EyeDropper().open()).sRGBHex); } catch {} }));
  if (used) free.append(node('span', 'chip', 'No color', () => set('')));
  box.append(node('span', 'lab', used && all[used] ? 'color · style ' + used : used ? 'color · free' : 'color'), swatches, free);
  if (all[used]) {
    const edit = node('label', 'free');
    edit.append(picker(`Change style ${used} everywhere`, all[used], value => send([['set_style', { name: used, value }]], redraw)), node('span', '', `Change “${used}” everywhere`));
    box.append(edit);
  } else if (HEX.test(used)) {
    const name = document.createElement('input');
    name.placeholder = 'Save as style: name, Enter'; name.setAttribute('aria-label', 'New style name');
    name.onkeydown = e => { if (e.key === 'Enter' && !e.isComposing && name.value.trim()) { const n = name.value.trim(); name.blur(); send([['set_style', { name: n, value: used }], ['set_color', { target: key, value: n }]], redraw); } };
    box.append(name);
  }
  return box;
};
