#!/usr/bin/env python3
"""
Static linter, budget checker, version snapshotter, PNG renderer, and PDF page-count gate
for CS PhD fellowship proposals (.tex and .md drafts).
Reads proposal-project.toml automatically when present.
"""

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

PROGRAM_SPECS = {
    "google": {
        "name": "Google PhD Fellowship",
        "max_body_pages": 3,
        "refs_counted": False,
        "recommended_words": (1300, 2100),
        "required_markers": [],
        "recommended_markers": ["timeline", "deliverable"],
    },
    "nsf-grfp": {
        "name": "NSF GRFP Research Plan",
        "max_total_pages": 2,
        "refs_counted": True,
        "recommended_words": (850, 1250),
        "required_markers": ["intellectual merit", "broader impact"],
        "recommended_markers": ["hypothesis", "pitfall|fallback|alternative|risk"],
    },
    "nvidia": {
        "name": "NVIDIA Graduate Fellowship",
        "max_body_pages": 2,
        "refs_counted": False,
        "recommended_words": (850, 1350),
        "required_markers": [],
        "recommended_markers": ["timeline|milestone", "gpu|accelerator|cuda|hardware"],
    },
    "apple": {
        "name": "Apple Scholars in AI/ML",
        "max_total_pages": 4,
        "refs_counted": True,
        "recommended_words": (1000, 2200),
        "required_markers": [],
        "recommended_markers": ["evaluation|metric|baseline"],
    },
    "meta": {
        "name": "Meta PhD Fellowship",
        "max_total_pages": 2,
        "refs_counted": True,
        "recommended_words": (500, 1300),
        "required_markers": [],
        "recommended_markers": ["impact|deliverable|artifact"],
    },
    "msr": {
        "name": "Microsoft Research PhD Fellowship",
        "max_body_pages": 4,
        "refs_counted": False,
        "recommended_words": (1200, 2400),
        "required_markers": [],
        "recommended_markers": ["research question|aim|thrust"],
    },
    "janestreet": {
        "name": "Jane Street Graduate Research Fellowship",
        "max_body_pages": 3,
        "refs_counted": False,
        "recommended_words": (1100, 2100),
        "required_markers": [],
        "recommended_markers": ["baseline|metric|proof|bound"],
    },
}

AI_TELL_WORDS = [
    r"\bdelv(?:e[sd]?|ing)\b",
    r"\bunderscor(?:e[sd]?|ing)\b",
    r"\bintricate\b",
    r"\btapestry\b",
    r"\btestament\b",
    r"\bpivotal\b",
    r"\bshowcas(?:e[sd]?|ing)\b",
    r"\bfoster(?:s|ed|ing)?\b",
    r"\bseamless(?:ly)?\b",
    r"\brealm\b",
    r"\bmultifaceted\b",
    r"\bgroundbreaking\b",
    r"\bparamount importance\b",
    r"\bpaves? the way\b",
    r"\bsheds? light on\b",
    r"\bbridges? the gap\b",
    r"\bhas the potential to revolutionize\b",
    r"\bit is worth noting that\b",
    r"\bit should be emphasized that\b",
    r"\bto the best of our knowledge\b",
    r"\bfor the first time\b",
    r"\bin recent years,",
    r"\bwith the rapid development of\b",
    r"\bdespite recent advances,",
    r"\ba wide range of\b",
    r"\bextensive experiments\b",
    r"\bcomprehensive experiments\b",
]

WEAK_HEDGES = [
    r"\bmight\b",
    r"\bcould possibly\b",
    r"\bhope to explore\b",
    r"\bsomewhat\b",
    r"\brelatively\b",
    r"\bfairly\b",
    r"\bto some extent\b",
]

SPECIALIZED_ACRONYMS = [
    "RCE", "TCB", "DIFC", "IPC", "kLoC", "VRAM", "TTFT", "TPOT", "ITL",
    "MPS", "MIG", "MPC", "ZKML", "SNARK", "IFC", "ASR", "SLO", "SLOs", "VMM",
]

AVOIDABLE_SHORT_ACRONYMS = [
    "RCE", "TCB", "DIFC", "IPC", "kLoC", "VRAM", "TTFT", "TPOT", "ITL",
    "MPS", "MIG", "IFC", "VMM", "MP", "CO",
]

