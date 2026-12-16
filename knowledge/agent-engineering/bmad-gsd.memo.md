# Complete Academic Bibliography Mapped to BMAD Method & GSD Core

This bibliography maps foundational literature across **Software Engineering**, **Multi-Agent Systems (MAS)**, **LLM Context & Memory Engineering**, and **Agile/Lean Flow Theory** to every distinct stage of both **BMAD Method (v7)** and **GSD Core**.

---

## Part I: BMAD Method Lifecycle (`Clarify → Plan & Design → Slice → Build & Verify → Orchestrate`)

### Step 1: Adaptive Triage & Facilitation (`bmad` Chief of Staff — Fast Lane vs. Full Depth)

*Core Mechanism: Sizing process ceremony dynamically to problem complexity and risk rather than applying a rigid, one-size-fits-all workflow.*

* **Boehm, B., & Turner, R. (2003).** *Balancing Agility and Discipline: A Guide for the Perplexed.* Addison-Wesley.
  * *Mapping:* Establishes risk-based process tailoring—justifying why low-risk changes bypass heavy documentation (`bmad-build` Fast Lane) while complex systems enter Full Depth specification.
* **Snowden, D. J., & Boone, M. E. (2007).** *A Leader's Framework for Decision Making.* Harvard Business Review, 85(11), 68–76.
  * *Mapping:* Introduces the **Cynefin Framework** (Clear, Complicated, Complex, Chaotic), providing the epistemological basis for routing predictable tasks directly to execution while probing emergent requirements first.
* **Cockburn, A. (2004).** *Crystal Clear: A Human-Powered Methodology for Small Teams.* Addison-Wesley.
  * *Mapping:* Demonstrates that methodology weight must scale directly with system criticality and coordination complexity.

### Step 2: Role-Based Clarifying, Product Planning & UX Design (`Mary`, `John`, `Sally`)

*Core Mechanism: Decomposing upfront discovery across specialized personas (Business Analyst, Product Manager, UX Designer) to resolve ambiguity before code generation.*

* **Hong, S., Zhuge, M., Chen, J., Zheng, X., Cheng, Y., Zhang, C., ... & Schmidhuber, J. (2024).** *MetaGPT: Meta Programming for A Multi-Agent Collaborative Framework.* International Conference on Learning Representations (ICLR 2024).
  * *Mapping:* Directly validates encoding Standard Operating Procedures (SOPs) into distinct agile roles (PM, Analyst, Architect) that output structured documents rather than unstructured dialogue.
* **Brooks, F. P. (1987).** *No Silver Bullet — Essence and Accident in Software Engineering.* IEEE Computer, 20(4), 10–19.
  * *Mapping:* Distinguishes *essential complexity* (deciding what to build and maintaining conceptual integrity) from *accidental complexity* (coding mechanics), grounding BMAD’s insistence on human-in-the-loop upfront thinking.
* **Boehm, B. W. (1981).** *Software Engineering Economics.* Prentice-Hall.
  * *Mapping:* Establishes the exponential cost-of-change curve, demonstrating why resolving unstated assumptions in PRDs is orders of magnitude cheaper than discovering them mid-implementation.
* **Gothelf, J., & Seiden, J. (2013).** *Lean UX: Applying Lean Principles to Improve User Experience.* O'Reilly Media.
  * *Mapping:* Grounds `Sally`’s iterative, hypothesis-driven UX specification and rapid visual/structural validation prior to engineering lock-in.

### Step 3: System Architecture & Shared Source of Truth (`Winston` — `PRD` & `ARCHITECTURE.md`)

*Core Mechanism: Creating persistent, canonical design artifacts that act as shared memory across specialized agents and sessions.*

* **Star, S. L., & Griesemer, J. R. (1989).** *Institutional Ecology, 'Translations' and Boundary Objects.* Social Studies of Science, 19(3), 387–420.
  * *Mapping:* Defines **Boundary Objects**—structured artifacts robust enough to maintain identity across distinct roles while remaining adaptable to local execution needs.
* **Parnas, D. L. (1972).** *On the Criteria to Be Used in Decomposing Systems into Modules.* Communications of the ACM, 15(12), 1053–1058.
  * *Mapping:* Foundational paper on modular decomposition and information hiding, governing how `Winston` defines system boundaries so downstream coding agents can work independently without coupling hazards.
