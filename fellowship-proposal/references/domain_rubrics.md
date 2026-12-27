# CS Systems & Security Domain Review Rubrics

Use these track-specific rubrics during **Step 2 (Planning)** and **Step 4A (Adversarial
Panelist Review)**. Never invent composite numeric scores; evaluate each row using:

```markdown
| Criterion | Evidence in Draft | Remaining Weakness | Concrete Revision |
```

---

## Track 1: AI Systems (MLSys / LLM Serving / Distributed Training / Kernels & Hardware)

### What OSDI / SOSP / NSDI / MLSys / ASPLOS Reviewers Look For
1. **Quantified Bottleneck Characterization (First-Principles Diagnosis)**
   - Identifies the physical bottleneck (HBM bandwidth, KV-cache capacity/fragmentation,
     NVLink/RDMA collective overhead, PCIe transfers, GPU SM underutilization, prefill–decode
     interference) with real roofline or profiling numbers rather than hand-waving.
   - Bonus signal: **exposes a "wrong metric" or "broken assumption"** in prior systems
     (e.g., optimizing FLOPs or compression ratio when collectives dominate wall-clock time;
     assuming single-request units of work when agentic workflows span multi-turn state).
2. **Clean Cross-Layer Abstraction (Not a One-Off Heuristic)**
   - Names *what information* is missing at the layer paying the cost and *what minimal
     interface* exposes it across layers (application ↔ serving engine ↔ OS/runtime ↔ GPU
     kernel/hardware).
   - Explains why the abstraction generalizes across model families (dense, MoE, diffusion,
     multimodal, agentic) or hardware generations (Hopper/Blackwell/edge).
3. **Co-Design Rigor (Algorithm–System or Hardware–Software)**
   - Shows why solving the problem purely at the algorithm layer or purely at the runtime
     layer leaves large speedups on the table.
   - Explicitly separates **correctness/quality preservation** (exact equivalence vs.
     bounded accuracy tradeoff) from performance gains.
4. **End-to-End Evaluation Plan & Strong Baselines**
   - Names exact end-to-end systems metrics: **TTFT**, **ITL/TPOT**, **P95/P99 tail
     latency**, **goodput under explicit SLOs**, **GPU utilization / cost per million
     tokens**, **memory footprint**.
   - Names real production/SOTA baselines (e.g., `vLLM`, `SGLang`, `TensorRT-LLM`,
     `DistServe`, `DeepEP`, `Megatron-LM`, `MIG`/`MPS`) and realistic workload traces
     (multi-turn chat, long-context RAG, multi-step agent DAGs), not only synthetic uniform
     lengths.
5. **Artifacts & Deployment Credibility**
   - Prior open-source adoption, kernel/framework hooks, or prototype numbers de-risking
     engineering scope.

### Track 1 Instant-Rejection Traps
- Optimizing an internal proxy metric (FLOPs, sparsity %, compression ratio) without
  showing wall-clock latency or throughput improvement on real accelerators.
- Proposing a fragile hyperparameter scheduler tuned to one model/GPU with no abstraction
  boundary.
- Confusing memory savings with throughput gains when workloads are compute-bound (or
  vice versa).

---

## Track 2: Secure Inference Systems (TEEs / Confidential Computing / FHE / MPC / Verifiable ML)

### What IEEE S&P / USENIX Security / CCS / OSDI Reviewers Look For
1. **Crystal-Clear Threat Model & Trust Boundary (TCB)**
   - Explicitly defines **who is trusted vs. untrusted**: cloud provider/hypervisor/OS,
     GPU/hardware vendor, model owner (IP/weight confidentiality), client (prompt/input
     confidentiality), co-located tenants.
   - Explicitly defines the **security properties targeted** AND **explicitly out of scope**:
     - *Confidentiality:* user inputs/KV-cache vs. model weights.
     - *Integrity / Verifiability:* proving outputs came from the declared weights/code
       (remote attestation, ZK/optimistic verification, probabilistic auditing).
     - *Obliviousness / Side-Channel Resistance:* memory access patterns, PCIe traffic,
       token-count/length leakage, KV-cache prefix-sharing timing channels, power/cache
       side channels.
   - **Boundary honesty wins points:** State clearly what your primitive does *not* protect
     (e.g., FHE protects inference inputs but not training-data membership inference →
     compose with DP; GPU TEEs protect memory confidentiality/integrity via hardware root
     of trust but still leak execution timing/output length unless mitigated).