SYNONYM_GROUPS = [
    ("actor:user-side", [r"\busers?\b", r"\btenants?\b", r"\bclients?\b"]),
    ("actor:model-owner", [r"\bmodel providers?\b", r"\bmodel owners?\b", r"\bvendors?\b"]),
    ("hardware:gpu-mem", [r"\bgpu memory\b", r"\bvram\b", r"\bhbm\b"]),
    ("security:tcb", [r"\btrusted core\b", r"\btrusted computing base\b", r"\btcb\b"]),
    ("component:defense", [r"\bfilters?\b", r"\bprovider checks?\b", r"\bcheck code\b", r"\bguardrails?\b"]),
    ("agent:noun", [r"\bllm agents?\b", r"\bai agents?\b", r"\bautonomous agents?\b"]),
]

REPETITION_TELLS = [
    r"\bas mentioned (?:above|earlier|previously)\b",
    r"\bas noted (?:above|earlier|previously)\b",
    r"\bas discussed (?:above|earlier|previously)\b",
    r"\bto reiterate\b",
    r"\bin other words,",
    r"\bthat is to say,",
    r"\bonce again,",
]

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "can", "cite", "for", "from", "has",
    "have", "in", "into", "is", "it", "its", "may", "of", "on", "or", "our", "that", "the",
    "their", "these", "this", "to", "we", "which", "while", "will", "with", "i", "my",
}


def load_manifest(draft_path: Path):
    """Load proposal-project.toml if present in draft_path's directory or parents."""
    d = draft_path.resolve().parent
    for cand in [d, *d.parents]:
        f = cand / "proposal-project.toml"
        if f.exists():
            try:
                import tomllib
                return tomllib.loads(f.read_text(encoding="utf-8")), cand
            except Exception:
                return {}, cand
    return {}, d


def strip_latex(text: str) -> str:
    lines = []
    for line in text.splitlines():
        line = re.sub(r"(?<!\\)%.*$", "", line)
        lines.append(line)
    s = "\n".join(lines)
    m = re.search(r"\\begin\{document\}(.*?)\\end\{document\}", s, re.S)
    if m:
        s = m.group(1)
    s = re.sub(r"\\bibliography\{[^}]*\}|\\bibliographystyle\{[^}]*\}", " ", s)
    for _ in range(3):
        s = re.sub(
            r"\\(?:textbf|textit|emph|texttt|section\*?|subsection\*?|subsubsection\*?|paragraph\*?|title|caption)\{([^{}]*)\}",
            r" \1 ",
            s,
        )
    s = re.sub(r"\\cite[a-z]*\*?(?:\[[^\]]*\])*\{[^}]*\}", " [CITE] ", s)
    s = re.sub(r"\\(?:ref|eqref|label|url|href)\{[^}]*\}", " ", s)
    s = re.sub(r"\\[a-zA-Z@]+\*?(?:\[[^\]]*\])?", " ", s)
    s = re.sub(r"[{}]", " ", s)
    return s


def check_undefined_acronyms(prose: str):
    undefined = []
    for ac in SPECIALIZED_ACRONYMS:
        if re.search(rf"\b{re.escape(ac)}\b", prose):
            defined = re.search(rf"\({re.escape(ac)}[\),;\s]|\b{re.escape(ac)}\s*\(", prose)
            if not defined:
                undefined.append(ac)
    return undefined


def check_avoidable_acronyms(prose: str):
    """Flag avoidable specialized/actor abbreviations that should be written out in plain English."""
    found = []
    for ac in AVOIDABLE_SHORT_ACRONYMS:
        hits = re.findall(rf"\b{re.escape(ac)}\b", prose)
        if hits:
            found.append(f"{ac} ({len(hits)}x)")
    return found


def check_synonym_drift(prose: str):
    """Flag mixing synonymous terminology across sections (strict terminology consistency)."""
    drifts = []
    for group_name, pats in SYNONYM_GROUPS:
        matched = []
        for p in pats:
            m = re.search(p, prose, re.I)
            if m:
                matched.append(m.group(0).lower())
        threshold = 2 if group_name in ("actor:model-owner", "hardware:gpu-mem", "component:defense") else 3
        # Skip GPU memory/HBM pair when HBM is specifically hardware bandwidth vs GPU memory? Keep warning gentle!
        if len(matched) >= threshold:
            drifts.append(f"{group_name}: mixes {', '.join(sorted(set(matched)))}")
    return drifts


