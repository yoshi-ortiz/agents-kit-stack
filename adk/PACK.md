# Pack

The skill each kind of work loads, read by `python3 adk/tools.py pack [WORK]` and by nobody at the start of a session. A row names a skill of
his catalog and when it earns its cost. `find` puts a skill of this table before the others, and `rank` hands the best three with his message
when it speaks of that work, in the order of the table. A row of `never` is a skill he turned down: nothing offers it and no ticket may name it.

```csv
work,skill,when
brief,matt-pocock:research,"a price, a rival or a fact of the page needs a source"
brief,benjitaylor-skills:stageshow,the page shows a product nobody has built yet
brief,addy-osmani:idea-refine,his idea still has two readings
design,benjitaylor-skills:stageshow,a screen or a thing he will look at
design,addy-osmani:frontend-ui-engineering,the screen is built and not only drawn
stack,addy-osmani:source-driven-development,a version or an option is chosen: its own documents say it
stack,context7:context7-mcp,a library is used for the first time
stack,pstack:architect,the parts and who owns each datum are not settled
build,ponytail:ponytail,any code: the smallest whole change
build,matt-pocock:tdd,the check does not exist yet
build,matt-pocock:codebase-design,the ticket crosses a module
fix,matt-pocock:diagnosing-bugs,it fails for a reason the ticket does not name
check,ponytail:ponytail-review,a diff is read before it lands
check,addy-osmani:browser-testing-with-devtools,a page is walked as he would
check,addy-osmani:doubt-driven-development,a claim or a decision is hard to undo
ship,addy-osmani:shipping-and-launch,something goes to people
ship,addy-osmani:git-workflow-and-versioning,"a merge, a tag or a rebase"
web,modern-web-guidance:modern-web-guidance,a page or an app in the browser
cloud,cloudflare:cloudflare,a service on Cloudflare
cloud,hashicorp:terraform-style-guide,infrastructure written as code
apple,tuist:using-tuist-generated-projects,an app for Mac or iPhone made with Tuist
apple,mindrally:swiftui-development,a screen in SwiftUI
security,addy-osmani:security-and-hardening,"a key, a login or data of people"
never,anthropic:frontend-design,"it makes generic slop: his words, 2026-12-23 and 2026-12-25"
```

What he says when he speaks of each work, in his two languages:

```csv
work,said
brief,infographic|infograf[ií]a|\bbrief\b|one.?pager|pitch
design,\b(?:ui|ux)\b|wireframe|mock-?ups?|\bdesign (?:the|a|an|of)\b|dise[ñn](?:o|a|ar)\b|\bscreens?\b|pantalla|dashboard|theme
stack,\bstack\b|architecture|arquitectura
build,\b(?:build|implement|develop|construye|implementa|desarrolla)\b
fix,\b(?:bugs?|crash\w*|glitch\w*|falla|arregla)\b
ship,\b(?:deploy|ship|publish|publica|release)\b
security,\b(?:passkeys?|passwords?|login|secrets?|contrase[ñn]a)\b
```