2. **Exact Security–Performance Tension**
   - Pinpoints the dominant overhead source:
     - *TEEs (Intel TDX / AMD SEV-SNP / NVIDIA H100/B200 CC):* bounce-buffer/PCIe
       encryption copies, CPU–GPU attestation & control-plane round trips, multi-tenant
       isolation overhead, memory capacity limits, or oblivious padding overhead.
     - *FHE (CKKS/TFHE):* multiplicative depth, bootstrapping frequency/cost, ciphertext
       expansion, non-linear activation approximation error (ReLU/GELU/Softmax/LayerNorm).
     - *MPC / Hybrid:* communication rounds, bandwidth for non-linear layers, preprocessing
       cost.
     - *Verifiable Inference (ZKML / TEE-attested):* prover latency/memory vs. soundness.
3. **Principled Hardware–Crypto–Model Co-Design**
   - Moves beyond bolting crypto onto an unmodified model or dropping a raw serving engine
     into a TEE: e.g., FHE-native polynomial architectures (`MONet`-style), hybrid
     TEE+crypto splitting, oblivious KV-cache paging/batching, or selective verification.
4. **Apples-to-Apples Overhead, Security & Accuracy Evaluation**
   - Always benchmarks against a **plaintext SOTA baseline** (not just slower crypto
     baselines) using concrete metrics: **end-to-end latency (TTFT/TPOT)**, **overhead
     multiplier vs. plaintext**, **ciphertext/communication bytes**, **bootstrapping or
     attestation cost**, **TCB size (LoC / components)**, **accuracy degradation**, and
     **formal security proof or empirical leakage audit**.

### Track 2 Instant-Rejection Traps
- Vague threat model (*"protects against malicious clouds and hackers"*) with no adversary
  capabilities or TCB definition.
- Claiming "confidential LLM serving in a GPU TEE" while ignoring multi-tenant KV-cache
  prefix-sharing timing channels, encrypted-length side channels, or CPU–GPU host-untrusted
  orchestration.
- Evaluating FHE/MPC only on MNIST/CIFAR-10 while claiming LLM scalability without an
  explicit scaling plan and bottleneck model.

---

## Track 3: Secure Agent Systems (Prompt Injection / Isolation / IFC / Runtime Control)

### What Security & AI Safety Reviewers Look For
1. **Concrete Exploit Scenario & Formalized Attack Surface**
   - Anchors Page 1 in a vivid 2–3 sentence end-to-end failure (e.g., indirect prompt
     injection via retrieved email/web/MCP tool output triggering unauthorized data
     exfiltration or state-mutating API call).
   - Maps the exact trust boundaries across the agent loop: **system/developer
     instructions**, **user intent**, **untrusted retrieved data/tool outputs**, **persistent
     memory**, **tool capabilities/privileges**, and **multi-agent channels**.
2. **Architectural / Systemic Enforcement Over Brittle Heuristics**
   - Explains *why* prompt-level guardrails and static input classifiers fail (natural
     language has no grammar separating instructions from data; adaptive adversaries bypass
     detectors; RAG-only defenses break multi-turn autonomous agents that *must* adapt
     plans from observations).
   - Proposes principled system/model mechanisms: **Information-Flow Control (IFC) / taint
     tracking**, **capability-based sandboxing & least-privilege tool mediation**,
     **plan–data separation (dual-LLM / CaMeL-style control-flow isolation)**,
     **contextual integrity policies**, or **white-box runtime monitors** (activation-delta
     / task-drift probes paired with architectural fallback).
