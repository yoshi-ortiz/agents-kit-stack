// Hot reload for the app's own files. A classic script on purpose: it still works when a module is broken, so the next fix loads itself.
(() => {
  let seen = null, due = false;
  const busy = () => /^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement?.tagName) && document.activeElement.type !== 'search' || document.querySelector('#canvas.busy, .ghost, .chip-ghost');
  const reload = () => {
    if (!busy()) return location.reload(); // the hash, theme and camera carry over
    const line = document.querySelector('#state');
    if (line) { line.textContent = 'Update ready: it loads when you finish'; line.hidden = false; }
    if (!due) { due = true; const timer = setInterval(() => { if (!busy()) { clearInterval(timer); location.reload(); } }, 400); }
  };
  // the old sheet stays until the new one has loaded, so nothing flashes
  const restyle = stamp => {
    const old = [...document.querySelectorAll('link[rel=stylesheet]')].pop(), next = old.cloneNode();
    next.href = '/app/app.css?v=' + stamp;
    next.onload = () => old.remove();
    old.after(next);
  };
  new EventSource('/events').onmessage = e => {
    const now = JSON.parse(e.data), was = seen;
    seen = now;
    if (!was) return;
    if (now.app !== was.app) return reload();
    if (now.css !== was.css) restyle(now.css);
  };
})();