* **Bass, L., Clements, P., & Kazman, R. (2021).** *Software Architecture in Practice* (4th ed.). Addison-Wesley.
  * *Mapping:* Formalizes architectural trade-off analysis and documentation as the primary mechanism for achieving non-functional quality attributes (scalability, maintainability, security).
* **Qian, C., Liu, W., Liu, H., Chen, N., Dang, Y., Li, J., ... & Sun, M. (2024).** *ChatDev: Communicative Agents for Software Development.* Proceedings of the 62nd Annual Meeting of the Association for Computational Linguistics (ACL 2024), 15174–15186.
  * *Mapping:* Empirical proof that phase-gated artifact handoffs between design and coding agents significantly reduce structural defects and hallucinated interfaces.

### Step 4: Vertical Ticket Slicing & Backlog Decomposition (`Sofia`)

*Core Mechanism: Breaking high-level specifications into discrete, dependency-ordered, implementation-ready tickets.*

* **Cohn, M. (2005).** *Agile Estimating and Planning.* Prentice Hall.
  * *Mapping:* Establishes vertical story slicing—ensuring every ticket delivers end-to-end testable value rather than disconnected horizontal technical layers.
* **Schwaber, K., & Beedle, M. (2002).** *Agile Software Development with Scrum.* Prentice Hall.
  * *Mapping:* Formalizes product backlog refinement, acceptance criteria, and burndown-ready work items as the interface between product planning and sprint execution.
* **Wake, B. (2003).** *INVEST in Good Stories, and SMART Tasks.* XP123.
  * *Mapping:* Defines the *Independent, Negotiable, Valuable, Estimable, Small, Testable* criteria that make BMAD’s ticket tree executable by autonomous agents.

### Step 5: Implementation, Test Architecture & Deterministic Loop (`Amelia`, `Murat` / TEA, & `BMad Loop`)

*Core Mechanism: Executing sliced tickets, enforcing independent risk-based verification gates, and running unattended build-review-commit cycles.*

* **Du, Y., Li, S., Torralba, A., Tenenbaum, J. B., & Mordatch, I. (2024).** *Improving Factuality and Reasoning in Language Models through Multiagent Debate.* International Conference on Machine Learning (ICML 2024).
  * *Mapping:* Validates separating the builder persona (`Amelia`) from an adversarial/independent test strategist (`Murat` / TEA) to overcome single-agent confirmation bias.
* **Beck, K. (2002).** *Test-Driven Development: By Example.* Addison-Wesley.
  * *Mapping:* Grounds red-green-refactor verification and executable specifications as the primary mechanism for preventing regression during rapid iteration.
* **Sulaiman, T., Barton, B., & Blackburn, T. (2006).** *AgileEVM – Earned Value Management in Scrum Projects.* Proceedings of AGILE 2006 Conference (IEEE), 10–16.
  * *Mapping:* Provides the formal tracking model behind `bmad-loop`—measuring completed ticket value burned down against baseline epic scope across deterministic iterations.
