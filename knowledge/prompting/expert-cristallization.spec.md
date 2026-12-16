# Building Domain-Expert AI Agents Through Conversational Knowledge Crystallization

## Nurture-First Agent Development: Building Domain-Expert AI Agents  
Through Conversational Knowledge Crystallization

Linghao Zhang <sup>†</sup><sup>†</sup>thanks: Corresponding author. GitHub: [https://github.com/ZLHad](https://github.com/ZLHad). The author is an active user of OpenClaw and Claude Code, whose architectures motivated the NFD framework presented in this paper. Affiliation: Jiangsu Key Laboratory of Wireless Communications Affiliation: Nanjing University of Posts and Telecommunications (NJUPT) Affiliation: Nanjing, Jiangsu, China Email: [zhangczssx@gmail.com](mailto:)

###### Abstract

The emergence of large language model (LLM)-based agent frameworks has shifted the primary challenge in building domain-expert AI agents from raw capability to effective encoding of domain expertise. Two dominant paradigms—_code-first_ development, which embeds expertise in deterministic pipelines, and _prompt-first_ development, which captures expertise in static system prompts—both treat agent construction as a discrete engineering phase preceding deployment. We argue that this sequential assumption creates a fundamental mismatch with the nature of domain expertise, which is substantially tacit, deeply personal, and continuously evolving. We propose Nurture-First Development (NFD), a paradigm in which agents are initialized with minimal scaffolding and progressively _grown_ through structured conversational interaction with domain practitioners. The central mechanism is the _Knowledge Crystallization Cycle_, whereby fragmented knowledge embedded in operational dialogue is periodically consolidated into structured, reusable knowledge assets. We formalize NFD through: (1) a _Three-Layer Cognitive Architecture_ organizing agent knowledge by volatility and personalization degree; (2) the _Knowledge Crystallization Cycle_ with formal definitions of crystallization operations and efficiency metrics; and (3) an operational framework comprising a _Dual-Workspace Pattern_ and _Spiral Development Model_. We illustrate the paradigm through a detailed case study on building a financial research agent for U.S. equity analysis and discuss the conditions, limitations, and broader implications of NFD for human-agent co-evolution.

Keywords: AI Agents, Agent Development Methodology, Knowledge Crystallization, Tacit Knowledge, Human-Agent Interaction, Memory-Augmented Agents, Agentic Systems

## 1 Introduction

The rapid maturation of large language model (LLM)-based agent frameworks—exemplified by AutoGPT \[[1](https://arxiv.org/html/2603.10808v1#bib.bib1)\], MetaGPT \[[2](https://arxiv.org/html/2603.10808v1#bib.bib2)\], AutoGen \[[3](https://arxiv.org/html/2603.10808v1#bib.bib3)\], and personal agent infrastructures like OpenClaw \[[4](https://arxiv.org/html/2603.10808v1#bib.bib4)\] and Claude Code \[[5](https://arxiv.org/html/2603.10808v1#bib.bib5)\]—has shifted the bottleneck in AI agent development from raw capability to knowledge encoding \[[6](https://arxiv.org/html/2603.10808v1#bib.bib6)\]. The central question is no longer _“Can an agent perform task X?”_ but _“How do we encode the domain expertise that makes an agent’s outputs genuinely valuable?”_ We term this gap the _configuration gap_: the disparity between the general capabilities of foundation models and the domain-specific expertise required for agents to produce outputs a practitioner would trust for consequential decisions.

Two dominant paradigms address this challenge.

The Code-First Paradigm. Developers build domain agents by writing deterministic pipelines, API integrations, and rule-based logic \[[7](https://arxiv.org/html/2603.10808v1#bib.bib7), [8](https://arxiv.org/html/2603.10808v1#bib.bib8)\]. This paradigm yields reliable, reproducible agents but struggles to capture nuanced, judgment-heavy aspects of expert practice. A code-first medical triage agent can reliably classify symptoms but cannot replicate the interpretive judgment of a clinician who recognizes that a symptom constellation means something different in the context of a patient’s full history. The paradigm’s deeper limitation is temporal: code captures the developer’s understanding at the time of writing, and updating requires expensive engineering cycles.

The Prompt-First Paradigm. Users encode expertise through elaborate system prompts, persona definitions, and few-shot demonstrations \[[9](https://arxiv.org/html/2603.10808v1#bib.bib9), [10](https://arxiv.org/html/2603.10808v1#bib.bib10)\]. This approach is more accessible but faces a scaling problem: as domain complexity grows, the prompt expands until it exceeds context-window limits or degrades inference quality \[[11](https://arxiv.org/html/2603.10808v1#bib.bib11)\]. Moreover, prompts are static snapshots with no built-in mechanism for learning from operational experience. Prompt optimization tools like DSPy \[[10](https://arxiv.org/html/2603.10808v1#bib.bib10)\] can tune parameters, but the fundamental artifact remains a fixed text.

Both paradigms share a critical assumption: that agent development is a _discrete phase that precedes deployment_. We argue that this assumption creates a structural mismatch with how domain expertise is acquired and maintained.

As Polanyi \[[12](https://arxiv.org/html/2603.10808v1#bib.bib12)\] and Nonaka and Takeuchi \[[13](https://arxiv.org/html/2603.10808v1#bib.bib13)\] observed, domain expertise is substantially _tacit_—practitioners know more than they can articulate at any given moment. Expert decision-making is shaped by pattern recognition, contextual judgment, and accumulated case memory that resists comprehensive upfront formalization \[[14](https://arxiv.org/html/2603.10808v1#bib.bib14), [15](https://arxiv.org/html/2603.10808v1#bib.bib15)\]. Moreover, expertise _evolves_: practitioners continuously update their mental models based on new experiences. A static encoding begins degrading in value from the moment of its creation.

We propose a third paradigm: Nurture-First Development (NFD). In this paradigm, the agent is not “built” and then “deployed”—it is _born_ with minimal scaffolding and then _raised_ through sustained interaction with its user. Development and deployment are concurrent, interleaved processes. The agent’s domain expertise grows organically through daily use, accumulates in its memory system as fragmented experiential data, and is periodically consolidated into structured knowledge assets through deliberate _crystallization_ processes.

This paradigm draws direct inspiration from modern agent infrastructures. OpenClaw \[[4](https://arxiv.org/html/2603.10808v1#bib.bib4)\] exemplifies the enabling architecture: workspace-first design with structured identity files, modular skills loaded on demand, persistent memory with semantic search, and community-contributed skill ecosystems. Claude Code \[[5](https://arxiv.org/html/2603.10808v1#bib.bib5)\] demonstrates how agentic tools with persistent project memory can co-evolve with developers through sustained interaction. These platforms implicitly support the nurture-first pattern—our contribution is to formally articulate and systematize it as a development methodology.

The contributions of this paper are:

1.  1.
    
    A formal characterization of the Nurture-First Development paradigm and its principled distinction from code-first and prompt-first approaches (Section [3](https://arxiv.org/html/2603.10808v1#S3 "3 The Nurture-First Development Paradigm ‣ Nurture-First Agent Development: Building Domain-Expert AI Agents Through Conversational Knowledge Crystallization")).
    
2.  2.
    
    A _Three-Layer Cognitive Architecture_ that organizes agent knowledge by volatility and personalization degree, enabling clear separation between scaffolded structure and nurtured content (Section [4](https://arxiv.org/html/2603.10808v1#S4 "4 Three-Layer Cognitive Architecture ‣ Nurture-First Agent Development: Building Domain-Expert AI Agents Through Conversational Knowledge Crystallization")).
    
3.  3.
    
    The _Knowledge Crystallization Cycle_ as the core developmental mechanism, with formal definitions of crystallization operations, efficiency metrics, and an algorithmic specification (Section [5](https://arxiv.org/html/2603.10808v1#S5 "5 The Knowledge Crystallization Cycle ‣ Nurture-First Agent Development: Building Domain-Expert AI Agents Through Conversational Knowledge Crystallization")).
    
4.  4.
    
    A _Dual-Workspace Pattern_ and _Spiral Development Model_ that operationalize NFD into a practical development workflow (Section [6](https://arxiv.org/html/2603.10808v1#S6 "6 Operational Framework ‣ Nurture-First Agent Development: Building Domain-Expert AI Agents Through Conversational Knowledge Crystallization")).
    
5.  5.
    
    An illustrative case study applying NFD to the construction of a financial research agent for U.S. equity analysis (Section [7](https://arxiv.org/html/2603.10808v1#S7 "7 Case Study: Financial Research Agent ‣ Nurture-First Agent Development: Building Domain-Expert AI Agents Through Conversational Knowledge Crystallization")).
    

Figure [1](https://arxiv.org/html/2603.10808v1#S1.F1 "Figure 1 ‣ 1 Introduction ‣ Nurture-First Agent Development: Building Domain-Expert AI Agents Through Conversational Knowledge Crystallization") provides an integrated overview of the NFD framework, illustrating how these contributions form a coherent paradigm. The Three-Layer Cognitive Architecture (center) organizes agent knowledge by volatility; the Knowledge Crystallization Cycle (surrounding ring) drives progressive knowledge consolidation; the Dual-Workspace Pattern (flanking panels) separates developmental and operational concerns; and the Spiral Development Model (outer trajectory) governs the macro-level lifecycle. The remainder of this paper develops each component in turn.

![Refer to caption](https://arxiv.org/html/2603.10808v1/img/fig_nfd_overview.jpg)

Figure 1: Integrated overview of the Nurture-First Development framework. The diagram unifies the four core contributions: ➀ the _Three-Layer Cognitive Architecture_ (center stack) organizing knowledge by volatility—Constitutional (blue, low), Skill (teal, medium), and Experiential (amber, high); ➁ the _Knowledge Crystallization Cycle_ (surrounding ring) with four phases—Conversational Immersion, Experiential Accumulation, Deliberate Crystallization, and Grounded Application; ➂ the _Dual-Workspace Pattern_ (left: Surgical Workspace for crystallization; right: Nurturing Workspace for operational dialogue); and ➃ the _Spiral Development Model_ (outer expanding trajectory) through which these components interact across successive development revolutions. Arrows trace the flow of knowledge: tacit expertise enters through conversation (right), accumulates as experiential records (bottom), is crystallized into structured skill references (left), and grounds future interactions at progressively higher baselines (top). Section numbers indicate where each component is formally developed.

## 2 Related Work

Agent Frameworks and Architectures. The agent landscape has evolved from monolithic systems to modular, composable architectures. LangChain \[[7](https://arxiv.org/html/2603.10808v1#bib.bib7)\] and LlamaIndex \[[8](https://arxiv.org/html/2603.10808v1#bib.bib8)\] popularized pipeline-based approaches; ReAct \[[16](https://arxiv.org/html/2603.10808v1#bib.bib16)\] introduced the reasoning-and-acting loop now foundational to modern designs. AutoGPT \[[1](https://arxiv.org/html/2603.10808v1#bib.bib1)\] pioneered autonomous goal decomposition but exposed the fragility of fully autonomous agents. CrewAI \[[17](https://arxiv.org/html/2603.10808v1#bib.bib17)\], MetaGPT \[[2](https://arxiv.org/html/2603.10808v1#bib.bib2)\], and AutoGen \[[3](https://arxiv.org/html/2603.10808v1#bib.bib3)\] explored multi-agent collaboration. Sumers et al. \[[18](https://arxiv.org/html/2603.10808v1#bib.bib18)\] proposed cognitive architectures drawing on classical AI, and comprehensive surveys have charted the broader landscape \[[6](https://arxiv.org/html/2603.10808v1#bib.bib6)\]. OpenClaw \[[4](https://arxiv.org/html/2603.10808v1#bib.bib4)\] introduced workspace-first architecture with persistent memory, modular skills, and structured identity files—features that implicitly enable the nurture-first pattern we formalize here.

Knowledge Engineering and Elicitation. The challenge of encoding expert knowledge into computational systems has a long history in knowledge engineering \[[19](https://arxiv.org/html/2603.10808v1#bib.bib19)\]. Traditional approaches involved structured interviews and protocol analysis to extract and formalize expert knowledge into rule-based systems \[[20](https://arxiv.org/html/2603.10808v1#bib.bib20)\]. Nonaka and Takeuchi’s SECI model \[[13](https://arxiv.org/html/2603.10808v1#bib.bib13)\] describes organizational knowledge transformation through four modes: Socialization (tacit to tacit), Externalization (tacit to explicit), Combination (explicit to explicit), and Internalization (explicit to tacit). Our Knowledge Crystallization Cycle can be understood as an operationalization of the _Externalization_ mode within a human-agent interaction context, where the agent’s memory system serves as the medium for tacit-to-explicit conversion. The Dreyfus model of skill acquisition \[[14](https://arxiv.org/html/2603.10808v1#bib.bib14)\]—which identifies five stages from novice to expert—further informs our understanding of how expertise develops through progressive stages, a trajectory that NFD mirrors in the agent context.

Interactive Machine Teaching and Human-AI Collaboration. Interactive Machine Teaching (IMT) \[[21](https://arxiv.org/html/2603.10808v1#bib.bib21)\] explores how humans can teach machine learning systems through natural interaction rather than formal training data. Amershi et al. \[[22](https://arxiv.org/html/2603.10808v1#bib.bib22)\] established guidelines for human-AI interaction design, emphasizing the importance of supporting user-driven customization and learning from user behavior. Our approach extends IMT into the agent domain, encompassing not just concept transfer but the progressive co-construction of a shared cognitive framework between human and agent. Kolb’s experiential learning theory \[[23](https://arxiv.org/html/2603.10808v1#bib.bib23)\] and Lave and Wenger’s situated learning framework \[[24](https://arxiv.org/html/2603.10808v1#bib.bib24)\] provide theoretical grounding for our emphasis on learning through situated practice rather than abstract instruction.

Memory-Augmented and Self-Improving Agents. Retrieval-Augmented Generation (RAG) \[[25](https://arxiv.org/html/2603.10808v1#bib.bib25)\] established the paradigm of augmenting LLM outputs with retrieved context. MemGPT \[[26](https://arxiv.org/html/2603.10808v1#bib.bib26)\] introduced OS-inspired memory management with explicit tiers, while Generative Agents \[[27](https://arxiv.org/html/2603.10808v1#bib.bib27)\] demonstrated emergent behavior through experience-based memory. Reflexion \[[28](https://arxiv.org/html/2603.10808v1#bib.bib28)\] showed improvement through verbal self-reflection, Voyager \[[29](https://arxiv.org/html/2603.10808v1#bib.bib29)\] demonstrated skill acquisition through a growing library, and Madaan et al. \[[30](https://arxiv.org/html/2603.10808v1#bib.bib30)\] introduced iterative self-refinement. ExpeL \[[31](https://arxiv.org/html/2603.10808v1#bib.bib31)\] demonstrated that agents can extract reusable insights from task experience without parameter updates, and recent work on self-evolving agents \[[32](https://arxiv.org/html/2603.10808v1#bib.bib32)\] and lifelong learning roadmaps \[[33](https://arxiv.org/html/2603.10808v1#bib.bib33)\] has begun formalizing continuous improvement through experience. These systems provide infrastructure upon which NFD builds, yet none frames the process as a holistic development methodology centered on the human-agent co-construction of domain expertise.

Prompt Engineering and Optimization. DSPy \[[10](https://arxiv.org/html/2603.10808v1#bib.bib10)\] formalized prompt optimization as a programmatic process, while Constitutional AI \[[9](https://arxiv.org/html/2603.10808v1#bib.bib9)\] introduced the idea of encoding behavioral principles as persistent constraints. RLHF \[[34](https://arxiv.org/html/2603.10808v1#bib.bib34)\] demonstrated how human feedback can align model behavior with user preferences. The prompt-first paradigm draws on these traditions. However, prompt engineering treats the prompt as a _static artifact_ to be optimized, whereas NFD treats the agent’s knowledge base as a _living system_ that grows through interaction. The distinction is analogous to the difference between compiling a textbook and mentoring an apprentice.

## 3 The Nurture-First Development Paradigm

### 3.1 Core Propositions

We define Nurture-First Development through three foundational propositions:

These propositions collectively redefine the development lifecycle. Rather than a linear pipeline from specification to deployment, NFD operates as a continuous spiral where each interaction simultaneously serves operational and developmental purposes. The metaphor of “nurturing” is deliberate: like mentoring an apprentice, the process is incremental, bidirectional, and yields results that emerge organically from sustained interaction.

### 3.2 Paradigm Comparison

![Refer to caption](https://arxiv.org/html/2603.10808v1/img/fig_paradigm_comparison.jpg)

Figure 2: Three paradigms of agent development. Code-First and Prompt-First follow a linear develop-then-deploy lifecycle with a hard boundary between construction and operation. Nurture-First dissolves this boundary: a spiral of scaffolding, nurturing, and crystallization phases interleaves development with deployment, enabling continuous knowledge growth throughout the agent’s operational lifetime.

Table [1](https://arxiv.org/html/2603.10808v1#S3.T1 "Table 1 ‣ 3.2 Paradigm Comparison ‣ 3 The Nurture-First Development Paradigm ‣ Nurture-First Agent Development: Building Domain-Expert AI Agents Through Conversational Knowledge Crystallization") summarizes the key differences across the three paradigms along ten critical dimensions. Figure [2](https://arxiv.org/html/2603.10808v1#S3.F2 "Figure 2 ‣ 3.2 Paradigm Comparison ‣ 3 The Nurture-First Development Paradigm ‣ Nurture-First Agent Development: Building Domain-Expert AI Agents Through Conversational Knowledge Crystallization") illustrates the structural difference in development lifecycles.

Table 1: Comparative analysis of agent development paradigms across ten dimensions.

A critical distinction lies in _who develops the agent_. In code-first, a software engineer maintains logic; in prompt-first, a prompt engineer crafts prompts; in nurture-first, the _domain practitioner_ is the primary developer—their daily interaction constitutes the development process. This democratizes agent development for practitioners with deep domain expertise but limited engineering skills.

The _scalability ceiling_ also differs fundamentally. Code-first agents are limited by engineering capacity; prompt-first agents by context window size. NFD agents are bounded by memory search quality: vast experiential knowledge can be accumulated, but practical utility depends on how effectively retrieval surfaces relevant memories at inference time.

### 3.3 Applicability Conditions

NFD is not universally superior to existing paradigms. It is most appropriate when the following conditions hold:

1.  1.
    
    Domain expertise is substantially tacit. The practitioner cannot fully articulate their decision-making process upfront but can recognize and explain their reasoning in context when confronted with specific situations \[[12](https://arxiv.org/html/2603.10808v1#bib.bib12)\].
    
2.  2.
    
    Expertise is highly personal. Different practitioners in the same domain have legitimately different approaches, and the agent’s value derives from alignment with a _specific_ practitioner’s framework rather than encoding a universal best practice.
    
3.  3.
    
    Expertise evolves continuously. The domain environment changes frequently enough that any static encoding requires regular updates, making the maintenance cost of code-first or prompt-first agents prohibitively high.
    
4.  4.
    
    The interaction pattern is conversational. The user interacts with the agent through dialogue, providing natural opportunities for knowledge transfer during operational use.
    
5.  5.
    
    Experiential pattern recognition is valuable. The agent’s ability to recall and reference the user’s past experiences, decisions, and outcomes is a significant source of analytical value.
    

Domains satisfying these criteria include professional advisory work (legal, medical, financial), academic research, creative practice, strategic planning, and any skilled practice where “judgment” is the differentiating factor. Domains where expertise is fully formalizable and static (e.g., tax form processing) are better served by code-first approaches.

## 4 Three-Layer Cognitive Architecture

A central challenge in NFD is organizing the agent’s growing knowledge base so that different knowledge types are stored, accessed, and updated through mechanisms matched to their characteristics. We propose a Three-Layer Cognitive Architecture that partitions knowledge along two dimensions: volatility (how frequently the knowledge changes) and personalization degree (how specific the knowledge is to an individual user). This design draws on hierarchical memory systems in cognitive science \[[23](https://arxiv.org/html/2603.10808v1#bib.bib23)\] and tiered memory architectures in recent agent systems \[[26](https://arxiv.org/html/2603.10808v1#bib.bib26), [18](https://arxiv.org/html/2603.10808v1#bib.bib18)\].

![Refer to caption](https://arxiv.org/html/2603.10808v1/img/fig_architecture.jpg)

Figure 3: Three-Layer Cognitive Architecture. Knowledge is organized into three layers by volatility and personalization degree. The Constitutional Layer (low volatility, loaded every session) contains identity and principles. The Skill Layer (medium volatility, loaded on demand) contains structured domain knowledge. The Experiential Layer (high volatility, searched semantically) contains accumulated operational experience. Upward _crystallization_ arrows represent knowledge consolidation; downward _grounding_ arrows represent interpretive application.

### 4.1 Constitutional Layer

The Constitutional Layer contains the agent’s foundational identity, behavioral principles, and operational rules. In modern agent architectures such as OpenClaw \[[4](https://arxiv.org/html/2603.10808v1#bib.bib4)\], this corresponds to bootstrap files loaded into the system prompt on every session—persona definitions (SOUL.md), behavioral boundaries, operational rules (AGENTS.md), user profile (USER.md), and core memory summaries (MEMORY.md).

Characteristics: (a) Loaded every session as part of the system prompt; (b) low volatility, updated only when fundamental beliefs or principles change; (c) low-to-medium personalization; (d) acts as an implicit constraint on all agent behavior, including how other layers are interpreted; (e) size-sensitive, as it consumes context window on every interaction, typically occupying 10–15% of available context.

Design Principle: The Constitutional Layer should contain _indices and principles_, not detailed knowledge. A constitutional directive such as “Always apply the risk assessment framework before making recommendations” is appropriate; the full specification of that framework belongs in a Skill Layer reference file. This indexing strategy ensures that the Constitutional Layer remains concise while providing navigational pointers to deeper knowledge.

### 4.2 Skill Layer

The Skill Layer contains modular, task-specific capabilities packaged as reusable units. Each skill encapsulates: (i) instructional prompts defining how to perform a specific task, (ii) reference knowledge files containing domain knowledge needed for the task, and (iii) optionally, executable scripts for deterministic data processing. In OpenClaw’s architecture, these are organized as skill folders containing SKILL.md, references/, and scripts/ directories.

Characteristics: (a) Loaded on demand when the agent judges relevance to the current task; (b) medium volatility, updated periodically as domain understanding deepens through crystallization; (c) medium personalization—the skill’s task logic is generalizable, but reference knowledge may encode a practitioner’s specific analytical framework; (d) the primary container for crystallized knowledge assets; (e) no inherent size constraint beyond practical file length limits.

Design Principle: Skills should follow the Single Responsibility Principle—each handling one well-defined task. Complex workflows emerge from the agent’s reasoning about which skills to invoke, not from hard-coded dependencies. Inter-skill coordination occurs through shared memory files. Community-contributed skill ecosystems \[[4](https://arxiv.org/html/2603.10808v1#bib.bib4)\] enable rapid capability expansion while maintaining modularity.

### 4.3 Experiential Layer

The Experiential Layer contains the agent’s accumulated operational experience: daily interaction logs, case memories, identified behavioral patterns, performance statistics, and all knowledge arising from use rather than specification. This corresponds to persistent memory directories with dated entries (memory/YYYY-MM-DD.md) and specialized memory files (error patterns, case libraries).

Characteristics: (a) Accessed via semantic search (vector-based retrieval) or direct file read; (b) high volatility, with new entries added daily; (c) high personalization, inherently unique to each user-agent pair; (d) the raw material from which crystallization produces structured Skill Layer knowledge; (e) grows indefinitely, requiring periodic curation to maintain signal-to-noise ratio.

Design Principle: The Experiential Layer should be optimized for write-heavy, search-friendly operation. Daily logs should be append-only; a separate curation process synthesizes durable insights upward into higher layers. Temporal decay mechanisms \[[26](https://arxiv.org/html/2603.10808v1#bib.bib26)\] naturally handle relevance ranking of old versus new experiences.

### 4.4 Cross-Layer Information Flow

The three layers participate in a dynamic, bidirectional information flow (Figure [3](https://arxiv.org/html/2603.10808v1#S4.F3 "Figure 3 ‣ 4 Three-Layer Cognitive Architecture ‣ Nurture-First Agent Development: Building Domain-Expert AI Agents Through Conversational Knowledge Crystallization")):

Downward flow (Grounding): Constitutional principles and Skill knowledge provide the interpretive framework for new experiences. The agent reads relevant Skill references constrained by Constitutional principles; the experiential record is stored with this interpretive context attached, enriching future retrievability.

Upward flow (Crystallization): Accumulated experiential data is periodically consolidated into structured knowledge updating the Skill Layer or, less frequently, the Constitutional Layer. This is the core developmental mechanism of NFD (Section [5](https://arxiv.org/html/2603.10808v1#S5 "5 The Knowledge Crystallization Cycle ‣ Nurture-First Agent Development: Building Domain-Expert AI Agents Through Conversational Knowledge Crystallization")).

Lateral flow (Memory-mediated coordination): Skills coordinate through shared memory files rather than direct invocation. This loose coupling avoids context explosion from loading multiple Skills simultaneously while enabling emergent cross-skill reasoning.

## 5 The Knowledge Crystallization Cycle

The Knowledge Crystallization Cycle (KCC) is the core developmental mechanism of NFD—the process by which fragmented, contextual knowledge embedded in conversational interactions is progressively transformed into structured, reusable, and transferable knowledge assets. Drawing on Nonaka and Takeuchi’s concept of knowledge externalization \[[13](https://arxiv.org/html/2603.10808v1#bib.bib13)\], the KCC operationalizes tacit-to-explicit conversion within a human-agent interaction context, with the agent’s memory system serving as the medium for transformation.

### 5.1 Four Phases

Phase 1: Conversational Immersion. The user and agent engage in normal operational interaction—analyzing situations, making decisions, reflecting on outcomes. Knowledge transfer occurs implicitly through dialogue rather than explicit “teaching” sessions. When a user explains “This reminds me of last quarter—the same pattern of early consensus followed by sudden reversal,” they transfer complex, context-rich pattern recognition that resists upfront formalization. The agent gains access to the user’s _reasoning process_, not just conclusions. Immersion is most effective when the agent possesses enough baseline knowledge to be a meaningful conversational partner.

Phase 2: Experiential Accumulation. Every interaction generates experiential data logged in the agent’s memory system. We identify six categories of experiential knowledge:

1.  (i)
    
    _Operational Records_—decisions made, actions taken, outcomes observed.
    
2.  (ii)
    
    _Reasoning Traces_—explanations of decision logic, including assumptions and alternatives considered.
    
3.  (iii)
    
    _Pattern Observations_—regularities noticed across multiple experiences (“every time X happens, Y tends to follow”).
    
4.  (iv)
    
    _Error Records_—mistakes and their analysis, including what went wrong and the corrective principle.
    
5.  (v)
    
    _Contextual Annotations_—environmental metadata providing interpretive context.
    
6.  (vi)
    
    _Insight Fragments_—standalone principles articulated during conversation (“I’ve realized that…” or “the key thing about this domain is…”).
    

Not all experiential data requires crystallization. Insight fragments may be immediately promotable to higher layers. Error records typically require accumulation before patterns become visible. Operational records contribute primarily to aggregate statistics. The semi-structured nature of these categories, facilitated by consistent tagging (e.g., \[DECISION\], \[INSIGHT\], \[ERROR\]), enables efficient extraction during crystallization.

![Refer to caption](https://arxiv.org/html/2603.10808v1/img/fig_crystallization_cycle.jpg)

Figure 4: The Knowledge Crystallization Cycle. Four phases form an ascending spiral: (1) Conversational Immersion generates knowledge fragments through operational dialogue; (2) Experiential Accumulation logs and tags these fragments in persistent memory; (3) Deliberate Crystallization consolidates patterns into structured knowledge assets; (4) Grounded Application deploys crystallized knowledge in practice, generating new experiences at a higher baseline. Each revolution raises the agent’s knowledge fidelity.

Phase 3: Deliberate Crystallization. Unlike the organic first two phases, crystallization is a deliberate, periodic process that typically requires the surgical workspace (Section [6](https://arxiv.org/html/2603.10808v1#S6 "6 Operational Framework ‣ Nurture-First Agent Development: Building Domain-Expert AI Agents Through Conversational Knowledge Crystallization")). It involves five sub-operations: (a) _Pattern Extraction_—mining the experiential corpus for recurring patterns through both automated analysis and human review; (b) _Knowledge Structuring_—organizing extracted patterns into Skill Layer formats (reference documents, decision frameworks, case libraries); (c) _De-contextualization_—removing situation-specific details to produce generalizable principles; (d) _Validation_—checking crystallized knowledge against the full experiential corpus to confirm patterns are genuinely supported; and (e) _Integration_—writing validated assets into appropriate layers with version tracking.

Phase 4: Grounded Application. Crystallized knowledge enters active service in subsequent interactions, improving immediate performance while generating new experiential data that may confirm, refine, or _challenge_ crystallized patterns. This feedback loop is essential: crystallization is not one-way distillation but a _hypothesis-generating process_. Crystallized patterns are hypotheses that must be continuously tested against new experience, with contradictions triggering re-crystallization.

### 5.2 Formal Model

We formalize the key constructs of the Knowledge Crystallization Cycle.

###### Definition 1 (Agent Knowledge State).

An agent’s knowledge state at time is a tuple , where is the Constitutional Layer content, is the set of Skill Layer reference contents, and is the set of Experiential Layer entries.

###### Definition 2 (Experiential Accumulation).

After a conversational interaction at time (where is the user input and the agent response), the experiential layer is updated:

| Column 1 | Column 2 | Column 3 | Column 4 |
| --- | --- | --- | --- |
|  |  |  | (1) |

where is the experience extraction function producing a structured experiential record from the raw interaction.

###### Definition 3 (Knowledge Crystallization).

A crystallization operation at time is a function that transforms the current knowledge state:

| Column 1 | Column 2 | Column 3 | Column 4 |
| --- | --- | --- | --- |
|  |  |  | (2) |

where typically (experiential entries are consolidated) and (information content of the Skill Layer increases or remains equal).

We model the value of an agent’s knowledge state as:

| Column 1 | Column 2 | Column 3 | Column 4 |
| --- | --- | --- | --- |
|  |  |  | (3) |

where measures the coverage and diversity of experiential data, measures the quality and completeness of crystallized skill knowledge, measures the degree to which constitutional principles match the user ’s actual values and preferences, and are domain-dependent weights. The dominant term shifts over the agent’s lifecycle: in early nurturing, dominates (new experiences are highly valuable); after initial crystallization, dominates (structured knowledge enables qualitatively better reasoning); in mature agents, differentiates agents of comparable capability.

We define crystallization efficiency as:

| Column 1 | Column 2 | Column 3 | Column 4 |
| --- | --- | --- | --- |
|  |  |  | (4) |

Crystallization efficiency depends on three factors: (i) _diversity_ of accumulated experiences—a corpus with varied situations crystallizes better than one with repetitive data; (ii) _annotation quality_—experiences with explicit reasoning traces crystallize more efficiently than bare operational records; and (iii) _pattern density_ inherent in the domain—domains with strong regularities yield higher efficiency than those dominated by idiosyncratic situations.

###### Proposition 1 (Non-decreasing Value).

Under the assumption that crystallization operations are validated (i.e., only genuinely supported patterns are promoted to the Skill Layer), the value function is non-decreasing across crystallization cycles:

| Column 1 | Column 2 | Column 3 | Column 4 |
| --- | --- | --- | --- |
|  |  |  | (5) |

This follows from the definition of crystallization: ensures does not decrease, while validated crystallization preserves the experiential coverage captured by , since consolidated entries retain their informational content in structured form.

This property distinguishes NFD from paradigms where knowledge updates may introduce regressions. The human validation step in crystallization (Algorithm [1](https://arxiv.org/html/2603.10808v1#alg1 "Algorithm 1 ‣ 5.3 Crystallization Process ‣ 5 The Knowledge Crystallization Cycle ‣ Nurture-First Agent Development: Building Domain-Expert AI Agents Through Conversational Knowledge Crystallization"), line 3) serves as the critical safeguard ensuring monotonic improvement.

### 5.3 Crystallization Process

Algorithm [1](https://arxiv.org/html/2603.10808v1#alg1 "Algorithm 1 ‣ 5.3 Crystallization Process ‣ 5 The Knowledge Crystallization Cycle ‣ Nurture-First Agent Development: Building Domain-Expert AI Agents Through Conversational Knowledge Crystallization") formalizes the crystallization process as a sequence of operations performed in the surgical workspace.

Algorithm 1 Knowledge Crystallization Process

1: Knowledge state

, scope

2: Updated knowledge state

3:

Select relevant entries

4:

Automated pattern detection

5:

User validates patterns

6:

Knowledge assets to produce

7: for each validated pattern

do

8:   

Format for Skill Layer

9:   

Generalize

10:   if

then Check against full corpus

11:    

12:   end if

13: end for

14:

Update Skill Layer

15:

Consolidate entries

16:

If warranted

17: return

The algorithm highlights the _human-in-the-loop_ nature of crystallization: automated pattern extraction proposes candidates, but user validation (line 3) ensures that only meaningful patterns are promoted. The validation step (line 8) provides an additional safeguard by checking that crystallized knowledge is genuinely supported by the full experiential corpus, not just the scoped subset.

### 5.4 Crystallization Triggers

We identify three triggering modes: (a) _Scheduled crystallization_—performed at regular intervals (weekly, monthly), suitable for domains with steady experiential accumulation; (b) _Threshold-triggered crystallization_—initiated when the volume of un-crystallized experiential data exceeds a configurable threshold or when performance metrics indicate behavioral drift; and (c) _Event-triggered crystallization_—initiated after significant domain events (e.g., regime changes, project phase transitions, regulatory updates) that may require updating crystallized knowledge. In practice, most implementations combine scheduled and event-triggered crystallization, with the user exercising final judgment on timing.

## 6 Operational Framework

### 6.1 The Dual-Workspace Pattern

NFD operationally requires two distinct interaction environments that serve complementary purposes (Figure [5](https://arxiv.org/html/2603.10808v1#S6.F5 "Figure 5 ‣ 6.1 The Dual-Workspace Pattern ‣ 6 Operational Framework ‣ Nurture-First Agent Development: Building Domain-Expert AI Agents Through Conversational Knowledge Crystallization")).

![Refer to caption](https://arxiv.org/html/2603.10808v1/img/fig_dual_workspace.jpg)

Figure 5: The Dual-Workspace Pattern. The _Surgical Workspace_ (left) provides full filesystem access for batch processing, crystallization, and skill development. The _Nurturing Workspace_ (right) is the agent’s runtime environment for daily conversational interaction. Both operate on shared state—the agent’s file system—enabling seamless knowledge transfer between development and operational modes.

The Surgical Workspace is a development environment with full programmatic access to the agent’s file system—the workspace directory, memory files, skill definitions, and configuration. It handles operations that are structural, batch-oriented, or analytically complex: initial scaffolding of the workspace, bulk processing of historical data into memory format, crystallization operations requiring analysis of large experiential corpora, skill development and refactoring, and statistical analysis of agent performance. The surgical workspace treats the agent’s knowledge base as a _data structure to be analyzed and optimized_. Agentic coding tools such as Claude Code \[[5](https://arxiv.org/html/2603.10808v1#bib.bib5)\], with their persistent project memory and file manipulation capabilities, are well-suited for this role.

The Nurturing Workspace is the agent’s runtime environment—the conversational channel through which the user and agent interact in daily operational use. The agent maintains its persistent identity, accesses memory through semantic retrieval, and invokes skills as needed. This is where conversational immersion and experiential accumulation occur naturally. Platforms like OpenClaw \[[4](https://arxiv.org/html/2603.10808v1#bib.bib4)\], with their persistent memory, skill invocation infrastructure, and multi-channel communication, provide the foundation for this workspace.

The key insight is _separation of concerns_: the surgical workspace handles structural development (scaffolding, crystallization, refactoring), while the nurturing workspace handles conversational growth (immersion, accumulation). Both operate on shared state—the agent’s file system—enabling seamless knowledge transfer. This separation reflects a fundamental difference in interaction modality: surgical operations demand precision and batch-processing capability; nurturing operations demand continuity, identity persistence, and conversational fluency.

### 6.2 The Spiral Development Model

NFD follows a spiral development trajectory \[[35](https://arxiv.org/html/2603.10808v1#bib.bib35)\] where scaffolding and nurturing phases alternate, connected by crystallization checkpoints (Figure [6](https://arxiv.org/html/2603.10808v1#S6.F6 "Figure 6 ‣ 6.2 The Spiral Development Model ‣ 6 Operational Framework ‣ Nurture-First Agent Development: Building Domain-Expert AI Agents Through Conversational Knowledge Crystallization")).

![Refer to caption](https://arxiv.org/html/2603.10808v1/img/fig_spiral_model.jpg)

Figure 6: The Spiral Development Model. An expanding spiral alternates between four quadrants: Scaffold (surgical workspace builds structure), Nurture (conversational interaction accumulates experience), Crystallize (surgical workspace consolidates knowledge), and Nurture<sup>+</sup> (agent applies crystallized knowledge at a higher baseline). Inner revolutions correspond to early phases; outer revolutions to mature operation. Radial expansion represents growing knowledge depth.

Phase 0: Bootstrap (1–3 days). The surgical workspace creates minimal viable scaffolding: directory structure, skeleton bootstrap files with initial persona and principles, and basic skill definitions. The goal is _bootability_, not completeness. If historical data exists, a Historical Data Migration accelerates early phases by converting records into memory format, annotating them with category tags, and running preliminary pattern extraction—compressing months of experiential accumulation into days of surgical processing.

Phase 1: Initial Nurturing (1–3 weeks). The user begins daily interaction, establishing Constitutional Layer elements through dialogue (beliefs, principles, risk attitudes) while generating the first wave of experiential data through normal operational use.

Crystallization Checkpoint 1. The surgical workspace performs the first crystallization: updating memory summaries with emergent principles, creating initial skill reference files from discussed domain knowledge, and identifying structural issues. This checkpoint often reveals discrepancies between the user’s self-reported framework and actual practice—a discovery that is itself valuable.

Phase 2: Structured Nurturing (1–3 months). With crystallized knowledge now available in skill references, the agent becomes a more capable conversational partner. Interactions shift from foundational knowledge transfer to operational collaboration—analyzing real situations together, applying frameworks, generating and discussing recommendations. The experiential corpus grows in both volume and quality.

Crystallization Checkpoint 2. A deeper crystallization: extracting behavioral patterns from the accumulated operational record, creating specialized memory files for recurring knowledge structures (case libraries, error pattern databases), and refining skill reference files based on how knowledge has been applied in practice.

Phase 3+: Mature Operation. With a substantial experiential base and well-crystallized skill references, crystallization becomes routine maintenance. Focus shifts to edge cases, novel situations, and continuous refinement. The agent may begin proactively proposing crystallization candidates based on self-detected patterns.

## 7 Case Study: Financial Research Agent

To ground the NFD methodology, we present a case study of building a financial research agent designed to serve as an equity research partner for U.S. public-market analysis. This domain satisfies all five applicability conditions: equity analysis expertise is substantially tacit (analysts develop intuitive pattern recognition), highly personal (different analysts maintain legitimately different frameworks), continuously evolving (market regimes shift), conversational (analyst work involves extensive discussion and interpretation), and pattern-recognition-intensive.

![Refer to caption](https://arxiv.org/html/2603.10808v1/img/fig_case_study.jpg)

Figure 7: NFD applied to financial research agent development. The timeline shows the spiral development trajectory: from initial scaffolding (market data skills, skeleton analytical framework) through nurturing phases (daily market discussions, earnings analysis) to crystallization checkpoints (extracting evaluation frameworks, risk heuristics). Below: progressive population of the three cognitive layers. Inset: growth in agent usefulness over 12 weeks.

Context. An equity research analyst with over five years of experience in U.S. equity markets sought to build an AI agent that functions as a research and decision-support partner. The analyst possessed a corpus of historical research notes (400 entries spanning 18 months) and a partially articulated multi-factor evaluation framework applied intuitively but never fully documented.

Bootstrap Phase (Days 1–2). Using the surgical workspace, the initial scaffolding was constructed: workspace directory structure, a persona file defining the agent as a “rigorous, evidence-based research partner,” and basic skills for market data retrieval, earnings analysis, and sector comparison. Historical research notes were migrated into the memory format via bulk processing. Preliminary pattern extraction identified 10 recurring analytical themes, 6 frequent judgment errors, and 3 distinct strategic approaches.

Phase 1: Initial Nurturing (Weeks 1–3). During three weeks of daily interaction, the analyst and agent engaged in real-time market discussions. Several important knowledge transfers occurred naturally:

-   •
    
    The analyst explained their multi-factor evaluation framework across 5 conversations, revealing assessment criteria that had never been documented—including how the weighting of factors shifts depending on the macroeconomic environment.
    
-   •
    
    During earnings season, the agent captured the analyst’s nuanced view on how management guidance language correlates with subsequent performance—a form of tacit pattern recognition developed over years of experience.
    
-   •
    
    The analyst corrected 3 misinterpretations the agent had derived from the historical data, each correction generating a detailed reasoning trace in the experiential log.
    
-   •
    
    15 insight fragments were captured through natural dialogue, including several the analyst described as “things I knew but had never articulated.”
    

Crystallization Checkpoint 1 (End of Week 3). Crystallization produced: (a) a structured multi-factor evaluation reference file for the analytical skill, with explicit factor weights and conditional logic, (b) an updated memory summary reflecting refined investment principles, (c) an error pattern library with 8 historical and 2 newly identified judgment biases, and (d) the discovery that one of the 3 “approaches” from the historical data was actually two distinct strategies—the analyst confirmed this, noting they had never explicitly distinguished them before.

Phase 2: Structured Nurturing (Months 1–3). With crystallized frameworks available, the agent became a substantially more capable analytical partner. Table [2](https://arxiv.org/html/2603.10808v1#S7.T2 "Table 2 ‣ 7 Case Study: Financial Research Agent ‣ Nurture-First Agent Development: Building Domain-Expert AI Agents Through Conversational Knowledge Crystallization") summarizes progression metrics across the development lifecycle.

Table 2: Agent development progression metrics.

The agent successfully recalled relevant historical cases in 12 analytical discussions, drawing from the migrated historical corpus. It flagged potential judgment biases on 4 occasions—the analyst credited 2 of these interventions with improving decision quality. A second crystallization produced refined sector analysis frameworks, enriched case libraries with 12 new documented examples, and a newly formalized approach to integrating macroeconomic indicators into individual equity evaluation.

### 7.1 Illustrative Nurturing Episodes

To concretize how NFD operates at the interaction level, we present three representative episodes that illustrate the core dynamics of conversational nurturing (see Figure [8](https://arxiv.org/html/2603.10808v1#S7.F8 "Figure 8 ‣ 7.1 Illustrative Nurturing Episodes ‣ 7 Case Study: Financial Research Agent ‣ Nurture-First Agent Development: Building Domain-Expert AI Agents Through Conversational Knowledge Crystallization") for the micro-process overview).

![Refer to caption](https://arxiv.org/html/2603.10808v1/img/fig_nurturing_detail.jpg)

Figure 8: Micro-process of conversational nurturing. Three representative interaction episodes illustrating how domain expertise is progressively encoded through the NFD cycle. _Episode A_: Semantic correction and framework refinement through error identification. _Episode B_: Strategy externalization through guided dialogue, where tacit investment logic is made explicit and crystallized into a reusable decision framework. _Episode C_: Emergent skill extension, where a new analytical capability arises organically from operational need. Arrows indicate knowledge flow between experiential logs, skill references, and constitutional principles.

Episode A: Semantic Correction and Framework Refinement. During Week 2, the agent applied its bootstrapped analytical framework to evaluate a semiconductor company and produced a “strong buy” recommendation based on high revenue growth and expanding gross margins. The analyst disagreed:

> _“Your analysis is mechanically correct, but you’re missing the capital expenditure cycle. In semiconductors, high capex today compresses free cash flow for 2–3 years. You need to weight FCF yield much more heavily for capex-intensive sectors—revenue growth alone is misleading here.”_

This single correction triggered three knowledge updates: (1) an experiential log entry tagged \[ERROR\]\[SECTOR-SPECIFIC\] recording the misapplication and the corrective principle; (2) a refinement to the multi-factor evaluation skill, adding sector-conditional factor weighting logic (“if capex-intensive sector, increase FCF weight by 1.5, decrease revenue growth weight by 0.7”); and (3) a new entry in the error pattern library documenting “sector-blind factor application” as a recurring bias to monitor. At the next crystallization checkpoint, this correction was generalized into a design principle: _all factor-based evaluations must incorporate sector-specific weighting adjustments_—a rule that the analyst had always applied intuitively but had never formalized.

Episode B: Strategy Externalization Through Dialogue. In Week 5, the analyst asked the agent to analyze a biotech company approaching a key FDA decision. The agent produced a standard risk-reward analysis, but the analyst steered the conversation toward their personal strategy for binary-event situations:

> _“For binary events like FDA decisions, I don’t just look at probability-weighted outcomes. I look at what I call ‘asymmetric conviction’—if the market is pricing in 50/50 odds but I see 70/30 based on the clinical data pattern, the edge isn’t in the probability itself but in the decay rate of uncertainty. As trial data accumulates, the market adjusts slowly. I want to be positioned before the inflection point.”_

This dialogue externalized a sophisticated, deeply personal investment strategy that the analyst had never documented. The agent logged the reasoning trace with tags \[INSIGHT\]\[STRATEGY\]\[BINARY-EVENT\]. Over subsequent conversations, the analyst elaborated on specific indicators they use to estimate the “decay rate of uncertainty” (e.g., insider transaction patterns, conference presentation tone shifts, analogous historical precedents). At Crystallization Checkpoint 2, these fragments were consolidated into a new skill reference file: binary-event-strategy.md, containing the formalized decision framework with entry criteria, position sizing logic, and exit triggers—a structured asset that would have been nearly impossible to produce through a traditional upfront specification process.

Episode C: Emergent Skill Extension. During Month 2, the analyst repeatedly asked the agent to cross-reference earnings call language across multiple quarters for the same company—comparing how management framing of “supply chain challenges” evolved from Q1 to Q3. The agent initially performed this as ad hoc retrieval from experiential logs, but the pattern recurred frequently enough that the analyst remarked:

> _“We keep doing this manually. Can you build a way to systematically track how management narrative evolves quarter over quarter? That drift in language is often more informative than the numbers themselves.”_

This request triggered a skill extension in the surgical workspace: a new narrative-drift-analysis skill was scaffolded, with an instructional prompt defining the task (extract and compare key narrative themes across sequential earnings transcripts), a reference file encoding the analyst’s taxonomy of narrative signals (e.g., “hedging language increase,” “forward guidance specificity,” “risk factor emphasis shift”), and a simple script for structured extraction. The skill was initially minimal, but through 8 subsequent uses in the nurturing workspace, the agent accumulated feedback and edge cases that were crystallized into a refined version—demonstrating how _new capabilities emerge organically from operational patterns rather than being specified upfront_.

These three episodes illustrate the core dynamics distinguishing NFD from static development approaches: (1) _corrections refine existing knowledge_ rather than being discarded as one-off fixes; (2) _tacit strategies are externalized incrementally_ through contextual dialogue rather than formal elicitation sessions; and (3) _new capabilities emerge from observed usage patterns_ rather than predetermined specifications. Crucially, each episode simultaneously serves an operational purpose (analyzing a real situation) and a developmental purpose (enriching the agent’s knowledge base)—the defining characteristic of the nurture-first paradigm.

### 7.2 Key Observations and Limitations

Three notable outcomes emerged from the full case study: First, the most valuable aspect of NFD was the _forced externalization_ of reasoning—explaining interpretive judgments to the agent revealed inconsistencies in the analyst’s framework that had previously gone unrecognized. Second, the agent’s ability to recall and reference the analyst’s own historical analyses proved unexpectedly valuable, functioning as an “institutional memory” that compensated for natural forgetting. Third, the iterative crystallization process produced methodology documentation more accurate than anything previously written manually, because it was derived from _observed practice_ rather than _self-reported theory_.

Limitations. This case study is illustrative rather than definitive. As a single-user deployment without a control group, it demonstrates the _feasibility_ of the NFD paradigm but does not constitute a rigorous empirical evaluation. The “usefulness” metric reflects subjective practitioner assessment rather than objective performance measurement. Controlled studies with multiple practitioners, standardized evaluation criteria, and comparison against code-first and prompt-first baselines are needed to establish the paradigm’s quantitative advantages.

## 8 Discussion

### 8.1 Relationship to Existing Methodologies

NFD shares conceptual elements with several established approaches while remaining methodologically distinct from each.

Like Agile software development \[[35](https://arxiv.org/html/2603.10808v1#bib.bib35)\], NFD is iterative and values working systems over comprehensive documentation. However, Agile iterations are developer-driven sprints producing code artifacts, while NFD iterations are user-driven conversational cycles producing knowledge artifacts. The “customer” in Agile is a stakeholder who provides requirements; the “user” in NFD is the domain expert who _is_ the primary knowledge source.

Like cognitive apprenticeship \[[15](https://arxiv.org/html/2603.10808v1#bib.bib15)\], NFD emphasizes learning through situated practice. The agent occupies a role analogous to an apprentice: initially possessing general capability but lacking domain-specific judgment, and acquiring expertise through observation of and interaction with an experienced practitioner. The key difference is _bidirectionality_—the agent simultaneously serves as a memory and analytical resource for the practitioner, creating a symbiotic rather than purely pedagogical relationship.

Like knowledge management systems \[[13](https://arxiv.org/html/2603.10808v1#bib.bib13), [20](https://arxiv.org/html/2603.10808v1#bib.bib20)\], NFD addresses expertise capture and organization. However, traditional KM treats knowledge as an organizational resource to be collected, while NFD treats it as a co-constructed cognitive asset existing in the interaction between a specific human and agent.

Like RLHF \[[34](https://arxiv.org/html/2603.10808v1#bib.bib34)\], NFD aligns agent behavior with user preferences. However, RLHF operates at the model weight level through gradient-based optimization, while NFD operates at the knowledge representation level through memory accumulation and crystallization—enriching the context within which the model operates without modifying the model itself.

### 8.2 Limitations and Open Challenges

Cold start problem. An agent in the early stages of nurturing provides limited value, potentially discouraging the sustained engagement required to reach productive capability. Historical data migration partially mitigates this but cannot substitute for genuine conversational nurturing, as migrated data lacks the reasoning traces and contextual richness of interactive exchange.

Scalability to organizations. NFD produces highly personalized agents optimized for individual users. Extending to organizational contexts requires addressing how individually-nurtured agents can share and synthesize knowledge—raising questions about knowledge ownership, conflict resolution, and aggregation of diverse experiential corpora.

Quality assurance. Unlike code (unit-testable) or prompts (benchmarkable), the quality of nurtured knowledge is difficult to assess objectively. The agent may absorb user biases alongside genuine expertise. Developing crystallization quality metrics—analogous to test coverage—is an open research direction.

Context window economics. The Three-Layer Architecture mitigates but does not eliminate finite context constraints. The Constitutional Layer must remain concise (10–15% of context), and the Experiential Layer’s value depends on memory search quality. Advances in long-context models and efficient retrieval will directly expand NFD’s ceiling.

Crystallization bottleneck. Crystallization currently requires semi-manual direction. Fully automated crystallization—where agents self-identify patterns and propose consolidation \[[32](https://arxiv.org/html/2603.10808v1#bib.bib32)\]—remains an open challenge. Periodic self-reflection mechanisms in platforms like OpenClaw \[[4](https://arxiv.org/html/2603.10808v1#bib.bib4)\] provide natural trigger points for self-directed crystallization.

### 8.3 Broader Implications

Knowledge assets and transferability. NFD creates a spectrum of transferable knowledge assets. _Scaffold packages_ (workspace templates, skill definitions) are highly portable but carry minimal domain value. _Crystallized knowledge packages_ (populated skill references, decision frameworks, case libraries) represent substantive domain knowledge but require de-personalization for transfer. The transferability-value tradeoff is inherent to the paradigm’s emphasis on personalized expertise.

Reflexive benefits for practitioners. The act of nurturing an agent functions as a structured reflection practice \[[23](https://arxiv.org/html/2603.10808v1#bib.bib23)\]. Externalizing tacit knowledge through dialogue creates a feedback loop where nurturing the agent simultaneously deepens the practitioner’s own self-understanding. The case study analyst reported that the NFD process revealed previously unrecognized inconsistencies in their decision-making framework. This bidirectional value creation—agent capability _and_ practitioner insight—is a distinctive property that sets NFD apart from purely tool-building approaches.

New roles in agent development. NFD implies the emergence of the _agent nurturer_—a practitioner who develops domain-expert agents through sustained conversational interaction and periodic crystallization, deploying domain expertise as the primary development tool rather than code or prompts.

## 9 Conclusion

We have proposed Nurture-First Development as a paradigm for building domain-expert AI agents, addressing the fundamental mismatch between the tacit, evolving nature of domain expertise and the static nature of traditional agent configurations. The core innovation lies in reframing agent development as a _continuous, conversational process_, with the Knowledge Crystallization Cycle as the mechanism that transforms fragmented experiential knowledge into structured, reusable assets. The Three-Layer Cognitive Architecture organizes knowledge by volatility and personalization, while the Dual-Workspace Pattern and Spiral Development Model provide a practical operational framework that accommodates both structural development and conversational growth.

NFD redefines who the “developer” of a domain-expert agent is: not the engineer or prompt engineer, but the _domain practitioner_ whose expertise is being encoded. The agent’s value derives from accumulated experiences, crystallized patterns, and depth of alignment with its human partner—properties that compound over time through sustained use, mirroring the dynamics of expertise itself rather than those of software.

Future work should address: (1) _automated crystallization algorithms_ enabling self-directed knowledge consolidation; (2) _multi-agent knowledge sharing_ for organizational contexts; (3) _crystallization quality metrics_ providing objective signals for knowledge asset quality; (4) _nurturing interaction design_ studying which conversational patterns produce highest-quality experiential data; and (5) _longitudinal empirical studies_ across diverse domains to validate the theoretical framework.

## References

-   \[1\] Significant Gravitas. Auto-GPT: An autonomous GPT-4 experiment. GitHub repository, 2023. URL [https://github.com/Significant-Gravitas/Auto-GPT](https://github.com/Significant-Gravitas/Auto-GPT).
-   \[2\] Sirui Hong, Mingchen Zhuge, Jonathan Chen, Xiawu Zheng, Yuheng Cheng, Ceyao Zhang, Jinlin Wang, Zili Wang, Steven Ka Shing Yau, Zijuan Lin, Liyang Zhou, Chenyu Ran, Lingfeng Xiao, Chenglin Wu, and Jürgen Schmidhuber. MetaGPT: Meta programming for a multi-agent collaborative framework. In _Proceedings of the International Conference on Learning Representations (ICLR)_, 2024.
-   \[3\] Qingyun Wu, Gagan Bansal, Jieyu Zhang, Yiran Wu, Beibin Li, Erkang Zhu, Li Jiang, Xiaoyun Zhang, Shaokun Zhang, Jiale Liu, Ahmed Hassan Awadallah, Ryen W. White, Doug Burger, and Chi Wang. AutoGen: Enabling next-gen LLM applications via multi-agent conversation, 2023.
-   \[4\] OpenClaw Contributors. OpenClaw: Personal AI agent infrastructure. GitHub repository, 2025. URL [https://github.com/openclaw/openclaw](https://github.com/openclaw/openclaw).
-   \[5\] Anthropic. Claude code: Agentic coding tool. Documentation, 2025. URL [https://docs.anthropic.com/en/docs/claude-code](https://docs.anthropic.com/en/docs/claude-code).
-   \[6\] Zhiheng Xi, Wenxiang Chen, Xin Guo, Wei He, Yiwen Ding, Boyang Hong, Ming Zhang, Junzhe Wang, Senjie Jin, Enyu Zhou, Rui Zheng, Xiaoran Fan, Xiao Wang, Limao Xiong, Yuhao Zhou, Weiran Wang, Changhao Jiang, Yicheng Zou, Xiangyang Liu, Zhangyue Yin, Shihan Dou, Rongxiang Weng, Wensen Cheng, Qi Zhang, Wenjuan Qin, Yongyan Zheng, Xipeng Qiu, Xuanjing Huang, and Tao Gui. The rise and potential of large language model based agents: A survey. _arXiv preprint arXiv:2309.07864_, 2023.
-   \[7\] Harrison Chase. LangChain: Building applications with LLMs through composability. GitHub repository, 2022. URL [https://github.com/langchain-ai/langchain](https://github.com/langchain-ai/langchain).
-   \[8\] Jerry Liu. LlamaIndex: A data framework for LLM applications. GitHub repository, 2022. URL [https://github.com/run-llama/llama\_index](https://github.com/run-llama/llama_index).
-   \[9\] Yuntao Bai, Saurav Kadavath, Sandipan Kundu, Amanda Askell, Jackson Kernion, Andy Jones, Anna Chen, Anna Goldie, Azalia Mirhoseini, Cameron McKinnon, Carol Chen, Catherine Olsson, Christopher Olah, Danny Hernandez, Dawn Drain, Deep Ganguli, Dustin Li, Eli Tran-Johnson, Ethan Perez, Jamie Kerr, Jared Mueller, Jeffrey Ladish, Joshua Landau, Kamal Ndousse, Kamile Lukosuite, Liane Lovitt, Michael Sellitto, Nelson Elhage, Nicholas Schiefer, Noemi Mercado, Nova DasSarma, Robert Lasenby, Robin Larson, Sam Ringer, Scott Johnston, Shauna Kravec, Sheer El Showk, Stanislav Fort, Tamera Lanham, Timothy Telleen-Lawton, Tom Conerly, Tom Henighan, Tristan Hume, Samuel R. Bowman, Zac Hatfield-Dodds, Ben Mann, Dario Amodei, Nicholas Joseph, Sam McCandlish, Tom Brown, and Jared Kaplan. Constitutional AI: Harmlessness from AI feedback, 2022.
-   \[10\] Omar Khattab, Arnav Singhvi, Paridhi Maheshwari, Zhiyuan Zhang, Keshav Santhanam, Sri Vardhamanan, Saiful Haq, Ashutosh Sharma, Thomas T. Joshi, Hanna Mober, Pawan Kumar Shah, Neel Tleel, Claudio Pinhanez, Christopher Potts, and Matei Zaharia. DSPy: Compiling declarative language model calls into self-improving pipelines. In _Proceedings of the International Conference on Learning Representations (ICLR)_, 2024.
-   \[11\] Jason Wei, Xuezhi Wang, Dale Schuurmans, Maarten Bosma, Brian Ichter, Fei Xia, Ed H. Chi, Quoc V. Le, and Denny Zhou. Chain-of-thought prompting elicits reasoning in large language models. In _Advances in Neural Information Processing Systems (NeurIPS)_, volume 35, 2022.
-   \[12\] Michael Polanyi. _The Tacit Dimension_. University of Chicago Press, Chicago, IL, 1966.
-   \[13\] Ikujiro Nonaka and Hirotaka Takeuchi. _The Knowledge-Creating Company: How Japanese Companies Create the Dynamics of Innovation_. Oxford University Press, New York, 1995.
-   \[14\] Hubert L. Dreyfus and Stuart E. Dreyfus. _Mind Over Machine: The Power of Human Intuition and Expertise in the Era of the Computer_. Free Press, New York, 1986.
-   \[15\] Allan Collins, John Seely Brown, and Susan E. Newman. Cognitive apprenticeship: Teaching the crafts of reading, writing, and mathematics. In Lauren B. Resnick, editor, _Knowing, Learning, and Instruction: Essays in Honor of Robert Glaser_, pages 453–494. Lawrence Erlbaum Associates, Hillsdale, NJ, 1989.
-   \[16\] Shunyu Yao, Jeffrey Zhao, Dian Yu, Nan Du, Izhak Shafran, Karthik Narasimhan, and Yuan Cao. ReAct: Synergizing reasoning and acting in language models. In _Proceedings of the International Conference on Learning Representations (ICLR)_, 2023.
-   \[17\] João Moura. CrewAI: Framework for orchestrating role-playing, autonomous AI agents. GitHub repository, 2024. URL [https://github.com/crewAIInc/crewAI](https://github.com/crewAIInc/crewAI).
-   \[18\] Theodore R. Sumers, Shunyu Yao, Karthik Narasimhan, and Thomas L. Griffiths. Cognitive architectures for language agents. _Transactions on Machine Learning Research (TMLR)_, 2024.
-   \[19\] Guus Schreiber, Hans Akkermans, Anjo Anjewierden, Robert de Hoog, Nigel Shadbolt, Walter Van de Velde, and Bob Wielinga. _Knowledge Engineering and Management: The CommonKADS Methodology_. MIT Press, Cambridge, MA, 2000.
-   \[20\] Maryam Alavi and Dorothy E. Leidner. Review: Knowledge management and knowledge management systems: Conceptual foundations and research issues. _MIS Quarterly_, 25(1):107–136, 2001.
-   \[21\] Patrice Y. Simard, Saleema Amershi, David M. Chickering, Alicia Edelman Pelton, Soroush Ghorashi, Christopher Meek, Gonzalo Ramos, Jina Suh, Johan Verwey, Mo Wang, and John Wernsing. Machine teaching: A new paradigm for building machine learning systems. _arXiv preprint arXiv:1707.06742_, 2017.
-   \[22\] Saleema Amershi, Dan Weld, Mihaela Vorvoreanu, Adam Fourney, Besmira Nushi, Penny Collisson, Jina Suh, Shamsi Iqbal, Paul N. Bennett, Kori Inkpen, Jaime Teevan, Ruth Kiber, and Eric Horvitz. Guidelines for human-AI interaction. In _Proceedings of the 2019 CHI Conference on Human Factors in Computing Systems_, pages 1–13. ACM, 2019.
-   \[23\] David A. Kolb. _Experiential Learning: Experience as the Source of Learning and Development_. Prentice-Hall, Englewood Cliffs, NJ, 1984.
-   \[24\] Jean Lave and Etienne Wenger. _Situated Learning: Legitimate Peripheral Participation_. Cambridge University Press, Cambridge, UK, 1991.
-   \[25\] Patrick Lewis, Ethan Perez, Aleksandra Piktus, Fabio Petroni, Vladimir Karpukhin, Naman Goyal, Heinrich Küttler, Mike Lewis, Wen-tau Yih, Tim Rocktäschel, Sebastian Riedel, and Douwe Kiela. Retrieval-augmented generation for knowledge-intensive NLP tasks. In _Advances in Neural Information Processing Systems (NeurIPS)_, volume 33, pages 9459–9474, 2020.
-   \[26\] Charles Packer, Sarah Wooders, Kevin Lin, Vivian Fang, Shishir G. Patil, Ion Stoica, and Joseph E. Gonzalez. MemGPT: Towards LLMs as operating systems, 2023.
-   \[27\] Joon Sung Park, Joseph C. O’Brien, Carrie J. Cai, Meredith Ringel Morris, Percy Liang, and Michael S. Bernstein. Generative agents: Interactive simulacra of human behavior. In _Proceedings of the 36th Annual ACM Symposium on User Interface Software and Technology (UIST)_. ACM, 2023.
-   \[28\] Noah Shinn, Federico Cassano, Ashwin Gopinath, Karthik Narasimhan, and Shunyu Yao. Reflexion: Language agents with verbal reinforcement learning. In _Advances in Neural Information Processing Systems (NeurIPS)_, volume 36, 2023.
-   \[29\] Guanzhi Wang, Yuqi Xie, Yunfan Jiang, Ajay Mandlekar, Chaowei Xiao, Yuke Zhu, Linxi Fan, and Anima Anandkumar. Voyager: An open-ended embodied agent with large language models. _arXiv preprint arXiv:2305.16291_, 2023.
-   \[30\] Aman Madaan, Niket Tandon, Prakhar Gupta, Skyler Hallinan, Luyu Gao, Sarah Wiegreffe, Uri Alon, Nouha Dziri, Shrimai Prabhumoye, Yiming Yang, Shashank Gupta, Bodhisattwa Prasad Majumder, Katherine Hermann, Sean Welleck, Amir Yazdanbakhsh, and Peter Clark. Self-refine: Iterative refinement with self-feedback. In _Advances in Neural Information Processing Systems (NeurIPS)_, volume 36, 2023.
-   \[31\] Andrew Zhao, Daniel Huang, Quentin Xu, Matthieu Lin, Yong-Jin Liu, and Gao Huang. ExpeL: LLM agents are experiential learners. In _Proceedings of the AAAI Conference on Artificial Intelligence_, volume 38, 2024.
-   \[32\] Yiming Gao, Zhiyu Shi, Guanlin Chen, Renren Xu, Xin Zhang, and Lei Wang. EvolveR: Self-evolving LLM agents through an experience-driven lifecycle, 2025.
-   \[33\] Junhao Zhao, Tian Chen, Zhen Zhang, Zhiwei Li, and Jinjun Xiong. Lifelong learning of large language model based agents: A roadmap, 2025.
-   \[34\] Long Ouyang, Jeffrey Wu, Xu Jiang, Diogo Almeida, Carroll L. Wainwright, Pamela Mishkin, Chong Zhang, Sandhini Agarwal, Katarina Slama, Alex Ray, John Schulman, Jacob Hilton, Fraser Kelton, Luke Miller, Maddie Simens, Amanda Askell, Peter Welinder, Paul Christiano, Jan Leike, and Ryan Lowe. Training language models to follow instructions with human feedback. In _Advances in Neural Information Processing Systems (NeurIPS)_, volume 35, 2022.
-   \[35\] Barry W. Boehm. A spiral model of software development and enhancement. _Computer_, 21(5):61–72, 1988.