def check_forbidden_synonyms(prose: str, forbidden: list[str]):
    hits = []
    for term in forbidden:
        found = re.findall(rf"\b{re.escape(term)}\b", prose, re.I)
        if found:
            hits.append(f"{term} ({len(found)}x)")
    return hits


def check_repetitions(prose: str, sentences: list[str]):
    """Detect repetition tells, repeated 6-word n-grams, and near-duplicate sentences."""
    rep_warnings = []

    # 1. Explicit repetition tells
    tell_hits = []
    for pat in REPETITION_TELLS:
        found = re.findall(pat, prose, re.I)
        if found:
            tell_hits.append(f"'{found[0]}' ({len(found)}x)")
    if tell_hits:
        rep_warnings.append("Repetition-tell filler detected (say it once, cleanly): " + ", ".join(tell_hits))

    # 2. Repeated 6-word n-grams (exact phrase duplication across sections)
    tokens = [w.lower() for w in re.findall(r"\b[a-zA-Z0-9'-]+\b", prose) if w.lower() != "cite"]
    ngram_counts = {}
    for i in range(max(0, len(tokens) - 5)):
        ng = tuple(tokens[i : i + 6])
        # Ignore n-grams made mostly of stopwords
        content = [w for w in ng if w not in STOPWORDS]
        if len(content) < 3:
            continue
        ngram_counts[ng] = ngram_counts.get(ng, 0) + 1
    repeated_ngrams = [" ".join(k) for k, v in ngram_counts.items() if v >= 2]
    # Deduplicate overlapping windows by keeping non-substrings
    pruned = []
    for ph in repeated_ngrams:
        if not any(ph in existing or existing in ph for existing in pruned):
            pruned.append(ph)
    if pruned:
        rep_warnings.append(
            f"Repeated 6+ word phrase(s) ({len(pruned)}): " + "; ".join(f'"{p}"' for p in pruned[:4])
        )

    # 3. Near-duplicate sentences (content-word Jaccard >= 0.55 on sentences >= 10 words)
    sent_sets = []
    for idx, s in enumerate(sentences):
        ws = [w.lower() for w in re.findall(r"\b[a-zA-Z0-9'-]+\b", s) if w.lower() != "cite"]
        if len(ws) < 10:
            continue
        cset = {w for w in ws if w not in STOPWORDS and len(w) > 2}
        if len(cset) >= 5:
            sent_sets.append((idx + 1, cset, s))
    dup_pairs = []
    for i in range(len(sent_sets)):
        id1, s1, txt1 = sent_sets[i]
        for j in range(i + 1, len(sent_sets)):
            id2, s2, txt2 = sent_sets[j]
            inter = len(s1 & s2)
            union = len(s1 | s2)
            if union and (inter / union) >= 0.55:
                dup_pairs.append((id1, id2, inter / union, txt1[:65]))
    if dup_pairs:
        summary = "; ".join(f"S{a}~S{b} ({sim:.0%}: '{t}...')" for a, b, sim, t in dup_pairs[:3])
        rep_warnings.append(f"Near-duplicate / restated sentence pair(s) ({len(dup_pairs)}): {summary}")

    return rep_warnings


def check_pillar_mirroring(prose: str, pillars: list[str]):
    """Verify locked [vocabulary].pillars appear in prose in matching 1 -> 2 -> 3 first-mention order."""
    if len(pillars) < 2:
        return []
    positions = []
    missing = []
    for p in pillars:
        m = re.search(rf"\b{re.escape(p)}\b", prose, re.I)
        if m:
            positions.append((m.start(), p))
        else:
            missing.append(p)
    notes = []
    if missing:
        notes.append("Locked pillar(s) from proposal-project.toml not found in draft: " + ", ".join(missing))
    elif [p for _, p in sorted(positions)] != pillars:
        seen_order = [p for _, p in sorted(positions)]
        notes.append(f"First-mention pillar order {seen_order} differs from locked 1->2->3 order {pillars}.")
    return notes


