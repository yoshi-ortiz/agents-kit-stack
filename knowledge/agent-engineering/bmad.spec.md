---
title: How BMad Works
description: BMad's four activities and the artifacts they share, the key terms, the ticket that serves as the spec at each level, and how to tell where your work starts.
sidebar:
  order: 1
---

Read this page to see how BMad's skills fit together before you pick one. If you already have BMad installed, the fastest way to learn what to run next is to ask [The BMad Agent](https://docs.bmad-method.org/start/the-bmad-agent/) (`bmad`) directly in your coding tool chat.

BMad works on an intent of any size in four activities and keeps what you decide in one place, the ticket, so every new coding session builds from the same specification. You start where your inputs are and skip what does not apply.

Depending on your AI coding tool (such as Claude Code, Codex, or Cursor), you invoke a skill by typing its name with a prefix or in plain text, such as `/bmad`, `$bmad`, or `bmad`. Examples in these guides use `/bmad` syntax, and plain skill names work in chat when your tool supports them.

## Key Terms

| Term | Meaning |
| --- | --- |
| **Skill** | A named command you invoke inside your AI coding tool to run a specific job, such as building a change or reviewing code. |
| **Agent** | A specialist persona (such as Mary the Business Analyst or Sofia the Product Owner) that guides you through decisions and runs the right skills for its role. |
| **Initiative** | A top-level project container grouping several related capabilities toward one outcome, such as a new product or a major feature set. |
| **Epic** | One cohesive capability that a person can see working by itself, made up of one or a few stories. |
| **Epic inception** | The just-in-time planning pass right before you start building an epic, when Sofia expands that epic's outline, offers any needed epic-level PRD, UX design, or technical design, and writes its approved stories while later epics stay thin. |
| **Story** | One complete, bounded piece of user-facing behavior that you can verify end to end. |
| **Program** | An optional container above initiatives used when multiple related initiatives share portfolio outcomes or cross-team rules. |
| **PRD** | Product Requirements Document: a shared written agreement on what a product or feature must do, who it serves, and what is out of scope. |
| **Ticket tree** | The folder structure inside your project where BMad stores initiatives, epics, stories, and their linked planning documents. |

## The Four Activities

