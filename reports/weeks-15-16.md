# Weeks 15-16 — Every decade covered, *Pride and Prejudice* in depth, the final documents

**Period:** Weeks 15-16 (2026-12-08 to 2026-12-21); report filed 2026-12-22
**SOW phase:** Phase 4 — Deep Analysis & Documentation (Weeks 13-15) — **complete**. Week 16 carries the supervisor meeting's additions and prepares for the supplemental corpus (SOW Draft 1, January 2027).

## Summary

The SOW's fifteen weeks end here. Phase 4's last deliverables are final:
- the methodology document;
- the case studies;
- a clean README;
- a codebase with 87 tests.

The Weeks 13-14 supervisor meeting added four items, and each is done:

| From the meeting | What was done |
|---|---|
| "in depth analysis of the missing [decades] … 1830s *Oliver Twist*; 1820s *The Last Man* (1826); 1850s *Westward Ho!* (1855)" | The three novels are fully analysed, audited, and written up. **The deep-analysis set now has 13 novels, one or more from every decade of the century.** |
| "*Pride and Prejudice*" | An in-depth study, [`docs/pride_and_prejudice.md`](../docs/pride_and_prejudice.md): the novel's whole calendar rebuilt by hand from its own dates, and the engine measured against it. |
| "direct link to pdf instead of db data" | **Every mark in the dashboard now leads back to the text.** Hovering still shows the database's values. Clicking shows the sentence the mark came from, in its paragraph, with the cue words marked, its chapter, and its original page where the pagination is reliable. A link opens the whole chapter at that sentence, and that page saves as a PDF. A human can now check any detection against the novel in two clicks. The documents are also PDFs now, with direct links to every figure. |
| "no gender thing needed (really complex problem)" | The gender analysis is archived: no further work or claims, and its open items are closed. Its code stays, because its per-novel table supplies narration measures the other analyses use. |

Two findings from the new work change what the project can claim:
- **First recall measurement: the flashback detector finds 1 of 22 of
  *Pride and Prejudice*'s dated looks back.** Austen's characters say
  "when he went to town last November" and "we have not met since the 26th
  of November". There is no past perfect for the detector to read. Its
  precision is real (70% at confidence 1.0, now over 102 judged items),
  but it sees one kind of retrospection, the narrator's past perfect, not
  all of it.
- ***Westward Ho!* shows a narrator's prolepses misread as elapsed time.**
  "Even thirty years after, when old, worn out" adds thirty years to a
  scene, so the engine states over 160 years for a story of about 13.
  The flash-forward detector, which listens for "would", misses every one
  of these real flash-forwards.

## Timeline

```mermaid
gantt
    title SOW timeline (start 2026-09-01) -- today: 2026-12-22
    dateFormat YYYY-MM-DD
    axisFormat %b %d
    section Phase 1 (Wks 1-3)
    Corpus pipeline + full ingestion :done, p1, 2026-09-01, 21d
    section Phase 2 (Wks 4-9)
    Engine, granularity, full run :done, p2, 2026-09-22, 35d
    Taxonomy, apparatus, paragraph study :done, p2d, 2026-10-27, 14d
    section Phase 3 (Wks 8-12)
    Dashboard, three views, publication set :done, p3, 2026-10-20, 35d
    section Phase 4 (Wks 13-15)
    Ten novels, flashback audit, methodology draft :done, p4a, 2026-11-24, 14d
    Three decades added, audit round 2 :done, p4b, 2026-12-08, 7d
    Pride and Prejudice in depth :done, p4c, 2026-12-08, 7d
    Final documents, PDFs, README :done, p4d, 2026-12-11, 7d
    section Beyond the SOW
    Supplemental corpus readiness :done, s1, 2026-12-15, 7d
    Supplemental novels from Dr. Ross :s2, 2027-01-04, 14d
```

## Architecture & Code

### Repository structure and commit history