def check_bib(tex_text: str, tex_path: Path):
    cites = []
    for m in re.finditer(r"\\cite[a-z]*\*?(?:\[[^\]]*\])*\{([^}]*)\}", tex_text):
        keys = [k.strip() for k in m.group(1).split(",") if k.strip()]
        cites.append((m.start(), keys))

    dumps = [keys for _, keys in cites if len(keys) >= 4]

    bib_matches = re.findall(r"\\(?:bibliography|addbibresource)\{([^}]*)\}", tex_text)
    bib_keys = set()
    bib_files_checked = []
    for bm in bib_matches:
        for bname in bm.split(","):
            bname = bname.strip()
            if not bname:
                continue
            cand = tex_path.parent / (bname if bname.endswith(".bib") else f"{bname}.bib")
            if cand.exists():
                bib_files_checked.append(str(cand))
                btxt = cand.read_text(encoding="utf-8", errors="ignore")
                bib_keys.update(re.findall(r"@\w+\s*\{\s*([^,\s]+)\s*,", btxt))

    all_cited = {k for _, keys in cites for k in keys}
    missing = sorted(all_cited - bib_keys) if bib_files_checked else []
    unused = sorted(bib_keys - all_cited) if bib_files_checked else []
    return {
        "total_cite_calls": len(cites),
        "unique_cited": len(all_cited),
        "citation_dumps": dumps,
        "bib_files": bib_files_checked,
        "missing_keys": missing,
        "unused_keys": unused,
    }


def check_pdf_pages(pdf_path: Path):
    pdfinfo = shutil.which("pdfinfo")
    if not pdfinfo:
        return None, "pdfinfo not installed"
    r = subprocess.run([pdfinfo, str(pdf_path)], capture_output=True, text=True)
    if r.returncode != 0:
        return None, r.stderr.strip() or "pdfinfo failed"
    m = re.search(r"^Pages:\s+(\d+)", r.stdout, re.M)
    if not m:
        return None, "Could not parse page count"
    return int(m.group(1)), None


def render_pdf_pngs(pdf_path: Path, out_root: Path):
    pdftoppm = shutil.which("pdftoppm")
    if not pdftoppm:
        return [], "pdftoppm not installed"
    inspect_dir = out_root / "inspect" / pdf_path.stem
    inspect_dir.mkdir(parents=True, exist_ok=True)
    for old in inspect_dir.glob("page-*.png"):
        old.unlink()
    prefix = inspect_dir / "page"
    r = subprocess.run([pdftoppm, "-png", "-r", "150", str(pdf_path), str(prefix)], capture_output=True, text=True)
    if r.returncode != 0:
        return [], r.stderr.strip() or "pdftoppm failed"
    pngs = sorted(inspect_dir.glob("page-*.png"))
    return pngs, None


def create_snapshot(draft_path: Path, label: str, pdf_path: Path | None, out_root: Path):
    base_dir = draft_path.resolve().parent
    versions_dir = out_root / "versions"
    versions_dir.mkdir(parents=True, exist_ok=True)
    existing = [d.name for d in versions_dir.iterdir() if d.is_dir() and re.match(r"^v\d+", d.name)]
    next_n = max([int(re.match(r"^v(\d+)", name).group(1)) for name in existing], default=0) + 1
    safe_label = re.sub(r"[^a-zA-Z0-9_-]+", "-", label.strip()).strip("-") or "snapshot"
    dest = versions_dir / f"v{next_n}-{safe_label}"
    dest.mkdir()
    copied = []
    for ext in ("*.tex", "*.bib", "*.cls", "*.md", "*.toml"):
        for f in base_dir.glob(ext):
            if f.is_file():
                shutil.copy2(f, dest / f.name)
                copied.append(f.name)
    if pdf_path and pdf_path.exists():
        shutil.copy2(pdf_path, dest / pdf_path.name)
        copied.append(pdf_path.name)
    print(f"Snapshot created: {dest} ({len(copied)} files: {', '.join(sorted(copied))})")


