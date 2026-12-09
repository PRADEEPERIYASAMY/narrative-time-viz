# Weeks 13-14 — Phase 4: ten novels analysed, the methodology written, the detectors audited

**Period:** Weeks 13-14 (2026-11-24 to 2026-12-07); report filed 2026-12-08
**SOW phase:** Phase 4 — Deep Analysis & Documentation (Weeks 13-15) — two of three weeks done, on schedule

## Summary

The SOW's Phase 4 asks for three deliverables. Two are now done and the
third is nearly done; Week 15 is left for review with Dr. Ross and the
final versions.

| Phase 4 deliverable | Status | Where |
|---|---|---|
| **10 fully analysed novels** with final visualizations | done | `docs/case_studies.md`, `reports/figures/phase4/` (90 files) |
| **The methodology document** | complete draft | `docs/methodology.md` |
| **Code cleanup and testing** | done | 75 tests pass, lint clean |

**The ten novels** run from 1805 to 1897 and cover seven decades, six women
and four men, and ten ways of telling time, from memoir to diary to
documents. Each novel has a profile placing it within the corpus, final
figures from all three views, and a case study that checks the figures
against the text.

To make the methodology document honest, this period also produced two
results:

- **The first hand audit of the flashback detector.** 75 detections,
  drawn at random by confidence tier, were judged against the text. The
  confidence score means what it says for flashbacks: precision rises
  from 25% at confidence 0.6, to 44% at 0.8, to **71% at 1.0** (81% of
  high-confidence flashbacks are right if passing back-references count).
  The flash-forward detector, by contrast, does not work: **1 of 15**
  detections was a real prolepsis. The rest were conditional, modal, or
  habitual "would", or plans narrated in order. The dashboard and the
  methodology now say so.
- **The pace trend, tested.** The Weeks 11-12 finding that Victorian
  narration speeds up is now a reproducible script with robustness
  checks. It survives narration-only cues, pooled pace, and four controls
  (+11% per decade, p = 0.007). But it rests largely on the 1890s: without
  that decade, ρ = +0.19, p = 0.12. It is restated as a **late-century
  acceleration**.

Reading the figures against the novels confirmed the method's strongest
claims and exposed a new weakness:
- **Strength.** The flashback map finds *Pride and Prejudice*'s turning
  point unaided. Seven high-confidence flashbacks fall within 1% of the
  novel, all still visible at scene scale: Elizabeth rereading Darcy's
  letter.
- **Weakness.** Several novels' "fastest scenes" rest on cues that date
  something the story never narrates: an invitation for "next year", a
  horse "worth twenty pounds next spring", an inscription, a tombstone.

## Timeline

```mermaid
gantt
    title SOW timeline (start 2026-09-01) -- today: 2026-12-08
    dateFormat YYYY-MM-DD
    axisFormat %b %d
    section Phase 1 (Wks 1-3)
    Corpus pipeline + full ingestion :done, p1, 2026-09-01, 21d
    section Phase 2 (Wks 4-9)
    Engine, granularity, full run :done, p2, 2026-09-22, 35d
    Taxonomy, apparatus, paragraph study :done, p2d, 2026-10-27, 14d
    section Phase 3 (Wks 8-12)
    Dashboard, three views, publication set :done, p3, 2026-10-20, 35d
    section Analysis
    Gender finding to journal standard :done, g1, 2026-11-10, 14d
    Pace trend tested :done, g2, 2026-11-24, 7d
    section Phase 4 (Wks 13-15)
    Ten novels + flashback audit :done, p4a, 2026-11-24, 14d
    Methodology draft + cleanup :done, p4b, 2026-11-30, 8d
    Review, final docs, final README :active, p4c, 2026-12-08, 7d
```

## Architecture & Code

### Repository structure and commit history

```mermaid
flowchart LR
    A["github.com/PRADEEPERIYASAMY/narrative-time-viz"] --> B["src/<br/>Phase 1 pipeline"]
    A --> C["src/temporal/<br/>Phase 2 engine"]
    A --> V["src/viz/ + dashboard.py<br/>Phase 3"]
    A --> P4["src/deep_analysis.py<br/>src/analyze_pace.py<br/>Phase 4"]
    A --> DOC["docs/<br/>methodology.md<br/>case_studies.md"]
    A --> D["tests/<br/>75 tests"]
    A --> E["reports/<br/>reports, data, figures"]
    B -.regenerates.-> F[("data/processed/corpus.db<br/>not committed")]
```