![BMad's four activities in a row, each with its own starting point, writing to shared project artifacts that bmad reads to name the next step; Build repeats for the next story, a blocked story or changed requirement goes to Learn and adjust, and Learn and adjust returns to Plan](https://docs.bmad-method.org/diagrams/activity-map.svg)

| Activity | Question it answers | It ends with | Main skills and agents |
| --- | --- | --- | --- |
| [Clarify](https://docs.bmad-method.org/clarify/clarify-the-idea/) | Why build it, and is it worth it? | A clear intent: what should be true, what must not change, and what is out of scope | Mary (`bmad-agent-analyst`) for briefs, business cases, PRFAQs, `bmad-brainstorming`, and `bmad-deep-recon`; also `bmad-ingest` and `bmad-forge-idea` |
| [Plan](https://docs.bmad-method.org/plan/plan-the-work/) | What exactly, how, and in what order? | Requirements in the ticket, any shared UX or technical decisions, and stories ready to build | John (`bmad-agent-pm`), Sofia (`bmad-agent-po`), Sally (`bmad-agent-ux-designer`), and Winston (`bmad-agent-architect`) |
| [Build and verify](https://docs.bmad-method.org/build/build-and-verify/) | Does it work as intended? | Reviewed, tested, committed code that a person has marked done | Amelia (`bmad-agent-dev`), `bmad-build`, `bmad-build-auto`, `bmad-code-review`, `bmad-walkthrough`, and `bmad-qa-generate-e2e-tests` |
| [Learn and adjust](https://docs.bmad-method.org/learn/learn-and-adjust/) | What should we change? | Each finished epic reviewed with a verdict and closed, and mid-flight changes routed back into the plan | Amelia (`bmad-retrospective`), then Sofia (`bmad-agent-po`) to validate and close or replan |

The activities are not a sequence. A small fix starts at Build and verify, a rough idea at Clarify, and a change mid-flight at Learn and adjust. You can go back to any activity and repeat it at each level, and most work never touches every skill.

A few skills help in any activity:

| You want | Use |
| --- | --- |
| To know what to run next | `bmad`: ask "What's next?" |
| A draft challenged before you accept it | `bmad-advanced-elicitation` |
| Several viewpoints on one decision | [`bmad-party-mode`](https://docs.bmad-method.org/customize/run-multi-agent-discussions/) |
| Agents that follow your repository's conventions | [`bmad-project-context`](https://docs.bmad-method.org/existing-codebases/set-and-maintain-project-context/) |
| A skill that behaves differently for your team | [`bmad-customize`](https://docs.bmad-method.org/customize/customize-bmad/) |
| A skill for a workflow BMad does not cover | Smithy, in the [Toolsmith](https://docs.bmad-method.org/toolsmith/toolsmith/) module |

At the end of an epic, mark its stories done, run the retrospective on the finished epic, and then ask Sofia to validate and close it.

To see every activity once, from the brief to the closed epic, follow [Part 3 of Walk Through Three Routes](https://docs.bmad-method.org/start/walk-through-three-routes/#part-3-full-route). For the same process with a team, its sign-offs, and what to do when requirements change, see [Plan a Feature as a Team](https://docs.bmad-method.org/scenarios/plan-a-feature-as-a-team/).

## Who Does What

Each role on a software team has a specialist agent you can talk to in plain language. See [Meet the Agents](https://docs.bmad-method.org/agents/agents/) for a fuller guide to working with them.

| Role | Agent | How they help |
| --- | --- | --- |
| Business analyst | [Mary](https://docs.bmad-method.org/agents/mary-analyst/) (`bmad-agent-analyst`) | Explores rough ideas, researches markets, competitors, or your own codebase, and writes briefs, business cases, and PRFAQs to decide whether and why something is worth building |
| Product manager | [John](https://docs.bmad-method.org/agents/john-pm/) (`bmad-agent-pm`) | Plans work at any scale, from tightening a small idea or scoping a prototype to writing a full PRD or launch plan |
| Product owner | [Sofia](https://docs.bmad-method.org/agents/sofia-po/) (`bmad-agent-po`) | Turns ideas, notes, or PRDs into clear requirements and ordered stories, tracks what is ready next, and replans when scope shifts |
| UX designer | [Sally](https://docs.bmad-method.org/agents/sally-ux-designer/) (`bmad-agent-ux-designer`) | Designs how your product looks, feels, and works: user motivations, brand identity, visual direction, screens and flows, websites, external design handoffs, and UI audits |
| System architect | [Winston](https://docs.bmad-method.org/agents/winston-architect/) (`bmad-agent-architect`) | Settles shared technical rules, weighs build-vs-buy trade-offs, plans migrations, reviews security, and audits repos for AI coding agent readiness |
| Developer | [Amelia](https://docs.bmad-method.org/agents/amelia-dev/) (`bmad-agent-dev`) | Builds changes interactively or unattended, runs independent code reviews, walks you through unfamiliar code, adds end-to-end tests, and runs epic retrospectives |

Say what you want in plain words. Powered by the BMad Facilitation Engine, each agent carries deep capabilities it recommends organically in conversation — offering adaptive coaching without cluttering your coding tool with dozens of single-purpose skills. If you open an agent without a specific request, they orient you in a few short sentences and ask one starter question so you never have to memorize commands.

## Pick a Route

| You have | Route |
| --- | --- |
| An obvious, low-risk edit (typo, label rename, formatting) | Ask your AI coding tool directly with no BMad skill needed |
| One clear, self-contained change or small new app | [Make a Small Change](https://docs.bmad-method.org/scenarios/make-a-small-change/) or [Build Your First Change](https://docs.bmad-method.org/start/build-your-first-change/) |
| A clear idea with multiple connected parts and no plan yet | Sofia sizes it and writes the initiative or epic: [Write and Slice the Initiative](https://docs.bmad-method.org/plan/write-and-slice-the-initiative/) |
| A decision made in a conversation or brainstorm with one decision-maker | [Build from a Conversation](https://docs.bmad-method.org/scenarios/build-from-a-conversation/) |
| A quick prototype that proved an idea | [Turn a Prototype into a Product](https://docs.bmad-method.org/scenarios/turn-a-prototype-into-a-product/) |
| A feature several people must agree on first | [Plan a Feature as a Team](https://docs.bmad-method.org/scenarios/plan-a-feature-as-a-team/) |
| Multiple related initiatives across a larger program | [Plan Inside an Organization](https://docs.bmad-method.org/plan/plan-inside-an-organization/) |
| Code that works but has no written decisions | [Change an Existing Codebase](https://docs.bmad-method.org/scenarios/change-an-existing-codebase/) |
| Raw notes, a vague idea, or doubts that it is worth building | [Clarify the Idea](https://docs.bmad-method.org/clarify/clarify-the-idea/) |
| An initiative already written | Ask Sofia "what's next?" so she reads the current state and names the next step |
| An epic whose stories are all built, or a change mid-flight | [Learn and Adjust](https://docs.bmad-method.org/learn/learn-and-adjust/) |

:::tip[Ask BMad]
Run `bmad` and describe what you have. It follows the same routes and recommends the smallest one that fits.
:::

BMad works alongside any other skills you like (such as `grill-me`) with no lock-in. The `bmad` agent coaches them together, [Toolsmith](https://docs.bmad-method.org/toolsmith/toolsmith/) can optimize or make third-party skills customizable for you, and when a custom skill is registered in a module, `bmad` recommends it right next to built-in skills; see [Modules and Registration](https://docs.bmad-method.org/toolsmith/modules/#what-registering-gives-you).

## The Ticket Is the Spec

Everyday tracked work lives in a ticket tree with three levels: Initiative, Epic, and Story. When a portfolio spans multiple related initiatives, BMad adds an optional top-level **Program** container above them, and when a project only needs a single cohesive capability, you can start directly with a standalone **Epic** container without creating an initiative wrapper first.

| Level | What it is | Holds |
| --- | --- | --- |
| Program *(optional)* | Several bounded initiatives sharing portfolio outcomes or cross-domain rules | Child initiatives in build order |
| Initiative | Several capabilities toward one outcome, such as a new product or a feature set | Its epics (or stories directly for small initiatives) in build order |
| Epic | One cohesive capability that a person can see working by itself (can also stand alone at the top level) | Its stories in build order |
| Story | One complete capability a person can verify end to end; also a spike (research task) or a bug | Nothing; a local build plan records its progress |

Each initiative and epic file is the single source of truth at its level. It records numbered requirements (what the work delivers), constraints (what it must obey everywhere), what done looks like, what is out of scope, and links to any shared UX or technical documents a coding session needs. Every skill working on a ticket reads that ticket first and trusts it, so later sessions do not have to re-read raw transcripts or long background notes.

Sofia, the Product Owner, writes and maintains those tickets. Her inputs can be a PRD from John, a brief from Mary, meeting notes, or designs from Sally. She lifts what they settle into the ticket with clear citations, attaches UX designs and shared architecture documents as references, and breaks each epic into ordered stories. By default, once you approve an epic's story breakdown, Sofia writes a full story file with clear acceptance criteria for each story so coding agents know exactly what to verify. If you prefer, you can ask her to leave later stories thin until you are ready to pick them up.

![The room booker's check-in feature as a ticket tree: one initiative, two epics, and their stories in build order, one marked hitl and one waiting on another](https://docs.bmad-method.org/diagrams/room-booker-ticket-tree.svg)

A story marked `hitl` (human-in-the-loop) means a person handles part of the work outside code, such as mounting a door tablet or completing a manual approval. An `after` arrow shows which story must be built first.

```text
_bmad-output/initiative-check-in/
  initiative-check-in.md        # the spec for the whole initiative
  prd-check-in/  ux-system-check-in/  arch-spine-check-in/
  tickets/
    epic-door-check-in/
      epic-door-check-in.md     # the spec for this epic
      tickets/
        story-show-each-room-on-its-door-tablet.md        # refined story criteria
        story-show-each-room-on-its-door-tablet-plan.md   # build plan and status
```

Exact folder layout, IDs, and status fields are documented in [The Ticket Tree](https://docs.bmad-method.org/reference/ticket-tree/).

## The Example App

Examples across these docs use one made-up app, the **room booker**: an office meeting-room app where staff book rooms for 15 minutes to 4 hours. The feature most examples follow is called "Check in or lose the room". It adds a tablet at each door where people check in and frees a room nobody checks into within the no-show window so someone else can book it.

Agent questions and outputs are shortened in these examples, so your own sessions will phrase things differently.

## Size and Stakes

Scope and coupling decide how many stories or epics the work needs, while stakes (from a hobby project to regulated or contracted software) decide how much planning and sign-off happens up front. A large hobby project can keep planning light, while a small change to a regulated system may need formal review. [Write a PRD](https://docs.bmad-method.org/plan/write-a-prd/#2-choose-the-mode) explains how planning depth adjusts to stakes. High risk, unclear requirements, shared technical contracts, or multiple stakeholders pull work into planning even when the code change looks small.

![Four nested paths reuse the same unit: edit directly, run one Build, repeat Build across an epic, or repeat epic paths across a project](https://docs.bmad-method.org/diagrams/development-paths.svg)

Every size builds the same way: one build per story, over as many coding sessions as its plan needs. Epics are split by user-visible capability and deployment boundaries, rather than by who will build them. Larger work adds shared context around each build and repeats the loop instead of switching to a different delivery process.

### How Big Each Piece Is

| Piece | Size | When it is too big or too small |
| --- | --- | --- |
| Build session | One focused goal (roughly 500 changed lines, excluding tests, in a handful of files) started in a fresh chat | When a request mixes two independent goals, `bmad-build` offers to split the second goal out and save it for later |
| Story | One complete capability a person can see working end to end; an epic typically holds one to a few stories | Sofia merges slices that cannot be verified on their own; setup and deployment belong inside the story that needs them rather than as separate stories, and internal coding steps stay in the build plan |
| Epic | One cohesive capability a person can see working by itself | If an epic uses "and" to glue two independent capabilities together, split it into two epics; a single-story epic is fine when it belongs inside a larger initiative |
| Initiative | Several epics toward one outcome | Work spanning multiple bounded initiatives uses a program container holding child initiatives rather than nesting epics inside epics |

Sofia sizes stories and epics by judgment. If a story turns out larger than expected, `bmad-build` keeps it as one ticket and works through its plan's tasks over several sessions. See [Why BMad Works This Way](https://docs.bmad-method.org/start/why-bmad-works-this-way/#one-story-one-capability) for the reasoning behind this sizing.

## You Make the Calls

BMad skills investigate your repository and documents first and only ask you for choices that require human judgment. Whenever a skill has to make an assumption or leaves a question unresolved, it flags it clearly in the document or ticket for your review. Checking those flagged items is important because the next session treats written decisions as settled. At any point you can also run `bmad-advanced-elicitation` (an independent second-pass critique that proposes a stronger revision of a draft) or `bmad-party-mode` (a structured discussion where several specialist agents weigh in together).

A build always stops at `built`; only you, or a script or agent session you explicitly direct, mark a story done. In an organization, people approve at five formal sign-offs before work moves forward; [Plan Inside an Organization](https://docs.bmad-method.org/plan/plan-inside-an-organization/) lists each one.

To understand the design reasoning behind these choices, read [Why BMad Works This Way](https://docs.bmad-method.org/start/why-bmad-works-this-way/).

---
title: 'Customize BMad'
description: Change how BMad agents, workflows, and documents behave using bmad-customize, without editing installed files.
sidebar:
  order: 1
---

You can tailor BMad so agents follow your organization's rules, workflows match your review depth, documents include your required sections, and multi-agent rooms use your own personas. Customizations live under `_bmad/custom/` beside BMad's defaults, so updates never overwrite your changes and you never edit installed skill files.

## Start with the BMad Agent or `bmad-customize`

Describe what you want changed in plain English inside your AI coding tool's chat. You can invoke `bmad-customize` directly, or ask the BMad Agent (`bmad`), which knows how to route your request to `bmad-customize` and apply it for you. It inspects your installed skills, chooses the right override file or document template, shows you the proposed change before writing, and verifies that the merged configuration includes your edit.

```text
Hey BMad, customize the build skill to always check our API compatibility rules when modifying endpoints, and ensure we are always in thorough review mode.
```

```text
/bmad-customize Add a Security Sign-off section to every PRD for the whole team.
```

Other everyday requests work the same way:

- "Hey BMad, tell Amelia to always check our internal component library before writing new UI primitives."
- "Hey BMad, make Mary always include a one-line risk summary when she creates a brief, just for me."
- "Hey BMad, set my personal writing voice guide at `.local/my-voice.md` for facilitated documents, just for me."
- "For all BMad workflows on this team, always read `docs/api-standards.md` as a persistent fact and append a one-line outcome summary to `docs/run-log.md` when done" — `bmad-customize` writes a `[[rules]]` entry in `_bmad/custom/rules.toml` and verifies it with `resolve_customization.py --check` (personal cross-skill rules, such as "just for me across all agents," go to `_bmad/custom/rules.user.toml`).

`bmad-customize` handles agent behavior, workflow settings, and document templates end to end. You do not need to know which underlying skill or file owns a setting before asking.

:::note[Prerequisites]
You need BMad installed and set up in your project (see [Install BMad](https://docs.bmad-method.org/start/install-bmad/)) plus [`uv`](https://docs.astral.sh/uv/) on your PATH so BMad can run its configuration scripts.
:::

## What You Can Customize

Every customization falls into one of these areas:

| What you want to change | How to do it | Examples |
| --- | --- | --- |
| **An agent's behavior** | Tell `bmad-customize` what to change on that agent | Change role focus, communication style, principles, standing facts, startup hooks, or custom menu shortcuts |
| **A workflow's settings** | Tell `bmad-customize` which workflow behavior to change | Raise `bmad-build` review depth to `thorough`, add `on_complete` publishing steps, or set `bmad-facilitate` defaults |
| **Cross-skill rules** | Ask `bmad-customize` to write a `[[rules]]` entry in `_bmad/custom/rules.toml` (or `.user.toml`) | Apply shared `persistent_facts` or `on_complete` instructions across every skill matching `bmad-*` |
| **Central and module settings** | Ask `bmad-customize` for `_bmad/custom/config.toml` (or `config.user.toml`) overrides, or run `bmad setup` initially | Override `core.output_folder`, external sources/destinations, or `[modules.<code>]` module settings without touching `_bmad/config.toml` |
| **A document's structure or look** | Tell `bmad-customize` what a document should ask for, contain, or render | Add a required PRD section, change default facilitation mode, or set HTML view preferences |
| **Custom party casts** | Ask `bmad-party-mode` or `bmad-customize` for custom discussion casts | Save custom personas or focus groups in `bmad-party-mode` |

## Team Scope vs. Personal Scope

Every customization can apply to the whole team or to you alone:

- Team overrides live in committed files such as `_bmad/custom/<skill>.toml` and `_bmad/custom/facilitate-templates/`, so anyone who pulls the repository inherits them automatically.
- Personal overrides live in gitignored files such as `_bmad/custom/<skill>.user.toml` and `_bmad/custom/config.user.toml`, layering on top of team defaults for preferences only you want, such as tone, extra template libraries, or a personal voice guide.

When `bmad-customize` writes an override, tell it whether the rule is for your team or just for you. To undo a customization, ask `bmad-customize` to remove it or delete the file from `_bmad/custom/`.

## Customizing Agents

Each named agent in [Meet the Agents](https://docs.bmad-method.org/agents/agents/) has a fixed name and domain so prompts like "talk to Mary" or "ask Winston" stay predictable. Everything else about how the agent works is customizable through `bmad-customize`:

- Adjust the agent's role focus, communication style, principles, or icon.
- Give the agent persistent standing context, such as facts or file paths (for example, a compliance handbook or glossary) that load on every session.
- Add startup hooks to run extra steps before or after the agent greets you.
- Add custom menu shortcuts that launch one of your own skills or run a saved prompt (for example, adding a `COMPLIANCE` shortcut to John or replacing one of Sofia's shortcuts).

Changes to an agent apply whenever that agent is active. Changes to a single workflow (such as raising review depth in `bmad-build`) apply only to that workflow. If you are not sure whether a rule belongs on an agent or a workflow, ask `bmad-customize`; it explains the tradeoff and recommends the cleaner fit.

## Customizing Documents and Facilitated Workflows

Every structured document across BMad Method (Mary, John, Sally, and Winston), [Founder](https://docs.bmad-method.org/founder/founder/) (Nadia), and [Creative](https://docs.bmad-method.org/creative/creative/) (Clio) runs through one shared facilitation skill (`bmad-facilitate`) and a markdown template per document type.

- To change one document type (for example, adding a Support Readiness section to every PRD), tell `bmad-customize` what the document needs. It writes a small template extension in `_bmad/custom/facilitate-templates/` so future updates to the shipped template still reach you. See [Customize Facilitation for Your Team](https://docs.bmad-method.org/customize/customize-a-document-for-your-team/).
- To change settings across every facilitated document (such as default review standards, external handoffs, visuals, HTML views, or a personal voice guide), ask `bmad-customize` to update `bmad-facilitate`.
- To configure a project-wide brand or design system for HTML outputs, run `bmad setup` to set the core tools design system path.

## Customizing Multi-Agent Casts

Multi-agent features (`bmad-party-mode`, `bmad-forge-idea`, and `bmad-advanced-elicitation`, as well as team discussions that `bmad-retrospective` launches through `bmad-party-mode`) draw their default cast from the agents installed by your modules.

To build custom personas, themed casts, or reusable focus groups, ask `bmad-party-mode` to create or edit a party, or run `/bmad-customize bmad-party-mode` to manage custom members, saved groups, default party, and memory settings. See [Run Multi-Agent Discussions](https://docs.bmad-method.org/customize/run-multi-agent-discussions/) for examples.

## Shared Project Configuration

Shared project settings, such as the output folder and module setup answers, are initialized by `bmad setup` (writing team defaults to `_bmad/config.toml` and personal choices to `_bmad/custom/config.user.toml`). To set or switch your active initiative, ask the BMad Agent. To override central or module settings afterward — including team overrides in `_bmad/custom/config.toml`, personal overrides in `_bmad/custom/config.user.toml`, or defaults declared in `[bmod.config_defaults]` — ask `bmad-customize` or `bmad`, without editing `_bmad/config.toml` manually.

## How Configuration Layers Work

If you want to understand how team overrides, personal overrides, and defaults layer and merge under `_bmad/custom/`, see [Configuration and Customization Reference](https://docs.bmad-method.org/reference/configuration/). For team rollout patterns, see [Adopt BMad Across a Team](https://docs.bmad-method.org/customize/adopt-bmad-across-a-team/).
