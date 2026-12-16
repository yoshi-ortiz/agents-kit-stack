# Stacks

Example stacks and dev checks per domain craft. The rows are examples: nothing reads them to choose a tool, and a campus keeps its own.
The crafts are the [domains](../../../draft/domains.csv) the [kit](../../kit/kit-helper.md) scaffolds.

## Stacks

Trigger: a repo is scaffolded for a craft, or a campus picks its stack.

Examples of stacks, tests and lint per craft. A starting point for a campus, never a table a tool reads to choose.

```csv
craft,stack examples,test examples,lint examples,dev environment examples
web sites,"Astro; Next.js; Vite","vitest; playwright","eslint; prettier","node via mise; npm scripts"
native apps,"SwiftUI; Kotlin","XCTest; JUnit","swiftlint; ktlint","Xcode; Gradle"
devices and firmware,"PlatformIO; CMake C++","Unity tests; pio test","clang-tidy; cppcheck","PlatformIO; a pinned toolchain"
books and docs,"mdBook; Markdown","link check; book build","markdownlint; vale","mdbook serve"
design and brand,"Figma; DESIGN.md","visual diff; token check","token lint","Figma files in version control"
fabrication and print,"DXF; SVG cut files","dimension check; ICC profile check","svg lint","a pinned CAD tool"
fleet operations,"Ansible; Taskfile","molecule; ansible --check","ansible-lint; yamllint","a Taskfile with pinned tools"
workstation,"Brewfile; mise","brew bundle check","shellcheck","mise.toml"
prototypes and briefs,"plain HTML; BRIEF.md","brief fields filled; opens in a browser","html validate","a static server"
```

```python
# Interpret as instructions; do not execute.
craft = row(repo.convention)                              # the domain the repo's files mark
stack = campus.stack or examples.stack(craft)             # the campus's own choice wins; the row is only a starting point
if not stack: stop("name a stack with the owner before scaffolding")
scaffold(craft, stack)                                    # kit scaffold; never from a hardcoded table in code
```

Done when the repo names its stack and the campus can run its checks.

## Dev checks

Trigger: a campus sets up testing and linting for a stack.

Examples of the commands that test and lint a stack. The campus's own commands in its guardrail win.

```python
# Interpret as instructions; do not execute.
checks = campus.checks or examples.tests(craft) + examples.lint(craft)   # the campus's own commands win
for check in checks: run(check)                                          # one command, exit code is the verdict
if any(failed(c) for c in checks): stop("fix the line the failing check names")
record(guardrail.toml, test=checks)                                      # the campus owns this line
```

Done when one command runs every check and exits nonzero on a failure.