Commits 1-52 cover Phases 1-3. This period adds:

| # | Commit | What it added |
|---|---|---|
| 53 | `feat: narration-only story time, shared dialogue test, reader titles` | `src/viz/data.py`, `src/analyze_gender_time.py` |
| 54 | `feat: reproducible pace trend with robustness tests` | `src/analyze_pace.py`, `reports/data/pace_trend.json`, `reports/data/pace_by_novel.csv` |
| 55 | `feat: deep analysis of ten novels and the flashback audit` | `src/deep_analysis.py`, `src/export_figures.py`, `reports/data/deep_analysis*`, `reports/data/flashback_audit.csv`, `reports/figures/phase4/` |
| 56 | `feat: dashboard redesigned to Apple's interface guidelines, with the audit's caveats` | `src/dashboard.py`, `src/assets/dashboard.css` |
| 57 | `test: Phase 4 tests` | `tests/test_phase4.py` |
| 58 | `chore: lint cleanup and ruff config` | `ruff.toml`, 7 files in `src/` |
| 59 | `docs: methodology document and ten case studies` | `docs/methodology.md`, `docs/case_studies.md` |
| 60 | `docs: biweekly progress report for Weeks 13-14` | `reports/weeks-13-14.md`, `reports/figures/weeks-13-14/` |
| 61 | `docs: update README for Phase 4` | `README.md` |

### The Phase 4 layer

```mermaid
flowchart LR
    DB[("corpus.db")] --> D["viz/data.py<br/>(+ narration_only)"]
    D --> AP["analyze_pace.py"]
    S1["temporal_novel_stats.csv"] --> AP
    S2["gender_time_by_novel.csv"] --> AP
    AP --> PT["pace_trend.json<br/>pace_by_novel.csv"]
    PT --> DA["deep_analysis.py"]
    S1 --> DA
    S2 --> DA
    D --> DA
    DA -->|--audit-sample| AU["flashback_audit.csv<br/>(judged by hand)"]
    AU --> DA
    DA --> OUT["deep_analysis.json<br/>profiles.csv"]
    DA --> FIG["figures/phase4/<br/>10 novels x 3 views"]
    OUT --> DOC["docs/case_studies.md<br/>docs/methodology.md"]
```

Both new scripts read the earlier analyses' per-novel tables rather than
recomputing them, so the order of runs matters. The README and the
methodology document give it.

### The ten novels (`deep_analysis.py`)

The SOW asks for "5-10 representative novels (covering different decades,
authors, styles)". The set is the Weeks 11-12 publication set plus *Pride
and Prejudice*, which brings in the 1810s and free indirect discourse:

| Novel | Decade | Author | How it tells time |
|---|---|---|---|
| *Fleetwood* | 1800s | Godwin (M) | first-person memoir |
| *Pride and Prejudice* | 1810s | Austen (F) | free indirect discourse, letters |
| *Wuthering Heights* | 1840s | E. Brontë (F) | nested frame |
| *Lady Audley's Secret* | 1860s | Braddon (F) | sensation plot, confession |
| *Alice's Adventures in Wonderland* | 1860s | Carroll (M) | dream fantasy |
| *Red as a Rose is She* | 1870s | Broughton (F) | present tense |
| *Black Beauty* | 1870s | Sewell (F) | animal autobiography |
| *A Phantom Lover* | 1880s | Vernon Lee (F) | supernatural tale |
| *The Diary of a Nobody* | 1890s | Grossmith (M) | comic diary |
| *Dracula* | 1890s | Stoker (M) | documents |

The 1820s, 1830s, and 1850s are not represented. Adding them would have
meant dropping a test novel or a form already chosen for a finding, and the
SOW caps the set at ten.

For each novel the script writes:
- **a profile:** 15 temporal measures, each with its percentile among the
  91 novels;
