"""camera: a page as he sees it, on a phone in the dark and on a wide screen in the light, at rest and after each thing a person does there.

  python3 adk/camera.py URL FOLDER ["STATE = CONTROL > CONTROL; STATE = CONTROL"]

It drives the browser of this machine and opens no window. A phone is 390 wide for the page too: `--window-size=390` gives a page of 500 and cuts the picture
(2026-12-24: a judge and two builders worked from such pictures). What can be measured is measured here, so no judge has to notice it."""
import base64
import json
import os
import re
import select
import subprocess
import sys
import tempfile
import time
from pathlib import Path

BROWSER = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
SCREENS = (("phone-dark", 390, 844, "dark"), ("wide-light", 1280, 800, "light"))
MEASURE = """(() => {
 const seen = e => { const s = getComputedStyle(e), r = e.getBoundingClientRect(); return r.width > 1 && r.height > 1 && s.visibility != 'hidden' && s.opacity > .05 && r.bottom > 0 }
 const name = e => (e.innerText || e.getAttribute('aria-label') || e.tagName).trim().replace(/\\s+/g, ' ').slice(0, 40)
 const slides = e => { for (let p = e.parentElement; p; p = p.parentElement) if (/auto|scroll/.test(getComputedStyle(p).overflowX) && p !== document.body && p !== document.documentElement) return true }
 const all = [...document.body.querySelectorAll('*')].filter(seen), w = document.documentElement.clientWidth
 const press = all.filter(e => e.matches('button,a[href],input,select,textarea,[role=button],[tabindex="0"]'))
 const says = all.filter(e => [...e.childNodes].some(n => n.nodeType == 3 && n.data.trim()) && !e.closest('svg,script,style'))
 return {wide: w, cut: [...new Set([...press, ...says])].filter(e => { const r = e.getBoundingClientRect(); return (r.right > w + 1 && r.left < w || r.left >= w) && !slides(e) }).map(name).slice(0, 8),
  small: press.filter(e => { const r = e.getBoundingClientRect(); return (r.width < 44 || r.height < 44) && getComputedStyle(e).display != 'inline' }).map(name).slice(0, 8), tiny: says.filter(e => parseFloat(getComputedStyle(e).fontSize) < 12).map(name).slice(0, 8),
  tall: Math.min(document.documentElement.scrollHeight, 6000)}
})()"""
FIND = """(want => {
 const flat = t => (t || '').trim().replace(/\\s+/g, ' ').toLowerCase()
 const all = [...document.querySelectorAll('button,a[href],input,select,textarea,summary,label,[role],[tabindex],[onclick]')].filter(e => e.getClientRects().length)
 const says = e => [e.innerText, e.getAttribute('aria-label'), e.placeholder, e.id].map(flat)
 const word = t => (' ' + t.replace(/[^\\p{L}\\p{N}]+/gu, ' ') + ' ').includes(' ' + want.replace(/[^\\p{L}\\p{N}]+/gu, ' ').trim() + ' ')  // "Ana" is no part of "ventana", and a drawing is no control
 const e = all.find(e => says(e).includes(want)) || all.find(e => !e.matches('[role=img],[role=status]') && says(e).some(word))
 if (!e) return null
 e.scrollIntoView({block: 'nearest'}); const r = e.getBoundingClientRect(), x = r.x + r.width / 2, y = r.y + r.height / 2, top = document.elementFromPoint(x, y)
 return {x, y, free: !!top && (e.contains(top) || top.contains(e))}
})(%s)"""