```mermaid
flowchart LR
    A["github.com/PRADEEPERIYASAMY/narrative-time-viz"] --> B["src/ pipeline,<br/>temporal/ engine,<br/>viz/ + dashboard"]
    A --> P4["deep_analysis.py (13 novels)<br/>pride_and_prejudice.py<br/>build_docs.py<br/>import_supplemental.py"]
    A --> DOC["docs/<br/>methodology, case studies,<br/>P&amp;P study, figure index,<br/>corpus notes, pdf/"]
    A --> D["tests/<br/>87 tests"]
    A --> E["reports/<br/>reports, data, figures"]
    B -.regenerates.-> F[("data/processed/corpus.db<br/>not committed")]
```

Commits 1-61 cover Phases 1-3 and the first half of Phase 4. This period
adds:

| # | Commit | What it added |
|---|---|---|
| 62 | `perf: batch static exports in one browser session` | `src/export_figures.py` |
| 63 | `feat: three novels for the missing decades, audit round 2` | `src/deep_analysis.py`, `reports/data/flashback_audit.csv`, `reports/data/deep_analysis*` |
| 64 | `feat: final figures for 13 novels, with readers' titles` | `src/viz/data.py`, `src/viz/timeline.py`, `src/viz/pace.py`, `src/viz/flashback_map.py`, `reports/figures/phase4/` |
| 65 | `feat: Pride and Prejudice in depth` | `src/pride_and_prejudice.py`, `reports/data/pp_calendar.csv`, `reports/data/pride_and_prejudice.json`, `reports/data/pp_chapters.csv` |
| 66 | `feat: prepare supplemental novels from Project Gutenberg` | `src/import_supplemental.py` |
| 67 | `feat: PDF documents with direct links, and a figure index` | `src/build_docs.py`, `ruff.toml` |
| 68 | `test: Weeks 15-16 tests` | `tests/test_supplemental.py`, `tests/test_phase4.py` |
| 69 | `docs: final methodology, 13 case studies, P&P study, PDFs` | `docs/` |
| 70 | `docs: biweekly progress report for Weeks 15-16` | `reports/weeks-15-16.md`, `reports/figures/weeks-15-16/` |
| 71 | `docs: final README` | `README.md` |
| 72 | `feat: every mark leads back to its sentence in the text` | `src/viz/data.py`, `src/viz/reader.py`, `src/viz/style.py`, `src/viz/timeline.py`, `src/viz/pace.py`, `src/viz/flashback_map.py`, `src/dashboard.py`, `src/assets/dashboard.css`, `src/assets/source_panel.js` |
| 73 | `test: back-to-the-text tests` | `tests/test_source.py` |
| 74 | `docs: back to the text in the report, methodology, README, PDFs` | `reports/weeks-15-16.md`, `reports/figures/weeks-15-16/`, `docs/methodology.md`, `docs/pdf/`, `README.md` |

### Thirteen novels: every decade

![Temporal fingerprints of the thirteen novels](figures/weeks-15-16/deep_fingerprint.png)

| Decade | Novel | How it tells time |
|---|---|---|
| 1800s | *Fleetwood* (Godwin) | first-person memoir |
| 1810s | *Pride and Prejudice* (Austen) | free indirect discourse, letters |
| **1820s** | ***The Last Man* (M. Shelley)** | **first person from the future: a prophecy of the 2090s** |
| **1830s** | ***Oliver Twist* (Dickens)** | **third-person omniscience, in monthly serial parts** |
| 1840s | *Wuthering Heights* (E. Brontë) | nested frame |
| **1850s** | ***Westward Ho!* (Kingsley)** | **historical romance of the 1570s-80s, with a narrator in 1855** |
| 1860s | *Lady Audley's Secret* (Braddon); *Alice* (Carroll) | sensation plot; dream fantasy |
| 1870s | *Red as a Rose is She* (Broughton); *Black Beauty* (Sewell) | present tense; animal autobiography |
| 1880s | *A Phantom Lover* (Vernon Lee) | supernatural tale |
| 1890s | *The Diary of a Nobody* (Grossmith); *Dracula* (Stoker) | comic diary; documents |