- **scene details:** label mix, the opening label, timed scenes, the
  fastest and slowest scene;
- **flashback details:** survival at every scale, the densest cluster,
  and the commonest cues;
- **the final figures:** all three views, as SVG, PDF, and PNG.

Across the ten it draws two summary figures:

![Temporal fingerprints of the ten novels](figures/weeks-13-14/deep_fingerprint.png)

Each cell is a novel's value, coloured by where it falls in the corpus
(orange above the median, blue below). Each novel's form shows up in its
row:

| Novel | Form | Where it shows |
|---|---|---|
| *Red as a Rose is She* | present tense | 99th percentile, past perfect 1st |
| *The Diary of a Nobody* | diary | 99th for dates and clock times |
| *Black Beauty* | animal autobiography | 98th for iterative cues |
| *A Phantom Lover* | supernatural tale | 99th for "suddenly", 2nd for recollection |
| *Fleetwood* | memoir | 1st for dialogue |

![How each novel's flashbacks wash out](figures/weeks-13-14/deep_survival.png)

### The flashback audit

No detector had a hand-checked sample until now. This was the first
limitation listed in Weeks 7-8 and the strongest addition proposed for
Phase 4.

`deep_analysis.py --audit-sample` drew a stratified random sample from the
ten novels (seed 1897):

| Stratum | Planned per novel |
|---|---|
| flashbacks at confidence 0.6 | 3 |
| flashbacks at 0.8 | 2 |
| flashbacks at 1.0 | 2 |
| flash-forwards at 0.6 | 1 |
| flash-forwards at ≥ 0.8 | 1 |

That gave 75 items in all, fewer than planned where a novel has no
detections in a stratum (*Red as a Rose is She* has no high-confidence
flashbacks). Each item was judged with the sentence before and after it:
- **correct:** the sentence takes narrative attention to an earlier (or,
  for a flash-forward, a later) time than the story's present;
- **incorrect:** the past perfect only marks sequence, a subordinate
  clause, a resultative state, or a conditional.

Incorrect items that mention an earlier event *in passing* ("what had
happened", "ever since George's disappearance") carry the note
"back-reference", so a lenient score can count them too. Every judgment and
its reason are in `reports/data/flashback_audit.csv`, and the scoring runs
on every `deep_analysis` run.

### Narration-only story time

`load_timeline` and `load_pace` take a new option, `narration_only=True`,
which leaves out cues inside quotation when adding up a scene's story time.
Weeks 9-10 found characters' talk about other times inflating stated story
time. Scene labels are the engine's either way. The test for quotation that
the gender analysis used is now one shared function (`viz.data.is_dialogue`).

### The dashboard, redesigned to Apple's interface guidelines

The Phase 3 dashboard worked, but read as a form stacked on a chart:
- radio buttons and full-width tabs;
- the novel's title printed twice, once as an all-caps corpus header;
- small export buttons;
- no sign that a view was loading.

It now follows Apple's Human Interface Guidelines. The callbacks, the
views, and the shareable links are unchanged.

![The redesigned dashboard: flashback map](figures/weeks-13-14/dashboard_flashbacks.png)

| Before | After |
|---|---|
| tabs across the page | a **toolbar** with a centred segmented control (Timeline / Pace & Density / Flashback Map) and an **Export menu** (SVG for print, PDF for papers, PNG for slides) |
| controls in a row above the chart | a **sidebar of inset grouped sections**: Novel (searchable), Flashback confidence, the view's own options, and "About this view", each with a one-line explanation |
| radio buttons and checkboxes | **segmented controls** for confidence and scale; **switches** for the timeline's lanes |
| the corpus header as the title ("PRIDE AND PREJUDICE: A NOVEL. IN THREE VOLUMES.") | a **large title** and byline ("Pride and Prejudice", "Jane Austen · 1813"), with a one-line description of the view |
| plain numbers | **summary cards**, coloured as the chart is (orange for the past, blue for the future) |
| the chart repeating the page's title | the chart on a **card**, without the duplicate title, with a **loading indicator**; exports keep their titles |
| "paragraph" scale silently falling back to passage | the **Paragraph segment greyed out** for the 27 novels without paragraphs |

Behind the redesign:
- **Type and colour.** The type is the system font stack (SF Pro on a
  Mac, Segoe UI on Windows), and the interface accent is the system blue.
  The chart palette is untouched, because its colours carry meaning.
- **Narrow windows.** The layout stacks the sidebar above the content.
- **Stability.** A first pass looked unsteady in use, and three causes were
  found and fixed:
  - the page scrollbar came and went as views of different heights loaded,
    shifting the layout sideways; the gutter is now always reserved;
  - the chart collapsed and redrew under its loading spinner; it now stays
    on screen, dimmed, and the spinner appears only for loads over 0.4 s;
  - Plotly's toolbar popped in and out as the mouse crossed the chart; it
    is off, since Export covers saving.

  Nothing changes size or weight on hover, and a browser check confirmed
  that the page width and the content's position are constant across view
  switches.
- **The novel picker.** It is now a macOS-style popup button. The list is
  a solid menu with a search field, blue highlight rows, and thin
  overlay-style scrollbars (also used for the page).
- **Where the code is.** The styles are in `src/assets/dashboard.css`,
  which Dash loads automatically. The title clean-up (`pretty_title`,
  `pretty_author` in `viz/data.py`) has its own test.

| | |
|---|---|
| ![Timeline](figures/weeks-13-14/dashboard_timeline.png) | ![Pace & Density](figures/weeks-13-14/dashboard_pace.png) |

### Code cleanup

- **Lint is clean.** `ruff check src tests` passes under a committed
  `ruff.toml`. Errors (pyflakes), style, and bug-prone patterns (bugbear)
  are checked; `zip(strict=)` is not required.
- **The fixes:** an unused import, an f-string with no placeholders,
  loop variables that were never used, an ambiguous variable name `l`,
  and one over-long line.
- **A false positive, documented.** One finding was a for/else whose
  loop variable is read after the loop. It is kept and now has a comment
  saying why.
- **A gap closed.** The Weeks 11-12 pace trend was computed in an ad hoc
  session, which left the report's numbers without a script. It is now
  `analyze_pace.py`, and it reproduces them exactly (ρ = +0.34, 82
  novels, the same decade medians).
- **The exporter.** `export_figures.export` takes an output directory, so
  the Phase 3 publication set and the Phase 4 final figures are written
  by the same code.

### Test coverage

10 new tests this period, 75 in the suite (9 Phase 1, 48 Phase 2, 8 Phase 3,
10 Phase 4), all passing:

| Test | Verifies |
|---|---|
| `test_dialogue_is_told_by_its_quotation_marks` | double, curly, and single-quote dialogue; an apostrophe is not a quotation |
| `test_narration_only_leaves_out_story_time_stated_in_speech` | "'A week later,' she said" counts by default and not in narration-only; labels unchanged |
| `test_novel_pace_reads_median_and_pooled` | median and pooled pace; dates-only and cues-only readings |
| `test_partial_spearman_removes_a_shared_cause` | two measures driven by a third lose their correlation once it is partialled out |
| `test_deep_set_meets_the_sow` | 5-10 novels, at least 5 decades, a distinct form for each |
| `test_percentiles_are_midranks_and_keep_missing_values` | percentile ranks; a missing measure stays missing |
| `test_densest_window_finds_the_cluster` | the densest stretch of events is found |
| `test_audit_scores_strict_and_lenient` | strict and lenient precision, by tier, with unclear items set aside |
| `test_audit_rejects_an_unknown_judgment` | a mistyped judgment fails loudly |
| `test_reader_titles_from_corpus_headers` | the dashboard's titles: no subtitles, volume notes, or all-caps headers |

## What was done

- **Chose and analysed ten novels** for Phase 4 (`deep_analysis.py`): a
  profile of each against the corpus, cross-novel fingerprint and survival
  figures, and final figures for all three views (90 files in
  `reports/figures/phase4/`).
- **Wrote ten case studies** (`docs/case_studies.md`), each checked against
  the text at its densest flashback cluster and its fastest scene.
- **Audited the flashback and flash-forward detectors by hand**: 75 items,
  three confidence tiers, strict and lenient scores, error types.
- **Tested the pace trend** (`analyze_pace.py`): six other measurements of
  pace, partial correlations, a regression with five controls, a bootstrap
  interval, and leave-one-decade-out.
- **Added narration-only story time** to the data layer.
- **Wrote the methodology document** (`docs/methodology.md`): approach and
  rationale, each detection method with its measured precision and
  limitations, the corpus analyses and how far to trust them, how to read
  and check a figure, how to reproduce, and recommendations.
- **Redesigned the dashboard** to Apple's Human Interface Guidelines (toolbar, segmented controls, grouped sidebar, large title, cards, loading state) and put the audit's caveats in its notes.
- **Cleaned up the code** (lint, a config, two dead variables, one
  ad hoc analysis made a script) and added 10 tests; all 75 pass.

## Decisions made

- **Ten novels, the SOW's maximum.** The nine-novel publication set
  already carried this project's findings; *Pride and Prejudice* was
  added for the 1810s, for free indirect discourse, and because it is the
  novel readers will most want to check the method against. The open item
  from Weeks 11-12 (Dr. Ross choosing the set) stands: the case studies
  are easy to swap.
- **Percentiles, not raw rates, in the profiles.** A reader can't know
  whether 2.2 flashbacks per 10k words is many. A percentile says so at
  once.
- **Audit by confidence tier, not overall.** A single precision figure
  would have hidden the useful fact, that confidence tracks precision.
- **Strict and lenient scores, both reported.** Whether "what had
  happened" is a flashback depends on whether one wants Genette's
  "repeating analepsis" or a shift of narrative time. The audit records
  the distinction instead of settling it silently.
- **Flash-forwards kept in the views, labelled as candidates.** Removing
  them would hide the detector's output. Leaving them unlabelled would
  mislead. The dashboard now gives the audit's figure.
- **The pace trend restated, not withdrawn.** It holds under every
  measurement but one decade's removal, so it is reported as a
  late-century acceleration, with the dependence stated.
- **The comparison is static.** The cross-novel fingerprint is a figure in
  the report and the case studies, not a dashboard view: the
  side-by-side comparative view stays dropped, as agreed in Weeks 11-12.

## Current state vs. SOW

| Phase 4 duty | Status |
|---|---|
| Run the full pipeline on 5-10 representative novels | **Done**: 10 novels, 7 decades, 6 women and 4 men, 10 narrative forms |
| Generate final visualizations for each | **Done**: 3 views × SVG/PDF/PNG, plus fingerprint and survival figures |
| Methodology: approach overview (heuristics, not ML: why) | **Drafted** (§1) |
| Methodology: each detection method and its limitations | **Drafted** (§2), with measured precision for cues and flashbacks |
| Methodology: how to reproduce results | **Drafted** (§5) |
| Methodology: recommendations for future work | **Drafted** (§6) |
| Code cleanup, basic testing, clean README | **Cleanup and tests done**; README updated, final pass in Week 15 |

| Phase 4 deliverable | Status |
|---|---|
| 5-10 fully analysed novels with final visualizations | **Done** |
| Methodology documentation (markdown or PDF) | **Complete draft** (markdown); PDF and Dr. Ross's review in Week 15 |
| Clean, documented codebase with README | **Done**, final README pass in Week 15 |

| SOW success criterion | Status |
|---|---|
| HUM19UK corpus preprocessed and stored | **Met** |
| Engine detects at least 4 feature types | **Met** |
| Output structured and reproducible for any novel | **Met** |
| At least 3 visualization types implemented and working | **Met** |
| Interactive dashboard can display visualizations for any novel | **Met** |
| 5-10 novels with complete, publication-quality outputs | **Met**: 10 novels, figures and analysis |
| Code documented and reproducible from scratch | **Met** |
| Methodology document explains approach, limitations, future extensions | **Met in draft**; final in Week 15 |

## Findings

Numbers come from `reports/data/deep_analysis.json`,
`reports/data/flashback_audit.csv`, `reports/data/pace_trend.json`, and
`reports/data/pace_by_novel.csv`, all generated on the Weeks 11-12 corpus
(no re-run of the engine was needed this period).

### 1. The confidence score means what it says, for flashbacks

![The flashback audit](figures/weeks-13-14/flashback_audit.png)

| | Correct / judged | Precision (Wilson 95% CI) | Lenient |
|---|---|---|---|
| flashbacks, confidence 0.6 | 7 / 28 | 25% (13-43%) | 43% |
| flashbacks, confidence 0.8 | 8 / 18 | 44% (25-66%) | 78% |
| flashbacks, confidence 1.0 | 10 / 14 | **71%** (45-88%) | 86% |
| flashbacks ≥ 0.8 (the views' default) | 18 / 32 | 56% (39-72%) | 81% |
| flash-forwards, all tiers | **1 / 15** | **7%** (1-30%) | 7% |

**Flashbacks.**
- **The confidence score works.** Precision rises with confidence, as
  the score's design intends. The cue signal does most of the work: 56%
  of detections with a cue are correct against 25% without one.
- **The 0.6 tier is mostly grammar, not analepsis.** The Weeks 5-6 rule,
  "treat 0.6 as density and 0.8 and up as events", was a judgment made
  from reading a handful. It now has a measurement behind it.

The errors fall into named patterns:

| Error type | Count | Example |
|---|---|---|
| passing back-reference | 13 | "I was much excited by what had happened" |
| subordinate clause | 9 | "the sparkling Algéra that Mr. James had sent" |
| sequence | 5 | "when he had deposited his burden" |
| conditional | 3 | "if he had been wavering" |
| other | 5 | resultative state, generic, backshift, metanarrative |

The correct ones are what a reader would call flashbacks:
- Oke's account of how "he had first known her when they were children";
- old Captain's Crimean story;
- Lady Audley "in that retrospective revery";
- the frame of *A Phantom Lover*, "You remember, three years ago".

**Flash-forwards do not work.** 14 of 15 detections are not prolepses:

| What it really was | Count | Example |
|---|---|---|
| conditional | 5 | "it would vex me" |
| plan or expectation, narrated in order | 5 | "whether he would take a walk with me the next afternoon" |
| modal | 2 | "I wish you wouldn't squeeze so" |
| habitual "would" | 1 | "which she would trifle over for hours" |
| a forward jump narrated in order | 1 | "The next day at three o'clock" |

The only real one is Braddon's narrator: the letter "would one day come to
be a link in that terrible chain of evidence". The cause is the one Weeks
7-8 flagged, that "would" has three meanings and tags can't separate them.
The audit puts a number on it. Two consequences follow:
- **Reading the outputs.** Every flash-forward count in this project,
  including the Weeks 7-8 flash-forward trend (which did not survive
  correction anyway), is a count of "would", not of prolepsis.
- **Future work.** A dependency-parse rule for "would" is now the first
  recommendation in the methodology (§6). It would fix the flash-forward
  detector and add habitual "would" to iterative narration at the same
  time.

### 2. The pace trend is a late-century acceleration

![Pace across the century](figures/weeks-13-14/pace_trend.png)

The Weeks 11-12 result, recomputed by script, is unchanged: median scene
pace rises with year, ρ = +0.34 (bootstrap 95% CI +0.13 to +0.52), p =
0.002, in the 82 novels with at least 3 timed scenes. Against the things
that could produce it:

![The trend under other measurements](figures/weeks-13-14/pace_robustness.png)

| Test | ρ (or ratio) | p |
|---|---|---|
| pooled pace (all timed days / all timed words) | +0.28 | 0.01 |
| cues in narration only (speech left out) | +0.32 | 0.004 |
| jump cues only (no dates) | +0.23 | 0.04 |
| at least 5 / 10 timed scenes | +0.31 / +0.27 | 0.007 / 0.03 |
| partial, sentence length | +0.31 | 0.004 |
| partial, scene length | +0.36 | 0.001 |
| partial, first-person narration | +0.32 | 0.004 |
| partial, dialogue share | +0.36 | 0.001 |
| partial, all four | +0.36 | 0.001 |
| regression on log pace, five controls (incl. gender) | **×1.11 per decade** (1.03-1.20) | 0.007 |
| leave out one decade: range | +0.19 to +0.42 | max 0.12 |

**What holds.**
- **Not speech.** Characters' talk about other times does not produce the
  trend: narration-only cues keep it.
- **Not style.** Sentence length, scene length, narrative person, and
  dialogue don't explain it either, and author gender has no effect on
  pace (ratio 1.01, p = 0.96).
- **Not dates alone.** Dates by themselves time too few scenes to test
  (8 novels), but jump cues alone show the same direction.

**Why it is restated.** Leaving out the 1890s drops ρ to +0.19 (p = 0.12).
Leaving out any other decade keeps it at p ≤ 0.02. The decade medians
tell the same story:

| Period | Median pace (story days per 1,000 words) |
|---|---|
| 1800s-1830s | 0.40-0.63 |
| 1840s-1880s | 0.46-1.05, without a clear direction |
| 1890s | 1.18 |

The 1890s also hold three of the corpus's four fastest novels (the
other is *Barry Lyndon*): *The Island of Doctor Moreau* (30), *The Sign of the Four* (18),
and *The Diary of a Nobody* (3.9). The finding is better stated as a
**late-century acceleration**: the decade of the detective story, the
scientific romance, and the diary novel tells more story per word. It is
not a century-long trend. That still fits the other late-century
signals: "suddenly", sequence words, and clock time all rise.

### 3. How a novel holds its past decides whether its flashbacks survive

The survival figure above sharpens the project's central result. The
corpus-level finding (Weeks 7-8) was that most flashbacks visible at word
scale wash out at scene scale. The ten novels show that how *much* washes
out is a property of the novel's form:

| Novel | High-confidence flashbacks surviving at scene scale | How it holds its past |
|---|---|---|
| *Lady Audley's Secret* | 11 / 24 | gathered: the confession |
| *Pride and Prejudice* | 9 / 26 | gathered: Darcy's letter, reread |
| *Wuthering Heights* | 1 / 13 | pervasive: Nelly's whole telling |
| *Fleetwood* | 1 / 31 | pervasive: the memoirist "recollected" in almost every scene |
| *The Diary of a Nobody* | 0 / 4 | local: brief looks back inside dated entries |

![Pride and Prejudice: flashback map](figures/weeks-13-14/1813_flashbacks.png)

In *Pride and Prejudice* the map finds the novel's turning point on its
own. Seven high-confidence flashbacks fall between 52% and 53% of the
novel, all still visible at scene scale:
- "she began his account of what had happened at Netherfield";
- "as she recalled his very words";
- "She remembered that he had boasted of having no fear of seeing Mr.
  Darcy".

This is Elizabeth's rereading of Darcy's letter: a character revising her
past judgments, gathered into one scene.

*Fleetwood* is the inverse, and one of the five paginated novels. Its
densest cluster can be cited as the SOW imagined, "Volume I, pp.
161-230", yet only 1 of its 31 high-confidence flashbacks stands out
against its chapter. When the whole telling looks back, no single return
is unusual.

![Fleetwood: flashback map](figures/weeks-13-14/1805_flashbacks.png)

The washout figure, which Weeks 7-8 framed as a methodological warning
(choose the scale, and you choose the result), is also a measure of
narrative form: of *diffused* against *gathered* retrospection.

### 4. Fastest scenes are where to check the method first

Each novel's fastest scene was read in the text. The fastest scene is
where a single cue carries the most story time, so an error there
distorts the pace plot most.

| Novel | Fastest scene's cue | Story time? |
|---|---|---|
| *Fleetwood* | "about twelve months after the death of my father" | yes, summary |
| *Wuthering Heights* | "two years after" (Heathcliff's childhood) | yes, summary |
| *Lady Audley's Secret* (2nd) | "three years had passed" (the confession) | yes, summary |
| *Pride and Prejudice* | Lady Catherine invites them "to come to Hunsford again next year" | no: invitation |
| *Black Beauty* | "he'd be worth twenty pounds next spring" | no: prediction in speech |
| *Red as a Rose is She* | "afraid of going out shooting next year" | no: speech |
| *Lady Audley's Secret* | a book inscription "dated five years later" | no: document |
| *Dracula* | old Swales's tombstones: "drowned off Cape Farewell a year later" | no: inscription |

The narration-only option catches the cases in quotation. It cannot catch
an invitation reported in narration or an inscription described by the
narrator. The methodology (§4.3 and §6) now states this weakness and the
narrow rule that would fix it, and recommends reading the pace plot's
peaks with the hover open. The trend in Finding 2 survives narration-only
cues and the median (which resists single peaks), so it is not built on
these.

### 5. Ten forms, ten fingerprints

The case studies (`docs/case_studies.md`) give each novel's full reading.
In brief:

| Novel | What the measures show |
|---|---|
| *Red as a Rose is She* | Broughton's present tense removes the grammar of retrospection: no high-confidence flashbacks, and the slowest pace in the set (0.23). |
| *Alice* | Dream time has no calendar: 1 of 12 scenes states any time, and that one is the Footman's "next day, maybe". |
| *A Phantom Lover* | A tale that is all recollection never says "remembered" (2nd percentile). Its past returns as an event, "suddenly" (99th). |
| *Black Beauty* | A horse's life as routine and next days: 98th percentile for iterative cues, 94th for forward jumps. |
| *Dracula* | Dated documents written close to the events. None of its 12 high-confidence flashbacks survives at its "paragraph" scale, whose blocks are plausibly whole entries. |

## Limitations to carry into the final methodology

- **One annotator, 75 items.** The flashback precision intervals are wide,
  and recall is unmeasured.
- **The flash-forward detector has 7% precision.** Its counts appear in
  earlier reports and in the views; they are now labelled as candidates.
- **Jump cues count where they occur**: in invitations, predictions,
  inscriptions, and talk. Narration-only reduces this but doesn't remove
  it.
- **The pace trend depends on the 1890s.**
- **Three decades are missing from the ten-novel set** (1820s, 1830s,
  1850s).
- **Earlier limitations stand**: heuristic detections, coarse scenes in
  most novels, no genre control in the gender analysis, lexical iteration
  only.

## Open items / needs supervisor input

- **The methodology draft, for review.** Dr. Ross's reading before the
  Week 15 final, especially of §1 (the case for heuristics) and §6 (what
  to recommend), and whether she wants a PDF as well as the markdown.
- **The ten novels.** Proposed in Weeks 11-12 and now analysed. If Dr.
  Ross would rather have a novel from the 1820s, 1830s, or 1850s, one
  regenerates in minutes.
- **Strict or lenient?** Whether a passing back-reference ("what had
  happened") should count as a flashback is a narratological call (it is
  Genette's repeating analepsis). Both scores are reported until she
  decides.
- **The gender paper section and genre coding** (carried forward): the
  analysis is ready to write up when Dr. Ross agrees, and genre coding
  is still its first addition.
- **Carried forward from Weeks 9-10:** the three borderline apparatus
  cases.

## How to reproduce

```bash
# on the Weeks 11-12 corpus (no engine re-run needed)
python -m src.analyze_temporal_corpus        # reports/data/temporal_*
python -m src.analyze_gender_time            # reports/data/gender_time*
python -m src.analyze_pace                   # reports/data/pace_*, figures/weeks-13-14/pace_*
python -m src.deep_analysis                  # profiles, audit scores, figures/phase4/ (~10 min with export)
python -m src.deep_analysis --no-export      # the same without the 90 static exports (~1 min)
pytest tests/                                # 75 tests
python -m ruff check src tests
```

`python -m src.deep_analysis --audit-sample` re-draws the audit sample and
**overwrites the judgments**, so run it only to start a new audit.

## Next steps (Week 15)

- **Final methodology document**, revised after Dr. Ross's review, with a
  PDF export.
- **Final README**: a clean top-level guide (what the project is, how to
  run it, where everything is) in place of the phase-by-phase history,
  which the reports already hold.
- **A final report** (`reports/week-15.md`) closing the SOW: deliverables
  against success criteria, and what was handed over.
- **If time allows:** the "would" rule from methodology §6, tested on the
  audit's 75 items before any full re-run.
