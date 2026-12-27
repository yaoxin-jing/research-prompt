/**
 * Worked example: why checkpoint frequency is a trade-off (4 progressive slides, ~45 s).
 *
 * Slide-generation counterpart to `explainer-video/examples/checkpoint_cost.py`.
 * Demonstrates every `top-systems-talk` convention in ~85 lines:
 *   - Semantic colours (`colour("blue")`, `colour("orange")`) + neutral roles (`INK`, `GREY`, `PALE`, `FAILURE`)
 *     loaded from `qa/palette.json` (`talk palette`), never hardcoded hex literals.
 *   - Named layout grid (`X0`, `X1`, `Y`, `UNIT`) inside the 10.0" x 5.625" budget.
 *   - "Draw the thing, not a box": work steps and checkpoint overhead drawn as proportional timeline slots.
 *   - Spatial continuity across joins: one shared `drawAxis()` function keeps the timeline anchor at
 *     identical coordinates on all 4 progressive slides; lost steps dim to `PALE` rather than disappearing.
 *   - Short on-screen text (9-14 words/slide); spoken sentences loaded from `qa/storyboard_notes.json`.
 */

const fs = require("fs");
const path = require("path");
const PptxGenJS = require("pptxgenjs");

const PAL = JSON.parse(fs.readFileSync(path.resolve("qa/palette.json"), "utf8"));
const NOTES = fs.existsSync("qa/storyboard_notes.json")
  ? JSON.parse(fs.readFileSync("qa/storyboard_notes.json", "utf8"))
  : {};

const P = PAL.pptx.colours;
const R = PAL.pptx.roles;
const colour = (name) => P[name] || R[name];

const WORK = colour("blue");
const WORK_FILL = colour("blueFill");
const SAVE = colour("orange");
const SAVE_FILL = colour("orangeFill");

// Named layout grid: one 12-unit timeline centered on the 10" x 5.625" canvas.
const X0 = 0.80;
const X1 = 9.20;
const Y = 2.45;
const UNIT = (X1 - X0) / 12; // 0.70" per time unit

async function buildExample() {
  const pres = new PptxGenJS();
  pres.layout = "LAYOUT_16x9";

  const drawAxis = (sl, claimTitle, idx) => {
    sl.addText(claimTitle, {
      x: 0.55, y: 0.34, w: 8.9, h: 0.50,
      fontSize: 22, bold: true, color: colour("navy"), margin: 0, isTextBox: true,
    });
    // Persistent spatial anchor across all 4 progressive slides
    sl.addShape(pres.shapes.RECTANGLE, {
      x: X0, y: Y + 0.92, w: X1 - X0, h: 0.03,
      fill: { color: R.grey }, line: { color: R.grey, pt: 0 },
    });
    sl.addText("Time →", {
      x: X1 - 1.10, y: Y + 1.02, w: 1.10, h: 0.30,
      fontSize: 13, bold: true, color: R.grey, align: "right", margin: 0, isTextBox: true,
    });
    if (NOTES[String(idx)]) sl.addNotes(NOTES[String(idx)].formatted);
  };

  const addSlot = (sl, start, len, fill, stroke, text = "") => {
    const x = X0 + start * UNIT;
    const w = len * UNIT - 0.04;
    sl.addShape(pres.shapes.RECTANGLE, {
      x, y: Y, w, h: 0.76,
      fill: { color: fill }, line: { color: stroke, pt: 1.5 },
    });
    if (text) {
      sl.addText(text, {
        x, y: Y, w, h: 0.76,
        fontSize: 13, bold: true, color: R.ink, align: "center", valign: "middle", margin: 0, isTextBox: true,
      });
    }
  };

  // Beat 1: Normal execution without checkpoints
  const s1 = pres.addSlide();
  drawAxis(s1, "A Job Runs One Step After Another", 1);
  for (let i = 0; i < 8; i++) addSlot(s1, i, 1, WORK_FILL, WORK, `W${i + 1}`);

  // Beat 2: Machine fails -> without a checkpoint, every completed step dims to PALE (lost)
  const s2 = pres.addSlide();
  drawAxis(s2, "Without Checkpoints, One Failure Loses Every Step", 2);
  for (let i = 0; i < 8; i++) addSlot(s2, i, 1, R.pale, R.grey, `W${i + 1}`);
  slFailBadge(s2, X0 + 6.8 * UNIT, Y - 0.66, "× Crash at W8");

  // Beat 3: Periodic checkpointing bounds lost work to 2 steps
  const s3 = pres.addSlide();
  drawAxis(s3, "Periodic Checkpoints Bound Lost Work to Two Steps", 3);
  [0, 1, 2.5, 3.5, 5].forEach((st, idx) => addSlot(s3, st, 1, WORK_FILL, WORK, `W${idx + 1}`));
  [2.0, 4.5].forEach((st) => addSlot(s3, st, 0.5, SAVE_FILL, SAVE, "CP"));
  [5, 6].forEach((st, idx) => addSlot(s3, st, 1, R.pale, R.grey, `W${idx + 5}`));
  slFailBadge(s3, X0 + 5.8 * UNIT, Y - 0.66, "× Lose ≤ 2 Steps");

  // Beat 4: Frequent checkpointing pays overhead on every single step
  const s4 = pres.addSlide();
  drawAxis(s4, "Checkpointing Every Step Pays Overhead on Every Round", 4);
  for (let i = 0; i < 6; i++) {
    addSlot(s4, 1.5 * i, 1, WORK_FILL, WORK, `W${i + 1}`);
    addSlot(s4, 1.5 * i + 1, 0.5, SAVE_FILL, SAVE, "CP");
  }

  function slFailBadge(sl, x, y, txt) {
    sl.addText(txt, {
      x, y, w: 2.10, h: 0.44,
      fontSize: 15, bold: true, color: R.failure, align: "center", margin: 0, isTextBox: true,
    });
  }

  await pres.writeFile({ fileName: path.resolve("qa/checkpoint_tradeoff_example.pptx") });
}

buildExample();
