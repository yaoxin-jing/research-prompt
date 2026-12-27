# Distilled Winning Fellowship & Research Statement Exemplars

Concrete structural teardowns distilled from real, publicly shared successful fellowship
applications and top CS systems/security statements. Use these for **architecture, pacing,
and rhetorical moves**—never copy phrasing.

---

## 1. Shan Chen — 2024 Google PhD Fellowship Submission (3 pp. body + 2 pp. refs)
**Source:** `https://shanchen.dev/img/google_fellowship.pdf`

### Exact Page Budget & Blueprint
- **Page 1 top (`1 Introduction`, ~0.25 p.):** One crisp paragraph: capability → unexpected failure mode ("reversal curse") → high-stakes domain consequence → overarching proposal objective. Zero throat-clearing.
- **Page 1 middle (`2 Previous Works`, ~0.55 p.):** Two tightly linked paragraphs. Does *not* write a neutral textbook survey—critiques prior benchmarks/RLHF **while weaving in the applicant's own published and ongoing work** to establish domain authority and expose the exact missing mechanistic link.
- **Page 1 bottom – Page 3 middle (`3 Aims`, ~1.85 pp.):**
  - `3.1 AIM 1` (Benchmark/Foundation) split into 3 numbered sub-aims (`3.1.1`, `3.1.2`, `3.1.3`), each opening with a crisp *"The objective is to..."* sentence followed by concrete datasets, perturbations, and multi-level metrics (embeddings, logits, generated text).
  - `3.2 AIM 2` (Mechanistic Mitigation & Analysis) split into 2 numbered sub-aims (`3.2.1`, `3.2.2`), connecting directly to Aim 1's benchmark. Uses a **concise footnote for preliminary experimental numbers** (*"Preliminary results show that GPT-4 success rate drops as entities are newer and rarer"*) to prove feasibility without bloating body prose.
- **Page 3 bottom (`4 Timeline and Deliverables`, ~0.35 p.):** Overlapping month-range milestones (`Month 1–9`, `Month 6–12`, `Month 9–24`, `Month 12–24`, `Month 21–24`) explicitly paired with concrete **Deliverable:** lines (open benchmark on GitHub/HuggingFace, code, human studies plan, papers).
- **Pages 4–5 (`References`):** Clean, full bibliography outside the 3-page body limit.

### Key Takeaway to Reuse
For **Google PhD Fellowship (3p)** and **NVIDIA (2p)**, numbered sub-aims (`Aim 1.1`, `Aim 1.2`) plus an explicit **Timeline & Deliverables** block with open-source artifacts makes execution feasibility unmistakable.

---

## 2. Morgan Klaus Scheuerman — Google '21 Proposal, Companion Packet & Applying/Interviewing Guide
**Sources:**
- Proposal: `https://www.morgan-klaus.com/pdfs/misc/Fellowship_Materials/Google2021_Proposal.pdf`
- Companion Packet (Impact, Leadership, Facebook Summary, MSR Thesis): `https://www.morgan-klaus.com/fellowships.html`
- Guide: `https://medium.com/@morganklausscheuerman/tips-for-applying-to-phd-fellowships-in-hci-social-computing-5abf5052987d`