class Page:
    """One tab of a browser with a profile of its own, spoken to over two pipes."""
    def __init__(self, home):
        (mine, its), (hears, tells) = os.pipe(), os.pipe()
        self.out, self.into, self.left, self.n, self.events = tells, mine, b"", 0, []
        self.app = subprocess.Popen(["/bin/bash", "-c", f'exec "$@" 3<&{hears} 4>&{its}', "-", BROWSER, "--headless=new", "--remote-debugging-pipe", f"--user-data-dir={home}", "--use-mock-keychain", "--password-store=basic", "--no-first-run", "--disable-gpu",
                                     "--hide-scrollbars", "--mute-audio", "--disable-background-networking", "--disable-component-update", "about:blank"], pass_fds=(hears, its), stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        os.close(hears), os.close(its)
        self.tab = ""
        found = next(t for t in self.ask("Target.getTargets")["targetInfos"] if t["type"] == "page")
        self.tab = self.ask("Target.attachToTarget", targetId=found["targetId"], flatten=True)["sessionId"]
        for part in ("Page", "Runtime", "Log"):
            self.ask(f"{part}.enable")

    def hear(self, until):
        while b"\0" not in self.left:
            if not select.select([self.into], [], [], max(0, until - time.time()))[0]:
                raise TimeoutError("the browser did not answer")
            got = os.read(self.into, 1 << 20)
            if not got:
                raise OSError("the browser ended")
            self.left += got
        one, self.left = self.left.split(b"\0", 1)
        return json.loads(one)

    def ask(self, method, limit=30, **params):
        self.n += 1
        os.write(self.out, json.dumps({"id": self.n, "method": method, "params": params, **({"sessionId": self.tab} if self.tab else {})}).encode() + b"\0")
        until = time.time() + limit
        while (got := self.hear(until)).get("id") != self.n:
            self.events.append(got)
        if "error" in got:
            raise OSError(f"{method}: {got['error'].get('message')}")
        return got["result"]

    def run(self, script):
        return self.ask("Runtime.evaluate", expression=script, returnByValue=True, awaitPromise=True)["result"].get("value")

    def close(self):
        self.app.kill()
        self.app.wait()
        os.close(self.out), os.close(self.into)


def states(show):
    """[(state, [control, ...])] of a `show:` line."""
    pairs = [part.partition("=") for part in (show or "").strip().split("\n\n")[0].split(";") if part.strip(" `*\n.").lower() not in ("", "nothing", "none", "nada")]
    return [(name.strip(" `*\n"), [c.strip(" `\"'\n") for c in steps.split(">") if c.strip(" `\"'\n")]) for name, _, steps in pairs]


def shoot(url, folder, name, show="", screen=SCREENS[0]):
    """([pictures], [what is broken], [what a judge should know]) of one screen."""
    label, width, height, light = screen
    pictures, broken, notes = [], [], []
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as home:
        page = Page(home)
        try:
            page.ask("Emulation.setDeviceMetricsOverride", width=width, height=height, deviceScaleFactor=1, mobile=width < 768)
            page.ask("Emulation.setEmulatedMedia", features=[{"name": "prefers-color-scheme", "value": light}])

            def keep(state, **more):
                path = Path(folder) / f"{name}-{label}-{len(pictures)}-{re.sub(r'[^a-z0-9]+', '-', state.lower()).strip('-')[:30]}.png"
                path.write_bytes(base64.b64decode(page.ask("Page.captureScreenshot", format="png", **more)["data"]))
                pictures.append(path)

            def rest():  # the ring on a pressed control is no answer of the page
                html = page.run("document.documentElement.outerHTML")
                page.ask("Input.dispatchMouseEvent", type="mouseMoved", x=0, y=0)
                page.run("document.activeElement && document.activeElement.blur()")
                time.sleep(.3)
                return html, page.ask("Page.captureScreenshot", format="png")["data"]

            went = page.ask("Page.navigate", url=url)
            if went.get("errorText"):
                return [], [f"{label}: the page did not open: {went['errorText']}"], []
            until = time.time() + 15
            while page.run("document.readyState") != "complete" and time.time() < until:
                time.sleep(.1)
            time.sleep(1)
            keep("first screen")
            before = rest()
            for state, controls in states(show):
                for control in controls:
                    for _ in range(8):  # a thing still on its way covers the next one for a moment, as it would for a person
                        if (at := page.run(FIND % json.dumps(" ".join(control.lower().split())))) and at["free"]:
                            break
                        time.sleep(.5)
                    if not at or not at["free"]:
                        broken.append(f"{label}, {state}: a person cannot press \"{control}\": " + ("something covers it" if at else "no such control on the page"))
                        break
                    for kind in ("mouseMoved", "mousePressed", "mouseReleased"):
                        page.ask("Input.dispatchMouseEvent", type=kind, x=at["x"], y=at["y"], **({} if kind == "mouseMoved" else {"button": "left", "clickCount": 1}))
                    time.sleep(1)
                else:
                    keep(state)
                    now = rest()
                    if now == before:
                        broken.append(f"{label}, {state}: nothing on the screen changed")
                    before = now
            got = page.run(MEASURE)
            keep("whole page", captureBeyondViewport=True, clip={"x": 0, "y": 0, "width": width, "height": max(height, got["tall"]), "scale": 1})
            if width < 768 and got["wide"] != width:
                broken.append(f"{label}: the page lays itself out {got['wide']} wide on a screen of {width}; it lacks a viewport")
            if got["cut"]:
                broken.append(f"{label}: cut at the edge of the screen: {', '.join(got['cut'])}")
            notes += [f"{label}: {what}: {', '.join(got[key])}" for key, what in (("small", "targets under 44 px"), ("tiny", "text under 12 px")) if got[key]]
            for e in page.events:
                if e.get("method") == "Runtime.exceptionThrown":
                    d = e["params"]["exceptionDetails"]
                    broken.append(f"{label}: a script failed: {(d.get('exception') or {}).get('description', d.get('text', ''))[:200]}")
        except (OSError, TimeoutError, ValueError, StopIteration) as why:
            broken.append(f"{label}: it could not be photographed: {type(why).__name__}: {str(why)[:200]}")
        finally:
            page.close()
    return pictures, broken, notes


def word(text, path):
    """A picture of a word: whoever cannot tell it back did not open the pictures."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as home:
        page = Page(home)
        try:
            page.ask("Emulation.setDeviceMetricsOverride", width=500, height=120, deviceScaleFactor=1, mobile=False)
            page.run(f"document.body.innerHTML = '<p style=\"font:700 48px sans-serif;margin:24px\">{text}</p>'")
            path.write_bytes(base64.b64decode(page.ask("Page.captureScreenshot", format="png")["data"]))
        finally:
            page.close()


if __name__ == "__main__":
    if len(sys.argv) not in (3, 4):
        sys.exit(__doc__)
    for one in SCREENS:
        for part in shoot(sys.argv[1], sys.argv[2], "page", (sys.argv[3:] or [""])[0], one):
            print(*part, sep="\n")
