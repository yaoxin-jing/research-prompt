# Storyboard for Conference Slides

Plan the explanation before writing any slide-generation code. Most bad conference decks are either paper paragraphs pasted into boxes, or an accurate spoken script paired with generic rectangles that show none of the mechanism's actual behavior.

## Single slide vs. progressive build sequence

Decide upfront whether an idea is **one static picture** or a **progressive sequence of 2–3 slides on one fixed stage**:
- If you explain an idea by pointing at parts of one structure (*"Here are the three layers of our stack"*), make it **one slide**.
- If you explain it as *"first X happens, then Y blocks it, then Z resolves it"*, split it into **progressive build slides** on the *exact same spatial stage*—each slide mutating one thing while dimming inactive context. Never cram Steps X, Y, and Z simultaneously as three paragraphs on a single slide.

## The four decisions

Write these four answers at the top of `storyboard.md`:

1. **Visual thesis.** One sentence the attendee should walk out remembering (e.g., *"<System> isolates each tenant in a zero-authority worker behind a policy gate—achieving per-tenant isolation at shared-GPU memory density and warm-pool speed without modifying existing engines."*). Every slide must serve it.
2. **Audience.** Default: an attendee at the target venue (SOSP, OSDI, NSDI, ASPLOS, NDSS) who knows the field's fundamentals (GPUs, page tables, TCBs, RPCs) and has *not* read your paper. Define any paper-specific abstraction on screen the first time it carries weight, in the paper's exact words.
3. **Misconception or opening question.** What naive solution does the audience assume works before your talk begins? (*"Why not share one vLLM instance, or run one container per tenant?"*) Your problem slides test that naive assumption visually on screen; your payoff slides answer it quantitatively.
4. **The "aha".** The single visual interaction where the paper's core trick clicks (e.g., a compromised engine `Owns: NONE` producing tokens tainted `● + ■` that cannot exit anywhere except through Alice's Gate). Give the "aha" its own unhurried slide and clearest visual stage.

## Arc (Default `60–70` Slide Progressive-Annotation *Murakkab* OSDI '26 Structure for a 15-Min Slot)

Scale the arc to the conference slot (aiming for **~85–90% speaking time**, e.g. `12.5–13.5 min` for a `15-min` slot). **It is completely okay—and preferred—to build `60–70` progressive slides (`~16–20` core visual stages × `3–6` annotation beats each, `~11–13 s/click`), just like *Murakkab* OSDI '26 (76 slides)!** Expanding annotations across slides keeps every single frame airy (`~60–70%` white space) while guiding the audience's eye with leader lines, highlight frames, blocked-attack callouts, and progressive chart reveals:

| Part | Share (15-min slot) | Slides (`~60–70` total) | Job |
|---|:---:|:---:|---|
| **1. Hook, Example, Entities & Threats** | `~24%` (`~3.1m`) | `16` | Title → 4 well-known app icons → 2-line core tension (no title repeat) → `5`-slide step-by-step running example (**zero premature benchmark numbers**) → `8`-slide 2-over-1 entity triangle (keeping running example alive: 2 locked canonical requirements/card + directional red threat pills between exact attacker→victim pairs) |
| **2. Challenges, Tradeoff & `"We need:"`** | `~15%` (`~2.0m`) | `10` | `4`-slide faded example + progressive leader-line challenge callouts (bolding `Enforcement`, `Efficiency`, `Elasticity` in lockstep) → `4`-slide annotated baseline tradeoff scored strictly against Paper Table 1 & those exact 3 terms → centered Red problem recap → centered `"We need:"` bumper |
| **3. 3-Pillar Overview, `1→2→3` Deep Dives & Synthesis** | `~36%` (`~4.8m`) | `23` | `3`-slide progressive 1-to-1 Challenge-to-Pillar Overview → Deep Dives unfolded in the **EXACT same `1 → 2 → 3` order** (enclosing Monitor boundary with external leak targets; plain-English `1. → 2. → 3.` steps; 2-challenge framing + `(1/2) → (2/2)` sub-problem payoffs; zero cryptic YAML or redundant sub-text) → `2`-slide uniform cross-stack Synthesis callback reconnecting Slide 13 requirements |
| **4. Question Bumper, Progressive Plots & Summary** | `~25%` (`~3.2m`) | `17` | Centered Eval Question bumper → `2`-slide `Experiment Setup` → `5–6` progressive slides per dual-plot canvas (`Axes` → `Baseline + annotation` → `<System>` → `Black focal dot + dashed drop-line + boxed callout` → reviewer-proof non-conflated Blue/Green headline) → `3`-slide ultra-concise bullet-by-bullet `Summary` (`~12–15` words/bullet, `1→2→3` pillar order) |

Skip related-work laundry lists, threat-table codes (`A1–C3`), 20-line code dumps, and minor ablations—mention them in one closing sentence as reasons to read the paper (or keep in optional backup slides if requested).

**Each slide adds ONE visual beat or annotation — strictly monotonically ("only show more, never less").** Once a block or annotation callout enters a progressive sequence, keep it at fixed coordinates across every remaining beat of that stage so attendees instantly spot what is new on each slide!

## Time budget (`talk speech`)

Spoken narration determines how long a talk takes. Because progressive annotation slides advance every `~8–18` seconds (`slide_pause_s = 0.35` in `talk-project.toml`), timing stays tightly calibrated when each beat carries `1–2` crisp spoken sentences (`12–35` words):