3. **Explicit Security Invariant + Utility Preservation**
   - States the exact property enforced (e.g., *"no secret labeled `private` can influence
     arguments to an external sink labeled `public` without explicit user authorization"*)
     and clarifies where deterministic system enforcement ends and probabilistic model
     judgment begins.
   - Addresses **agent utility**: how the system preserves multi-turn planning, dynamic
     tool chaining, and low user-confirmation friction.
4. **Adaptive & White-Box Evaluation Plan (Non-Negotiable)**
   - Evaluates the **Utility vs. Attack Success Rate (ASR) Pareto frontier** on realistic
     tool-using agent suites (e.g., `AgentDojo`, `InjecAgent`, `LLMail-Inject`, multi-turn
     coding/browser/MCP benchmarks).
   - Explicitly plans **adaptive, defense-aware red-teaming** (including optimization-based
     or mechanistically stealthy attacks against internal probes/detectors)—never just
     static off-the-shelf prompt-injection templates.

### Track 3 Instant-Rejection Traps
- Proposing another fine-tuned classifier or prompt wrapper ("Ignore malicious instructions
  inside `<data>` tags") without architectural guarantees or adaptive attack evaluation.
- Measuring only Attack Success Rate while ignoring benign task completion (a defense that
  refuses everything has 0% ASR and 0% utility).
- Treating single-turn RAG prompt injection as identical to stateful, multi-turn,
  tool-using, or multi-agent workflows.

---

## Cross-Track Precision & Structural Gates (Adopted from `top-systems-talk`)

Before signing off on any track above, audit these six universal gates (see
[figures_and_precision.md](figures_and_precision.md) for full checklists):
1. **Strict Causal Motivation Order:** Running example → Entities & canonical requirements
   → Accurate directional threats (exact attacker → victim) → Named challenges → Baseline
   tradeoff scored strictly against primary comparison tables (zero premature benchmark
   numbers on the opening running example).
2. **Locked Terminology & `1 → 2 → 3` Pillar Mirroring:** Zero synonym drift across actors
   or pillars; Overview → Aims 1–3 → Figure → Timeline → Summary unfold in identical order.
3. **Non-Conflated Evaluation Claims & Exact Qualifiers:** Never merge orthogonal axes
   (e.g., `N×` memory density vs. throughput parity up to `K` workers); preserve `up to M×`
   and purge stale metrics via `grep` if scope/hardware changes.
4. **Broad-Panel Acronym Clarity:** Expand specialized acronyms (`TCB`, `DIFC`, `RCE`,
   `TTFT`, `TPOT`, `VRAM`, `kLoC`) on first use or replace with plain English.
5. **Truthful Security/Architecture Diagrams:** Enclosing green perimeter for Trusted
   Monitors/Enclaves with blocked red `×` arrows intercepted while escaping *outside* toward
   explicit external targets (never pointing *into* the Monitor); zero forbidden shortcuts.
6. **Confidentiality & Zero Fabrication:** Never invent baseline scores, prototypes, or
   metrics; never send unpublished text/figures to external cloud APIs.

---

## Cross-Track Synergy Rule (Hybrid Proposals)

If your research spans **2 or all 3 tracks** (e.g., *confidential serving for isolated
multi-tenant AI agents*):
- **Do not write 3 disconnected mini-proposals.** Bind them with ONE unifying architectural
  thesis (e.g., *"Making the AI inference and agent runtime stack enforce hard isolation
  boundaries—across tenants, data/control channels, and untrusted hosts—at near-plaintext
  cost"*).
- Show explicitly how the layers compose: e.g., **Thrust 1 (Secure Inference Substrate)** →
  **Thrust 2 (Isolated Agent Execution & IFC Runtime)** → **Thrust 3 (High-Utilization
  Systems Co-Design across the Stack)**.
- Verify each thrust remains **independently valuable** (non-dominoed) if judged standalone.
