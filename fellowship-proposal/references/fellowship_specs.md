# Fellowship Specifications, Packaging & Interview Playbook

> Always verify current-cycle limits, nomination rules, and AI-use policies against the
> official call URL before final submission. Requirements below summarize typical norms for
> CS Systems, AI, and Security PhD fellowships.

---

## 1. Program-by-Program Format Matrix

| Fellowship | Proposal Limit | References Counted? | Companion Essays | Nomination Route | Typical Interview? | Core Reviewer Lens |
|---|---|---|---|---|---|---|
| **Google PhD Fellowship** | **3 pages** (typical) | Usually **excluded** (verify live call) | Research Impact (~350 words), Leadership (~350 words), Student CV, 1p Advisor CV, 2–3 Recs | University-nominated (NA/Europe/East Asia) or direct (select regions) | Usually **No** | Track fit (*Systems/Networking*, *ML*, *Privacy/Safety/Security*), 2–3 yr clarity, industry/societal scale |
| **NSF GRFP** | **2 pages** Research Plan | **Included** in 2 pages (11pt Times/CM/Helvetica, 1" margins, ≥10pt refs) | **3-page** Personal, Relevant Background & Future Goals Statement, 3 Recs | Direct (US citizens / nationals / permanent residents; early PhD) | **No** | **Intellectual Merit** + **Broader Impacts** equally evaluated by broad CISE panel |
| **NVIDIA Graduate Fellowship** | **2 pages** Research Summary | Usually **excluded** (+ bibliography) | CV, 2–3 Recs (incl. advisor), summer internship commitment | Direct (PhD candidates with ≥1 yr left) | Rare / team-specific | Accelerated computing / GPU systems relevance, concrete 1-year deliverables, hardware impact |
| **Apple Scholars in AI/ML** | **2–4 pages** Research Statement | Usually **included** (verify live nomination packet) | CV, Recs (advisor + others) | University-nominated | Varies | Deep niche mastery, on-device efficiency, privacy-preserving ML, systems–ML co-design |
| **Meta PhD Fellowship** | **1–2 pages** Research Summary | Often **included** or short ref list | CV, 2 Recs (advisor + 1) | Direct | Rare | Crisp high-impact vision tied to Meta tracks (*AI Systems*, *Distributed Systems*, *Security & Privacy*) |
| **Microsoft Research PhD Fellowship** | **2–4 pages** Thesis Proposal + short Summary | Verify live call | CV, Advisor nomination, Recs | University-nominated (NA/EMEA/etc.) | **Yes** (for finalists) | Bold thesis vision, practical real-world systems/security impact, researcher fit |
| **Jane Street GRF** | **2–3 pages** Research Statement | Typically **excluded** | CV, Recs | Direct | Varies | Technical depth, mathematical/systems rigor, open-ended research excellence (no finance tie needed) |

---

## 2. Opportunity Compliance Matrix (Build in Step 0)

Before writing or critiquing, fill this table from the live solicitation:

| Requirement | Official Rule / Limit | Source URL & Checked Date | Target File | Status / Gap |
|---|---|---|---|---|
| Main research proposal | e.g., 3 pages excl. refs, 11pt, 1" margins | | `proposal.tex` | |
| Companion statement 1 | e.g., Impact Statement ≤ 350 words | | `impact.tex` | |
| Companion statement 2 | e.g., Leadership Statement ≤ 350 words | | `leadership.tex` | |
| Required headings | e.g., NSF Intellectual Merit & Broader Impacts | | | |
| Track / Research Area | e.g., Privacy, Safety, and Security | | | |
| AI-use disclosure/policy | Check live sponsor guidance | | | |
| Letters of recommendation | Count, who must write (advisor + complementary writers) | | | |
| Deadline & time zone | Internal uni deadline vs. sponsor portal deadline | | | |

---

## 3. Repackaging One Agenda Across Multiple Fellowships

Distilled from Morgan Klaus Scheuerman's multi-fellowship packet (Google + Meta + MSR):

### A. Google PhD Fellowship — 3-Document Trio
1. **Research Proposal (3 pages + refs):** Full 5-beat arc (Stakes → Prior Work + Your Momentum → Structural Gap → 2–3 Concrete Aims/Thrusts with metrics & fallbacks → Timeline & Deliverables).
2. **Research Impact Statement (~350 words):** Do *not* copy-paste the proposal abstract. Structure in 3 tight paragraphs:
   - *Para 1:* Broad stakes and who/what is harmed or bottlenecked today.
   - *Para 2:* Your core philosophy/paradigm shift (why a holistic/systemic view beats piecemeal patches).
   - *Para 3:* Concrete transferable artifacts (open-source systems, benchmarks, frameworks) and how they generalize beyond one model or workload.
3. **Leadership Statement (~350 words):** Pick **one specific initiative you led and completed** (e.g., organizing a workshop/benchmark competition, leading an open-source serving engine or security red-team effort, building a mentoring program):
   - *Para 1:* Gap you noticed + concrete goal.
   - *Para 2:* How you mobilized people, managed milestones, and shipped a tangible artifact.
   - *Para 3:* Concrete external adoption/reception (downloads, citations, invited talks, cross-institution use) — prove leadership through *completed outcomes*, not adjectives.

### B. Meta / Facebook PhD Fellowship — 1-Page Executive Research Summary
- **Opening hook (3–4 lines):** Connect directly to real-world scale relevant to the sponsor's ecosystem (e.g., multi-tenant LLM serving clusters, confidential cloud inference, agentic tool safety across billions of users) without sounding sycophantic.
- **Middle (2 paragraphs):** Your prior foundation + crisp 3-pillar summary `(1) ...; (2) ...; (3) ...` of your remaining PhD plan.
- **Close (1 paragraph):** Actionable deliverable (framework/system/benchmark) applicable to both industry infrastructure and the broader research community.

### C. NSF GRFP — Strict 2-Page Research Plan + Explicit Headings
- Must contain clear, unmissable **Intellectual Merit** and **Broader Impacts** sections (reviewers literally grade both boxes).
- Write Page 1 so a non-specialist CS professor (e.g., an HCI or theory faculty member on a CISE panel) grasps the problem and bet in 60 seconds, while a systems/security specialist sees exact protocols, baselines, and metrics on Page 2.
- Tie Broader Impacts directly to the research: open-source tooling/benchmarks lowering adoption barriers, critical infrastructure/privacy protection, and named outreach/mentoring activities (never generic *"we will publish papers and mentor students"*).

---

## 4. Strategic Letters, Iteration & Interview Playbook

Distilled from Morgan Klaus Scheuerman's *Tips for Applying to PhD Fellowships* (Medium):

### Letters & Multi-Cycle Persistence
- **Complementary recommenders:** Work with your advisor to select 1–2 additional letter writers who validate *different* dimensions (e.g., advisor → independence and dissertation trajectory; industry internship mentor → real-world systems execution and impact; external collaborator → cross-area rigor). Give letter writers your 1-page outline + bulleted evidence list 3–4 weeks early.
- **Expect multi-cycle iteration:** Strong candidates routinely get rejected in one cycle and win in the next with a tightened version of the same core agenda plus 1–2 stronger preliminary publications. Preserve versioned drafts and post-mortem feedback.

### Navigating Fellowship Interviews (e.g., Microsoft Research, Hertz, Industry Finals)
- **Format:** Usually **unstructured, conversational 1-on-1s** (30–45 min each) with researchers in your broad area—closer to **faculty job-market interviews** than coding screens.
- **Preparation Checklist:**
  1. **Know your proposal cold:** Be ready to give a crisp 2-minute thesis pitch, then jump straight into whiteboard-level depth on any Aim, baseline, threat model, or fallback.
  2. **Research every interviewer:** Read 2–3 recent papers from each researcher on your schedule; prepare 2 genuine technical questions where their problems intersect yours.
  3. **Prepare the 3 hardest pushbacks:**
     - *"Why doesn't [strongest baseline / simple engineering fix] already solve 80% of this?"*
     - *"What happens to Aim 2 and Aim 3 if your hypothesis in Aim 1 turns out false?"*
     - *"What does this look like in 3 years when hardware/models double in capability?"*
  4. **Highlight real-world stakes:** For industry labs, connect your academic abstraction to concrete deployment pain points (cluster utilization, TCB/compliance cost, production agent failures) without pitching a narrow product feature.