def main():
    ap = argparse.ArgumentParser(description="Lint CS PhD fellowship proposal drafts & verify PDF page limits.")
    ap.add_argument("draft", help="Path to .tex or .md proposal draft")
    ap.add_argument("--program", choices=sorted(PROGRAM_SPECS.keys()), help="Target fellowship preset (defaults to proposal-project.toml)")
    ap.add_argument("--pdf", help="Optional compiled PDF path for hard page-count verification")
    ap.add_argument("--max-words", type=int, help="Hard word limit (e.g., 350 for Google Impact/Leadership)")
    ap.add_argument("--render-pngs", action="store_true", help="Render compiled PDF pages at 150 DPI into <out>/inspect/ for visual audit")
    ap.add_argument("--snapshot", metavar="LABEL", help="Archive current draft/bib/outline/toml/pdf into <out>/versions/v<N>-<LABEL>/")
    args = ap.parse_args()

    draft_path = Path(args.draft)
    if not draft_path.exists():
        print(f"ERROR: File not found: {draft_path}", file=sys.stderr)
        sys.exit(2)

    manifest, proj_root = load_manifest(draft_path)
    out_dir = proj_root / manifest.get("out", "qa")
    program = args.program or manifest.get("project", {}).get("program")
    if program and program not in PROGRAM_SPECS:
        program = None

    pdf_path = Path(args.pdf) if args.pdf else None
    if not pdf_path and args.render_pngs and manifest.get("pdf"):
        cand_pdf = proj_root / manifest["pdf"]
        if cand_pdf.exists():
            pdf_path = cand_pdf

    if args.snapshot:
        create_snapshot(draft_path, args.snapshot, pdf_path, out_dir)
        if not args.program and not args.pdf and not args.max_words and not args.render_pngs:
            sys.exit(0)

    raw = draft_path.read_text(encoding="utf-8", errors="ignore")
    is_tex = draft_path.suffix.lower() == ".tex"
    prose = strip_latex(raw) if is_tex else raw

    words = re.findall(r"\b[\w'-]+\b", prose)
    word_count = len(words)

    hard_errors = []
    warnings = []

    print(f"=== Fellowship Proposal Check: {draft_path.name} ===")
    if program:
        spec = PROGRAM_SPECS[program]
        print(f"Program: {spec['name']}")
    print(f"Approx. prose word count: {word_count}")

    # 1. Word-limit checks
    if args.max_words and word_count > args.max_words:
        hard_errors.append(f"Word count {word_count} exceeds --max-words {args.max_words}")
    elif program:
        lo, hi = PROGRAM_SPECS[program]["recommended_words"]
        if word_count < lo:
            warnings.append(f"Word count ({word_count}) is below typical range ({lo}–{hi}); check depth.")
        elif word_count > hi:
            warnings.append(f"Word count ({word_count}) exceeds typical range ({lo}–{hi}); verify compiled PDF page limit.")

    # 2. Unresolved [NEED: ...] or TODO markers
    body_no_comments = "\n".join(re.sub(r"(?<!\\)%.*$", "", l) for l in raw.splitlines()) if is_tex else raw
    placeholders = re.findall(r"\[(?:NEED|TODO|TBD|INSERT)[^\]]*\]|\btodo:\s*\S+", body_no_comments, re.I)
    if placeholders:
        hard_errors.append(f"Unresolved placeholders ({len(placeholders)}): " + "; ".join(placeholders[:5]))

    # 3. Em-dashes
    em_dashes = re.findall(r"—|---", body_no_comments)
    if em_dashes:
        warnings.append(f"Found {len(em_dashes)} em-dash(es) ('—' or '---'); academic-humanizer recommends recasting with commas, colons, or split sentences.")

    # 4. AI-tell vocabulary & formulaic openers
    ai_hits = []
    for pat in AI_TELL_WORDS:
        found = re.findall(pat, prose, re.I)
        if found:
            ai_hits.append(f"{found[0]} ({len(found)}x)")
    if ai_hits:
        warnings.append("AI-tell phrasing detected: " + ", ".join(ai_hits))

    # 5. Weak hedging
    hedge_hits = []
    for pat in WEAK_HEDGES:
        found = re.findall(pat, prose, re.I)
        if found:
            hedge_hits.append(f"{found[0]} ({len(found)}x)")
    if hedge_hits:
        warnings.append("Tentative hedging detected (verify it is in Risks/Approach, not Thesis/Aims): " + ", ".join(hedge_hits))

    # 6. Undefined & avoidable specialized/actor acronyms
    undef_acronyms = check_undefined_acronyms(prose)
    if undef_acronyms:
        warnings.append("Specialized acronym(s) used without parenthetical expansion on first use: " + ", ".join(undef_acronyms))
    avoid_acronyms = check_avoidable_acronyms(prose)
    if avoid_acronyms:
        warnings.append("Avoidable abbreviation(s) detected (prefer plain English, or full actor name once then short noun e.g. 'model provider (provider)' -> 'provider'): " + ", ".join(avoid_acronyms))

    # 7. Strict terminology consistency: synonym drift & manifest forbidden_synonyms
    for d in check_synonym_drift(prose):
        warnings.append(f"Terminology inconsistency ({d}); lock one canonical term per concept.")
    forbidden_syns = manifest.get("vocabulary", {}).get("forbidden_synonyms", [])
    if forbidden_syns:
        fhits = check_forbidden_synonyms(prose, forbidden_syns)
        if fhits:
            warnings.append("Forbidden drift synonym(s) from proposal-project.toml detected: " + ", ".join(fhits))

    # 8. Locked 1->2->3 pillar mirroring from proposal-project.toml
    locked_pillars = manifest.get("vocabulary", {}).get("pillars", [])
    if locked_pillars:
        for note in check_pillar_mirroring(prose, locked_pillars):
            warnings.append(note)

    # 9. Overlong sentences (>38 words) & zero-repetition audit
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", re.sub(r"\s+", " ", prose)) if s.strip()]
    long_sents = []
    for s in sentences:
        wc = len(re.findall(r"\b[\w'-]+\b", s))
        if wc > 38:
            long_sents.append((wc, s[:90] + "..."))
    if long_sents:
        warnings.append(f"{len(long_sents)} sentence(s) exceed 38 words (consider splitting): " + " | ".join(f"[{w}w] {txt}" for w, txt in long_sents[:3]))

    for rw in check_repetitions(prose, sentences):
        warnings.append(rw)

    # 10. Program-specific required & recommended markers
    lower_prose = prose.lower()
    if program:
        spec = PROGRAM_SPECS[program]
        for req in spec["required_markers"]:
            if not re.search(req, lower_prose):
                hard_errors.append(f"Missing required section/marker for {spec['name']}: '{req}'")
        for rec in spec["recommended_markers"]:
            if not re.search(rec, lower_prose):
                warnings.append(f"Recommended element not clearly signaled: '{rec}'")

    # 11. Bibliography cross-check (for .tex)
    if is_tex:
        bib = check_bib(body_no_comments, draft_path)
        print(f"Citations: {bib['total_cite_calls']} calls, {bib['unique_cited']} unique keys")
        if bib["citation_dumps"]:
            warnings.append(f"Found {len(bib['citation_dumps'])} citation dump(s) with 4+ keys in one \\cite{{...}}; prefer naming 1–2 closest baselines and why they fall short.")
        if bib["missing_keys"]:
            hard_errors.append("Missing .bib keys: " + ", ".join(bib["missing_keys"]))
        if bib["unused_keys"]:
            warnings.append(f"Unused .bib entries ({len(bib['unused_keys'])}): " + ", ".join(bib["unused_keys"][:6]))

    # 12. PDF page-count gate & optional 150-DPI PNG inspection rendering
    if pdf_path:
        if not pdf_path.exists():
            hard_errors.append(f"PDF not found: {pdf_path}")
        else:
            pages, err = check_pdf_pages(pdf_path)
            if err:
                warnings.append(f"PDF check skipped: {err}")
            else:
                print(f"Compiled PDF page count: {pages} ({pdf_path.name})")
                if program:
                    spec = PROGRAM_SPECS[program]
                    if "max_total_pages" in spec and pages > spec["max_total_pages"]:
                        hard_errors.append(
                            f"PDF has {pages} pages, exceeding hard {spec['max_total_pages']}-page limit for {spec['name']}."
                        )
                    elif "max_body_pages" in spec and pages > spec["max_body_pages"] + 2:
                        warnings.append(
                            f"PDF has {pages} total pages (body limit for {spec['name']} is {spec['max_body_pages']} pages excl. refs); visually verify body ends on page {spec['max_body_pages']}."
                        )
            if args.render_pngs:
                pngs, rerr = render_pdf_pngs(pdf_path, out_dir)
                if rerr:
                    warnings.append(f"PNG rendering skipped: {rerr}")
                else:
                    print(f"Rendered {len(pngs)} page PNG(s) for visual inspection:")
                    for p in pngs:
                        print(f"  {p}")

    print("\n--- Summary ---")
    if hard_errors:
        print(f"HARD ERRORS ({len(hard_errors)}):")
        for e in hard_errors:
            print(f"  [ERROR] {e}")
    else:
        print("HARD ERRORS: 0")

    if warnings:
        print(f"WARNINGS ({len(warnings)}):")
        for w in warnings:
            print(f"  [WARN]  {w}")
    else:
        print("WARNINGS: 0")

    sys.exit(1 if hard_errors else 0)


if __name__ == "__main__":
    main()