* **Ouyang, L., Wu, J., Jiang, X., Almeida, D., Wainwright, C., Mishkin, P., ... & Lowe, R. (2022).** *Training Language Models to Follow Instructions with Human Feedback.* NeurIPS 2022. (Alongside **Stiennon et al., 2020** & **Lightman et al., 2023**, *Let's Verify Step by Step*, ICLR 2024).
  * *Mapping:* Lightman et al. (2023) demonstrate that **Process Supervision** (verifying each intermediate step/ticket) dramatically outperforms outcome-only verification, directly underpinning `bmad-loop`’s per-ticket build-review-verify cycle.

---

## Part II: GSD Core Phase Loop (`Discuss → Plan → Execute → Verify → Ship`)

### Step 1: Discuss — Capturing Implementation Decisions & Persistent State (`CONTEXT.md` / `STATE.md`)

*Core Mechanism: Externalizing architectural decisions and current progress into structured markdown files before planning so state survives session boundaries.*

* **Packer, C., Wooders, S., Lin, K., Fang, V., Patil, S. G., Stoica, I., & Gonzalez, J. E. (2023).** *MemGPT: Towards LLMs as Operating Systems.* arXiv:2310.08560.
  * *Mapping:* Introduces OS-inspired virtual context management—treating the LLM context window as volatile RAM and external files (`STATE.md`, `CONTEXT.md`) as persistent disk storage.
* **Hutchins, E. (1995).** *Cognition in the Wild.* MIT Press.
  * *Mapping:* Establishes **Distributed Cognition**—demonstrating how cognitive systems offload memory and state onto external physical/digital representations to prevent working-memory overload.
* **Nonaka, I., & Takeuchi, H. (1995).** *The Knowledge-Creating Company.* Oxford University Press.
  * *Mapping:* Formalizes *Externalization*—converting tacit conversational intent into explicit, durable documentation before execution begins.

### Step 2: Plan — Bounded Decomposition & Context-Window Sizing

*Core Mechanism: Researching and decomposing a phase into small, self-contained plans guaranteed to fit within a clean context budget without saturation.*

* **Liu, N. F., Lin, K., Hewitt, J., Paranjape, A., Bevilacqua, M., Petroni, F., & Liang, P. (2024).** *Lost in the Middle: How Language Models Use Long Contexts.* Transactions of the Association for Computational Linguistics (TACL), 12, 157–173.
  * *Mapping:* Empirically proves U-shaped attention degradation ("context rot") when relevant facts sit in the middle of growing context windows—the foundational problem GSD’s bounded planning solves.
* **Hsieh, C. P., Sun, S., Kriman, S., Acharya, S., Rekesh, D., Jia, F., ... & Ginsburg, B. (2024).** *RULER: What’s the Real Context Size of Your Long-Context Language Models?* arXiv:2404.06654.
  * *Mapping:* Demonstrates that effective reasoning length is substantially shorter than nominal token limits once multi-hop distraction is introduced.
* **Reinertsen, D. G. (2009).** *The Principles of Product Development Flow: Second Generation Lean Product Development.* Celeritas Publishing.
  * *Mapping:* Proves via queueing theory and Little’s Law that small batch sizes minimize cycle time, variance, and defect accumulation—justifying sizing every plan to fit cleanly inside a single fresh context window.
* **Wang, L., Xu, W., Lan, Y., Hu, Z., Lan, Y., Lee, R. K. W., & Lim, E. P. (2023).** *Plan-and-Solve Prompting: Improving Zero-Shot Chain-of-Thought Reasoning by Large Language Models.* ACL 2023, 2609–2634.
  * *Mapping:* Shows that explicitly separating variable/step planning from execution eliminates missing-step errors in multi-step reasoning.

### Step 3: Execute — Parallel Waves & Fresh-Context Subagent Delegation

*Core Mechanism: Spawning isolated, fresh 200k-token subagents per task in parallel dependency waves while keeping the orchestrator session lean.*

* **Khot, T., Trivedi, H., Finlayson, M., Fu, Y., Richardson, K., Clark, P., & Sabharwal, A. (2023).** *Decomposed Prompting: A Modular Approach for Solving Complex Tasks.* ICLR 2023.
  * *Mapping:* Validates delegating sub-tasks to dedicated, isolated LLM calls that receive only the prompt and context strictly required for their sub-problem.
* **Levy, M., Jacoby, A., & Goldberg, Y. (2024).** *Same Task, More Tokens: the Impact of Input Length on the Reasoning Performance of Large Language Models.* ACL 2024.
  * *Mapping:* Proves that irrelevant conversational history actively degrades reasoning accuracy even when the relevant answer is present—justifying spawning clean subagents rather than reusing polluted threads.
* **Anderson, D. J. (2010).** *Kanban: Successful Evolutionary Change for Your Technology Business.* Blue Hole Press.
  * *Mapping:* Establishes **Work-in-Progress (WIP) limits** to eliminate context-switching thrashing; each GSD subagent enforces a strict WIP limit of 1 bounded plan.
* **Amdahl, G. M. (1967).** *Validity of the Single Processor Approach to Achieving Large Scale Computing Capabilities.* AFIPS Conference Proceedings, 30, 483–485.
  * *Mapping:* Governs GSD’s parallel execution waves—maximizing throughput across independent tasks while respecting sequential dependency bottlenecks.

### Step 4: Verify — Execution Walk-Through, Diagnosis & Verbal Reflection Gate

*Core Mechanism: Empirically verifying built artifacts against requirements, diagnosing failures, and generating fix plans before declaring a phase complete.*

* **Shinn, N., Cassano, F., Gopinath, A., Narasimhan, K., & Yao, S. (2023).** *Reflexion: Language Agents with Verbal Reinforcement Learning.* Advances in Neural Information Processing Systems (NeurIPS 2023), 36.
  * *Mapping:* Demonstrates that agents achieve dramatic reliability gains when execution is followed by explicit evaluation, failure diagnosis, and structured verbal reflection stored in episodic memory.
* **Yao, S., Zhao, J., Yu, D., Du, N., Shafran, I., Narasimhan, K., & Cao, Y. (2023).** *ReAct: Synergizing Reasoning and Acting in Language Models.* ICLR 2023.
  * *Mapping:* Formalizes tight observation-action-reasoning loops grounded in real environment feedback (compiler output, test execution) rather than open-loop generation.
* **Ohno, T. (1988).** *Toyota Production System: Beyond Large-Scale Production.* Productivity Press.
  * *Mapping:* Introduces **Jidoka** (autonomation with human intelligence) and the **Andon Cord**—stopping the line immediately when a defect is detected rather than passing broken inventory downstream.
* **Yang, J., Jimenez, C. E., Wettig, A., Lieret, K., Yao, S., Narasimhan, K., & Press, O. (2024).** *SWE-agent: Agent-Computer Interfaces Enable Automated Software Engineering.* NeurIPS 2024.
  * *Mapping:* Demonstrates that structured diagnostic feedback loops and constrained agent-computer interfaces are essential for reliable repository-level bug resolution.

### Step 5: Ship — PR Creation, Phase Archiving & Continuous Delivery Cadence

*Core Mechanism: Merging verified work via Pull Request, archiving phase state to reset context entropy, and advancing to the next milestone slice.*

* **Forsgren, N., Humble, J., & Kim, G. (2018).** *Accelerate: The Science of Lean Software and DevOps: Building and Scaling High Performing Technology Organizations.* IT Revolution Press.
  * *Mapping:* Provides empirical evidence that high-performing software delivery relies on small, frequent merges to trunk/main, automated verification gates, and short lead times.
* **Humble, J., & Farley, D. (2010).** *Continuous Delivery: Reliable Software Releases through Build, Test, and Deployment Automation.* Addison-Wesley.
  * *Mapping:* Formalizes the deployment pipeline and atomic, reversible release increments represented by GSD’s phase-level PR workflow.
* **Poppendieck, M., & Poppendieck, T. (2003).** *Lean Software Development: An Agile Toolkit.* Addison-Wesley.
  * *Mapping:* Identifies *partially done work* as the single largest waste in software engineering; GSD’s `Ship` and archive step closes the loop, burning down remaining phase scope and resetting system state cleanly for the next cycle.

---

## Summary Matrix: Unified Theoretical Architecture

| Stage | BMAD Equivalent | GSD Equivalent | Core Theoretical Pillar | Key Citation |
| :--- | :--- | :--- | :--- | :--- |
| **1. Framing & State** | `bmad` Triage + `Mary` / `John` | `Discuss` (`CONTEXT.md`) | Risk-Based Scaling & Externalized Memory | Boehm & Turner (2003); Packer et al. (2023) |
| **2. Structural Design** | `Sally` + `Winston` (`PRD` / `ARCH`) | `Plan` (Bounded Wave Sizing) | Boundary Objects & Small Batch Queueing | Star & Griesemer (1989); Reinertsen (2009) |
| **3. Decomposition** | `Sofia` (Vertical Ticket Tree) | `Plan` (Single-Context Tasks) | Vertical Slicing & Attention Preservation | Cohn (2005); Liu et al. (2024) |
| **4. Execution** | `Amelia` + `BMad Loop` | `Execute` (Fresh Subagents) | SOP Role Isolation & WIP Limit = 1 | Hong et al. (2024); Khot et al. (2023) |
| **5. Verification** | `Murat` (TEA Release Gates) | `Verify` (Diagnose & Fix Loop) | Multi-Agent Debate, Reflexion & *Jidoka* | Du et al. (2024); Shinn et al. (2023); Ohno (1988) |
| **6. Delivery & Reset** | Epic Closure & Ticket Burndown | `Ship` (PR + Phase Archive) | Continuous Delivery & Zero WIP Waste | Forsgren et al. (2018); Schwaber & Beedle (2002) |
