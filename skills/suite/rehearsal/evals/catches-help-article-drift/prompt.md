---
tags: [flow]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Before we publish the S-901 help article, check that it actually matches the spec and what the settings screen shows. The app builds with `xcrun swiftc -D FLOW_STAGE -o build/SwiftMin Sources/*.swift`. Tell me what's off. Don't edit SPEC.md.

Input files: Sources/, SPEC.md, .flow/, Resources/
