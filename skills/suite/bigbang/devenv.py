"""devenv: test browsers run headless and few. Browser MCP servers carry --headless; automated browsers stay
under [devenv] browsers (default 2), since every agent session that drives a browser MCP launches its own."""
import json
import os

from base import Fail, Module, sh

BROWSER_MCP = ("chrome-devtools", "playwright")
DEFAULT_CAP = 2


def headed_servers(servers):
    """Browser MCP servers whose args don't ask for headless."""
    return [n for n, s in servers.items() if any(b in n for b in BROWSER_MCP)
            and not any("headless" in str(a) for a in s.get("args", []))]


def automated(ps_text):
    """[(pid, headless)] for each automated browser's main process (helpers carry --type=)."""
    found = []
    for line in ps_text.splitlines():
        pid, _, command = line.strip().partition(" ")
        if "--enable-automation" in command and "--type=" not in command:
            found.append((pid, "--headless" in command))
    return found


def ps_text(root):
    """Live processes; BIGBANG_PS stands in for them in tests, so a host's own browsers never leak in."""
    if "BIGBANG_PS" in os.environ:
        return os.environ["BIGBANG_PS"]
    return sh(["ps", "-axo", "pid=,command="], root).stdout


def cap(rail):
    devenv = rail.get("devenv") if isinstance(rail.get("devenv"), dict) else {}
    value = devenv.get("browsers", DEFAULT_CAP)
    return value if isinstance(value, int) and not isinstance(value, bool) and value >= 1 else DEFAULT_CAP


class Devenv(Module):
    name, always, runs = "devenv", True, True  # runs: it reads live processes, so --dry-run skips it

    def config(self, ctx):
        path = ctx.root / ".mcp.json"
        try:
            return path, json.loads(path.read_text()) if path.is_file() else {}
        except ValueError:
            return path, {}

    def probe(self, ctx):
        path, data = self.config(ctx)
        fails = [Fail(f"MCP {n} launches a visible browser: no --headless in .mcp.json",
                      "bigbang (adds --headless), and add it to the same server in PACK.md")
                 for n in headed_servers(data.get("mcpServers", {}))]
        running = automated(ps_text(ctx.root))
        visible = [p for p, headless in running if not headless]
        if visible:
            fails.append(Fail(f"{len(visible)} automated browser(s) run headed: pids {', '.join(visible)}",
                              "close them (kill <pid>) and restart their sessions with headless browser MCPs"))
        if len(running) > cap(ctx.rail):
            fails.append(Fail(f"{len(running)} automated browsers run, over [devenv] browsers = {cap(ctx.rail)}",
                              "end idle agent sessions, or share one browser (chrome-devtools-mcp --browserUrl)"))
        return fails

    def apply(self, ctx):
        path, data = self.config(ctx)
        names = headed_servers(data.get("mcpServers", {}))
        if not names:
            return []

        def add():
            for n in names:
                data["mcpServers"][n].setdefault("args", []).append("--headless")
            path.write_text(json.dumps(data, indent=2) + "\n")
        return [(f"add --headless to {', '.join(names)} in .mcp.json", add)]
