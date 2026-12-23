# Narrative Time in the Nineteenth-Century Novel

A heuristic analysis tool that detects and visualizes how narrative time
works in novels: pace, scene duration against story time, flashbacks and
flash-forwards, temporal gaps, and habitual (iterative) narration. It runs
on all 91 analysable novels of the HUM19UK corpus (1800-1899, 12.4 million
words).

A graduate assistantship project supervised by Dr. Shawna Ross
(English, Texas A&M), September-December 2026.

| | |
|---|---|
| **Engine** | rule-based detectors (no trained models) for tense shifts, temporal cues, scene boundaries, scene duration, flashbacks and flash-forwards, each with a confidence score; every event compared across five scales (word, paragraph, passage, scene, page) |
| **Event log** | 344,378 events in SQLite, one row per detection, each with the reason it fired |
| **Views** | an interactive dashboard with the three views (timeline, pace & density, flashback map) for any novel, exportable as SVG, PDF, or PNG; every mark links back to its sentence in the novel |
| **Deep analysis** | 13 novels, one from every decade, analysed in full; *Pride and Prejudice* in depth |
| **Validation** | hand audits: 130 cue detections, 102 flashback detections, and *Pride and Prejudice*'s whole calendar (58 sentences) |

## Read the results (no code, no database)

| Document | Markdown | PDF |
|---|---|---|
| Methodology: approach, each detector and its limits (with measured precision and recall), reproduction, future work | [docs/methodology.md](docs/methodology.md) | [PDF](docs/pdf/methodology.pdf) |
| Thirteen novels, analysed | [docs/case_studies.md](docs/case_studies.md) | [PDF](docs/pdf/case_studies.pdf) |
| *Pride and Prejudice* in depth: the calendar against the engine | [docs/pride_and_prejudice.md](docs/pride_and_prejudice.md) | [PDF](docs/pdf/pride_and_prejudice.pdf) |
| Figure index: every final figure, linked directly | [docs/figures.md](docs/figures.md) | [PDF](docs/pdf/figures.pdf) |
| The corpus and the pipeline: source, file format, design decisions | [docs/corpus.md](docs/corpus.md) | |

In the PDFs every link goes straight to the file on GitHub, so they work
when sent on their own.

The biweekly reports record every decision, finding, and correction, in
order:
- [Weeks 1-2](reports/weeks-01-02.md): Phase 1 pipeline, corpus-wide analysis
- [Weeks 3-4](reports/weeks-03-04.md): GitHub publish, Phase 2 kickoff
- [Weeks 5-6](reports/weeks-05-06.md): the detectors and the event log
- [Weeks 7-8](reports/weeks-07-08.md): granularity comparison, first findings
- [Weeks 9-10](reports/weeks-09-10.md): Dr. Ross's cue taxonomy, the paragraph study, the dashboard
- [Weeks 11-12](reports/weeks-11-12.md): Phase 3 complete, the gender analysis
- [Weeks 13-14](reports/weeks-13-14.md): ten novels, the flashback audit, the pace trend, the methodology draft
- [Weeks 15-16](reports/weeks-15-16.md): every decade covered, *Pride and Prejudice* in depth, final documents

## Quick start: the dashboard

Needs Python 3.10+ and the database (`data/processed/corpus.db`, built
below; it is not in the repository).

```bash
pip install -r requirements.txt
python -m src.dashboard            # open http://127.0.0.1:8050 (Ctrl+C to stop)
```

- **Choose a view and a novel.** Choose the view in the toolbar and a
  novel in the sidebar (type a title, author, or year).
- **Explore.** Drag to zoom and double-click to reset.
- **Check a mark against the novel.** Hovering a mark shows the database's
  values. Clicking it shows the sentence it came from, in its paragraph,
  with the cue words marked, the chapter, and the original page where
  known. "Open the chapter at this sentence" opens a reading page for the
  whole chapter, which can be saved as a PDF.
- **Export.** Export saves the current view as SVG, PDF, or PNG.
- **Link directly.** A link can open a novel and view:
  `http://127.0.0.1:8050/?novel=1813.txt&view=flashbacks`. Use
  `--port 8060` if 8050 is busy.

## Reproduce everything from scratch

```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm

# 1. the corpus -> data/processed/corpus.db
python -m src.download_corpus --with-description
python -m src.build_pipeline
python -m src.enrich_metadata "data/raw/_description/HUM19UK Corpus Contents.pdf"
python -m src.verify

# 2. the temporal engine on all 91 novels (35-65 min, one core)
python -m src.analyze_temporal
python -m src.verify_phase2 --require-full

# 3. analyses, in this order (later ones read earlier outputs)
python -m src.analyze_temporal_corpus   # corpus findings     -> reports/data/temporal_*
python -m src.compare_middle_scale      # paragraph vs passage -> reports/data/middle_scale_*
python -m src.analyze_gender_time       # per-novel narration measures (gender results archived)
python -m src.analyze_pace              # pace trend          -> reports/data/pace_*
python -m src.deep_analysis             # 13 novels, audit, final figures -> reports/figures/phase4/
python -m src.pride_and_prejudice       # the in-depth study  -> reports/data/pride_and_prejudice.json

# 4. figures and documents
python -m src.plot_phase2               # corpus figures      -> reports/figures/phase2/
python -m src.export_figures            # publication set     -> reports/figures/phase3/
python -m src.build_docs                # figure index + PDFs -> docs/figures.md, docs/pdf/

# checks
pytest tests/                           # 87 tests
python -m ruff check src tests          # lint (pip install ruff)
```