The SOW asks for 5-10 novels. The three beyond ten were the supervisor's
request, and are recorded as such in the code and the methodology. Each
of the three went through the same process as the first ten:
- a corpus profile;
- final figures for all three views (27 new files);
- a round of the hand audit;
- a case study checked against the text at its extreme points.

### The flashback audit, round 2

The audit is now drawn in fixed **rounds** (`AUDIT_ROUNDS` in
`deep_analysis.py`):
- seed 1897 for the first ten novels (Weeks 13-14);
- seed 1826 for the three added novels.

Adding novels therefore never changes an earlier round's sample. Round 1
was redrawn and checked to reproduce exactly the 75 items already judged.

A new option, `--audit-extend`, draws only the rounds a file doesn't hold
yet, keeping every judgment. It added 27 items (21 flashbacks, 6
flash-forwards), which were judged by the same criteria as round 1.

### *Pride and Prejudice* in depth (`pride_and_prejudice.py`)

```mermaid
flowchart LR
    T["58 sentences naming a date,<br/>holiday, month, or season"] --> H["hand-coded:<br/>present / past / future / generic<br/>+ story month"]
    H --> CAL[("pp_calendar.csv")]
    CAL --> L["the story's present,<br/>chapter by chapter"]
    DB[("corpus.db")] --> E["engine: labels, story time,<br/>flashbacks, flash-forwards"]
    L --> Q1["story time:<br/>engine vs. calendar"]
    E --> Q1
    CAL --> Q2["recall: looks back/forward<br/>found by the detectors"]
    E --> Q2
    L --> Q3["reach: how far<br/>each look goes"]
```

Every sentence of the novel that names a date, a holiday, a month, or a
season was found and read, and each was hand-coded:
- **present** (15), **past** (22), **future** (18), or **generic** (3);
- with the story month it names, counted from 1 September of the novel's
  first year. The text never names a year.

The coding (`reports/data/pp_calendar.csv`) is a small gold standard of
one novel's time. Any future version of the engine can be re-scored
against it by running the same script.

### Back to the text: every mark leads to its sentence (`viz/data.py`, `viz/reader.py`)

The meeting's "direct link to pdf instead of db data" asked for each data
point to lead to its place in the novel, as well as its database values,
so that a person can verify it. Before, every hover showed only what the
database held: a confidence, a cue, the first 180 characters of a
sentence. Now both are there.

![A clicked flashback, back in the text](figures/weeks-15-16/dashboard_source.png)

| Where | What it shows |
|---|---|
| **Hover** (unchanged) | the database's values, plus a grey hint to click the mark (a hover label vanishes with the cursor, so the hint names the mark, and marks pick up the cursor from 20 px away) |
| **Click → source panel**, under the chart, which scrolls into view | the sentence in its **paragraph** (or, in the 27 novels whose transcription lost its paragraphs, a window of five sentences either side, labelled "passage"), never crossing a chapter boundary; the sentence highlighted and its **cue words** marked; the **chapter**, the **sentence's number in the chapter**, the **paragraph's number**, the **original page** where pagination is reliable, and the position in the novel |
| **"Open the chapter at this sentence"** | a reading page (`/read/<novel>?s=<sentence>`) with the whole chapter in paragraphs, every sentence numbered, the target highlighted and centred, previous/next chapter, and **Save as PDF** |

![The reading page](figures/weeks-15-16/reader_page.png)

Every kind of mark carries its reference:
- **events** (flashbacks, flash-forwards, jumps, dates) lead to their own
  sentence;
- **scenes, story-time dots, and pace steps** lead to the first sentence
  whose date or quantified cue gave the scene its story time, with all of
  that scene's cues listed. A scene that states none opens its chapter.

The design records the sentence in each mark (`customdata`), so nothing
is recomputed on a click. The context comes straight from the database's
own offsets: each sentence's place in the cleaned text, its chapter, and
its page.

