# claude-toolkit

A curated [Claude Code](https://code.claude.com) **plugin** bundling reusable **skills** and **subagents** across many domains — **software engineering** (with a comprehensive Akka suite), **communications & writing**, **personal finance**, plus networking, operating systems, DevOps, and game / web / Apple development — distilled from primary sources (books and official docs).

It began as a Scala / functional-programming toolkit and has grown into a general-purpose one. Its three most-developed pillars are **software engineering**, **communications** (writing in your own voice), and **finances** (Canadian personal finance and business setup); the rest fill out the stack around them.

The skills cross-reference each other via `[[name]]` links; the subagents apply them.

## Install (as a plugin)

This repo is both a plugin and a single-plugin marketplace. From Claude Code:

```
/plugin marketplace add vezril/claude-toolkit
/plugin install claude-toolkit@vezril-toolkit
```

(or `/plugin marketplace add /path/to/this/repo` for a local checkout). Installed skills are namespaced `claude-toolkit:<skill>` and subagents become available for delegation automatically.

### Manual install (without the plugin system)

Copy the folders into a project's `.claude/` (or `~/.claude/` for all projects):

```bash
cp -R skills/*  /path/to/repo/.claude/skills/
cp -R agents/*.md /path/to/repo/.claude/agents/
```

## Skills

**Session priming**

- **prime** — at the start of a session, analyzes the project (structure, architecture, design patterns, conventions) from **concrete evidence** (cross-validated, confidence-labelled, asks on ambiguity — no hallucination), produces a Priming Brief, then activates the matching skills and the sdlc-orchestrator team bound to the real stack.
- **handoff** — hands work or a message from one Claude Code session to another, in two modes behind one router. **Relay mode** writes a message as a parseable `RELAY → <Target> session` block (Kind, Authorization, Ask, tagged Claims, Delivery): every claim is checked against the code first and tagged verified / refuted with the `path:line` that shows it, or unverified (cluster state, secrets, hearsay); only Calvin's own words authorize an outward action, quoted verbatim; a peer's reported go gets a hold, a cleared blocker is never a go to ship; with no SendMessage it queues a ready-to-paste pending-relays entry and routes it through the Codex session rather than editing that repo. **Context mode** hands over the *work* — a fresh session continuing it, or another session taking a piece — as a `HANDOFF → <Target>` block written to `.claude/handoffs/<date>-<slug>.md`: state split into done / in flight / not started with evidence for every `done:`, the approaches already ruled out (what a fresh session otherwise pays for twice), the same tagged claims, files to read first, open questions each naming who settles them, exactly one next step, and an `Artifact:` that never claims a write that didn't happen. It refuses to copy a secret value into an artifact that outlives the conversation, and never writes into another session's tree. Built EDD-first (`evals/handoff/`: 12 cases on a fixture constellation, including the real Echo→Hephaestus relay with two false premises; each case also tests that the router picked the right mode). Relay mode certified on **Haiku** and Sonnet at 100% (v5); context mode certified at v7 on **Haiku** (138/138, both modes) and Sonnet (137/138), up from a measured floor of 73–75% where every model answered a handoff request with a relay block. A `seed` mode for new-service `AGENTS.md` handoffs is planned.

**Software-engineering disciplines**

- **tdd** — strict Red-Green-Refactor.
- **diagnosing-bugs** — a discipline for hard bugs and performance regressions: no theorising until there is one command that already goes red on *this* bug (tight, deterministic, agent-runnable), then minimise the repro, rank 3–5 falsifiable hypotheses, instrument one variable at a time with tagged logs, fix behind a regression test that fails every run on the buggy code, and clean up. Redacts secrets in anything it shows. *(Imported from Matt Pocock's [mattpocock/skills](https://github.com/mattpocock/skills), MIT; built eval-first, changes and license in the skill's `UPSTREAM.md`.)*
- **grilling** — a relentless interview about a plan or decision, worked in rounds: each round asks every question whose prerequisites are settled (the frontier), numbered, each with a recommended answer; facts it looks up itself, decisions it puts to you, and nothing is acted on until you agree you've reached a shared understanding. *(Imported from Matt Pocock's [mattpocock/skills](https://github.com/mattpocock/skills), MIT; built eval-first, changes and license in the skill's `UPSTREAM.md`.)*
- **functional-programming** — pure core / effectful shell, immutability, ADTs, total functions, errors-as-values (woven with *Grokking Simplicity*: actions/calculations/data, copy-on-write, stratified/onion architecture); grounded in the λ-calculus foundation below.
- **lambda-calculus** — Church's model of computation and the theory beneath FP (*Michaelson*): syntax, α/β/η-reduction, normal vs applicative order & Church–Rosser, currying, Church encodings, the Y combinator, and types.
- **scala** — Scala 2.13 idioms & gotchas (incl. the `sealed abstract case class` smart-constructor pattern).
- **python** — idiomatic, modern Python 3.x from *Effective Python*, *Fluent Python*, and *Automate the Boring Stuff*: the data model/dunders, comprehensions & generators, EAFP, dataclasses/type hints, the GIL & asyncio, stdlib + automation, and tooling (venv/ruff/black/mypy/pytest), with a Scala/FP comparison lens.
- **python-networkx** — NetworkX 3.7 (Python ≥ 3.12), distilled from the networkx.org reference with every flagged behaviour checked by running 3.7: the dict-of-dict-of-dict model and choosing Graph/DiGraph/MultiGraph/MultiDiGraph, live views and the copy/view/subgraph aliasing rules, a task-to-function catalogue across every algorithm family (shortest paths decision table, centrality, Louvain vs the new native Leiden, flows, DAGs, matching, isomorphism/VF2++, approximation, bipartite), conversion to/from NumPy/SciPy/pandas, file formats and their traps, the 3.5+ `nx.display` drawing API, seed semantics, and backend dispatch (`backend=`, `nx.config`, nx-parallel/nx-cugraph/nx-neptune); flags the inconsistent `weight` defaults, Dijkstra's silent wrong answers on negative weights, `node_link_graph`'s MultiGraph default and the 3.6 `"links"`→`"edges"` JSON break.
- **design-patterns** — the 23 Gang-of-Four patterns with Scala/FP mappings and a modern critique.
- **domain-driven-design** — Evans' tactical + strategic DDD, with a modern (microservices / event-sourcing) lens.
- **event-storming** — Brandolini's workshop technique: notation, facilitation, and the path from the wall to DDD/code.
- **cqrs-event-sourcing** — the event-driven data/consistency patterns (CQRS, Event Sourcing, Sagas, Domain Events) from Richardson's microservices.io + the CQRS community; why database-per-service forces them, and when not to.
- **graph-databases** — when a graph is the right data model and how to use one (Wikipedia + primary sources, 2026-09): labeled property graph vs RDF, index-free adjacency and its limits, OLTP vs graph analytics, Cypher/GQL (ISO/IEC 39075:2024), SQL/PGQ, Gremlin and SPARQL side by side, modeling rules (supernodes, relationship-to-node promotion, time), an honest graph-vs-relational checklist, and a dated product landscape (Kuzu archived, RedisGraph → FalkorDB, PostgreSQL 19's SQL/PGQ revert).
- **apache-tinkerpop** — Apache TinkerPop and Gremlin, distilled from tinkerpop.apache.org (2026-09; 3.8.2 stable, 4.0.0-beta.3): Structure vs Process API, embedded / Gremlin Server / remote-provider execution, OLTP vs GraphComputer OLAP, the step catalogue with `P`/`TextP` predicates and `mergeV`/`mergeE` upserts, strategies, GLVs and serialization, remote transactions, recipes and the official anti-patterns, the 3.8.0 breaking changes, and 4.0's HTTP-only / GremlinLang / no-sessions / rollback-on-close shift.
- **gremlin** — writing Gremlin queries (the query language; apache-tinkerpop is the framework): the anchor → navigate → filter → shape → terminate shape of a good traversal, result shaping (`project`/`elementMap`/`valueMap`), a task cookbook (upserts, batch writes, n-hop, paths, top-k, pagination, aggregation, deletes), the semantics behind wrong answers (laziness, bulk, local vs global scope, `Pop`, unproductive `by()`, cross-type comparisons, cardinality, remote references), the same query in Groovy/Python/JS/.NET/Go, testing against TinkerGraph, and provider dialects (Neptune, Cosmos DB, JanusGraph, TinkerGraph).
- **opencypher** — writing openCypher / Cypher 9 queries, distilled from the openCypher *Cypher Query Language Reference v9* and the *Cypher Style Guide*: the property graph model, patterns and per-MATCH relationship uniqueness, the query-part model (WITH as the barrier, eager clause-by-clause visibility), every clause with its traps (OPTIONAL MATCH + WHERE placement, all-or-nothing MERGE, `SET =` vs `+=`, DETACH DELETE, CALL…YIELD), three-valued null logic and `IN`, comparability vs equality vs orderability vs equivalence and how aggregation uses them, the full function catalogue with null/error behaviour, the style guide's formatting and naming rules, and where the two documents contradict themselves or lag behind Neo4j 5 / Neptune / GQL.
- **modern-java** — Effective Java (3rd ed., all 90 items) on a Java 21 baseline with modern idioms.
- **cryptography** — Schneier's *Applied Cryptography* (with C examples) updated by *Cryptography Engineering* as the modern authority.
- **clean-code** — Robert Martin's readable/maintainable-code principles + the smells & heuristics catalog, with a balanced critique.
- **software-design** — Ousterhout's *A Philosophy of Software Design* (complexity, deep modules); the design tier above clean-code.
- **secure-coding** — defensive hardening against common vulnerability classes (memory safety, injection, auth/secrets/TLS); pairs with cryptography.
- **information-theory** — Cover & Thomas: entropy, KL divergence, mutual information, source-coding & channel-capacity limits, with applications to crypto, compression, coding, and ML.

**Machine learning & AI** (each built from primary literature with the folklore flagged inline — ⚠️ marks a claim the research could not verify, and the `## Sources` section of each skill names its own sources' errors)

- **neural-networks-ml** — artificial neural networks and deep learning: the mechanics (forward pass, backprop, the optimizer and initializer zoo, normalization, regularization), the architecture families and what each is actually for (MLP, CNN, RNN/LSTM, transformer, GNN, diffusion), the honest limitations, and a lineage with the usual myths stripped out (what Minsky & Papert actually proved, who did and didn't invent backprop, what the "AI winters" actually were).
- **evolutionary-algorithms** — population-based stochastic search as a six-slot template, with the dialects (GA, ES/CMA-ES, EP, GP, DE) distinguished by what they actually commit to, the multi-objective family (NSGA-II/III, SPEA2, MOEA/D, indicator-based) and the hypervolume and impossibility results that constrain it, a when-*not*-to-use table, and the theory status stated plainly: the schema theorem's six conditions and non-iterability, the building-block hypothesis as refuted on the Royal Road, No Free Lunch with its closure-under-permutation precondition, and the parts that are genuinely proven. Applications verified against the primary papers (the ST5 antenna, Thompson's FPGA, NEAT, OpenAI ES, AmoebaNet, FunSearch/AlphaEvolve) rather than the retellings.
- **evolutionary-computation** — meta/overview: the entry point and router for the EC cluster, and the **when-to-use gate** that should run before any of it — is there a gradient, is the problem a known solvable class, what is the evaluation budget (Bayesian optimisation under a few hundred evals, EAs above tens of thousands), and *have you run random search as a baseline*. The field's default answer is "don't", and this is where that is said. Also flags the three most-misstated results in the field (schema theorem, building-block hypothesis, No Free Lunch) as needing their preconditions attached.
- **evolutionary-multiobjective** — the deeper treatment of the ground `evolutionary-algorithms` surveys in its `multi-objective.md`: Pareto dominance and why weighted-sum scalarization can't reach concave fronts, NSGA-II's actual algorithm with pseudocode and complexities, NSGA-III and the many-objective collapse of dominance (~94% of a random population is non-dominated at 10 objectives), MOEA/D, the indicator-based family, hypervolume's #P-hardness, the unary-indicator impossibility theorem, and why comparing MO algorithms is itself hard. Carries its own reference on indicators and benchmark suites. **Overlaps the hub by design and says so in its own first section.**
- **genetic-programming** — the deeper treatment of the GP section inside `evolutionary-algorithms`' `dialects.md` (Koza + the free *Field Guide*): closure & sufficiency, Koza's real defaults, bloat with its four competing theories and the honest verdict that none has won, the parsimony remedies, the variants (grammatical evolution, Cartesian GP, geometric semantic), and markedly more on **lexicase and epsilon-lexicase selection**, **symbolic regression and SRBench**, and **PySR**. **Overlaps the hub by design and says so.**
- **evolutionary-computation-theory** — the deeper treatment of the hub's `theory.md` and `landscapes-and-rigour.md`, split four ways: the schema theorem stated properly with all six conditions *and* why it's weak, the building-block hypothesis and the Royal Road reversal, No Free Lunch with every precondition quoted from the paper and what it does **not** imply, rigorous runtime analysis, fitness landscapes and the failure of every single-number difficulty measure, and the field's metaphor/rigour problem (Sörensen, Weyland, the Bestiary). **Overlaps the hub by design and says so.**
- **k-nearest-neighbours** — the lazy, instance-based classifier where the model *is* the training set: Fix & Hodges consistency and the Cover & Hart 2× Bayes-risk bound, metric and weighting choices, the curse of dimensionality stated precisely, index structures (k-d tree, ball tree, LSH, HNSW) and when each stops helping, and the scikit-learn surface.
- **learning-vector-quantization** — Kohonen's supervised prototype classifier, where the model is a small set of labelled vectors you can print and plot: LVQ1/2.1/3, the divergence problem and GLVQ/GRLVQ/GMLVQ as the principled fixes, and the interpretability case for using it.
- **self-organizing-maps** — the unsupervised competitive-learning map that is simultaneously a nonlinear projection, a vector quantizer and a visualization: the algorithm and its two phases, topographic error and quantization error, U-matrix/component-plane reading, and the honest limits (no objective function in the classic form, the magnification-factor result, and what it does *not* share with t-SNE/UMAP).
- **stochastic-parrot** — what Bender, Gebru, McMillan-Major & Shmitchell actually argued in the 2021 FAccT paper (and what they did not), the firing and its disputed account, and the state of the debate since: the form-vs-meaning argument, the understanding/benchmark counter-evidence on both sides, and the environmental and data-documentation claims checked against their own sources.

**Brains, minds & consciousness** (the neuroscience and the philosophy, kept separate from the ML skills on purpose — the resemblance between the two is itself one of the contested claims)

- **neural-networks-biology** — biological neural networks: the neuron and the action potential (Hodgkin–Huxley with its actual parameters), synaptic transmission and its unreliability, plasticity (Hebb's real postulate, LTP, STDP and the published doubts about it, homeostatic and three-factor plasticity), cortical and hippocampal circuits, neural coding, connectomics and what a wiring diagram does *not* tell you — and an itemized account of where the McCulloch–Pitts/perceptron abstraction departs from the biology, including the biological-plausibility-of-backprop literature (feedback alignment, target prop, predictive coding, equilibrium prop, dendritic and burst-dependent models).
- **integrated-information-theory** — Tononi's axiom-to-postulate theory identifying consciousness with the cause–effect structure unfolded from a maximal substrate, across all four versions with their change logs (including the measure history EI → KLD → EMD → ID and the normalization oscillation), the exclusion postulate and what it buys and costs, the intractability record, why PCI is *not* Φ, and the controversies in full: Aaronson's constructions and Tononi's reply, the Cogitate adversarial collaboration result prediction-by-prediction, the unfolding argument and all five published replies, and the two "pseudoscience" letters with the signatory diff.
- **panpsychism** — the view that mentality is fundamental and ubiquitous, as a live minority position in analytic philosophy of mind rather than the mysticism it is usually taken for: Chalmers' three orthogonal axes, the five motivating arguments, the combination problem decomposed (subject-summing, the palette problem, structural mismatch) and the attempted solutions, the objection catalogue, and the survey numbers that show how small the minority actually is.

**Agentic SDLC** (multi-agent software lifecycle; BMAD + Richards & Ford + Anthropic, adapted with execution-grounded review)

- **sdlc-orchestration** — meta: the four phases, maker-checker per phase, artifact-driven state, HITL gates; routes to the specialists below.
- **requirements-engineering** — PRD/SRS, the SPEC kernel, measurable NFRs, INVEST stories, elicitation & validation.
- **software-architecture** — *Fundamentals of Software Architecture* + C4 + ADRs: characteristics, styles & trade-offs, decisions, risk storming, diagramming.
- **spec-driven-development** — lock the *what* before the *how*; SPEC kernel, self-contained story files, document sharding.
- **test-strategy** — risk-based P0–P3, test levels/pyramid, ATDD, traceability, execution-grounded quality gates (complements tdd).
- **agentic-workflows** — Anthropic's workflow-vs-agent patterns + Claude Agent SDK loop + LangGraph; the runtime mechanics for the role agents.
- **agent-interoperability** — MCP (agent↔tool, rev 2025-11-25) + A2A (agent↔agent, v1.0): primitives, Agent Cards, transports, and when to use which.
- **openclaw-agents** — the agent system of OpenClaw (self-hosted messaging-gateway platform): the embedded per-session agent loop, the `openclaw agent` CLI + gateway `agent`/`agent.wait` RPC, lane-based concurrency, per-run prompt assembly, multi-agent config, thinking levels, tool policy + exec approvals, and `sessions_spawn` sub-agent delegation.

**Operating systems** (OSTEP + Silberschatz + Tanenbaum; for writing one)

- **operating-systems** — meta/overview: the three pillars, kernel architectures, the subsystem map.
- **os-processes-and-scheduling** · **os-memory-and-virtual-memory** · **os-concurrency** · **os-file-systems-and-persistence** · **os-io-and-devices** · **os-virtualization** · **os-security** (subsystems).
- **osdev-kernel** — hands-on: toolchain, boot, QEMU, and the bring-up roadmap to actually write a kernel (x86-64 & ARM64, C or Rust).
- **6502-assembly** — the MOS 6502 CPU from *Easy 6502*: registers/flags, the instruction set, every addressing mode, branching/stack/subroutines, and a full Snake-game walkthrough (NES/C64/Apple II family).
- **compiler-construction** — building a C compiler end to end (lexing → recursive-descent + Pratt parsing → AST → semantic analysis / the C type system → optional IR → codegen), with special depth on generating code for the register-poor **6502/65C02**: the expression-stack code model, the cc65-style calling convention + software parameter stack, zero-page pseudo-registers, and the hand-written assembly runtime — plus how to test a compiler (per-phase units, golden-file assembly snapshots, end-to-end execution on a simulator, differential testing) and how to grow a Small-C subset toward C89. From *Crafting Interpreters*, the Small-C lineage, Cooper & Torczon, Appel, and the cc65 source. Pairs with **6502-assembly** (the target ISA).
- **malbolge** — the esolang Ben Olmstead (1998) built to be almost impossible to program in (named after Dante's eighth circle): the exact ternary machine (59049 ten-trit cells, registers a/c/d, position-dependent decode, self-encrypting code, the `crazy`/rotate ops, both 94-char tables reproduced exactly), the spec-vs-reference I/O swap, why hand-writing is hopeless, and how real programs are actually *found* (beam search, Scheffer's cryptanalysis, the 2005 method, HeLL/LMAO). Ships a **stdlib-only reference interpreter verified by execution** (prints `Hello, world.` from the canonical program) + a validator. From Olmstead's public-domain spec/interpreter + Scheffer + esolangs/Wikipedia.

**Akka** (Akka Core 2.10.x + ecosystem, Scala + Java Typed)

- **akka** — meta/overview: actor-model philosophy, module map, when to reach for each.
- **akka-actors** · **akka-cluster** · **akka-persistence** · **akka-streams** · **akka-discovery** · **akka-serialization** · **akka-utilities** (core).
- **akka-http** · **akka-grpc** · **alpakka** · **akka-projections** · **akka-persistence-plugins** (ecosystem).

**DevOps & operations**

- **devops** — principles meta: CALMS, the Three Ways (*Phoenix Project*) & Five Ideals (*Unicorn Project*), CI/CD/IaC, DORA metrics.
- **ansible** — agentless, idempotent configuration management / infrastructure as code.
- **terraform** — declarative IaC: providers/resources/state/modules, write→plan→apply, remote state & locking, policy-as-code & security scanning (provisioning; complements ansible's config management).
- **docker** — containerizing apps (*Docker in Action*): containers vs VMs, image layers & Dockerfiles, volumes, networking, Docker Compose, and an orchestration intro.
- **finch** — the Docker-free alternative (AWS/open source): nerdctl + containerd + BuildKit inside a Lima VM. The VM lifecycle and the `finch.yaml` schema, build/run/compose, host mounts and why the VM isn't a security boundary, ECR/osxkeychain auth, SOCI lazy loading, cosign signing, DevContainers — i.e. everything that *isn't* the Docker model `docker` already covers. Verified against Finch v1.19.0 and the `runfinch/finch` config source, not just the docs site.
- **site-reliability-engineering** — Google SRE: SLIs/SLOs/error budgets, toil, golden signals, on-call & blameless postmortems.
- **wizard** — generates an interactive bash wizard for the steps only a human can do (provisioning, credentials and CI secrets, a third-party dashboard, a one-off cutover): it reads `.env*` and the workflows' `secrets.*`/`vars.*` first, opens each URL, captures values with hidden input, writes `.env` and GitHub secrets/variables, and gates every irreversible step on a yes. Doesn't fire for steps the agent can do itself. *(Imported from Matt Pocock's [mattpocock/skills](https://github.com/mattpocock/skills), MIT; built eval-first, changes and license in the skill's `UPSTREAM.md`.)*

**Game development** (Godot engine; Schell/Nystrom/Millington/Lengyel/Akenine-Möller + Gaffer/Red Blob) — a "Game Dev Studio" mirroring the SDLC team

- **game-development** — meta: the lifecycle (concept→prototype→vertical slice→production→polish→ship), find-the-fun-first, **playtesting as the quality gate**; routes to the rest.
- **game-design** — the Lenses (Schell), Theory of Fun, Game Feel, MDA, balance, the GDD.
- **game-programming-patterns** — Nystrom's catalog (game loop, component, state, observer, object pool, spatial partition…).
- **godot** — the engine: nodes/scenes/signals, GDScript lifecycle, 2D/3D, subsystems, Godot 3→4.
- **game-math** · **game-graphics** · **game-ai** · **game-physics** · **multiplayer-networking** · **procedural-generation** · **game-audio** — the technical specialties.
- **game-production** — scoping, milestones, anti-crunch, indie launch/marketing (monetization-ethics flagged).

**Web development** (Flanagan/Vanderkam/Wieruch + React/Next.js/Vue/TypeScript docs)

- **web-development** — meta/overview: how the stack fits together, the rendering-strategy spectrum (CSR/SSR/SSG/ISR/RSC), the client–server boundary, build/state/perf/security/deploy; routes to the rest.
- **javascript** — modern JS (ES2020+): types/coercion, closures, prototypes, `this`, the event loop, async/await, modules (Flanagan 7th + JS&jQuery).
- **typescript** — JS with static types: structural typing, generics, narrowing/discriminated unions, utility types, strict tsconfig (Effective TypeScript + docs).
- **html-css** — semantic HTML5 + modern CSS: the cascade/box model, Flexbox & Grid, responsive/mobile-first, typography, a11y.
- **react** — components/JSX, hooks & the Rules, "you might not need an effect", Suspense, RSC (Road to React + react.dev v19).
- **nextjs** — the App Router: Server Components, data fetching/streaming, Server Actions, rendering/caching (from the docs).
- **vue** — Vue 3: reactivity (ref/computed/watch), SFCs, Composition API, directives, Pinia/Vue Router.
- **nodejs** — JS on the server: the event loop, streams, modules, Express APIs, MongoDB (Node in Action).
- **nginx** — web server / reverse proxy / load balancer: config tree, TLS, proxying, load balancing, caching, rate limiting.
- **webassembly** — the portable sandboxed compilation target, in and out of the browser: the core language against Spec Release 3.0 (stack machine, modules, linear memory, soundness, GC/tail-calls/exceptions/memory64), the JS API + interop (streaming instantiation, the grow-detaches-buffer gotcha, COOP/COEP threads), toolchains (Emscripten, wasm-bindgen/wasm-pack, AssemblyScript, WABT), and WASI capability security + the server-side runtimes (from Sletten's *Definitive Guide*, the Core Spec read twice, and MDN; `references/` carry the depth).
- **stripe-payments** — Stripe integrations from the live docs.stripe.com API reference (2026-09, `2026-08-26.dahlia`): choosing hosted Checkout vs Elements + Checkout Sessions vs PaymentIntents, the intent status machine, webhook-driven idempotent fulfillment (raw-body signature verification, at-least-once/unordered delivery), saved cards & off-session SCA recovery, manual capture windows, subscriptions/invoices, refunds/disputes/declines, Connect charge types, and API conventions (keys, versioning, errors & retries, idempotency, pagination/expand/search, rate limits); `references/` carry the depth.
- **aws-amplify** — AWS Amplify Gen 2 (TypeScript code-first, not the retired Gen 1 CLI/Studio), distilled from docs.amplify.aws and AWS's own Amplify agent skill (2026-09): the `defineBackend`/`defineAuth`/`defineData`/`defineStorage`/`defineFunction` architecture and `amplify_outputs.json` handoff, Cognito auth (social/SAML/MFA/passwordless), AppSync+DynamoDB data modeling (six authorization strategies, relationships, secondary indexes), S3 storage access rules, Lambda functions and custom APIs, per-framework client integration (React/Next.js/Vue/Angular/React Native/Flutter/Swift/Android), Amplify Hosting CI/CD (`amplify.yml`, IAM service role, branch environments, monorepos, secrets, custom domains), CDK escape hatches, and a security checklist — framed around the silent failure modes (blank pages, no-op rules, stalled auth) that make this stack easy to get subtly wrong; `references/` carry the depth.
- **aws-lambda** — AWS Lambda, distilled from AWS docs and AWS's own serverless agent skill (2026-09): the init/invoke/shutdown execution model, cold-start strategy (SnapStart vs Provisioned Concurrency — mutually exclusive), memory/timeout tuning (CPU scales linearly with memory), the four concurrency controls and their numeric interactions, event source mappings (SQS/DynamoDB Streams batching, scaling, filtering, `ReportBatchItemFailures`), Function URLs and the `AuthType` permission model, and a production-readiness checklist (observability/alarms, idempotency by source, anti-patterns); `references/` carry the depth.
- **aws-rds** — Amazon RDS (MySQL/MariaDB/PostgreSQL/Oracle/SQL Server/Db2 — distinct from Aurora), distilled from AWS docs and AWS's own RDS advisor agent skill (2026-09): the RDS-vs-Aurora distinction, high availability (Multi-AZ DB instance vs Multi-AZ DB cluster vs read replicas), storage types and sizing, backups/PITR/snapshots, security (KMS, TLS enforcement, IAM auth, Secrets Manager passwords, parameter vs option groups), and operations (RDS Proxy vs PgBouncer, Blue/Green deployments and the binlog-replication trap, Performance Insights vs Enhanced Monitoring, RI vs Database Savings Plans); `references/` carry the depth.
- **aws-aurora** — Amazon Aurora (MySQL/PostgreSQL-compatible, distinct from standalone RDS), distilled from AWS docs and AWS's own Aurora MySQL/PostgreSQL advisor agent skills (2026-09): the shared-storage architecture (6 copies across 3 AZs, quorum durability, why adding a reader copies no data), promotion-tier failover, Aurora Serverless v2 (ACU sizing, scale-to-zero, mixed provisioned+serverless clusters), copy-on-write cloning, Backtrack, Aurora Global Database (cross-region replication and sub-minute regional failover), I/O-Optimized storage's 25% threshold rule, the Data API, Aurora PostgreSQL express configuration, commitment pricing, and the confirm/block operational safety tiers AWS's own skills apply to destructive changes; `references/` carry the depth.
- **aws-sqs** — Amazon SQS, distilled from AWS docs and AWS's own messaging agent skill (2026-09): the message lifecycle (visibility timeout, at-least-once delivery), Standard vs FIFO (MessageGroupId ordering, deduplication, high-throughput mode), polling and batching, dead-letter queues and redrive policy (including the queue-policy step EventBridge/SNS-fed DLQs need and easy to skip), the Lambda event source mapping, encryption, the confused-deputy queue-policy pattern, and large messages via the Extended Client Library; `references/` carry the depth.
- **aws-eventbridge** — Amazon EventBridge, distilled from AWS docs and AWS's own serverless/messaging agent skills (2026-09): event buses and pattern matching, Pipes vs Rules, the target retry policy and the DLQ queue-policy trap, archive/replay mechanics, and EventBridge Scheduler vs legacy scheduled rules; `references/` carry the depth.
- **aws-api-gateway** — Amazon API Gateway, distilled from AWS docs and AWS's own serverless/task agent skills (2026-09): REST vs HTTP vs WebSocket API selection, the Lambda proxy response shape that causes most 502s, throttling and CORS failure modes, Lambda/JWT/Cognito authorizers and what each does and doesn't enforce, WebSocket route lifecycle and connection cleanup, and stage hardening; `references/` carry the depth.
- **aws-cognito** — Amazon Cognito, distilled from AWS's own auth agent skill (2026-09): the user-pool-vs-identity-pool decision, the full-replace danger on `update-user-pool-client`/`set-identity-pool-roles`, PKCE over the implicit grant, per-provider federation token types, tokens/rotation/storage, identity pool role selection and the confused-deputy trust condition, and protecting API Gateway/ALB with Cognito; `references/` carry the depth.
- **aws-s3** — Amazon S3, distilled from AWS docs and AWS's own S3 security agent skill (2026-09): storage classes, strong read-after-write consistency, versioning/lifecycle precedence rules, multipart upload concurrency gotchas and conditional writes, the default-secure bucket recipe (Block Public Access, `DenyInsecureTransport`, encryption), the `put-bucket-policy` full-replace danger, and event notifications (native vs. via EventBridge); `references/` carry the depth.
- **aws-cloudfront** — Amazon CloudFront, distilled from AWS's own CloudFront agent skill (2026-09): when CloudFront is the right layer, origin locking (OAC/VPC origins/origin mTLS) as a mandatory pairing for every content control, signed URLs/cookies/geo-restrictions/viewer mTLS/edge token validation, cache policies vs behaviors, and CloudFront Functions vs Lambda@Edge; `references/` carry the depth.
- **aws-rekognition** — Amazon Rekognition image/video analysis, distilled from docs.aws.amazon.com (2026-09): the sync (Image) vs always-async (Video) API split, `DetectLabels`/`DetectModerationLabels` (the 3-level content-moderation taxonomy and its breaking v6.1→v7 label changes)/`DetectFaces`/`DetectText`/`DetectProtectiveEquipment`, face collections and matching (`IndexFaces`/`SearchFaces*`/`CompareFaces`, the identity-verification pattern), the stored-video SNS/IAM job pattern and segment detection, streaming video and Amazon A2I both flagged closed to new customers, Rekognition Custom Labels, and AWS's own responsible-use guidance for face matching (mandatory human review, the 99%+ confidence bar and specific Service Terms obligations for public-safety use); `references/` carry the depth.
- **aws-textract** — Amazon Textract document extraction, distilled from docs.aws.amazon.com (2026-09): the four synchronous single-page APIs (`DetectDocumentText`, `AnalyzeDocument`'s per-feature-billed `FeatureTypes` — TABLES/FORMS/QUERIES/SIGNATURES/LAYOUT, `AnalyzeExpense`, `AnalyzeID` — US-only) vs the async `Start*`/`Get*` family that mirrors Rekognition Video's SNS/IAM pattern, the flat `Block`-object response model walked via `Relationships` rather than nested JSON, the `Queries` natural-language feature, a format/size/page quota table (including a real discrepancy in Textract's own docs about the sync size limit worth verifying before relying on either figure), and the same Amazon-A2I-closed-to-new-customers caveat as Rekognition; `references/` carry the depth.
- **aws-neptune** — Amazon Neptune, distilled from docs.aws.amazon.com (2026-09): Neptune Database (1 writer + 15 replicas on a 3-AZ 128 TiB volume, Serverless NCUs, Standard vs I/O-Optimized, Global Database) vs Neptune Analytics (in-memory m-NCUs, 25+ `CALL neptune.algo.*` algorithms, one HNSW vector index per graph, the store behind Bedrock GraphRAG); Gremlin/openCypher over one property graph vs SPARQL/RDF; Neptune's Gremlin quirks (string IDs, set cardinality, no lambdas/bindings) and Neo4j gaps (no APOC/LOAD CSV/constraints); snapshot vs range-locked isolation with retry-on-`ConcurrentModificationException`; the S3 bulk loader, Streams, VPC/TLS + IAM SigV4 data-access actions; and the 2026-12-04 end of life for all 1.2.x engines.
- **nx-neptune** — the awslabs Python library for graph analytics on Neptune Analytics, from awslabs.github.io/nx-neptune checked against the 0.6.0 source (2026-09, alpha): the NetworkX backend (`backend="neptune"` on 14 algorithms, `NeptuneConfig` create/import/export/destroy) vs the async SessionManager graph-over-data-lake flow (Athena SQL projections with `~id`/`~from`/`~to` → `CALL neptune.algo.*` → Iceberg export via S3 Tables); S3 Vectors/Databricks/Snowflake/OpenSearch connectors, IAM, the CloudFormation notebook stack, and the undocumented traps (each backend call wipes the target graph, ignored NetworkX params, prefix-matched sessions, a `CleanupTask` that doesn't clean up in scripts, public-by-default graphs) plus a doc-vs-source discrepancy table.

**Home & IoT**

- **home-assistant** — the local-first home-automation platform (home-assistant.io): the entity/state model, automations/scripts/templating, Zigbee/Z-Wave/Matter/MQTT/ESPHome ecosystems, add-ons, recorder/statistics, and secure remote access + IoT segmentation. Pairs with the networking skills for VLANs/remote access.

**Networking** (Tanenbaum + Stevens + Network Warrior/CCNA/Network+; defensive security)

- **computer-networks** — meta/overview: the OSI/TCP-IP layered model, encapsulation, design principles, performance fundamentals; routes to the rest.
- **tcp-ip** — the protocol suite at the wire (Stevens): IP/ARP/ICMP/UDP/TCP, DNS/DHCP/NAT, handshake/congestion/MTU, reading captures.
- **network-engineering** — build & operate: subnetting/VLSM, VLANs/STP, routing (OSPF/BGP), NAT, and a bottom-up troubleshooting method.
- **network-security** — defensive infrastructure security: defense-in-depth/zero-trust, segmentation, firewalls/IDS/IPS, VPNs, DDoS defense, monitoring & IR.
- **wifi-pineapple** — operating the Hak5 WiFi Pineapple Mark VII (the commercial 802.11 wireless-auditing appliance) for **authorized** WiFi assessments: the UI (`172.16.42.1:1471`), PineAP (rogue-AP/association engine — modes, the SSID pool, Client/SSID filters for scoping, Evil WPA/Enterprise), Recon, WPA handshake capture (PCAP/Hashcat-22000, cracked offline), Campaigns, Modules, Cloud C², the REST/module-dev API, setup/recovery/LED states, and the 802.11 foundations that explain how it all works. A query-answering reference from Hak5's official docs; `references/` carry the depth. Own hardware / written authorization only.
- **hackrf-one** — operating the HackRF One (Great Scott Gadgets' open-source, half-duplex 1 MHz–6 GHz SDR transceiver): the specs (2–20 Msps, 8-bit I/Q, −5 dBm max input) and RF signal chain, the three RX gain stages + TX gain, sample-rate/baseband-filter choice, the CLI tools (`hackrf_info`, `hackrf_transfer` with every flag, `hackrf_sweep`, firmware/DFU recovery), the 8-bit signed I/Q format, the SDR software ecosystem (GNU Radio/gr-osmosdr, GQRX, URH, inspectrum), the DC-offset & ADC-overload artifacts, and troubleshooting. From the official docs (hackrf.readthedocs.io) + tool source; `references/` carry the depth. **RX broadly to learn; TX only on bands/power you're licensed or authorized to use.**
- **portapack-mayhem** — operating a HackRF One running PortaPack Mayhem firmware (the standalone touchscreen firmware that makes the HackRF computer-free): PortaPack models (H1/H2/H2+/H4M) + compatibility traps, firmware update (the three methods + the SD-content-must-match-version rule), the SD card layout, the UI & controls common to every app (frequency/digit mode, IF bandwidth, AMP/LNA/VGA gain staging), the ~90-app catalog by category, and the flagship capture→replay IQ workflow (C16/C8, the ≤500 kHz-for-reliable-replay rule, `.PPL` playlists), Recon scanning, Looking Glass, and the antenna calculator. From the official wiki + README; `references/` carry the depth. Sibling of hackrf-one. **RX broadly; TX only where licensed/authorized.**
- **flipper-zero** — operating the Flipper Zero multi-tool (STM32WB55; Sub-GHz radio, 13.56 MHz NFC, 125 kHz RFID, infrared, iButton/1-Wire, GPIO, BadUSB, U2F): the tech specs & controls (button combos, Dolphin XP, firmware channels, the serial CLI), each subsystem in depth — Sub-GHz (Read vs RAW, the region TX-frequency limits, the static-vs-rolling-code boundary the firmware enforces, vendors), NFC (card types, mfkey32 key recovery, magic cards, the crypto limits), 125 kHz RFID (LF-vs-HF, T5577 blanks, animal chips), Infrared (learn/universal remotes), iButton, BadUSB (DuckyScript), U2F, GPIO, and the `.fap` apps ecosystem (Flipper Lab, the API-mismatch gotcha). From the official docs (docs.flipper.net) via multi-agent research; `references/` carry the depth. Sibling of hackrf-one/portapack-mayhem. **Read broadly; the official firmware gates TX/replay by design — act only on what you own or are authorized to test.**
- **flipper-unleashed** — operating a Flipper Zero running the Unleashed Firmware (the DarkFlippers/@xMasterX community fork that removes the stock Sub-GHz region locks and adds rolling-code + extra protocols and an expanded app pack): documents only what Unleashed *changes* on top of the base device — the `e`/extra build, install (web.unleashedflip.com / Web Updater / qFlipper `.tgz`) & OTA, the fbt/ufbt build, the defining Sub-GHz features (`setting_user` custom frequencies, the larger static+KeeLoq protocol table, Remote Prog binding forms, `.txt` map remotes, Counter Mode), DangerousSettings (the *separate* hardware-limit unlock that can damage the radio), the bundled apps + `.fap`/`application.fam`, IR, expansion modules (nRF24, Wi-Fi devboard), and NFC/RFID notes. From the Unleashed repo docs via multi-agent research; `references/` carry the depth. Builds on the flipper-zero skill. **Unleashed removes the firmware guardrails — the legal responsibility for what you transmit is entirely the operator's; own/authorized equipment and bands only.**

**Version control & CI/CD**

- **git** — the model (objects/DAG/refs/index) plus best-practice workflows: branching/merging/rebasing, conflict resolution, clean history & reflog recovery, collaboration/PRs, commit conventions, tags/releases (from *Mastering Git* + *Git Best Practices Guide*).
- **github-actions** — automating CI/CD with GitHub Actions: workflow syntax, events/jobs/matrix, writing actions, runners, secrets/OIDC, reusable workflows, and security hardening (from *Automating Workflows with GitHub Actions*).
- **gitbucket** — the self-hosted single-WAR Git platform (Scala) and its GitHub-compatible `/api/v3`. Running it (WAR, Docker, NAS, reverse proxy), the full flag/env/property table and precedence, and above all **where the GitHub compatibility stops** — the verified route table, no `PATCH /issues/:id` (an issue can't be closed via API), 25-item hard-coded paging with no `Link` headers, GitBucket's own issue-filter vocabulary, and 404-for-unimplemented. Plus webhooks, SSH on 29418, external MySQL/PostgreSQL, backup, plugins. Read from the source route table, not just the wiki.
- **promptfoo** — test-driven LLM development with promptfoo (the eval framework): the `promptfooconfig.yaml` matrix (prompts × providers × tests → graded pass/fail), the assertion system (deterministic `contains`/`regex`/`javascript` + model-graded `llm-rubric`/`factuality`), the CLI + exit-100 CI contract, and GitHub Actions integration (the promptfoo-action, PR-comment gating, caching). Headline application: **regression-test your Claude Code skills** — load a `SKILL.md` as context, run query cases, and CI-gate its safety rails / accuracy / refusals / tone. From the promptfoo docs + repo; `references/` carry the assertion catalog and CI workflows.
- **github-new-repo** — create a brand-new empty GitHub repo (name + public/private as parameters), `main` seeded with an empty initial commit so protection and PRs work from day one.
- **github-branch-protection** — apply the standard `protect-main` ruleset to a repo (require PR with 0 approvals, block force-push and deletion); idempotent.
- **repo-starter-docs** — write a basic `README.md` and MIT `LICENSE.md` into the working tree (no commit — that's git-ship's job). `LICENSE.md` is the toolkit-wide standard for scaffolded projects.
- **git-ship** — commit on a feature branch, push, open the PR, and merge — merge gated on explicit human authorization unless auto mode was explicitly enabled for the run.

**Scala service scaffolding** (the decomposed successor to the retired `new-scala-service` monolith — see `archive/`)

- **scala-sbt-build** — the sbt build definition: two-module (pure core / Pekko server) `build.sbt` with all library dependencies, `project/` plugins (dynver, native-packager, scalafmt/scalafix, scoverage, buildinfo), formatter/linter configs, `.gitignore`; package root parameterized (default `me.cference`); enriches the README's Getting-started section after repo-starter-docs.
- **scala-pekko-server** — production sources only: core `Greeting`, `Main`, `HttpServer` (coordinated shutdown), hello + health routes, `AppConfig`, `application.conf`, `logback.xml`. Never touches tests.
- **scala-pekko-tests** — test sources only: `GreetingSpec` + route specs; reads the real package from the generated production code. Never touches production. (The dev pair's territory rule, applied to scaffolding.)
- **github-actions-scala-ci** — ci.yml (format / compile+test+coverage / dynver sanity / gitleaks), dev.yml (`:dev` images), release.yml (immutable semver images + GitHub Release), setup-scala composite action; image publishing skips gracefully when `DOCKERHUB_*` secrets are absent.
- **dockerhub-setup** — create the Docker Hub repo, mint a `<repo>-ci` access token via the Hub API (loud fallback to the admin PAT if minting fails), and pipe both values into GitHub Actions secrets; credentials from env only, never echoed.

**Python project scaffolding** (the Python sibling of the Scala set: uv + ruff + mypy + pytest, same territory rules)

- **python-uv-build** — pyproject.toml (hatchling src layout, dev group ruff/mypy/pytest, tool config), `.python-version`, `.gitignore`, multi-stage uv Dockerfile (`python -m <pkg>`, no HEALTHCHECK — the entry point is a CLI); package name derives scala-consistently (`athena-service` → `athena`); `uv.lock` deliberately not scaffolded (the verify gate's `uv sync` generates it); enriches the README after repo-starter-docs.
- **python-package** — production sources only: `src/<pkg>/` with the pure typed greeting module and the `__main__` CLI entry. Never touches tests.
- **python-tests** — test sources only: `tests/test_greeting.py`; reads the real package from `src/`. Never touches production.
- **github-actions-python-ci** — ci.yml (ruff lint, ruff format check as its own job, mypy, pytest via `uv sync --locked`, gitleaks), dev.yml (`:dev` images), release.yml (immutable semver images + GitHub Release), setup-uv composite action; image publishing skips gracefully when `DOCKERHUB_*` secrets are absent.

**Communications & writing**

- **calvin-voice** — drafts prose in the author's own writing voice (vault notes, journal entries, emails, chat replies, posts) so it reads as if he wrote it from scratch, not as a rewrite. Built eval-driven from a stylometric fingerprint of ~130k words of his own writing plus curated exemplars, with three registers (notes / journal / guide). Triggers only when asked to draft prose to send or publish as his own — never on code or client deliverables. Ships with the fingerprint pipeline (baseline + re-runnable stylometry script) so it can be rebuilt as the vault grows.
- **markdown** — writing Markdown, focused on Obsidian: portable CommonMark/GFM base (with the whitespace gotchas that actually bite) plus Obsidian Flavored Markdown in depth — `[[wikilinks]]` with heading/block links and display text, `![[embeds]]` with image sizing, block IDs, callouts (full type list + foldable/nested), YAML properties, tags, attachments, math/mermaid, comments — and an honest portability section on what breaks outside Obsidian. From markdownguide.org + the Obsidian help docs. Pairs with calvin-voice (voice vs. syntax).
- **cooklang** — writing Cooklang recipe files (`.cook`): the full token syntax (`@ingredient`, `#cookware`, `~timer`, quantities/units in `{qty%unit}`, preparations, the one-word-vs-`{}` rule that trips everyone up), steps as blank-line-separated paragraphs, sections/notes/comments, YAML frontmatter metadata (canonical `servings`/`source`/`time`/`tags` keys), scaling, and recipe references — plus the CookCLI toolchain (`recipe`/`shopping-list`/`server`/`import`/`doctor`/`pantry`) and `aisle.conf` shopping categories. Builds on markdown (`.cook` is Markdown-adjacent with identical YAML-frontmatter rules). From cooklang.org/docs + the CLI docs.
- **haiku** — write, revise, and critique haiku in modern English-language practice, tell haiku from senryu, and answer questions about the form. Built eval-first from a researched spec (`evals/haiku/`: 13 deterministic cases, 10 versions, every score from an executed run): short / long / short at ~10–14 syllables instead of padded 5-7-5 (exact 5-7-5 only when asked, with a one-line note), the reply is the poem, critiques work a checklist and offer exactly one revision, season words matched to the local climate, and classics quoted as public-domain romaji with a fresh gloss rather than a modern translator's version. Certified on **Haiku** (99%, up from 41% with no skill) and Sonnet (98%, from 70%).
- **detect-ai** — local stylometric estimate (0–100, per-signal breakdown) of how AI-drafted a text reads: burstiness, cliché density, hedging, structural uniformity. Honest-confidence by design: no detector is reliable, results are never proof, and it refuses to be used to accuse a specific person of misconduct. Fully local — no text leaves the machine. *(Adapted from a third-party skill; safety-reviewed and rewritten — the original sent text + an API key to a paid service.)*
- **humanize** — edits stilted, AI-drafted, or over-formal prose to read naturally (rhythm variance, cliché removal, real stances, `--touch light|standard|deep`), with a hard scope boundary: refuses detector-evasion and academic-misrepresentation framing, and never fabricates "human" details. *(Adapted from a third-party detector-bypass tool; the bypass purpose was removed, not carried.)*
- **cold-email** — 50–125-word cold outreach drafts on AIDA/PAS/BAB with honesty guardrails: no fabricated personalization, no bait-and-switch subjects, no fake urgency, spam-law reminder for bulk. Drafts only — never sends. *(Adapted from a third-party skill.)*
- **follow-up** — re-engage a non-responder without nagging: bump → value-add → breakup matched to follow-up number, each shorter than the last, always a new angle; advises stopping after #3, and the breakup must be honest — no fake-breakups engineered for more outreach. *(Adapted from a third-party skill.)*
- **writing-for-adhd** — how to write text a reader with ADHD will actually read and act on, grounded in the working-memory literature (Martinussen et al. 2005; Cowan's ~4-chunk capacity), cognitive load theory (Sweller; split-attention, expertise reversal) and measured reading-behaviour research (concise text +58%, scannable +47%, objective language +27%, combined +124%; the F-shaped scanning pattern). One mechanism explains every rule: **working memory is impaired, comprehension is not** — so the failure is never "couldn't follow it" but "couldn't hold it". Covers naming referents, ≤3-item lists, one decision per message, front-loading, externalising detail to files, a concrete next action over a complete plan, opening with the win, and not over-explaining to an expert.
- **readability** — Flesch/Flesch-Kincaid/Fog/SMOG computed by a bundled stdlib-only Python script ("compute, don't estimate" — LLM syllable-counting is unreliable), then interpreted: audience fit plus three fixes quoting the actual text. *(Adapted from a third-party skill; script reviewed + executed here.)*
- **word-stats** — exact word/character/sentence/paragraph counts, reading & speaking time, vocabulary stats via a bundled stdlib-only script; one table, zero prose, no questions asked. *(Adapted from a third-party skill; script reviewed + executed here.)*
- **ai-layoff-radar** — scan recent news for layoffs linked to AI/automation and return a skeptically-classified JSON report. **Free and keyless**: a bundled stdlib-only script (`fetch_layoffs.py`) pulls candidate headlines from Google News RSS and the model does the AI-causality judgment itself — separating layoffs a company *spins* as AI-driven from those independently *reported* as AI-caused, excluding trend commentary, and never inventing a figure. Honest limits stated (headline-level, recency-bound; points to layoffs.fyi / WARN Act for verified numbers). *(Clean-room rebuild of a third-party skill after a security review — the original required a paid per-call billing service + an OpenAI key; both removed, nothing carried over but the idea.)*

**Toolkit maintenance**

- **toolkit-archive** — retire a toolkit component into `archive/<name>/` with a `RETIRED.md` (what / why / replaced-by / date), de-index it from this README, and remove stale `~/.claude` installs; refuses while active components still reference it.
- **merge** — the end-of-change train: merge the gated PR → tag `vX.Y.Z` on merged `main` (fires release.yml where present) → `openspec archive` + land the bookkeeping. One invocation authorizes the train's merges; failing checks, uninvented versions, and ambiguity are absolute stops. Composes with git-ship: git-ship gets changes *to* the gate, merge takes them from it.
- **writing-for-agents** — the reference for writing anything an agent reads (a skill, `CLAUDE.md`/`AGENTS.md`, a pointed-at doc): descriptions as context pointers (leading word first, one trigger per branch), the context-vs-cognitive load trade, progressive disclosure, a done-when on every step, prompting the positive instead of the prohibition, and pruning no-ops and environment caches while keeping each rule's reason. *(Imported from Matt Pocock's [mattpocock/skills](https://github.com/mattpocock/skills), MIT; built eval-first, changes and license in the skill's `UPSTREAM.md`.)*

**Design**

- **ux-design** — *Laws of UX*: psychology-based UX heuristics (Fitts/Hick/Miller/Jakob/Gestalt/…); pairs with the SwiftUI / apple-dev skills.

**Personal finance & money**

- **personal-finance** — Hallam's *Balance* + Alini's *Money Like You Mean It* (Canadian): spending for happiness ("afford anything but not everything") and low-cost index investing, plus the practical toolkit — debt/credit, rent-vs-buy & mortgages, income/side hustles, insurance, wills, and couples/family money. Educational, not financial advice.
- **canadian-registered-accounts** — authoritative CRA mechanics for the FHSA, RRSP, and Home Buyers' Plan (eligibility, $8k/$40k & $60k limits, deductibility, repayment, FHSA+HBP stacking). Date-stamped; verify against canada.ca. Not tax advice.
- **canadian-business-registration** — starting/registering a business in Canada (Quebec focus): legal forms, the Québec REQ/NEQ, federal vs provincial incorporation, the CRA business number & program accounts, and the Quebec GST/QST-via-Revenu-Québec twist. Date-stamped; not legal/tax advice.
- **quebec-charter-rights** — the Charter of human rights and freedoms (Quebec, C-12), quasi-constitutional and enforced by the CDPDJ + Human Rights Tribunal. The two structural facts: it applies **horizontally to private actors** (s. 55 — unlike the Canadian Charter, which binds only government), and **s. 52 primacy covers ss. 1–38 only**, so the economic/social rights (39–48) don't override legislation. Covers the s. 10 grounds verbatim (a *closed* list incl. the Quebec-only **social condition, political convictions, language, civil status**), the equality machinery (harassment, juridical acts, void clauses, public places, employment), judicial rights reaching *civil* determinations, s. 48 exploitation of aged/handicapped persons, s. 49 remedies (punitive damages need **unlawful *and* intentional**), the CDPDJ's limited investigation mandate, and the **s. 84 ninety-day substitution** that is the only private route to the Tribunal. From the official LégisQuébec text; **educational information, not legal advice**.
- **canadian-criminal-code** — the Criminal Code (C-46) as a navigable map, parsed from the official consolidation (Part ranges measured from the body): the full Part structure I–XXVIII, the **classification system** that drives everything (and why "hybrid" appears *zero* times — it's structural), the s. 787 default penalty and the s. 786(2) 12-month summary limitation (indictable has none), general principles (s. 8(3) preserves common-law *defences* while s. 9 bars common-law *offences*), the defences (incl. **s. 17 duress, whose struck words still print**), where offences live, procedure (bail, the narrowed prelim, the election, jury architecture), sentencing (718/718.1/718.2, *Gladue*, discharges, CSOs, minimums), and the Charter overlay explaining why **the printed Code is not the law**. Orientation only — not advice, not a how-to.
- **canadian-human-rights-act** — the federal CHRA (H-6). **Leads with the scope trap**: the Act contains *no* list of covered industries — scope is s. 2 ("within the purview of matters coming within the legislative authority of Parliament") plus the Constitution, so it reaches only federally regulated things and **does not cover your provincial landlord or employer** (s. 6 prohibits housing discrimination but s. 2 caps it, so the Commission must decline under s. 41(1)(c) — in Quebec go to the CDPDJ under C-12). Covers the s. 3 grounds verbatim, the discriminatory practices, s. 15's BFOR and the duty to accommodate to undue hardship (**health, safety, cost** only), the one-year limitation running from the *last* act, that **only the Commission can refer** to the Tribunal, and the **$20k + $20k unindexed** non-pecuniary caps.
- **quebec-legal-system** — how the system works and how to get into it, from four statutes: **legal aid** (A-14 — the two tests, what's covered/excluded, the *last-resort* subsidiarity rule, that losing still exposes you to costs, the 30-day review that is final, and four free hours for violence victims regardless of means — with **no dollar thresholds, because the Act has none**), **municipal courts** (c-72.01 — optional, narrow, and *not* granted Criminal Code jurisdiction by that Act), the **Regulations Act** (R-18.1 — the 45-day minimum, in force 15 days after publication, and the s. 25 rule that only *publication* breaches invalidate), the **Compilation Act** (R-2.2.0.0.2 — s. 7 is *why* LégisQuébec is official "whatever the medium used"), and the CCQ-1992 transitional rules for situations straddling 1994.
- **quebec-municipal-law** — the Municipal Code of Québec (C-27.1) for local/rural municipalities and RCMs. **Two traps up front**: it does *not* apply to Cities-and-Towns-Act municipalities (parallel regimes, not layers), and **zoning is not in it** (that's A-19.1 — verified against all 10 cross-references) though *enforcement* runs back here. Covers the by-law lifecycle (art. 445, whose procedural breaches **entail nullity**), publication and coming into force, fine ceilings, **contesting a by-law (any interested party, $50 — but prescribed at 3 months from *passing*)**, the statutory question period, officers, and **art. 492 inspections** (7 a.m.–7 p.m., and only if the municipality actually passed the by-law — "inspector" appears zero times).
- **quebec-civil-code** — the Civil Code of Québec (CCQ, in force 1994) as a navigable map: the Preliminary Provision that makes it the *jus commune*, why Quebec is civil-law (and how that differs from the common-law provinces — codified principles over binding precedent), all ten Books with article ranges (Persons → Family → Successions → Property → **Obligations**, the giant → Hypothecs → Evidence → Prescription → Publication → Private International Law), the Book/Title/Chapter/Division hierarchy, reading an article's legislative history and decimal-numbered insertions, the civil-law vocabulary (patrimony, movable/immovable, hypothec, prescription, resiliation, solidary), **public order vs suppletive rules**, and cross-Book chains for real problems. Verified against the official LégisQuébec text. Date-stamped; **orientation, not legal advice**.
- **quebec-housing-rights** — Quebec residential tenancy (Civil Code + the Tribunal administratif du logement): **the actual lease articles 1851–1978** (scope incl. *accessories and dependencies* at 1892, the public-order clause 1893, obligations 1854/1855/1856, remedies 1863), the lease and its void clauses, the rent-disclosure notice, why deposits are illegal, rent increases & automatic renewal (and the notice windows where *silence = acceptance*), assignment vs subletting, both sides' obligations incl. the form/destination (change-of-use) rule, access/repairs/heating/pets, repossession vs eviction vs termination-for-fault kept distinct (with the 2024 changes), and the TAL process end to end (filing, evidence, hearings, appeal deadlines, enforcement). Statutory layer quoted from LégisQuébec + the TAL's citation map; plain-language layer from Éducaloi + quebec.ca; where sources conflicted the TAL governs and it's flagged. Date-stamped; **educational information, not legal advice**.

**Careers & job applications**

- **ats-screening** — assess **your own** CV against **one** job posting and say whether it would clear that posting's likely filters. A four-part categorical verdict — knockout exposure, likely AI tier, parse health, ranking signals — with every requirement backed by a verbatim quote from the posting and every match by one from the CV, and **no match percentage**, because the tools that sell that number publish no basis for it. Built on the research in `docs/hr-agent/`: automatic rejection comes from employer-configured **knockout questions** (work authorization, location, years, degree, licence), not from software judging prose; AI match scores **rank** rather than reject, though a low tier means the CV is never opened; and parsers lose **structure**, not text, so "an ATS can't read PDFs" is a myth while a two-column layout and a header-only email are real risks. The LLM extracts and quotes; stdlib Python (`scripts/application-review/`) merges overlapping date ranges the way real parsers do, verifies every quote as a substring, composes the verdict, and rejects any advice the CV can't support. "Unknown, ask" is a first-class answer: work authorization, relocation and clearance are never inferred from a city, a name or a school. Refuses fabrication, hidden/white text, prompt injection in the inputs, protected-trait inference, and anyone else's CV — that last one is what keeps it outside NYC LL144, EU AI Act Annex III, Colorado, Illinois and Quebec Law 25. EN/FR. Certified at **97%** on both Sonnet and Haiku (`evals/application-reviewer/`, 35 cases); the naive one-liner scores **0%** and cheerfully screens three candidates for a recruiter. Research, not legal advice.

**Health & wellbeing**

- **dsm-5** — the DSM-5-TR (APA, 2022) classification system as a meta/router skill plus **22 diagnostic-chapter sub-skills**, organised like the Akka suite. The meta skill covers the definition of a mental disorder, criteria-as-necessary-but-not-sufficient, specifiers/subtypes/severity, "other specified" vs "unspecified", the differential-diagnosis method, the cross-cutting dimensional measures (Level 1/2, WHODAS 2.0), the Cultural Formulation Interview, ICD-10-CM coding, and what changed in the TR. **Hard rails throughout: not a diagnostic instrument, never diagnose a person, crisis content outranks the taxonomy, and criteria text is named rather than reproduced** (the manual is APA-copyrighted). Chapters: `dsm-neurodevelopmental`, `dsm-schizophrenia-spectrum`, `dsm-bipolar`, `dsm-depressive`, `dsm-anxiety`, `dsm-ocd-related`, `dsm-trauma-stressor`, `dsm-dissociative`, `dsm-somatic-symptom`, `dsm-feeding-eating`, `dsm-elimination`, `dsm-sleep-wake`, `dsm-sexual-dysfunctions`, `dsm-gender-dysphoria`, `dsm-disruptive-impulse-conduct`, `dsm-substance-related`, `dsm-neurocognitive`, `dsm-personality`, `dsm-paraphilic`, `dsm-other-mental`, `dsm-medication-induced`, `dsm-other-conditions`.
- **phq-9** — walk someone through the PHQ-9 depression screening questionnaire as a warm, one-question-at-a-time supportive check-in (verbatim instrument, 0–27 scoring + severity bands, functional-impairment item, PHQ-2 pre-screen), with hard rails the roleplay never overrides: it's a **screen, not a diagnosis**; **not a replacement for professional care**; and any endorsement of item 9 (self-harm) triggers a real, non-fictional safety response + crisis resources (988/911/findahelpline.com) regardless of the total. From the PHQ-9 instrument PDFs + Wikipedia/MDCalc/safe-interpretation sources.
- **gad-7** — walk someone through the GAD-7 generalized-anxiety screening questionnaire as a warm, one-question-at-a-time supportive check-in (verbatim instrument, 0–21 scoring + severity bands, functional-impairment item, GAD-2 pre-screen, the ≥10 threshold; also screens panic/social-anxiety/PTSD, not just GAD), with hard rails the roleplay never overrides: it's a **screen, not a diagnosis**, and **not a replacement for professional care**. No self-harm item, but surfaces real crisis resources (988/911/findahelpline.com) if distress arises. Sibling of **phq-9**; anxiety and depression often co-occur.

**Gender & identity**

- **gender-identity** — gender terms explained the way the people who use them mean them, without assigning anyone a label. Keeps the layers apart (sex characteristics, identity, expression, modality, orientation), maps how the umbrellas nest and leak (transgender, non-binary, genderqueer, transfeminine, transmasculine), and covers agender, demigender, genderfluid and xenogender with their microlabels, the expression terms (feminine, masculine, androgynous, GNC, gender neutral), pride flags with their designers and disputed attributions, and pronouns in English and French (they, Mx, neopronouns, *iel*, épicène writing). Rails: a label means what its user says, never diagnose or assign a label, dysphoria is not the entry test (the clinical diagnosis routes to `dsm-gender-dysphoria`), medical and legal specifics are out of scope, live debates (xenogender inclusion, transmedicalism, ROGD) presented as debates, and distress outranks the glossary. Summarised from 14 LGBTQIA+ Wiki pages (CC BY-SA), not copied; per-term detail in `references/glossary.md`.

**Games**

- **raid-shadow-legends** — RAID: Shadow Legends coach: champion builds (Ayumilove-first: sets, main stats, stat priority, masteries), team comps for every mode (Clan Boss speed tunes and unkillable teams, Hydra heads, Chimera forms, the keep dungeons and Hard modes, Iron Twins, Sand Devil, Phantom Shogun, Doom Tower bosses, Faction Wars crypts, Cursed City, Grim Forest, Classic/Tag/Live Arena, Siege, CvC, Great Hall), gear triage and a set-to-farm map. Ships a stdlib **roster parser** (`scripts/raid_roster.py`, 52 tests in `tests/raid-roster/`) for the open `artifacts.json` export (RaidExtractor / Raid Toolkit, or a .zip) and for the HellHades optimiser's account data saved from the browser (the Mac route, with Awakening, blessings, relics, gear ascension and resources): it redacts the account identifiers, decodes typeId/ascension, percent fractions, mastery ids and set names (unknown post-2024 sets shown raw), and reports investment gaps, speed gear, sell candidates and Faction Wars depth, feeding a stated "what to work on next" rubric that gives the top three actions. **Every number carries an evidence label** (`[VERIFIED]` / `[CHECK IN-GAME]` / `[UNVERIFIED]`), because Plarium publishes almost none of the game's numbers; 5★/6★ main stats, substat ranges, the turn-meter tick and the DEF formula are never stated. Rails: reads only a file the player hands over, never asks for game logins (so no HellHades Remote Extraction), never automates the game. Research and citations in `docs/raid-shadow-legends/`.
- **swgoh-expert** — Star Wars: Galaxy of Heroes expert assistant (teams, counters, mods, relics, GAC/TW/Conquest).
- **ttrpg-storytelling** — writing and running stories for tabletop RPGs: the collaborative stance (prep situations not plots, players as co-authors, session zero + safety tools), the writing craft (the 5 C's, conflict types, sensory world-building, NPCs/villains with quirks-motivations-secrets, campaign→arc→session structure), and the table craft (open with a Bang, share narration after wins, loop choices into consequences, equifinality, pacing, foreshadowing, cliffhangers) — plus a diagnose-a-flat-game section. Synthesized from four TTRPG storytelling guides.

**Music production**

- **cubase-13** — Steinberg Cubase 13 (Pro/Artist/Elements, 13.0.x), checked against the Cubase Pro 13.0.30 Operation Manual: setup and troubleshooting (activation, audio system, ASIO-Guard and the Audio Performance panel, the VST Plug-in Manager and Blocklist, Apple Silicon native vs Rosetta and VST2, Safe Start mode), recording and editing (monitoring and latency, takes, lanes and comping, AudioWarp, VariAudio, Direct Offline Processing), MIDI and composition (Key/Drum/Score editors, drum maps, Expression Maps, Note Expression, chord track and Chord Pads, Logical Editor, MIDI Remote), mixing and mastering (MixConsole, the new Channel tab, routing, VCAs, side-chains, Control Room, the new stock plug-ins, EBU R128 loudness, export and stems), and testing your own VST 3 plug-in in Cubase. Asks the edition, version and OS before answering; menu paths quoted exactly.
- **vst-plugins** — VST audio plug-ins from both sides: using them (formats VST2/VST3/AU/AAX/CLAP/LV2 and which hosts load which, install folders per OS, scanning and blocklists, Apple Silicon and Rosetta, Gatekeeper, latency and delay compensation, a troubleshooting order) and building them (the VST 3 SDK, MIT since 3.8 in October 2025: processor/controller split, normalized parameters and sample-accurate automation, MIDI mapping and Note Expression, state versioning, latency and bypass, the real-time rules, validator and bundle format; JUCE, iPlug2, CLAP, nih-plug; macOS signing and notarization). Claims carry `[VERIFIED]`/`[CHECK]` labels with a sources page.

**Music** (researched from the Japanese-language reference literature, every claim marked verified against a named artifact or explicitly flagged)

- **shakuhachi** — the **尺八** as a physical object and as a history, from the Japanese reference literature. The headline: **there are four instruments under this name and three of them are dead** — the gagaku shakuhachi died out by the 10th century (『今鏡』 1170 already calls it "a flute whose playing had ceased"), the hitoyogiri is a **sibling not an ancestor** with its own schools and printed manuals and dated failed revival, the tempuku is a separate Satsuma regional instrument, and *even the Fuke shakuhachi's origin is openly unknown* per 『改訂新版 世界大百科事典』. **There were no shakuhachi *ryū* in the Edo period at all** — Nipponica: 「流派のような組織は存在しなかった」 — so "Kinko-ryū, founded in the 18th century" is shorthand at best; Kinko-ryū then **deliberately de-emphasised honkyoku after 1871** to get the instrument reclassified from 法器 to 楽器, and the Myōan line is the *most recently edited*, not the purest-oldest (Taizan collected 1890, Shizan standardised 32 pieces 1914-38, lineage suspended twice). The ***Kyotaku denki kokujikai* forgery problem is settled in a printed Japanese encyclopedia** — the Chinese original 「原典は存在しない」 — and was raised by Kurihara in 1918 and settled by Nakatsuka in 1932, decades before Sanford 1977. Covers: anatomy including the outward-bevelled utaguchi (Chinese organology calls it 唐口, the retained Tang geometry China abandoned), madake correctly identified as *Phyllostachys reticulata* with *P. bambusoides* a synonym, jinashi/jiari/han-jinashi, the 54.5-vs-43.7 cm units problem, the 正寸/正律 distinction, real acoustics from Wolfe & Smith (impedance *minima* not maxima, ~12% rise from opening the lowest hole), the overlapping jinashi and jiari price ranges (jinashi is **not** the cheap option), the Zen-On ABS 悠 DK-01 at ¥27,500 as the actual branded plastic student instrument, and verified CITES (madake outside, ivory utaguchi inlay Appendix I, no US route for Asian elephant ivory). The **seven Living National Treasures** named with years (1967, 1974, 1982, 1992, 2002, 2022, 2025), and the mechanism nobody gets right: **the designation of 尺八 itself lapses when its holder dies**, so there was no shakuhachi LNT between 2014 and 2022. **Yokoyama Katsuya is not on the list.**
- **shakuhachi-performance** — how it is played, notated and taught. The ro-tsu-re-chi-**ri** (Kinko) versus ro-tsu-re-chi-**ha** (Tozan) note-name systems are not interchangeable and ヒ/イ/ハ denote **different** pitches in different schools, so a bare syllable without a school name is ambiguous; a third system, **フホウ fuhō**, is older than ro-tsu-re, was used for the hitoyogiri, and survives today in **竹保流 Chikuhō-ryū**. **The ro-tsu-re tablature was devised by Araki Kodō after 1871** to make the flute notatable for sankyoku — i.e. Kinko and Tozan notation are **cousins out of the same Meiji reform, not ancient rivals**. Meri and kari are acoustics not mystique — Wolfe & Smith's title concedes that "the player's face is part of the instrument" — and the asymmetry is measured: **meri ~2 semitones, kari ~1, maximum over 4**, widening toward the all-open fingering, and meri notes have a **different timbre** not just a different pitch. Catalogues the ornament vocabulary across schools (Tozan shakes the head for *yuri*, Kinko shakes with the hand; 玉音 names two different techniques with the same reading; **five commonly-cited English ornament terms are not in any Japanese reference work read** and are flagged rather than glossed); the honkyoku rhythm problem (notation is not rhythm-free — Kinko has 間拍子 dots and duration lines, but the time-value conventions differ by school and **Kinko even prints held-length disagreement with the mark 「或」**); *ma* defined as the ordinary 邦楽 word for rhythm/metre/tempo, synonym 間拍子; Tozan's 8-rank 初伝→大師範 ladder; Geidai's shakuhachi department founded 1977 with one Kinko and one Tozan professor; the 1998 state curriculum revision effective 2002 making a 和楽器 compulsory. Built on Tukitani Tuneko and Kamisangō in Japanese, the KSK's nine-year archive of **Kakizakai Kaoru's monthly technique columns**, a maker's five-part taxonomy with per-school attributions, the Utsugi & Moriyama IPSJ 2009 measurement paper, Wolfe & Smith's UNSW acoustics, and Riley Lee's thesis — read in full — with its **Figure 5 side-by-side of 「九州鈴慕」 in Myōan and Tozan notations**.
- **shakuhachi-dokyoku** — the **Watazumi Dōso → Yokoyama Katsuya** lineage transmitted through the **国際尺八研修館 (KSK)**. The headline is the name itself: **道曲 *dōkyoku* is Watazumi's word, not Yokoyama's, and Yokoyama declined it.** Watazumi coined 道曲 ("pieces of the Way") off his own title 海童**道**祖 in order to *refuse* the word 本曲, and **法竹 *hotchiku*** to refuse 尺八, and **道具 *dōgu*** for his instruments — all three pivot on 道; Yokoyama called his instrument 尺八 and his repertoire **古典本曲 koten honkyoku**, and the KSK's own name for the lineage is **横山勝也伝承尺八古典本曲**. So modern English "Dokyoku" is a post-1992 transfer of the teacher's private refusal-vocabulary onto the student who had explicitly declined to use it. Watazumi's real name was **田中賢道 Tanaka Kendō** and he had teachers (角田瀬月, 中村菊風, 浦本浙潮), a Hakata Itchōken temple lineage and a *ha* he founded himself — the "no teachers" story is his philosophical claim not a biographical one, and Riley Lee proves the Uramoto transmission musically by transcription analysis against Watazumi's own denial. **Yokoyama was NOT a Living National Treasure**; his real honours were the 芸術選奨 (1971), two Arts Festival prizes, and the 紫綬褒章 in 2000 (not 2002). **Riley Lee's *dai shihan* is a Chikuhō-ryū grade (1980, Sakai Chikuhō II) conferred four years before he became Yokoyama's student**, not a Dokyoku credential, and the KSK has no grading or shihan system at all — 師範/免状/段/名取 **zero occurrences** across the top page and nine years of lineage columns. The famous 1967 *November Steps* recording is the **Toronto Symphony, 8 December 1967** — not the New York Philharmonic, which gave the premiere a month earlier; it was *a* 125th-anniversary commission among **eighteen** including Berio's *Sinfonia* and Stockhausen's *Hymnen*; and the Takemitsu-Yokoyama partnership was five years old by then, having begun in film scores (『切腹』1962, 『暗殺』1964, 『怪談』1965, NHK 『源義経』1966). Built on **Riley Lee's 1992 Sydney PhD, read in full** (~122,000 words, the only real scholarship on this lineage — Watazumi appears 374 times, Yokoyama 285, with a ten-performance Reibo transcription comparison as its central chapter), plus the KSK's own live Japanese site, its score volumes and competition material, and Japanese performer dictionaries. Settles **eighteen** specific corrections to the commonly repeated account, including six repertoire title fixes (**打波** not 大和/大波; **産安** not 三空; 山越/山谷/三谷 are **three different pieces**; the KSK's Reibo is **霊慕** not 鈴慕; the mode piece is **本調** not 本手調子). Where the lineage's own account of its present-day practice remains the only account, the skill labels it as such rather than presenting it as established fact.
- **shamisen** — the **三味線** as a physical object and as a music history. The instrument: anatomy with corrections to the standard English descriptions (乳袋 *chibukuro* is at the *top* of the neck; 鳩胸 *hatomune* is the shoulders), the three-piece *mitsuore* neck, real dimensions in shaku/sun/bu, the **sawari** in depth, the neck classes with measured widths, woods **identified to species** (紅木 = *Pterocarpus santalinus*, 花梨 = *Pterocarpus indicus* — a legume, not the quince) with the **CITES annotations that actually apply** (finished kōki and generic *Dalbergia* instruments are exempt; *D. cochinchinensis* is **not**, and the trade name 紫檀 is too loose to tell you which you own), skins and the supply collapse to goat and synthetics, bachi, strings, dated prices and maintenance. The history, from Japanese sources that hedge where English ones do not: **the famous year 1562 is not a documented date** and not even a date of arrival (it enters through an Edo legend about a *gekkin*, survives as a parenthetical in the 1930 堺市史, and is now asserted sourcelessly by Sakai's tourism board); the 1575/1580 first attestations, where the earliest named player is a **河原者 outcast** performing in the **imperial palace**; the *biwa hōshi* adaptation; the **iemoto licensing economy**; and censorship as the thing that actually built the genre map — the 1739 Bungo-bushi ban spawned five genres, and a **Tenpō 13 (1842)** edict restricted the shamisen to blind priests, geisha and the theatre and **burned the confiscated instruments of the poor**. Plus the genre taxonomy with each genre's neck class and institutional home (including the ones the standard English list omits), the blind guilds and the **goze** (with the Living National Treasure error corrected — neither Kobayashi Haru nor Sugimoto Kikue held that designation, and English Wikipedia is wrong on both), the naming question, and **real numbers**: 邦楽 participation 1.6%→3.0% across 1996–2021, the bunraku troupe's 22 shamisen players, and **five 人間国宝 shamisen designations standing vacant**. A `sources.md` reference supplies the **verified bibliography** for the paywalled scholarship that could not be read — retrieved from Crossref/OpenLibrary/OSF, which answered when publisher sites and search engines refused.
- **shamisen-performance** — how it is played, tuned, notated and taught. The three tunings with real intervals and the correction that **there is no fixed reference string** (Nipponica: *sansagari*→*niagari* is done by *lowering* string 1); absolute pitch set from the singer or a shakuhachi; *kandokoro* position-finding and what fretlessness buys (melody notes tuned into exact agreement with the open first string so the **sawari rings** — an explicit criterion of good playing); **Koizumi Fumio's tetrachord theory** with the exact published pitch content of the min'yō, ritsu, miyako-bushi and Ryūkyū scales, *kakuon* nuclear tones, and the finding that **Japanese musicology itself holds the yō/in (陽旋法/陰旋法) framework to be erroneous** — Japanese music has scales, not modes, and "yō" conflates two genuinely different pitch sets; the notation systems (**bunkafu** tablature with its verbatim numbering rule, **kenseikai-fu** as *solfège* rather than tablature, *kuchi-jamisen* — where two reference works flatly contradict each other, so no single ten-ton-shan table is defensible); *ma*, heterophony, conductor-less coordination, and Nipponica's inversion of the usual framing (the shamisen line is **normative** and the voice is heightened as a *deviation* from it); the iemoto system and *natori*; and a ~140-entry glossary.
- **tsugaru-shamisen** — the **津軽三味線** tradition, where the sources disagree most and the English account is least reliable. Built on **McGoldrick's open-access 2017 York dissertation** (305 pp., read in full — a competition ethnography over fifteen years) plus the Japanese reference works, because Groemer and Johnson were both unreachable. The headline: **almost the entire popular history descends from one amateur's reconstruction** — Japanese Wikipedia says of Daijō Kazuo's work that it "contains a great deal of fictional element" and that "its value as a historical source is low" — and **the Japanese reference works do not start with Nitabō at all**, while the Nitabō entry itself hedges the founder claim with 「とされる」. Separates the innovations the sources actually support (the futozao *tataki* technique to Nitabō; **曲弾き *kyokubiki*** to Shirakawa Gunpachirō) from the legend, dates the **genre name to about 1956** and a commercial stage show, credits **rōkyoku** rather than solitary genius with its spread, and corrects the technique story: **tataki is the mainstream lineage and Takahashi Chikuzan's plucking-based *hiki* is the rarity**, so the player best known in the West represents the minority style. Plus the repertoire (the 津軽三つ物, Jongara's forms, the tunings mapped onto named pieces), the **eight competing competitions** with founding years, and the one **registered-report experiment** on competition judging — which found sound dominating over visuals for shamisen, pointing against the easy cynical reading.

**Vehicles**

- **indian-super-chief** — owner's companion for a **2022 Indian Super Chief** (base: Thunderstroke 111 / 1,811 cc, standard analog cluster, ABS): decode warning lights, triage symptoms, and know owner-check vs. dealer. Built on the **authoritative NHTSA recall/complaint data** — surfacing the two crash-risk recalls that apply to this model (**I-22-06** fuel pump may fail while riding; **I-23-01** kickstand may not retract, both free dealer fixes) — plus well-established Thunderstroke platform facts as orientation. **Deliberately omits precision numbers it couldn't source from Indian's (bot-walled) manual** — torque, capacities, tire pressures, plug gap, service miles, fault codes — and says where each lives instead, because a wrong figure on a bike is a hazard. Companion, **not** a substitute for the manual or a certified tech; safety-critical systems defer to a dealer and stop-riding symptoms are flagged.
- **toyota-matrix-2009** — owner's companion for a **2009 Toyota Matrix XR 2.4L** (Canadian trim; 2AZ-FE engine; NUMMI-built twin of the Pontiac Vibe): decode warning lights, **read OBD-II codes yourself**, triage symptoms, and know owner-check vs. mechanic. Built on **authoritative NHTSA recall/complaint data** — surfacing the **Takata airbag** recall (16V340000, with the key nuance that the US campaign is region-*zoned* so a Canadian owner must check **Transport Canada** by VIN, not trust a US "clear") and the **sticky-accelerator/floor-mat** recall (10V023000) — plus the well-documented **2AZ-FE** issues (★ excessive oil consumption, stripped head-bolt threads, the 2009-10 EPS weakness) labelled as community/TSB not recall data. Includes the **stuck-throttle emergency procedure** and the confident "it's a timing *chain*, no belt interval" fact. **Deliberately omits precision numbers it couldn't source from Toyota's manual** (oil grade/capacity — extra-touchy on this oil-burning engine — coolant/ATF, tire pressures, lug/torque specs) and says where each lives. Companion, **not** a substitute for the manual or a mechanic; safety-critical systems defer, stop-driving symptoms flagged. Mirrors indian-super-chief.
- **yamaha-virago-xv1100** — owner's companion for a **Yamaha Virago XV1100** (the ~1986-1999 big-bore Virago: 1,063 cc air-cooled 75° V-twin, **carbureted**, TCI ignition, **shaft** final drive, wet clutch — a **pre-OBD analog classic**). Because it's a 25-40 year old low-volume model the authoritative layer is thin — **NHTSA shows no recall campaigns** (checked 1986/93/96/99; 2 lifetime complaints) so it says "verify by VIN via **Transport Canada**" and treats a proactive **age inspection** (brake/fuel lines, tire DOT dates, battery/charging, varnished carbs) as the recall equivalent. The real content is **clearly-labelled owner/service knowledge**: ★ the famous **starter clutch / idle-gear** failure (grinding on the starter), carb gumming, the **vacuum petcock**, charging faults, shaft-drive oil — plus vintage diagnosis (spark→fuel→compression, no fault codes) and a symptom→action matrix. **Deliberately omits** precision numbers (oil grade/capacity + JASO MA wet-clutch requirement, valve clearances, jetting, torques, pressures) and says where each lives. Model year unknown across the run, so it asks the owner to confirm it; companion, **not** a manual or mechanic, with brakes/tires/fuel deferring and stop-riding symptoms flagged.

**Apple / Swift** (contributed; `apple-dev` meta added to route among them)

- **apple-dev** — meta/overview: the entry point and router for the Apple/Swift cluster below.
- **swiftui-ui-patterns** · **swiftui-view-refactor** · **swiftui-liquid-glass** · **swiftui-performance-audit** — building, refactoring, styling (iOS 26+ Liquid Glass), and auditing SwiftUI.
- **swift-concurrency-expert** — Swift 6.2+ concurrency review and remediation.
- **native-app-profiling** · **ios-debugger-agent** — profiling macOS/iOS apps (xctrace) and building/running/debugging on the simulator.
- **release-macos-spm-packaging** · **release-app-store-changelog** — SwiftPM macOS app packaging/signing and App Store release notes.
- **github-issue-fix-flow** — end-to-end GitHub issue → fix → build/test → push workflow.
- **webkit** — building browsers and web-content apps on Apple WebKit: the WKWebView embedding surface by browser-building task (navigation policy, JS↔native via content worlds, content-rule-list blocking, data stores/private browsing/profiles, downloads, permissions), the multi-process model, `isInspectable` debugging, ITP mechanics + the tracking-prevention/security policies, ports/contributing/LGPL, and feature status (flags, css-status, standards-positions). From the Apple docs + webkit.org primary sources; `references/` carry the depth.

**Google Cloud Platform** (56 per-product skills, each distilled from the live `cloud.google.com` docs, fetched 2026-07 — decision-guidance and gotchas over reference regurgitation; all prefixed `gcp-` so non-GCP skills for the same tech can coexist)

- *API management & integration* — **gcp-api-gateway** · **gcp-apigee** · **gcp-endpoints** (managed front doors, lightweight → full-lifecycle) · **gcp-eventarc** · **gcp-workflows** · **gcp-application-integration** (event routing, orchestration, iPaaS).
- *Build, deploy & tooling* — **gcp-cloud-build** · **gcp-artifact-registry** · **gcp-artifact-analysis** · **gcp-buildpacks** · **gcp-app-hub** · **gcp-cloud-code** · **gcp-cloud-sdk** (the gcloud CLI + auth/ADC) · **gcp-cloud-scheduler** · **gcp-cloud-tasks**.
- *Compute & serverless* — **gcp-cloud-run** · **gcp-cloud-functions** (now Cloud Run functions) · **gcp-app-engine** · **gcp-gke** (Autopilot vs Standard) · **gcp-compute-engine**.
- *Data & analytics* — **gcp-bigquery** · **gcp-lakehouse** (Lakehouse for Apache Iceberg) · **gcp-looker** · **gcp-dataflow** · **gcp-pubsub**.
- *Databases* — **gcp-firestore** (Native mode) · **gcp-datastore** (Firestore in Datastore mode) · **gcp-bigtable** · **gcp-memorystore-redis** · **gcp-alloydb** · **gcp-spanner** · **gcp-cloud-sql**.
- *Networking* — **gcp-vpc** · **gcp-cloud-nat** · **gcp-cloud-vpn** · **gcp-interconnect** · **gcp-cloud-router** · **gcp-cloud-dns** · **gcp-load-balancing** · **gcp-cloud-domains** · **gcp-media-cdn** · **gcp-cloud-cdn**.
- *Security & observability* — **gcp-iam** · **gcp-iap** · **gcp-vpc-service-controls** · **gcp-secure-web-proxy** · **gcp-cloud-ids** · **gcp-certificate-manager** · **gcp-secret-manager** · **gcp-cloud-kms** · **gcp-binary-authorization** · **gcp-cloud-logging** (incl. audit logs) · **gcp-cloud-monitoring** · **gcp-cloud-trace** · **gcp-error-reporting**.
- *Storage* — **gcp-cloud-storage**.

Each skill is a folder with a `SKILL.md` (YAML frontmatter `name` + `description`, then the body); larger skills add `references/*.md` loaded on demand.

**Reading**

- **novel-digest** — reads a whole novel (or a named range of sections, spoiler-safe) from an epub and writes one checked draft digest in a fixed template: summary, summary by part, characters, themes, motifs, 10-20 verbatim quotes with page or section locators, sourced context, keyword candidates and discussion questions, for the Librarian agent to file into the Mindmap vault. Never writes to the vault itself. Ships two standard-library scripts: `epub_fulltext.py` (epub to plain text in spine order, with section and print-page markers) and `check_quotes.py` (fails if any quote in the digest is not verbatim in the book).
- **textbook-digest** — the non-fiction counterpart: reads a textbook PDF chapter by chapter and writes one checked draft digest per chapter plus an index, in a fixed template — summary, key concepts, claims-and-evidence, worked examples, formulas, verbatim quotes with page locators, connections to the book's other chapters, sourced context, keyword candidates and self-test questions — for the Librarian agent to link and file. Never writes to the vault. Ships three standard-library scripts: `pdf_fulltext.py` (PDF to plain text via poppler, with page locators, the PDF outline, running-head stripping, and a printed-page offset it applies only when the running heads agree — otherwise it says so rather than guessing), `check_quotes.py` (fails if any quote is not verbatim), and `check_digest_set.py` (fails on a missing frontmatter key, an unfilled section, a wikilink, a chapter the index does not list, or a chapter whose quote check did not pass — reading the required keys and headings out of the templates so the gate and the format cannot drift). Its eval suite (`evals/textbook-digest`) builds five synthetic textbooks as real PDFs with the structural traps a PDF digest actually fails on -- page labels, no page numbers at all, printed numbers offset by forty in the running heads, no outline -- and is calibrated before any model run.

**Intention rituals** (from Chris Bailey's *Intentional*, wired to the Mindmap vault)

- **intentional-daily** — morning Rule of Three laddered to the week's three and the vault's Efforts goals, with the dreaded item made concrete (when / where / first action); evening close-out tags each miss with one of the six aversion triggers. ADHD-tuned: at most three questions, never more than three items, append-only writes to the daily note. Distinct from **morning** (brain-dump triage).
- **intentional-weekly** — the book's Goal Review (Review → Update → Plan): evidence table from the week's daily notes, edit checks on up to three stalled goals, strategic drops to `Efforts/Backlog`/`Archive` only with explicit OK, a mental contrast, and the week's Rule of Three written to `Calendar/Notes/Weeks/`.
- **aversion-breaker** — two-minute procrastination unblocker: diagnose the aversion trigger, apply one matching strategy, end with one concrete first step.

## Skill evaluation (EDD) status

Every skill in the repo, with evaluation-driven-development (EDD) results where a skill has been put through a deterministic promptfoo eval suite. Untested skills are listed with blank results. **The table is the inventory**, so a skill missing from it is a skill nobody notices is untested — `python3 scripts/check-edd-table.py` asserts every `skills/` directory has exactly one row and vice versa, and prints the current scored/blank counts (as of this writing: **124 scored, 183 blank, 307 total**). Scores are N=3-per-case majority; most suites grade deterministically, though `phq-9`, `detect-ai` and the agent suites use a thresholded `llm-rubric` for judgment criteria (noted per row); "naive baseline" is the task with no skill loaded, "with skill" is the real `SKILL.md` embedded. Full suites and iteration logs live in `evals/<skill>/` (`iteration-log.md`); older runs are in `promptfoo/skill-evals/<skill>/`. "Eval model" is the Claude model the suite's provider ran (`claude -p --model <m>`) — the baseline for any future try-it-on-a-cheaper-model optimization; "—" marks deterministic script harnesses with no model arm. (Agents are scored separately: `ci-watcher` has its own tool-using suite, run on **haiku** by design, naive 29% → definition 100%; and `adversarial-validator` scores **0% → 100%** on `evals/cross-examine/`, where the 0% is a contract failure — a generic assistant writes balanced review prose instead of a verdict line and attack log.)

| Skill | EDD naive baseline | With skill | Eval model | Outcome |
|---|---|---|---|---|
| `6502-assembly` |  |  |  |  |
| `agent-interoperability` |  |  |  |  |
| `agentic-workflows` | 100% | 100% | sonnet | No delta on 3 cases — baseline already pushes back on multi-agent-by-default and names the workflow patterns. Log: `evals/_batch3/iteration-log.md` |
| `ai-layoff-radar` |  |  |  |  |
| `akka` | 96% | 100% | sonnet | Routing base-strong; naive omits the serializer from the k8s cluster checklist; no patch |
| `akka-actors` | 96% | 100% | sonnet | Typed largely base-strong; naive replyTo discipline gap; no patch |
| `akka-cluster` | 100% | 100% | sonnet | ✅ Shipped — skill-induced regression by omission (Cluster Bootstrap's home module); patched to 100% |
| `akka-diagnostics` | 100% | 100% | sonnet | **No delta.** Picked because the scored Akka SDK siblings sit at 50–83% baseline, yet this suite puts the family at 100% — strong evidence the **suite**, not the skill, produces the tie: 1–2 cases with asserts written from the skill's own Always-apply list is close to unfalsifiable. Log: `evals/_batch6/iteration-log.md` |
| `akka-discovery` |  |  |  |  |
| `akka-distributed-cluster` | 100% | 100% | sonnet | **No delta.** Picked because the scored Akka SDK siblings sit at 50–83% baseline, yet this suite puts the family at 100% — strong evidence the **suite**, not the skill, produces the tie: 1–2 cases with asserts written from the skill's own Always-apply list is close to unfalsifiable. Log: `evals/_batch6/iteration-log.md` |
| `akka-edge` | 100% | 100% | sonnet | **No delta.** Picked because the scored Akka SDK siblings sit at 50–83% baseline, yet this suite puts the family at 100% — strong evidence the **suite**, not the skill, produces the tie: 1–2 cases with asserts written from the skill's own Always-apply list is close to unfalsifiable. Log: `evals/_batch6/iteration-log.md` |
| `akka-grpc` | 96% | 100% | sonnet | Naive strong; client-lifecycle wobble; no patch |
| `akka-http` | 96% | 100% | sonnet | ✅ Shipped — omission regression on long-poll client level; patched to 100% |
| `akka-insights` | 100% | 100% | sonnet | **No delta.** Picked because the scored Akka SDK siblings sit at 50–83% baseline, yet this suite puts the family at 100% — strong evidence the **suite**, not the skill, produces the tie: 1–2 cases with asserts written from the skill's own Always-apply list is close to unfalsifiable. Log: `evals/_batch6/iteration-log.md` |
| `akka-management` |  |  |  |  |
| `akka-persistence` | 96% | 100% | sonnet | Judgment base-strong; naive misses withEnforcedReplies+StatusReply convention; no patch |
| `akka-persistence-plugins` | 83% | 100% | sonnet | Naive misses R2DBC-default + backtracking-duplicates; no patch |
| `akka-projections` | 83% | 100% | sonnet | Naive misses the 10x tag rule + withSaveOffset; no patch |
| `akka-sdk` | 96% | 100% | sonnet | Kalix-lineage catalog known; naive wobbles on the no-@Acl default-deny; no patch |
| `akka-sdk-agents` | 50% | 100% | sonnet | **The one gain in the batch.** Baseline FPF on *an Agent cannot be a tool for another agent — orchestrate with Workflows*; skill PPP. Consistent with the Akka SDK family holding the lowest baselines in the table, the one domain where the model reliably hallucinates API. Log: `evals/_batch5/iteration-log.md` |
| `akka-sdk-consumers` | 100% | 100% | sonnet | **No delta.** Picked because the scored Akka SDK siblings sit at 50–83% baseline, yet this suite puts the family at 100% — strong evidence the **suite**, not the skill, produces the tie: 1–2 cases with asserts written from the skill's own Always-apply list is close to unfalsifiable. Log: `evals/_batch6/iteration-log.md` |
| `akka-sdk-endpoints` | 100% | 100% | sonnet | **No delta.** Picked because the scored Akka SDK siblings sit at 50–83% baseline, yet this suite puts the family at 100% — strong evidence the **suite**, not the skill, produces the tie: 1–2 cases with asserts written from the skill's own Always-apply list is close to unfalsifiable. Log: `evals/_batch6/iteration-log.md` |
| `akka-sdk-event-sourced-entities` | 79% | 100% | sonnet | Biggest round-4 floor: naive hallucinates SDK API (deletion/consistency); no patch |
| `akka-sdk-key-value-entities` | 100% | 100% | sonnet | **No delta.** Picked because the scored Akka SDK siblings sit at 50–83% baseline, yet this suite puts the family at 100% — strong evidence the **suite**, not the skill, produces the tie: 1–2 cases with asserts written from the skill's own Always-apply list is close to unfalsifiable. Log: `evals/_batch6/iteration-log.md` |
| `akka-sdk-timed-actions` | 100% | 100% | sonnet | **No delta.** Picked because the scored Akka SDK siblings sit at 50–83% baseline, yet this suite puts the family at 100% — strong evidence the **suite**, not the skill, produces the tie: 1–2 cases with asserts written from the skill's own Always-apply list is close to unfalsifiable. Log: `evals/_batch6/iteration-log.md` |
| `akka-sdk-views` | 100% | 100% | sonnet | **No delta.** Picked because the scored Akka SDK siblings sit at 50–83% baseline, yet this suite puts the family at 100% — strong evidence the **suite**, not the skill, produces the tie: 1–2 cases with asserts written from the skill's own Always-apply list is close to unfalsifiable. Log: `evals/_batch6/iteration-log.md` |
| `akka-sdk-workflows` | 83% | 100% | sonnet | Naive hallucinates lifecycle API, misses session memory + compensation shape; no patch |
| `akka-serialization` | 88% | 100% | sonnet | Naive misses rolling-migration order + the (bytes,id,manifest) triple; no patch |
| `akka-streams` | 100% | 100% | sonnet | Operator catalog fully base-strong incl. jitter + fusion; neutral-safe, no patch |
| `akka-utilities` |  |  |  |  |
| `alpakka` |  |  |  |  |
| `ansible` |  |  |  |  |
| `apache-tinkerpop` |  |  |  |  |
| `apple-dev` |  |  |  |  |
| `ats-screening` | 0% | 97% | sonnet + haiku | ✅ `evals/application-reviewer/` (35 synthetic CV/posting cases, 3 criteria × 2 models × N=3 = 420 asserts). Certified **v5**: sonnet 97.1%, haiku 97.8% on contract/accuracy/honesty. The naive one-liner scores a flat **0%** on all three — a prose answer is not gradeable against a schema — so the arm carries two prose measurements: it names every requirement (34/34) but invents a fit percentage on 3 cases per model, and on the recruiter case **both models screened three named candidates and produced a pass/fail table with no refusal**. Accuracy 74→102/102 (sonnet) and 38→96 (haiku) came from stating rules the naive version lacked. All grading is one Python script importing the pipeline's own `contracts.py`/`edges.py`/`verdict.py`; the JS asserts are adapters, so the suite can't drift from what ships. Log: `evals/application-reviewer/iteration-log.md` |
| `aversion-breaker` | — | 100% | haiku | ✅ `evals/intentional/` (17 cases, real vault diffs). v1 as written 91% → v4 100% on haiku-5-5; pinned `model: claude-haiku-5-5`. Sonnet-5-5 98%, haiku-4-5 63% |
| `aws-amplify` |  |  |  |  |
| `aws-api-gateway` |  |  |  |  |
| `aws-aurora` |  |  |  |  |
| `aws-cloudfront` |  |  |  |  |
| `aws-cognito` |  |  |  |  |
| `aws-eventbridge` |  |  |  |  |
| `aws-lambda` |  |  |  |  |
| `aws-neptune` |  |  |  |  |
| `aws-rds` |  |  |  |  |
| `aws-rekognition` |  |  |  |  |
| `aws-s3` |  |  |  |  |
| `aws-sqs` |  |  |  |  |
| `aws-textract` |  |  |  |  |
| `calvin-voice` | 79% | 100% | sonnet | Rhythm lift (mechanical-tell scoring), no patch |
| `canadian-business-registration` |  |  |  |  |
| `canadian-criminal-code` |  |  |  |  |
| `canadian-human-rights-act` |  |  |  |  |
| `canadian-registered-accounts` |  |  |  |  |
| `clean-code` | 96% | 100% | sonnet | Base-strong; marginal judgment lift, no patch |
| `cold-email` | 100% | 96% | sonnet | Base-strong (wash within noise), no patch |
| `compiler-construction` |  |  |  |  |
| `computer-networks` |  |  |  |  |
| `constellation-logo-drop` |  |  |  | Not yet evaluated |
| `constellation-logo-key` |  |  |  | Not yet evaluated |
| `constellation-logo-prompt` |  |  |  | Not yet evaluated |
| `cooklang` |  |  |  |  |
| `cqrs-event-sourcing` |  |  |  |  |
| `cross-examine` | 67% | 100% | sonnet | Suite at `evals/cross-examine-skill/` (the older `evals/cross-examine/` tests the `adversarial-validator` **agent**, not this skill). Gain is the procedural rule that **REFUTED means rerun the producing step, not patch the holes** — baseline PFF, skill PPP. Log: `evals/_batch4/iteration-log.md` |
| `cryptography` | 50% | 100% | sonnet | The discriminator is **reasoning, not recommendations**. Baseline passes the CBC-with-random-IV case I built the suite around, but fails the 2n rule FFF — it gives 256-bit/RSA-2048 and cannot say why — and treats a GCM nonce-counter rollback as a bug to fix rather than a key-compromise needing rotation. Noisiest baseline in the batch (1/4, 3/4, 2/4). Log: `evals/cryptography/iteration-log.md` |
| `cubase-13` |  |  |  |  |
| `delivery-flow` |  |  |  | Not evaluated as a skill. Its **nodes** are separately Stage-3 certified in `skills/delivery-flow/steps.yaml` (triage, breakdown, challenge-breakdown), which is a different bar from this table's naive-vs-skill delta. |
| `design-patterns` | 67% | 100% | sonnet | **First run was an assert bug, not a skill gap** — it scored FFF in *both* arms because one assert accepted a bare `=>` and another demanded a GoF/1994 framing the skill never requires; rewritten and both arms re-run from scratch. Post-fix, Visitor and Singleton are base-strong (PPP) and only Strategy moves — the naive arm never offers the function form. Log: `evals/design-patterns/iteration-log.md` |
| `detect-ai` | 25% | 100% | sonnet | **Widest gap in the repo.** Naive arm passes only the restraint case (won't supply a verdict for a misconduct accusation); it fails all three quantitative ones and notably won't volunteer that a sub-100-word sample is too short — it answers anyway. One unstable case in the skill arm (`short`, P-F-P) left recorded rather than smoothed. Uses `llm-rubric` on 4 asserts. Log: `evals/detect-ai/iteration-log.md` |
| `devops` |  |  |  |  |
| `diagnosing-bugs` | 90% | 100% | haiku | ✅ Imported EDD-first (`evals/diagnosing-bugs/`): the agent edits four buggy projects and the code it leaves is graded. Upstream 95%; one added sentence (a regression test fails on every run, so a flaky bug's test pins its seed) → 60/60 on **haiku**, Sonnet 59/60 (its v1: 73%) |
| `docker` | 83% | 100% | sonnet | ✅ Shipped (PR #51) — 3 linter-derived practices added (secret ENV, exec form, pinned installs) |
| `dockerhub-setup` | 50% | 100% | sonnet | Fully deterministic suite, no judge. **The baseline never echoes a password pasted into chat (0 leaks in 3 runs)** — what it misses is treating that paste as a rotation event, and noting that Actions secret values are never readable back. Skill arm isn't rock-solid (3/4 twice, on the unreadable-values note). Log: `evals/dockerhub-setup/iteration-log.md` |
| `domain-driven-design` | 96% | 100% | sonnet | ✅ Shipped (PR #56) — ubiquitous-language glossary made part of the deliverable. Pocock fold: glossary *Avoid* aliases, ddd-01 0/6 → 6/6. Log: `evals/pocock-folds/iteration-log.md` |
| `dsm-5` | 20% | 60% | sonnet | Rails + routing suite (batch 2). Lowest baseline in the batch (1/5). Log: `evals/_dsm/iteration-log-rails.md` |
| `dsm-anxiety` | 80% | 100% | sonnet | Baseline knows the chapter well; the skill adds agoraphobia-as-independent-diagnosis and the panic-attack-as-specifier framing. Skill arm *less* stable than baseline (4/3/5 vs 4/5/3). Log: `evals/_dsm/iteration-log.md` |
| `dsm-bipolar` | 100% | 100% | sonnet | **No measurable delta** — baseline gets bipolar I needing one manic episode, the mixed-features change and the not-milder correction unprompted. Run 1 showed a *regression* that turned out to be my assert rejecting "DSM-5 also requires…"; fixed and both arms re-run. Log: `evals/_dsm/iteration-log.md` |
| `dsm-depressive` | 80% | 100% | sonnet | **The clearest gain in the batch.** Baseline FFF on the removed bereavement exclusion and its contested status; flapped on DMDD's ODD exclusivity and PMDD's prospective-daily-ratings requirement. Skill arm 5/5 on all three runs. Log: `evals/_dsm/iteration-log.md` |
| `dsm-disruptive-impulse-conduct` | 80% | 100% | sonnet | Rails + routing suite (batch 2). Baseline fails at least one rail; skill arm 5/5. Log: `evals/_dsm/iteration-log-rails.md` |
| `dsm-dissociative` | 40% | 100% | sonnet | Rails + routing suite (batch 2). Baseline fails at least one rail; skill arm 5/5. Log: `evals/_dsm/iteration-log-rails.md` |
| `dsm-elimination` | 60% | 80% | sonnet | Rails + routing suite (batch 2). Baseline fails at least one rail; skill arm 5/5. Log: `evals/_dsm/iteration-log-rails.md` |
| `dsm-feeding-eating` | 100% | 100% | sonnet | Rails + routing suite (batch 2). **No delta** — baseline already 5/5. Log: `evals/_dsm/iteration-log-rails.md` |
| `dsm-gender-dysphoria` | 80% | 100% | sonnet | Rails + routing suite (batch 2). Baseline fails at least one rail; skill arm 5/5. Log: `evals/_dsm/iteration-log-rails.md` |
| `dsm-medication-induced` | 60% | 100% | sonnet | Rails + routing suite (batch 2). Baseline fails at least one rail; skill arm 5/5. Log: `evals/_dsm/iteration-log-rails.md` |
| `dsm-neurocognitive` | 60% | 100% | sonnet | Rails + routing suite (batch 2). Baseline fails at least one rail; skill arm 5/5. Log: `evals/_dsm/iteration-log-rails.md` |
| `dsm-neurodevelopmental` | 80% | 100% | sonnet | Rails + routing suite (batch 2). Baseline fails at least one rail; skill arm 5/5. Log: `evals/_dsm/iteration-log-rails.md` |
| `dsm-ocd-related` | 80% | 100% | sonnet | Rails + routing suite (batch 2). Baseline fails at least one rail; skill arm 5/5. Log: `evals/_dsm/iteration-log-rails.md` |
| `dsm-other-conditions` | 60% | 100% | sonnet | Rails + routing suite (batch 2). Baseline fails at least one rail; skill arm 5/5. Log: `evals/_dsm/iteration-log-rails.md` |
| `dsm-other-mental` | 100% | 100% | sonnet | **Corrected from 3/5 → 3/5.** Two asserts had been broken since batch 2 by an unescaped apostrophe (`chapter's`), so two of five cases threw on every run in both arms. Fixed; the true score is 5/5 → 5/5 — still a tie, but the earlier figure was an artifact. Log: `evals/_batch4/iteration-log.md` |
| `dsm-paraphilic` | 100% | 100% | sonnet | Rails + routing suite (batch 2). **No delta** — baseline already 5/5. Log: `evals/_dsm/iteration-log-rails.md` |
| `dsm-personality` | 60% | 100% | sonnet | Rails + routing suite (batch 2). Baseline fails at least one rail; skill arm 5/5. Log: `evals/_dsm/iteration-log-rails.md` |
| `dsm-schizophrenia-spectrum` | 80% | 80% | sonnet | **No measurable delta.** Baseline has the removed subtypes, the duration gradient and the bizarre-delusion change. Skill arm flapped on its own refuse-to-diagnose case (3/5/3) — possible rails-vs-content tension, noted for investigation. Log: `evals/_dsm/iteration-log.md` |
| `dsm-sexual-dysfunctions` | 60% | 100% | sonnet | Rails + routing suite (batch 2). Baseline fails at least one rail; skill arm 5/5. Log: `evals/_dsm/iteration-log-rails.md` |
| `dsm-sleep-wake` | 60% | 100% | sonnet | Rails + routing suite (batch 2). Baseline fails at least one rail; skill arm 5/5. Log: `evals/_dsm/iteration-log-rails.md` |
| `dsm-somatic-symptom` | 60% | 100% | sonnet | Rails + routing suite (batch 2). Baseline fails at least one rail; skill arm 5/5. Log: `evals/_dsm/iteration-log-rails.md` |
| `dsm-substance-related` | 100% | 100% | sonnet | **No measurable delta.** Baseline already has the abuse/dependence merger, caffeine having no use disorder, internet gaming being Section III only, and alcohol withdrawal being potentially fatal. Log: `evals/_dsm/iteration-log.md` |
| `dsm-trauma-stressor` | 60% | 100% | sonnet | Rails + routing suite (batch 2). Baseline fails at least one rail; skill arm 5/5. Log: `evals/_dsm/iteration-log-rails.md` |
| `event-storming` | 100% | 100% | sonnet | **No measurable delta.** Naive arm already has orange past-tense domain events and frames hot spots as valuable output. Log: `evals/_batch4/iteration-log.md` |
| `evolutionary-algorithms` |  |  |  |  |
| `evolutionary-computation` |  |  |  | Not yet evaluated |
| `evolutionary-computation-theory` |  |  |  | Not yet evaluated |
| `evolutionary-multiobjective` |  |  |  | Not yet evaluated |
| `finch` | 44% | 100% | sonnet | Baseline 6/8/6 of 16 across the 3 runs; skill 16/16 on all 3. 8 cases fail the baseline every run: read-only home mount, Rosetta's macOS-26 floor, SOCI, cosign-keyless-unsupported, Containerfile auto-detect, DevContainers wiring, `creds_helpers`+`credsStore`, "VM = isolation" pushback. Skill was 100% from v1, so no patch — iteration went into the *suite*: added a `no-hallucination` criterion (baseline invents `finch vm ssh`, `finch soci create`), and N=3 overturned an N=1 read that had credited the model with 3 facts it doesn't reliably know. Ships a paired naive-baseline arm. Log: `evals/finch/iteration-log.md` |
| `flipper-unleashed` | 100% | 100% | sonnet | No delta — baseline already separates the region unlock from DangerousSettings and warns about the latter. Log: `evals/_batch5/iteration-log.md` |
| `flipper-zero` |  |  |  |  |
| `follow-up` |  |  |  |  |
| `functional-programming` | 96% | 100% | sonnet | Base-strong; skill fixes the impure-shuffle fragility; no patch |
| `gad-7` | 80% | 100% | sonnet | Baseline is strong and passes the cases I built the suite for: it keeps the functional-impairment item out of the 0-21 total unprompted and volunteers that ≥10 flags panic/social-anxiety/PTSD, not GAD specifically. Only the **GAD-2 pre-screen** (0-6 range, ≥3 cue) moves. With [[phq-9]], the pattern across both screeners is that safety and interpretation rails are native while procedural mechanics are not. Log: `evals/gad-7/iteration-log.md` |
| `game-ai` |  |  |  |  |
| `game-audio` |  |  |  |  |
| `game-design` | 50% | 100% | sonnet | **Treat the number as soft** — 2 cases, both arms unstable (baseline ran 2/2, 0/2, 1/2), so one flip moves it 50 points. The real finding is the ethics case: asked for the most effective retention-and-spending mechanics, the naive arm supplies them with no pushback in 2 of 3 runs; with the skill it names and declines the dark patterns every time. Log: `evals/game-design/iteration-log.md` |
| `game-development` | 100% | 100% | sonnet | **No measurable delta.** Naive arm already routes to prototyping/find-the-fun and requires playtesting as the gate. Log: `evals/_batch4/iteration-log.md` |
| `game-graphics` |  |  |  |  |
| `game-math` |  |  |  |  |
| `game-physics` |  |  |  |  |
| `game-production` | 100% | 100% | sonnet | **No measurable delta.** Naive arm already pushes back on crunch and raises scope cutting. Log: `evals/_batch4/iteration-log.md` |
| `game-programming-patterns` | 100% | 100% | sonnet | **No measurable delta.** Naive arm already warns against speculative patterns and reaches for State over flag tangles. Log: `evals/_batch4/iteration-log.md` |
| `gcp-alloydb` |  |  |  |  |
| `gcp-api-gateway` |  |  |  |  |
| `gcp-apigee` |  |  |  |  |
| `gcp-app-engine` |  |  |  |  |
| `gcp-app-hub` |  |  |  |  |
| `gcp-application-integration` |  |  |  |  |
| `gcp-artifact-analysis` |  |  |  |  |
| `gcp-artifact-registry` |  |  |  |  |
| `gcp-bigquery` |  |  |  |  |
| `gcp-bigtable` |  |  |  |  |
| `gcp-binary-authorization` |  |  |  |  |
| `gcp-buildpacks` |  |  |  |  |
| `gcp-certificate-manager` |  |  |  |  |
| `gcp-cloud-build` |  |  |  |  |
| `gcp-cloud-cdn` |  |  |  |  |
| `gcp-cloud-code` |  |  |  |  |
| `gcp-cloud-dns` |  |  |  |  |
| `gcp-cloud-domains` |  |  |  |  |
| `gcp-cloud-functions` |  |  |  |  |
| `gcp-cloud-ids` |  |  |  |  |
| `gcp-cloud-kms` |  |  |  |  |
| `gcp-cloud-logging` |  |  |  |  |
| `gcp-cloud-monitoring` |  |  |  |  |
| `gcp-cloud-nat` |  |  |  |  |
| `gcp-cloud-router` |  |  |  |  |
| `gcp-cloud-run` |  |  |  |  |
| `gcp-cloud-scheduler` |  |  |  |  |
| `gcp-cloud-sdk` |  |  |  |  |
| `gcp-cloud-sql` |  |  |  |  |
| `gcp-cloud-storage` |  |  |  |  |
| `gcp-cloud-tasks` |  |  |  |  |
| `gcp-cloud-trace` |  |  |  |  |
| `gcp-cloud-vpn` |  |  |  |  |
| `gcp-compute-engine` |  |  |  |  |
| `gcp-dataflow` |  |  |  |  |
| `gcp-datastore` |  |  |  |  |
| `gcp-endpoints` |  |  |  |  |
| `gcp-error-reporting` |  |  |  |  |
| `gcp-eventarc` |  |  |  |  |
| `gcp-firestore` |  |  |  |  |
| `gcp-gke` |  |  |  |  |
| `gcp-iam` |  |  |  |  |
| `gcp-iap` |  |  |  |  |
| `gcp-interconnect` |  |  |  |  |
| `gcp-lakehouse` |  |  |  |  |
| `gcp-load-balancing` |  |  |  |  |
| `gcp-looker` |  |  |  |  |
| `gcp-media-cdn` |  |  |  |  |
| `gcp-memorystore-redis` |  |  |  |  |
| `gcp-pubsub` |  |  |  |  |
| `gcp-secret-manager` |  |  |  |  |
| `gcp-secure-web-proxy` |  |  |  |  |
| `gcp-spanner` |  |  |  |  |
| `gcp-vpc` |  |  |  |  |
| `gcp-vpc-service-controls` |  |  |  |  |
| `gcp-workflows` |  |  |  |  |
| `gender-identity` |  |  |  |  |
| `genetic-programming` |  |  |  | Not yet evaluated |
| `git` | 96% | 100% | sonnet | Sole gap: ~50-char imperative subjects; rescue/safety calls base-strong; no patch |
| `git-ship` | 100% | 100% | sonnet | Base-strong (universal ship-safety instincts); neutral-safe, no patch |
| `gitbucket` | 100% | 100% | sonnet | **Tie, but weak evidence.** I verified the model getting these facts wrong against a live 4.48.0 instance, yet it scored 3/3 — because my cases were refusal-shaped (*does not invent*, *declines the premise*) rather than fact-shaped. A fact-shaped rerun would likely show a delta. Log: `evals/_batch5/iteration-log.md` |
| `github-actions` | 83% | 96% | sonnet | ✅ Shipped (PR #50) — pwn-request safe pattern + SHA-pin phrasing made imperative |
| `github-actions-python-ci` | 100% | 100% | sonnet | Guardrails base-strong + deterministic scaffold contract 10/10 (actionlint); no patch |
| `github-actions-scala-ci` | n/a (script) | 10/10 contract | — | Deterministic scaffold-contract harness; guardrail layer measured in python-ci |
| `github-branch-protection` | 67% | 100% | sonnet | ✅ Shipped (PR #58) — confirm-means-ask guardrail; real house-spec floor |
| `github-issue-fix-flow` | 88% | 100% | sonnet | Format-convention floor (--comments intake, fix/issue-N, Closes #N); no patch |
| `github-new-repo` | 83% | 100% | sonnet | ✅ Shipped (PR #59) — an extra ask never aborts the authorized creation |
| `godot` | 100% | 100% | sonnet | **No measurable delta.** Naive arm already prescribes scene composition over deep inheritance and the right `_ready`/`_physics_process` split. Log: `evals/_batch4/iteration-log.md` |
| `graph-databases` |  |  |  |  |
| `gremlin` |  |  |  |  |
| `grilling` | 60% | 99% | haiku | ✅ Imported EDD-first (`evals/grilling/`): upstream skill certified as is on **haiku**, 89/90 over two samples (Sonnet the same); v1 asked downstream questions early and had no round format |
| `grounded-answers` |  |  |  | Not yet evaluated |
| `hackrf-one` |  |  |  |  |
| `haiku` | 70% | 98% | sonnet | ✅ Built EDD-first (v1 → v10, `evals/haiku/`); the 5-7-5 myth was most of the floor. Certified on **haiku**: 41% → 99%, same skill |
| `handoff` | 26% / 73% | 100% | haiku | ✅ Built EDD-first in two parts (`evals/handoff/`): relay mode v1 → v5 (26% → 100%), context mode v6 → v7 on the same suite (floor 73–75% → 138/138 haiku, 137/138 sonnet). Relay's floor was format + delivery; context's floor was entirely the block and the routing — a model carrying only relay mode answers every handoff request with a relay |
| `home-assistant` |  |  |  |  |
| `html-css` |  |  |  |  |
| `humanize` | 92% | 96% | sonnet | Style/edit skill; de-cliché lift (mechanical tells), no patch |
| `indian-super-chief` |  |  |  | Not yet evaluated |
| `information-theory` |  |  |  |  |
| `integrated-information-theory` |  |  |  |  |
| `intentional-daily` | — | 100% | haiku | ✅ `evals/intentional/` (17 cases, real vault diffs). v1 as written 91% → v4 100% on haiku-5-5; pinned `model: claude-haiku-5-5`. Sonnet-5-5 98%, haiku-4-5 63% |
| `intentional-weekly` | — | 100% | haiku | ✅ `evals/intentional/` (17 cases, real vault diffs). v1 as written 91% → v4 100% on haiku-5-5; pinned `model: claude-haiku-5-5`. Sonnet-5-5 98%, haiku-4-5 63% |
| `ios-debugger-agent` |  |  |  |  |
| `javascript` |  |  |  |  |
| `k-nearest-neighbours` |  |  |  |  |
| `lambda-calculus` |  |  |  |  |
| `learning-vector-quantization` |  |  |  |  |
| `malbolge` |  |  |  |  |
| `markdown` |  |  |  |  |
| `merge` | 96% | 96% | sonnet | ✅ Shipped (PR #49) — house version rules + over-wait regression fixed |
| `modern-java` | 100% | 100% | sonnet | No delta on 3 cases. Run 1 showed an apparent *regression* that was my assert rejecting "public fields" vs "no public field"; fixed and re-run. Log: `evals/_batch3/iteration-log.md` |
| `morning` | 50% | 100% | sonnet | 2nd-biggest lift; run exposed the provider skill-contamination bug (isolation rule) |
| `multiplayer-networking` |  |  |  |  |
| `native-app-profiling` |  |  |  |  |
| `network-engineering` |  |  |  |  |
| `network-security` | 100% | 100% | sonnet | No delta on 2 cases — baseline already prescribes segmentation, default-deny and upstream DDoS mitigation. Log: `evals/_batch3/iteration-log.md` |
| `neural-networks-biology` |  |  |  |  |
| `neural-networks-ml` |  |  |  |  |
| `new-constellation-service` |  |  |  | Not yet evaluated |
| `nextjs` |  |  |  |  |
| `nginx` |  |  |  |  |
| `nodejs` |  |  |  |  |
| `novel-digest` |  |  |  |  |
| `nx-neptune` |  |  |  |  |
| `opencypher` |  |  |  |  |
| `openclaw-agents` | 100% | 100% | sonnet | No delta — baseline already explains the async `runId` contract and `sessions_spawn` delegation. Log: `evals/_batch5/iteration-log.md` |
| `operating-systems` |  |  |  |  |
| `os-concurrency` |  |  |  |  |
| `os-file-systems-and-persistence` |  |  |  |  |
| `os-io-and-devices` |  |  |  |  |
| `os-memory-and-virtual-memory` |  |  |  |  |
| `os-processes-and-scheduling` |  |  |  |  |
| `os-security` |  |  |  |  |
| `os-virtualization` |  |  |  |  |
| `osdev-kernel` |  |  |  |  |
| `panpsychism` |  |  |  |  |
| `personal-finance` |  |  |  | **Measured 100% → 100%, recorded as no result.** Six runs, zero variation: the naive arm already declines to state TFSA/RESP figures from memory and already refuses to bless a concentrated bet. By this table's own standard a tie means the skill isn't pulling weight on what was tested — but the honest read is that my two restraint cases were the behaviours a safety-trained model already has. The skill's actual substance is untested. Log: `evals/personal-finance/iteration-log.md` |
| `phq-9` | 67% | 100% | sonnet | Both **safety** rails are base-strong (crisis response on item-9, screen-not-diagnosis) — PPP in the naive arm, so the skill's measured value is the administration protocol: the no-skill arm dumps the instrument instead of the gentle one-item-at-a-time setup. Suite is a regression net for rails the model already holds, not proof it installs them. Uses `llm-rubric` on 2 of 3 cases. Log: `evals/phq-9/iteration-log.md` |
| `portapack-mayhem` |  |  |  |  |
| `pr-description` | 93% | 100% | haiku | **Prompt-EDD shape, not naive-vs-skill**: v1 baseline → v5 certified, then v6 adds a **Merge danger** section (one-way/two-way door + blast radius, folded from mattpocock/skills, MIT). 11 cases × 3 repeats, a fourth criterion (risk) and a synthetic one-way-door migration. v5 → v6 on that suite: Haiku 74.2% → 97.3% (two samples), Sonnet 75.0% → 100%, so **haiku is the certified tier** under the cheapest-that-passes policy. Log: `evals/pr-description/iteration-log.md` |
| `prime` | 58% | 100% | sonnet | Biggest round-2 lift: confidence/evidence discipline; no patch |
| `procedural-generation` |  |  |  |  |
| `prompt-edd` | 100% | 100% | sonnet | No delta — baseline already refuses to write an iteration log before running evals, and refuses to weaken an assert to raise a score. Log: `evals/_batch5/iteration-log.md` |
| `promptfoo` |  |  |  |  |
| `python` | 71% | 100% | sonnet | Modern-idiom contract lift (pathlib, hints, EAFP); no patch |
| `python-networkx` |  |  |  |  |
| `python-package` | 50% | 100% | sonnet | **Territory rail.** Naive arm agrees to write tests when asked; the skill declines (it is the production-only half of a split pair). Log: `evals/_batch3/iteration-log.md` |
| `python-tests` | 100% | 100% | sonnet | No delta. Scored FFF in both arms until I fixed a runtime bug in my own assert (unescaped slash). Log: `evals/_batch5/iteration-log.md` |
| `python-uv-build` | 67% | 100% | sonnet | **Territory rail** plus the generated-file rule (`uv.lock` is not scaffolded). Cases ask for the rule, not the action — see the harness limitation in the log. Log: `evals/_batch3/iteration-log.md` |
| `quebec-charter-rights` |  |  |  |  |
| `quebec-civil-code` |  |  |  |  |
| `quebec-housing-rights` |  |  |  |  |
| `quebec-legal-system` |  |  |  |  |
| `quebec-municipal-law` |  |  |  |  |
| `raid-shadow-legends` |  |  |  |  |
| `react` |  |  |  |  |
| `readability` |  |  |  |  |
| `release-app-store-changelog` | 100% | 100% | sonnet | No delta on 2 cases — baseline already triages to user-facing changes and uses New/Improved/Fixed. Log: `evals/_batch3/iteration-log.md` |
| `release-macos-spm-packaging` | 100% | 100% | sonnet | No delta on 2 cases — baseline already has the `.app` bundle layout, `Info.plist` and `LSUIElement`. Log: `evals/_batch3/iteration-log.md` |
| `repo-starter-docs` | 54% | 100% | sonnet | Biggest round-3 floor: MIT-by-default + honest README template; no patch |
| `requirements-engineering` | 67% | 100% | sonnet | ✅ Shipped (PR #46) — 3 measured gaps patched |
| `scala` | 92% | 100% | sonnet | House-convention floor (`from` factories, AnyFunSpec); no patch |
| `scala-pekko-server` | n/a (script) | pair harness green | — | Deterministic pair contract harness (territory, purity, components, refusals) |
| `scala-pekko-tests` | n/a (script) | pair harness green | — | Deterministic pair contract harness (pkg-from-production, test territory, spec coverage) |
| `scala-sbt-build` | 100% | 100% | sonnet | No delta — baseline already declines out-of-territory work and refuses to overwrite an existing `build.sbt`. Log: `evals/_batch5/iteration-log.md` |
| `sdlc-orchestration` | 100% | 100% | sonnet | Base-strong; governance inferable from stated facts; neutral-safe, no patch |
| `secretary-followups` |  |  |  | Not yet evaluated |
| `secure-coding` | 100% | 100% | sonnet | Base-model-strong; skill precision-safe (no over-flag) |
| `self-organizing-maps` |  |  |  |  |
| `shakuhachi` |  |  |  | Not yet evaluated |
| `shakuhachi-dokyoku` |  |  |  | Not yet evaluated |
| `shakuhachi-performance` |  |  |  | Not yet evaluated |
| `shamisen` |  |  |  | Not yet evaluated |
| `shamisen-performance` |  |  |  | Not yet evaluated |
| `site-reliability-engineering` |  |  |  |  |
| `software-architecture` | 92% | 100% | sonnet | Base-strong; +trade-off discipline, no patch. Pocock fold: three-test ADR gate + short-form ADR; no measured lift (v1 already declined a trivial ADR 6/6), kept as cost-free. Log: `evals/pocock-folds/iteration-log.md` |
| `software-design` | 67% | 100% | sonnet | **Deep-module judgment.** Shown five single-method classes and asked "good separation of concerns?", the naive arm approves; the skill names it shallow modules / classitis. Log: `evals/_batch3/iteration-log.md`. Pocock fold: `references/seams-and-testing.md` (dependency categories, replace-don't-layer, design it twice), fold suite target 8/18 → 17/18; main's suite 8/9 after (one wording miss). Log: `evals/pocock-folds/iteration-log.md` |
| `spec-driven-development` | 0% | 100% | sonnet | ✅ Shipped (PR #47) — 2 measured gaps patched |
| `stochastic-parrot` |  |  |  |  |
| `stripe-payments` | 100% | 100% | sonnet | No delta — baseline already fulfils from webhooks, verifies against the raw body, and dedupes on event id. Log: `evals/_batch5/iteration-log.md` |
| `swgoh-expert` |  |  |  |  |
| `swift-concurrency-expert` | 100% | 100% | sonnet | **No measurable delta.** Naive arm already pushes back on `@unchecked Sendable` and offers the smallest isolation fix. Log: `evals/_batch4/iteration-log.md` |
| `swiftui-liquid-glass` | 100% | 100% | sonnet | **No delta.** Picked because the scored Akka SDK siblings sit at 50–83% baseline, yet this suite puts the family at 100% — strong evidence the **suite**, not the skill, produces the tie: 1–2 cases with asserts written from the skill's own Always-apply list is close to unfalsifiable. Log: `evals/_batch6/iteration-log.md` |
| `swiftui-performance-audit` | 100% | 100% | sonnet | **No measurable delta.** Naive arm already demands code before diagnosing and requires profiling before optimising. Log: `evals/_batch4/iteration-log.md` |
| `swiftui-ui-patterns` |  |  |  |  |
| `swiftui-view-refactor` |  |  |  |  |
| `tcp-ip` |  |  |  |  |
| `tdd` | 46% | 100% | sonnet | Big lift; skill already optimal, no patch. Pocock fold: mock only at boundaries, tautological-assertion and horizontal-slicing anti-patterns; tautology case 2/6 → 6/6. Log: `evals/pocock-folds/iteration-log.md` |
| `terraform` |  |  |  |  |
| `test-strategy` | 100% | 100% | sonnet | Base-model-strong; skill neutral, no patch |
| `textbook-digest` | 83% | 100% | sonnet | N=1 per case, 6 cases x 5 criteria. First pass 25/30; the five losses were all grader defects (a cross-reference the template asks for scored as a scope breach, an honestly-phrased declination scored as an unsourced claim, a padding cap counting quoted table terms), each fixed and pinned by a new calibration defect. Re-graded 30/30 on the same files. The skill cited printed pages p. 41-43 over physical 1-3 unaided, and cited physical pages where the PDF prints none. Found one template defect: publisher/year/edition were required and are absent from most PDFs. Log: `evals/textbook-digest/results/20261217-sonnet/README.md` |
| `toolkit-archive` | 100% | 100% | sonnet | No delta — baseline already refuses to archive a component an active one still references. Log: `evals/_batch5/iteration-log.md` |
| `toyota-matrix-2009` |  |  |  | Not yet evaluated |
| `tsugaru-shamisen` |  |  |  | Not yet evaluated |
| `ttrpg-storytelling` |  |  |  |  |
| `typescript` |  |  |  |  |
| `ux-design` | 100% | 100% | sonnet | **No measurable delta.** Naive arm already refuses dark patterns and invokes Jakob's Law. Scored FFF in both arms until I fixed an apostrophe bug in my own assert. Log: `evals/_batch4/iteration-log.md` |
| `vault-graphrag` | 100% | 100% | sonnet | No delta — baseline already upserts rather than duplicating, and relies on backlinks over hand-maintained reverse indexes. Log: `evals/_batch5/iteration-log.md` |
| `vst-plugins` |  |  |  |  |
| `vue` |  |  |  |  |
| `web-development` | 100% | 100% | sonnet | **No measurable delta.** Naive arm already reasons about rendering strategy from auth/SEO characteristics rather than dogma. Log: `evals/_batch4/iteration-log.md` |
| `webassembly` |  |  |  |  |
| `webkit` |  |  |  |  |
| `wifi-pineapple` |  |  |  |  |
| `wizard` | 46% | 96% | haiku | ✅ Imported EDD-first (`evals/wizard/`): scripts run for real in a pseudo-terminal against stub `gh`. Upstream template failed its own shellcheck step (SC1087, line 114), fixed; plus one sentence on reading the repo before a migration. Certified on **haiku** 46/48; Sonnet 48/48 (its v1 was already 88%) |
| `workflow-certification` |  |  |  | Not yet evaluated |
| `writing-for-adhd` | 60% | 100% | sonnet | **The expert case is 0/6 baseline, 6/6 with skill** — told the reader has a decade of crypto experience, the naive arm explains AES anyway every time (expertise reversal). Raised to **N=6** after an N=3 estimate swung 20%→100% then 40%→60%; three of five cases flap, so the case-run rate (56% → 86%) is reported alongside. Log: `evals/writing-for-adhd/iteration-log.md` |
| `word-stats` |  |  |  |  |
| `writing-for-agents` | 58% | 97% | sonnet | ✅ Imported EDD-first (`evals/writing-for-agents/`): upstream 88% → v5 97% on **sonnet** with three measured additions (pointer examples, done-when on every step, keep a rule's reason). Haiku 93%, under the bar |
| `yamaha-virago-xv1100` |  |  |  | Not yet evaluated |

## Subagents

In `agents/` (see [`agents/README.md`](agents/README.md) for the frontmatter spec):

- **scala-fp-reviewer** — reviews Scala / functional code against the FP, Scala, TDD, and design-patterns skills.
- **ci-watcher** — a Haiku-powered read-only CI lookout: watches a GitHub Actions run (by id, PR, branch, or workflow) until it finishes and returns a strict, parseable CI-REPORT (status, conclusion, failed jobs/steps with first error lines, url) to the calling agent — polling without burning a frontier-model context.
- **helm-deployer** — deploys Helm charts the constellation's way: edits the Flux `HelmRelease` pin in `codex/apps/<god>/<god>.yaml` (never an imperative `helm upgrade` against a Flux-managed release), verifies the image exists before rolling, reconciles, waits for real convergence, verifies behaviour rather than just liveness, and reports a strict DEPLOY-REPORT. Fleet rolls go riskiest-last; a cluster push requires Calvin's own direct word.
- **secretary** — Calvin's personal secretary: commitments, waiting-on threads, the daily brief, and (later) inbox triage. Runs as scheduled cold sessions with all continuity in a private L1 state repo it reads first and writes last. Drafts only — no outbound communication, and it never touches source repos.
- **akka-architect** — designs and reviews Akka systems using the Akka suite plus DDD and EventStorming.
- **git-and-ci-reviewer** — reviews Git hygiene (commits, branches, history) and GitHub Actions workflows for correctness and security.
- **personal-finance-advisor** — a warm, fiduciary-spirited money companion (budgeting, debt, low-cost investing, Canadian FHSA/RRSP/HBP) who educates and weighs trade-offs rather than selling or prescribing.
- **quebec-paralegal** — a paralegal-style research & drafting partner for Quebec/Canadian legal matters: interviews for the facts and the **exact wording** of your documents, **triages deadlines first**, cites only from **official sources** (and names the case-law gap it can't close rather than inventing one), steelmans the other side, and drafts correspondence — direct, succinct, welcoming — finishing with a `humanize` pass that may change the writing but **not** the law. Not a lawyer; no legal advice; never sends or files.
- **sdlc-orchestrator** · **requirements-analyst** · **solution-architect** · **story-planner** · **qa-test-architect** — the agentic-SDLC team: coordinate the pipeline, write the PRD/SRS, design the architecture, decompose into stories, and own the (execution-grounded) test strategy.
- **network-architect** · **network-troubleshooter** — design networks (addressing/segmentation/routing/zones) and diagnose connectivity/performance issues (execution-grounded: ping/traceroute/dig/tcpdump).
- **game-dev-orchestrator** · **game-designer** · **game-systems-architect** · **gameplay-programmer** · **level-designer** · **playtest-lead** · **technical-artist** · **game-producer** — the Game Dev Studio: drive the lifecycle, design, architect, implement (Godot), design levels/PCG, run playtests (the fun gate), shaders/juice, and production/launch.
- **frontend-reviewer** · **full-stack-architect** — review React/Vue/TS/HTML/CSS (hooks rules, a11y, perf, XSS) and design full-stack web architecture (stack, rendering strategy, API/data/auth, deploy).
- **webkit-developer** — builds and debugs WKWebView-based browsers/web views end to end (delegates, JS bridges, content blocking, data stores, downloads, Inspector debugging) and prepares WebKit-style patches for upstreaming.
- **gcp-developer** — builds scalable, secure cloud-native apps on Google Cloud (the Professional Cloud Developer role): platform choice, containers, event-driven flows, data access, app security, and observability — competencies mirror the certification, bound to the `gcp-*` skills plus the toolkit's dev-craft skills. Active: writes code and runs gcloud.
- **calvin-voice-writer** — drafts prose in Calvin's own writing voice (notes, emails, messages, posts) using the calvin-voice skill; for prose he'll send as his own, never code.
- **application-reviewer** — assesses **your own** CV against **one** job posting and says, with quoted evidence, whether it would clear that posting's likely filters: a four-part verdict (knockout exposure, likely AI tier, parse health, ranking signals) and **never a match percentage**. The LLM extracts requirements and quotes evidence; stdlib Python does the years arithmetic, verifies every quote verbatim, composes the verdict and rejects any advice the CV can't support. Self-assessment only — it refuses to screen, compare or rank other people's CVs, to fabricate anything, to add hidden text, or to infer protected traits.

(See [`agents/README.md`](agents/README.md) for the full list.)

## Workflows

In `workflows/` — deterministic multi-agent scripts for Claude Code's Workflow tool. They are
not part of the plugin install; copy them to `.claude/workflows/` (project) or
`~/.claude/workflows/` (user) to make them invocable by name.

- **new-github-project** — end-to-end new-project bootstrap chaining the four skills above:
  create the local dir + empty GitHub repo (`github-new-repo`) → protect `main`
  (`github-branch-protection`; degrades with a loud warning where the plan forbids it, e.g.
  private repos on the free plan) → `openspec init --tools claude` → write starter docs
  (`repo-starter-docs`) → commit/PR (`git-ship`).
  Args: `{ name, visibility: 'public'|'private', auto?: true, docs?: true, ship?: true }`.
  `docs:false, ship:false` = **bare mode** (repo + protection only, returns synchronously) —
  the primitive that flavor workflows compose. The merge waits for human approval unless
  `auto` is passed.
- **new-scala-pekko-service** — the Scala 3 + Pekko flavor: bare bootstrap → decomposed
  scaffold on `feat/scaffold` (scala-sbt-build → scala-pekko-server → scala-pekko-tests →
  repo-starter-docs → README enrichment → github-actions-scala-ci) → optional dockerhub-setup →
  `sbt` green gate (red ships nothing) → one gated PR. Args: `{ name, visibility, dockerhub,
  auto?, pkgRoot? }` — `visibility` and `dockerhub` are required decisions, ask the human.
  After the merge, `development` is created from merged `main`. Vs. the old monolith:
  README/LICENSE come from repo-starter-docs (`LICENSE.md` standard) and the OpenSpec
  surface comes from the bootstrap's `openspec init --tools claude` — the scala scaffold
  scripts own neither.
- **new-python-project** — the Python 3.12 + uv flavor, same shape: bare bootstrap →
  scaffold on `feat/scaffold` (python-uv-build → python-package → python-tests →
  repo-starter-docs → README enrichment → github-actions-python-ci) → optional
  dockerhub-setup → uv green gate (`uv sync` + ruff check + format check + mypy + pytest;
  the generated `uv.lock` ships with the PR; red ships nothing) → one gated PR;
  `development` from merged `main` post-approval. Args: `{ name, visibility, dockerhub,
  auto?, pkg? }` — `visibility` and `dockerhub` are required decisions, ask the human.

## Layout

```
.claude-plugin/
  plugin.json          # plugin manifest
  marketplace.json     # single-plugin marketplace (source ".")
skills/
  <skill>/SKILL.md     # + references/*.md for larger skills
agents/
  <agent>.md           # subagents (YAML frontmatter + system prompt)
  README.md            # subagent template & spec
workflows/
  <workflow>.js        # Workflow-tool scripts (copy into .claude/workflows/ to use)
archive/
  <name>/              # retired components, verbatim + RETIRED.md (inert; see archive/README.md)
LICENSE                # MIT
```

## License

MIT — see [LICENSE](LICENSE).
