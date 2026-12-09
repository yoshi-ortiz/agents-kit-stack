// Drive the map app in a real Chrome over its debugging protocol and check a spec. Prints one line per check; exit 1 on any failure.
//   node run.mjs SPEC.json URL STAMP RECEIPT.json
import { spawn } from 'node:child_process';
import { readFileSync, writeFileSync, mkdtempSync, mkdirSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';

const [specPath, url, stamp, receiptPath] = process.argv.slice(2);
const spec = JSON.parse(readFileSync(specPath, 'utf8'));
const CHROME = process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const port = 9400 + Math.floor(Math.random() * 400);
const profile = mkdtempSync(join(tmpdir(), 'uitest-'));
const chrome = spawn(CHROME, ['--headless=new', `--remote-debugging-port=${port}`, `--user-data-dir=${profile}`, '--window-size=1500,1000', '--no-first-run', 'about:blank'], { stdio: 'ignore' });
const sleep = ms => new Promise(r => setTimeout(r, ms));
let tabs;
for (let i = 0; i < 60; i++) { try { tabs = await (await fetch(`http://127.0.0.1:${port}/json`)).json(); if (tabs.length) break; } catch {} await sleep(250); }
if (!tabs) { console.log('FAIL: chrome did not start'); process.exit(2); }
const ws = new WebSocket(tabs.find(t => t.type === 'page').webSocketDebuggerUrl);
await new Promise(r => ws.onopen = r);
let id = 0; const wait = new Map(), errors = [];
ws.onmessage = e => {
  const m = JSON.parse(e.data);
  if (m.id && wait.has(m.id)) wait.get(m.id)(m);
  else if (m.method === 'Runtime.exceptionThrown') errors.push(m.params.exceptionDetails.exception?.description?.slice(0, 200));
  else if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') errors.push(m.params.args.map(a => a.value ?? a.description).join(' ').slice(0, 200));
};
const send = (method, params = {}) => new Promise(r => { const i = ++id; wait.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
const js = async expr => { const r = (await send('Runtime.evaluate', { expression: `(async () => (${expr}))()`, returnByValue: true, awaitPromise: true })).result; return r?.exceptionDetails ? { __error: r.exceptionDetails.exception?.description } : r?.result?.value; };
await send('Runtime.enable'); await send('Page.enable');
await send('Page.navigate', { url }); await sleep(3000);
const results = []; let view = null;
for (const check of spec.checks) {
  const want = check.view || 'before';
  if (want !== view) {  // the same buttons you press
    await js(`document.querySelector('[data-side=${want === 'after' ? 'after' : 'before'}]').click()`);
    await sleep(want === 'after' ? 4500 : 1800);
    if (want === 'comment') { await js(`document.querySelector('#note').click()`); await sleep(600); }
    view = want;
  }
  const got = await js(check.js);
  const ok = JSON.stringify(got) === JSON.stringify(check.equals);
  results.push({ name: check.name, view: want, ok, got: ok ? undefined : got, want: ok ? undefined : check.equals });
  console.log(`${ok ? 'ok  ' : 'FAIL'}: ${check.name}${ok ? '' : `  got ${JSON.stringify(got)} want ${JSON.stringify(check.equals)}`}`);
}
const clean = errors.length === 0;
console.log(`${clean ? 'ok  ' : 'FAIL'}: no console errors${clean ? '' : '  ' + JSON.stringify(errors.slice(0, 3))}`);
const shot = receiptPath.replace(/\.json$/, '.png');
mkdirSync(dirname(receiptPath), { recursive: true });
writeFileSync(shot, Buffer.from((await send('Page.captureScreenshot', { format: 'png' })).result.data, 'base64'));
const passed = results.every(r => r.ok) && clean;
writeFileSync(receiptPath, JSON.stringify({ stamp, url, passed, at: new Date().toISOString(), screenshot: shot, results, errors }, null, 1));
chrome.kill();
process.exit(passed ? 0 : 1);