Static export and the PDFs use a local Chrome or Edge.

## Repository map

```
src/
  config.py, download_corpus.py, inspect_corpus.py   corpus source, patterns, calibration
  preprocess.py, db.py, build_pipeline.py, verify.py Phase 1: raw text -> SQLite
  enrich_metadata.py                                 author metadata, single-volume exclusions
  analyze_corpus.py                                  descriptive corpus statistics
  temporal/                                          Phase 2 engine (rule-based)
    tense_tagger.py          dominant tense per sentence, from POS tags
    temporal_markers.py      cue matching; dates, clock times, years
    cue_taxonomy.csv         the controlled vocabulary (238 rows, editable)
    scene_boundaries.py      asterisk breaks, chapters as fallback
    scene_duration.py        evidence-based duration labels; stated story time
    flashback_detector.py    flashbacks / flash-forwards from three signals
    granularity.py           five scales; visible or washed out, per event
  analyze_temporal.py, verify_phase2.py              run and check the engine
  analyze_temporal_corpus.py, compare_middle_scale.py, analyze_gender_time.py, analyze_pace.py
                                                     corpus-level analyses
  viz/                                               Phase 3: data layer, three views, palette,
                                                     reader.py (a chapter, at a sentence)
  dashboard.py, assets/dashboard.css                 the interactive dashboard
  export_figures.py, plot_phase2.py                  static figures
  deep_analysis.py                                   Phase 4: the 13 novels and the flashback audit
  pride_and_prejudice.py                             the in-depth calendar study
  build_docs.py                                      figure index and PDF documents
  import_supplemental.py                             prepare a Project Gutenberg novel
tests/                                               87 tests, no corpus needed
docs/                                                methodology, case studies, studies, PDFs
reports/
  weeks-NN-NN.md                                     biweekly reports
  data/                                              every number in the reports, as CSV/JSON
  figures/phase2|phase3|phase4/                      corpus, publication, and final figures
  figures/weeks-NN-NN/                               each report's own figures, as of its run
```

## Status against the scope of work

| SOW success criterion | Status |
|---|---|
| HUM19UK corpus (100 novels) preprocessed and stored | **Met**: 100 ingested; 91 analysed (9 single volumes excluded at Dr. Ross's direction) |
| Engine detects at least 4 feature types | **Met**: tense shifts, temporal markers, scene boundaries, flashbacks/flash-forwards, plus scene duration |
| Output structured and reproducible for any novel | **Met**: SQLite event log; re-runnable per novel |
| At least 3 visualization types | **Met**: timeline, pace & density, flashback map |
| Interactive dashboard for any novel | **Met** |
| 5-10 novels with complete, publication-quality outputs | **Met**: 13 (10, plus the three decades the supervisor asked for) |
| Code documented and reproducible from scratch | **Met**: commands above; 87 tests; lint clean |
| Methodology document | **Met**: [docs/methodology.md](docs/methodology.md), final version |
| Supplemental corpus, 10-20 novels (SOW Draft 1) | **Ready to receive**: the texts are due from Dr. Ross in January 2027; `src/import_supplemental.py` prepares them |
| Comparative view (optional) | Dropped at the Weeks 11-12 supervisor meeting |

What the tool does and doesn't do well is set out, with measurements, in
the methodology. In short:
- **Flashbacks.** Confidence-1.0 flashbacks are real 70% of the time,
  but the detector finds only the narrator's past perfect, not
  characters' "last November".
- **Flash-forwards.** These are mostly conditional "would" (2 of 21
  real), so they are drawn as candidates.
- **Stated story time.** It is a lower bound, except where an invitation,
  a prediction, or a narrator's prolepsis inflates it.

The visualizations are a supplement to close reading, not a substitute.

## Adding a supplemental novel (January 2027)

```bash
python -m src.import_supplemental pg6593.txt --title "Tom Jones" \
    --author "Henry Fielding" --year 1749 --source "Project Gutenberg #6593"
```

This writes the novel in the corpus's own format to
`data/raw/_supplemental/`:
- a header is added;
- the Gutenberg licence is removed;
- the front matter is cut and printed, to be read before the file is
  trusted.

It also prints a quality check and lists the file in `manifest.csv`.
`build_pipeline.py` skips that folder, so the 91-novel results stay as
they are until the supplemental texts are ingested on purpose (see
methodology §6).