Checked in the browser on four marks:
- a *Pride and Prejudice* flashback (chapter 36, "recalled", in Elizabeth's
  rereading of Darcy's letter);
- a *Fleetwood* date (original page 82, paragraph 46);
- a *Lady Audley's Secret* paragraph;
- a *Lady Audley's Secret* pace step.

The last one shows at once what the click is for. That scene's story time
comes from "he had married a second wife three months after his
fifty-fifth birthday": backstory, not time passing in the scene. That kind
of error took a database query to find before. Now it takes a click.

### The documents, as PDFs with direct links (`build_docs.py`)


Alongside the dashboard, the written results also open without the
database or the code. `build_docs.py`:
- writes [`docs/figures.md`](../docs/figures.md), an index linking each of
  the 13 novels' final figures as PDF, SVG, and PNG, plus every study
  figure;
- renders the methodology, the case studies, the *Pride and Prejudice*
  study, and the index as PDFs in `docs/pdf/`. Diagrams are drawn,
  images embedded, and every relative link rewritten to its direct GitHub
  address, so a PDF that is emailed or downloaded on its own still links
  to every figure.

The case studies now head each novel with direct links to its three PDF
figures.

### Faster, sturdier static export

The first run of this period's exports hung on a stalled browser after
three files. Each figure was rendered by its own `write_image` call.
`export_figures.export_many` now renders every view of every novel in one
batch (`plotly.io.write_images`), in one browser session. The 117 final
files were re-exported this way. The figures' titles now use the
reader's title ("Oliver Twist … (Charles Dickens, 1837)") rather than the
corpus's all-caps header, as the dashboard already did.

### Ready for the supplemental corpus (`import_supplemental.py`)

SOW Draft 1 adds 10-20 supplemental novels: eighteenth-century novels,
modernists, and one or two American novels, to be chosen by Dr. Ross and
shared in early January 2027. Most will come from Project Gutenberg.
`import_supplemental.py` makes such a file readable by the existing
pipeline:
- **Header.** It writes the corpus's header (title, author, date, source).
- **Licence.** It removes the Gutenberg licence.
- **Front matter.** It cuts the front matter and prints it to be read
  before the file is trusted, following the Weeks 9-10 rule for apparatus.
  A contents list repeats the chapter headings, so the novel is taken to
  start at the first heading followed by 200 words of prose.
- **Where it goes.** The file goes to `data/raw/_supplemental/`, which the
  pipeline skips, so the 91-novel results don't change until the texts are
  ingested on purpose.

What it can't do yet is deliberate: ingesting under a corpus label, so
corpus statistics stay HUM19UK-only, is a schema decision best made with
the real texts in hand.

### Test coverage

12 new tests this period, and one updated, for 87 in the suite:

| Phase | Tests |
|---|---|
| Phase 1 | 9 |
| Phase 2 | 48 |
| Phase 3 | 8 |
| Phase 4 | 11 |
| Weeks 15-16 | 11 |

All pass, and lint is clean. The new tests:

| Test | Verifies |
|---|---|
| `test_the_novel_starts_after_the_contents_list` | a Gutenberg file's licence, title page, contents, and preface are cut; the novel starts at chapter I |
| `test_imported_file_reads_like_a_corpus_novel` | the prepared file parses with its title, author, year, and chapters; re-importing replaces its manifest row |
| `test_a_text_without_headings_is_kept_whole` | no heading, nothing cut |
| `test_present_is_interpolated_between_hand_coded_anchors` | the calendar's present between and beyond its anchors |
| `test_present_line_keeps_the_latest_anchor_per_chapter` | one present per chapter; looks back don't move it |
| `test_audit_rounds_cover_the_set_once` | every deep-analysis novel is audited in exactly one round |
| `test_deep_set_meets_the_sow` (updated) | 5-13 novels; every decade of the century represented |
| `test_a_reference_round_trips` | a mark's sentence reference; a scene's first cue sentence, or its chapter |
| `test_cue_words_are_marked_in_the_sentence` | cue phrases found in the sentence, any case, any spacing |
| `test_the_sentence_comes_back_in_its_paragraph` | the paragraph only; its number, the chapter, the sentence's place in it, the original page |
| `test_without_paragraphs_a_window_that_stays_in_the_chapter` | a passage window, never across a chapter boundary |
| `test_the_reading_page_shows_the_chapter_and_marks_the_sentence` | the chapter in paragraphs, the target and its cue marked, previous/next chapter, Save as PDF |
| `test_the_reading_page_escapes_the_text` | novel text can never inject markup into the page |

## What was done

- **Added the three missing decades** to the deep analysis: *The Last
  Man*, *Oliver Twist*, and *Westward Ho!*. Each has a profile, final
  figures, a second audit round (27 items judged), and a case study.
- **Studied *Pride and Prejudice* in depth**: hand-coded all 58 dated
  sentences, rebuilt the story calendar, and measured the engine's story
  time, recall, and reach against it.
- **Linked every mark in the dashboard back to its sentence in the
  novel**: a source panel on click (paragraph, chapter, page, cue words)
  and a reading page for the chapter, with Save as PDF.
- **Made every written result readable without the database**: a figure index
  with direct links, PDFs of every document, direct GitHub links in the
  PDFs, and PDF links at the head of each case study.
- **Archived the gender analysis**, as agreed at the meeting.
- **Finalized the methodology**, adding:
  - the full audit (102 items);
  - the first recall measurement;
  - two new limitations from the new novels: future years, and a
    narrator's prolepses read as duration;
  - recommendations re-ranked by what the new evidence shows.
- **Rewrote the README** as a short guide. The corpus and design notes
  moved, unchanged, to `docs/corpus.md`.
- **Made static export faster and sturdier**, and gave the figures
  readers' titles.
- **Prepared the supplemental-corpus path** (`import_supplemental.py`).
- **Added 12 tests** and updated one; all 87 pass, and lint is clean.

## Decisions made

- **The text, not a scanned page.** HUM19UK holds plain text, not images
  of the original editions, and only 5 of its novels have reliable page
  numbers. So a mark links to the sentence in the corpus text, and gives
  the original page number where it is known, rather than to a page scan
  that doesn't exist. The reading page prints and saves as a PDF, with the
  highlight kept, for anyone who needs a copy.
- **Both the data and the text.** The hover keeps the database's values,
  and the click adds the text. Verification means comparing the two, so
  neither replaces the other.

- **Thirteen novels, not ten.** The supervisor asked for the three missing
  decades, and they were added rather than swapped in. The ten already
  carried findings, and swapping would have lost them. The SOW's range
  (5-10) is noted as exceeded at the supervisor's request.
- **Audit rounds with their own seeds.** Adding novels to a single
  sample would have redrawn it and discarded the first round's judgments.
  Per-round seeds keep each round reproducible and every judgment valid.
- **Recall measured on dated references.** Every *Pride and Prejudice*
  sentence naming a date, holiday, month, or season was coded, not a
  sample. That makes it a complete set for one class of reference.
  Undated retrospection was not coded, and the study says so: recall for
  the narrator's past-perfect analepsis remains unmeasured.
- **Story months, not calendar years.** The novel never names a year, so
  the calendar is in "year 1" and "year 2" from Michaelmas. Assuming a
  year would have imported a scholarly chronology the text doesn't give.
- **Links to GitHub in the PDFs.** A PDF sent by email has no folder
  around it, so relative links would break. The repository is public, and
  GitHub opens PDFs in the browser.
- **The gender analysis archived, not deleted.** Its code, data, and
  report sections stay as a record. Its per-novel table also feeds the
  pace and deep analyses (first-person narration, dialogue share).
- **The supplemental path stops short of ingestion.** How supplemental
  novels sit beside HUM19UK in the database (a corpus label; which
  statistics include them) is best decided with the actual texts.

## Current state vs. SOW

| Phase 4 duty | Status |
|---|---|
| Run the full pipeline on 5-10 representative novels | **Done**: 13 novels, every decade (three at the supervisor's request) |
| Generate final visualizations for each | **Done**: 117 files (13 × 3 views × SVG/PDF/PNG), indexed with direct links |
| Methodology: approach overview (heuristics, not ML: why) | **Done** |
| Methodology: each detection method and its limitations | **Done**, with measured precision (102 items) and recall (*Pride and Prejudice*) |
| Methodology: how to reproduce results | **Done** |
| Methodology: recommendations for future work | **Done**, re-ranked on the new evidence |
| Code cleanup, basic testing, clean README | **Done**: 87 tests, lint clean, README rewritten |

| Phase 4 deliverable | Status |
|---|---|
| 5-10 fully analyzed novels with final visualizations | **Done** (13) |
| Methodology documentation (markdown or PDF) | **Done**, both |
| Clean, documented codebase with README | **Done** |

| SOW success criterion | Status |
|---|---|
| HUM19UK corpus preprocessed and stored | **Met** |
| Engine detects at least 4 feature types | **Met** |
| Output structured and reproducible for any novel | **Met** |
| At least 3 visualization types implemented and working | **Met** |
| Interactive dashboard can display visualizations for any novel | **Met** |
| 5-10 novels with complete, publication-quality outputs | **Met** (13) |
| Code documented and reproducible from scratch | **Met** |
| Methodology document explains approach, limitations, future extensions | **Met** |
| Supplemental corpus, 10-20 novels (SOW Draft 1 only) | **Ready to receive**; the texts are due in January 2027 |

Every success criterion of the SOW is met. The only open item belongs to
Draft 1 and waits on the supplemental texts.

## Findings

Numbers come from `reports/data/deep_analysis.json`,
`reports/data/flashback_audit.csv`, `reports/data/pride_and_prejudice.json`,
and `reports/data/pp_calendar.csv`, all on the Weeks 11-12 corpus (no
re-run of the engine was needed).

### 1. *Pride and Prejudice*: the story's year, and where it passes

![The story calendar of Pride and Prejudice](figures/weeks-15-16/pp_calendar.png)

- **The dated present runs from 18 November, year 1 (ch. 13), to 2
  August, year 2 (ch. 49): 8.5 months, about 258 days.** The novel opens
  before Michaelmas, and its last twelve chapters are never dated: they
  only look forward, to "the first of September", Michaelmas, and
  "Pemberley at Christmas". The story spans about fifteen months.
- **Volume II carries the year.** Its 28% of the words cover about 7.8 of
  the 8.5 dated months:
  - Christmas, then "did January and February pass away" (ch. 27);
  - Hunsford at Easter;
  - "the second week in May";
  - the summer.

  Volumes I and III are told slowly: an autumn, and a summer.
- **The novel increasingly looks back on itself.**

| Volume | Looks back (hand-coded) | Flashbacks detected per 10k words |
|---|---|---|
| I | 3 | 18.8 |
| II | 7 | 24.9 |
| III | 12 | 28.0 |

  All 12 of Volume III's looks back reach events of Volumes I-II: the ball
  of 26 November, "a certain event of last November", "your feelings last
  April". The last volume re-reads the first two, as befits a novel first
  titled *First Impressions*. The detector's density rises with the hand
  coding, volume by volume.

### 2. The first recall measurement: the detector sees one kind of retrospection

| Hand-coded in *Pride and Prejudice* | Items | Found by the matching detector | At ≥ 0.8 |
|---|---|---|---|
| dated looks back → flashback detector | 22 | **1** | 0 |
| dated looks forward → flash-forward detector | 18 | **0** | 0 |

The flashback detector is built on the past perfect ("Sir William Lucas
had been formerly in trade"), and for that it finds real cases: its
precision at confidence 1.0 is 70%. Austen's dated looks back are
something else:
- 13 of the 22 are in characters' speech;
- they use the simple past or present perfect with an adverb doing the
  work: "when he went to town **last November**", "**we have not met
  since** the 26th of November", "your advice to me **last May**".

There is no past perfect to reverse, so the detector has nothing to fire
on. The looks forward are plans and hopes ("You are all to come to
Pemberley at Christmas"), and the flash-forward detector, built on
"would", never sees them.

The consequence for reading the views: **the flashback map shows the
narrator's past-perfect retrospection, not characters remembering aloud.**
The fix is a cue family, not a tense rule. "Last" or "since" + a month,
season, or holiday, and "N years ago", as retrospective cues would let the
cue signal fire. It is now the methodology's second recommendation, and
the calendar coding is ready to measure the gain.

### 3. Story time: a lower bound once one invitation is removed

![Pride and Prejudice chapter by chapter](figures/weeks-15-16/pp_chapters.png)

Across the dated stretch (chapters 14-49) the calendar has 258 days:

| Reading | Story days |
|---|---|
| the engine, all cues | 491 |
| the engine, narration only | 488 |
| the engine, without chapter 37's "next year" | **126** (49%) |

Chapter 37's "next year" is Lady Catherine's invitation to "come to
Hunsford again next year", reported in narration, so the narration-only
filter keeps it. Without it, the engine's figure is a true lower bound.
The half it misses is the summary Austen dates without a span:
- in chapters 25-27 the calendar moves 2.2 months and the engine states
  29 days;
- in chapters 39-42 it moves 2.5 months and the engine states 19.

"By the middle of June" is a position, not a duration.

### 4. The audit, round 2: the pattern holds

![The flashback audit](figures/weeks-15-16/flashback_audit.png)

| | Round 1 (10 novels) | Round 2 (3 novels) | Both rounds | Precision (95% CI) |
|---|---|---|---|---|
| flashbacks, confidence 0.6 | 7 / 28 | 4 / 9 | 11 / 37 | 30% (18-46%) |
| flashbacks, confidence 0.8 | 8 / 18 | 1 / 5 | 9 / 23 | 39% (22-59%) |
| flashbacks, confidence 1.0 | 10 / 14 | 4 / 6 | 14 / 20 | **70%** (48-86%) |
| flash-forwards, all tiers | 1 / 15 | 1 / 6 | 2 / 21 | **10%** (3-29%) |

What round 2 adds:
- **The ordering holds.** Confidence 1.0 is clearly more precise than
  0.6, and the cue signal carries the gain (53% of detections with a cue
  are correct, 30% without).
- **Precision varies by novel**, with the narrator's habits:
  - ***Oliver Twist*, 1 of 7**: Dickens uses the past perfect for comic
    precision ("where it had previously rested");
  - ***The Last Man*, 5 of 7**: a solitary retrospect;
  - ***Westward Ho!*, 3 of 6.**
- **The second real flash-forward was found for the wrong reason.** It is
  a narrator's glance at "next day" in *Westward Ho!*, flagged because of
  a "would" in the speech beside it.

### 5. The three new novels

![The Last Man: flashback map](figures/weeks-15-16/1826_flashbacks.png)

***The Last Man* (1826)**
- **A retrospect with almost no dialogue** (6th percentile): Verney writes
  alone, and the past perfect carries his account (74th percentile).
- **Its flashbacks gather at the very end** (8 high-confidence between 89%
  and 99%, 6 of them visible at scene scale). There the story catches up
  with its narrator, alone in Rome, looking back on "twenty-five long,
  weary days".
- **One limitation.** Only a novel set in the future exposes it: the
  engine finds "the year 2092" but not "in 2094".

![Oliver Twist: flashback map](figures/weeks-15-16/1837_flashbacks.png)

***Oliver Twist* (1837)**
- **The set's most typical novel**: no measure outside the 26th-57th
  percentiles.
- **Dickens tells forward** ("next morning", "next day", 25 times) and
  withholds the past. The flashback map finds exactly where it surfaces:
  - the dying pauper's secret, at 68%, visible at scene scale;
  - the revelation of Oliver's parentage, at 93-97%.
- **Its longest stated spans are honest summary**: "For the first six
  months after Oliver Twist was removed"; "Before three months had
  passed".

![Westward Ho!: pace and density](figures/weeks-15-16/1855_pace.png)

***Westward Ho!* (1855)** misleads two detectors in instructive ways:
- **"In those days" reads as a flashback.** It is the commonest
  high-confidence cue, but it marks the Victorian narrator's distance
  from the 1580s, not a return to the past within the story. Spread
  through the book, these detections wash out: 5 of 38 survive at scene
  scale.
- **The narrator's prolepses read as elapsed time.** "Even thirty years
  after, when old, worn out", "fifty years had elapsed", and
  counterfactual asides make the engine state 59,186 story days (over 160
  years) for a story of about 13.

The flash-forward detector misses all of these real prolepses, because
none uses "would". The novel's median scene pace (1.05) resists the
outliers. The pace plot shows them as the few bars above "3 years".

### 6. What thirteen novels show

![How each novel's flashbacks wash out](figures/weeks-15-16/deep_survival.png)

The Weeks 13-14 conclusion holds across all thirteen: how a novel holds
its past decides whether its flashbacks survive aggregation.

| Retrospection | Novels | Effect |
|---|---|---|
| **gathered** | *Lady Audley's Secret* (11 of 24 at scene scale); *Pride and Prejudice*'s letter (9 of 26); *The Last Man*'s ending (8 of 25) | survives |
| **diffused** | *Fleetwood* (1 of 31); *Wuthering Heights* (1 of 13); *Westward Ho!*'s "in those days" (5 of 38) | washes out |

The new novels widen the range, at two extremes of the relation between
the time of telling and the time told:
- *The Last Man* narrates from the future;
- *Westward Ho!* narrates from three centuries on.

## Limitations to carry forward

- **Recall is measured for dated references in one novel only.** Recall
  for the narrator's past-perfect analepsis is still unmeasured.
- **One annotator** for the flashback audit (102 items) and the calendar
  coding (58).
- **Narrator's prolepses and asides inflate stated story time**
  (*Westward Ho!*), alongside invitations, predictions, and inscriptions.
- **Future years after "in" are not read** (*The Last Man*). Modernist
  supplemental novels will need the year pattern widened for the
  twentieth century in any case.
- **The SOW's 5-10 is exceeded** (13), at the supervisor's request.
- **Earlier limitations stand**: heuristic detections, coarse scenes in
  most novels, flash-forwards as candidates only.

## Open items / needs supervisor input

- **The supplemental novels** (SOW Draft 1): the list and texts, due in
  early January 2027.
  - Gutenberg editions can be prepared at once.
  - The open decision is whether supplemental novels should enter the
    corpus-level statistics, or only the dashboard and case studies. The
    current plan is the latter, under a corpus label.
- **Next steps for the engine.** If work continues past the assistantship
  (SOW §7), the two cheapest gains are:
  - the "would" rule;
  - the relative-past cue family.

  Both can be measured against the existing audit and calendar coding
  before any full re-run.
- **Publication** (SOW §7). The multi-granularity result, now read as a
  measure of narrative form across thirteen novels, and the *Pride and
  Prejudice* calendar study are the natural core of a paper, if Dr. Ross
  wishes to pursue one.
- **Carried forward from Weeks 9-10:** the three borderline apparatus
  cases.

## How to reproduce

```bash
# on the Weeks 11-12 corpus (no engine re-run needed)
python -m src.deep_analysis --audit-extend   # only if a new round is defined (keeps judgments)
python -m src.deep_analysis                  # profiles, audit scores, 117 final figures
python -m src.pride_and_prejudice            # the calendar study and its two figures
python -m src.build_docs                     # docs/figures.md and docs/pdf/*.pdf
pytest tests/                                # 87 tests
python -m ruff check src tests
```

## Next steps

- **January 2027: the supplemental novels.** Prepare each with
  `import_supplemental.py`, read the cut front matter, decide the corpus
  label with Dr. Ross, ingest, run the engine, and add the novels to the
  dashboard.
- **If the collaboration continues** (SOW §7):
  - the "would" rule and the relative-past cues, each scored on the audit
    and the calendar before a re-run;
  - a second annotator for both;
  - a paper draft built on the multi-granularity result and the
    *Pride and Prejudice* study.