### The 5-Step Proposal Formula (Zero-Filler Narrative)
1. **Broad, urgent real-world stakes** (concrete real-world incidents & industry/ACM responses).
2. **What prior work tried** (specific prior technical & analytical interventions).
3. **Exact gap + your holistic agenda** (critiques prior work as *"piecemeal, looking at only a singular layer"*; introduces applicant's prior papers as stepping stones to a multi-layer study).
4. **Explicit Research Questions + 3-Layer Plan** (opens `PLAN` with 2 crisp numbered research questions, then breaks execution into 3 clear layers: `1. Model`, `2. Annotation`, `3. Development`, explaining exact methods and how findings across layers compare/compose).
5. **Bookend Conclusion** (contrasts piecemeal status quo against your layered framework and reconnects to real-world intervention points).

### Companion Essay Moves (Distilled from His Full Packet)
- **Definitive Voice Rule:** Eliminate hesitant verbs (*might, could*) in your plan—use confident future tense (*"I will analyze..."*, *"Findings will illuminate..."*).
- **Google Impact Statement (~350 words):** Universal stakes → why a multi-layer technical+human view prevents harm → concrete transferable framework beyond the single application domain.
- **Google Leadership Statement (~350 words):** Focus on **one completed leadership story** (`Noticed gap → Organized conference workshop → Led 4 co-authors managing deadlines/editing → Shipped guidelines adopted by academia, law, education, and invited talk at Facebook`).
- **Meta/Facebook 1-Page Research Summary:** Opens directly with the sponsor's real-world scale/stewardship, condenses the 3-layer plan into one numbered paragraph, and closes on concrete applicability to industry products and the broader community.
- **Process & Interview Lessons:** Coordinate complementary recommenders with your advisor; treat rejections as normal multi-cycle iteration; prepare for MSR-style interviews like **unstructured 1-on-1 faculty chats** by knowing your proposal cold and reading each interviewer's recent work.

---

## 3. Domain-Specific Technical Exemplars (Your 3 Target Tracks)

### A. AI Systems — Saurabh Agarwal (*Rethinking the Machine Learning Systems Stack*, 4 pp.)
**Source:** `https://saurabh.dev/files/SA_ResearchStatement.pdf`
- **Opening Hook:** Real production telemetry (*5% average GPU utilization across tens of thousands of clusters* vs. *>\$500B 2026 ML infra spend*) → ONE unifying first-principles law (*dominant cost is data movement, and the information to eliminate it lives at a different stack layer*).
- **Credibility Block Early:** 6-line **Awards and Impact** block on Page 1 citing venues, Best Paper awards, PyTorch/Microsoft adoption, and commercialization.
- **3-Layer Technical Decomposition:** `Systems-Aware Algorithms` → `Training & Serving Systems` → `Kernels & Hardware`, showing twice how the field optimized the **wrong metric** (compression ratio vs. collective compatibility; draft perplexity vs. latency).
- **Forward-Looking Framing:** Names the exact **broken assumption** of today's stack (*unit of work = single request* → breaks for stateful agents & real-time physical AI; *static single deployment* → breaks for self-evolving stacks).

### B. Secure Inference Systems — Jonathan Gregory (*NSF GRFP Research Plan*, 2 pp.) & MIT EECS GRFP (2 pp.)
**Sources:**
- `https://www.jonathan-d-gregory.com/GRFP_ResearchProposal_Final.pdf`
- `https://mitcommlab.mit.edu/eecs/wp-content/uploads/sites/6/2016/09/GRFP-research-statement-example-2-hardware.pdf`
- **4-Beat Opening Funnel (Gregory):** Threat (*unencrypted residuals even on trusted services*) → Ideal primitive (*FHE homomorphism*) → Core systems bottleneck (*non-linear activations break FHE arithmetic*) → Clean architectural bet (*FHE-native Polynomial Networks like `MONet`*).
- **Summary Paragraph + 3 Escalating Objectives:** *Obj 1 Benchmark* (exact crypto+systems metrics: `ciphertext size`, `bootstrapping cost`, `latency/inference`, `CKKS`, `CryptoNets` & `ViT` on `RadImageNet`) → *Obj 2 Scale* (explicit overfitting hypothesis + FHE-native regularizer + decision framework) → *Obj 3 Compose* (**threat-model honesty**: FHE doesn't stop training-data inference attacks → compose with `DP-SGD`, hypothesizing smooth polynomial loss doubles as regularization).
- **MIT EECS Systems Moves:** Compact **Figure 1 system architecture** on Page 1, explicit **Scope Constraint** sentence, staged engineering validation (`CAD → FPGA upper bound → Silicon`), and a dedicated **Pitfalls and Alternatives** paragraph.

### C. Secure Agent Systems — Sahar Abdelnabi (*Research Statement*, 7 pp.)
**Source:** `https://s-abdelnabi.github.io/files/RS_SaharAbdelnabi.pdf`
- **Single Organizing Lens ("Context"):** Threads watermarking, RAG poisoning, indirect prompt injection, activation-delta probing, and multi-agent games under one clear concept (*"'Who is the user' is a context problem"*).
- **2-Sentence Concrete Exploit:** Email summarization client tricked by embedded text into calling a send-email API—instantly legible to any CS panelist.
- **Security Maturity (Self-Critique + Adaptive Red-Teaming):** Explicitly explains why RAG-era prompt injection defenses are too rigid for autonomous multi-turn agents, pivoting to **Contextual Integrity**, **information-flow trust labeling** (`private` → `public` non-interference), and **adaptive red-teaming** (*mechanistically stealthy attacks* via IEEE SaTML `LLMail-Inject`).
