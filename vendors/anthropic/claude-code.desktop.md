# Claude Code Desktop

What the Code tab of the Claude desktop app can do on a session, PR or tool. Read from the
[desktop reference](https://code.claude.com/docs/en/desktop.md) on 2026-12-18; only the sections linked below were read.

| Action | How | Limit | Source |
| --- | --- | --- | --- |
| Fix CI and review comments | **Auto-fix** in the PR's ⋯ menu | needs an authenticated `gh` | [PR status](https://code.claude.com/docs/en/desktop#monitor-pull-request-status) |
| Merge the PR | **Merge when ready** | repo must allow auto-merge; disabled in SSH and WSL | [PR status](https://code.claude.com/docs/en/desktop#monitor-pull-request-status) |
| Start a suggested task | **Start session**, **Start all**, **Do it here** | buttons differ on the earlier layout | [Suggested tasks](https://code.claude.com/docs/en/desktop#start-a-task-that-claude-suggests) |
| Work across sessions | ask Claude to list, read, message, rename or archive | only local, SSH and WSL Code tab sessions; no cloud, CLI or VS Code | [Across sessions](https://code.claude.com/docs/en/desktop#work-across-sessions) |
| Open in split view | "Open X in split view" | from a local session; may show an approval card | [Open a session](https://code.claude.com/docs/en/desktop#ask-claude-to-open-another-session) |
| Watch background work | **Background tasks** pane: view output or stop | current session only | [Background tasks](https://code.claude.com/docs/en/desktop#watch-background-tasks) |
| Block the app's own tools | `deny` rules such as `mcp__ccd_*` | `allowedMcpServers` and `deniedMcpServers` do not apply | [Stop Desktop tools](https://code.claude.com/docs/en/desktop#stop-claude-from-using-desktops-own-tools) |

- **Archive needs no card in Auto and Bypass permissions.** Use Manual to be asked.
- **Unverified:** the next-step box actions (`commit`, `create_pr`, `verify`) were not found in the pages searched.