- Give every part a time budget in parentheses at the end of its heading (`### 1. Opening & Annotated Example (~200 s)`).
- Write each slide beat as `- S<N> "Spoken narration..." [visual beat & annotation delta]`:

```markdown
### 1. Opening & Annotated Example (~200 s)
- S04 "Let's ground this in cloud medical consultation: a doctor sends private patient prompts..." [User ● + Prompt ->]
- S09 "Even in this simple workflow, three hard questions jump out immediately..."              [join: fades S08 to 20% opacity; neutral 3-challenge subtitle]
- S10 "First: enforcement—can both parties trust millions of lines of complex engine code?"    [join: bolds 'Enforcement'; pops grey shield callout + dotted leader line to Engine]
```

- Run `talk check-storyboard storyboard.md` and `talk speech storyboard.md --target 13.5m` after every narration edit. At a natural conference speaking pace (`~2.4 words/s` + `1.0 s` per slide advance), `13.5` minutes is roughly `1,800–1,950` spoken words. Cut words in `storyboard.md` if over target; `talk speech` exports `<out>/storyboard_notes.json` so your slide builder embeds the exact budgeted script into PowerPoint speaker notes automatically.

## Speaker narration discipline

Write every spoken sentence before writing slide code. **If you cannot narrate a slide smoothly, its visual structure is not ready.**

- **See, then hear:** Design each slide so the visual focus is immediately legible within 1 second, while your opening spoken clause names what the audience is looking at.
- **Write for the ear:** Short declarative sentences, subject first, no nested parentheses, no throat-clearing (*"In this slide I am going to talk about..."*), no closing sentence that merely repeats the previous sentence.
- **Walk one concrete instance before naming the abstraction.** Never open a mechanism slide with *"Each authority policy defines parametric clearance bounds over symbolic tag slots."* Instead say: *"Look at Alice's pre-warmed engine: Socket one locks upfront to the Provider's blue tag so weights can load safely, while Socket two—the user socket—stays empty and forbids tag ownership. When Alice connects, Socket two snaps shut once on Alice's orange tag."* Once they see one concrete instance work, the general rule is effortless.
- **Lock one canonical term per concept across every slide (Term Consistency).** Write a short canonical term list for actors, assets, and core problem pillars (`Enforcement`, `Efficiency`, `Elasticity`) and reuse those **exact same words** from Slide 4 to the final Summary. Never drift into synonyms (`users` vs. `tenants`/`clients`), and never introduce a critique term in a deployment tradeoff before defining it in the entity requirements and challenges (causal order: `Running Example → Entities, Requirements & Threats (same example) → Named Challenges → Today's Deployment Tradeoff → Problem Recap & "We need:"`).
- **Use the paper's precise term, not unexplained abbreviations or loose paraphrases.** Avoid jargon acronyms and truncated shorthand (`RCE`, `TCB`, `RO`, `VRAM`, `TTFT`, `DIFC`, `IPC`, `kLoC`, `sys`, `init`) on slides; spell terms in plain, concise words (`engine exploits`, `trusted core`, `read-only`, `GPU memory`, `time-to-first-token`, `information-flow monitor`, `system prompt`) so every conference attendee follows effortlessly. Define any paper-specific mechanism (`Policy Gate`, `capability sealing`, `bind-once slot`) in one short clause directly on the picture that shows it, then use that exact term consistently.

## Beat plan (shot list) for the hard mechanisms

For every non-obvious mechanism, plan four things before coding:
**`Viewer question → Visible object & action → Insight → Spoken seconds`**. Design the hardest mechanism slide *first*.

- **Correspondence:** Keep every recurring actor recognizable across the entire talk—same colour, same label, same left/center/right spatial coordinate.
- **Cause and consequence as separate beats:** Show why a mechanism is needed before showing how it works. Show the naive approach failing visually on an object (e.g., a `64 GiB` GPU bar overflowing on Slide 4), then bring back **that exact object** when your mechanism resolves it (the same bar packing `1` shared read-only model copy plus isolated per-user slices).
- **Verify against the paper's example:** Every beat on screen must be faithful to `[project] sources`. Never invent an unverified edge case or draw a shortcut path the system's architecture forbids.

## Continuity across slide joins

A deck that invents a brand-new box layout on every slide forces the audience to re-orient 15 times in 15 minutes. Plan the **joins** between consecutive slides:

- **Carry a visual anchor across every join within a part.** Write the hand-off into `storyboard.md`: *"S6 shows the full 3-pillar system map; S7 dims `[2] Warm Pool` and `[3] Shared GPU` at the bottom and zooms into the top `[1] Gate` serving pipe; S8 keeps that exact pipe and shows the reply packet traversing the Gate."*
- **Zoom out to the map, zoom in to the part.** Introduce all major system pillars *together by role* on one clean System Map slide early, zoom into each pillar in turn, and bring the exact System Map back on the final Conclusion/Q&A slide.
- **Introduce before use.** Never rely on a component or symbol on Slide 6 that isn't defined until Slide 9. Either introduce it on the early System Map or reorder the beats.

## Titles say the point

Every content slide carries a **single-line claim title** in the top-left corner (`x = 0.55"`, `y = 0.34"`), in the exact same font size (`22 pt` bold) across the whole deck.
- State the slide's claim: **`A Shared Engine Mixes Every Secret Together`**, never **`Background`**, **`Motivation`**, or **`Threat Model`**.
- Reserve the top band (`y < 0.95"`) strictly for the title so diagram elements never collide with it.
