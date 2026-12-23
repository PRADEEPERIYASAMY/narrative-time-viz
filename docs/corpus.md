# The corpus and the pipeline: notes

Moved here from the README in Weeks 15-16, when the README became a short
guide. Nothing below has changed: it records how HUM19UK was obtained,
what its files really look like, and why the pipeline is built the way it
is.

## Corpus source correction

The scope-of-work document points to `linguisticsathuddersfield.com/hum19uk-corpus`,
which no longer serves the files. As of Sept 2026 the corpus (same HUM19UK — 100 novels,
1800–1899, 13M words, 50/50 male/female, ~10 per decade) is mirrored decade-by-decade by
Uppsala University's English Department:

https://www.uu.se/en/department/english/research/english-linguistics/electronic-resource-projects/hum19-huddersfield-utrecht-uppsala-middelburg-corpus-of-19th-century-british-and-irish-fiction

`src/config.py` has the 10 decade-zip URLs plus the "Description of Contents" zip hardcoded.

## Corpus format (verified against real downloaded files)

The regexes in `config.py` were originally written from HUM19UK's public
documentation (which suggested TEI-style `<div type="chapter" n="3">` tags)
without having downloaded a real file to check against. That assumption
was wrong. The real format, confirmed against files from 3+ decades:

- Header block: `<Title: ...>`, `<Publication date: ...>` (also seen:
  `Date of publication`, and a `Publication data` typo), `<Page numbers:
  yes|no>`, `<Source: ...>` — bracket-wrapped, not bare `Title: ...` lines.
- `<text>...</text>` bounds the real novel body in every file (used as the
  hard content/header split point — also strips trailing OCR errata some
  Gutenberg-sourced files carry after `</text>`).
- Divisions: `<div title="VOL. I.">` / `<chapter title="...">` — no
  `type=`/`n=` attributes.
- Page markers: two conventions correlated with source library — bare
  `<3>` (Chawton House Collection) vs. `<Page 3 >` (public-library-UK).
  Only 9/100 novels have any page markers at all (most sources declare
  `Page numbers: no`), and only 6 of those 9 are dense enough to be real
  pagination rather than sparse editorial citations — see the report.

If a future decade or source introduces a new convention,
`inspect_corpus.py` is the calibration tool: it prints a file's raw
head/tail plus how many times each `config.py` pattern matches, so a
0-match regex is obvious immediately rather than silently ingesting
garbage.

```bash
python -m src.inspect_corpus data/raw/<decade>/*.txt | less
```

## Design decisions and how they set up Phase 2/3

- **Single-pass tag stripping with offset tracking** (`preprocess.py::_strip_tags_and_index`):
  rather than stripping tags then re-scanning for positions, the parser walks the raw text
  once, building the cleaned text incrementally and recording each division/page tag's
  offset *in the cleaned text* as it's produced. This is what makes page-anchored and
  chapter-anchored visualizations ("this shift occurs at page 47") a plain SQL join later,
  instead of a second pass over raw files in Phase 3.
- **Sentence-level granularity only, in Phase 1.** The SOW's Phase 2 wants word/sentence/
  scene/page granularity comparison. Word-level tense tagging is Phase 2's job (it needs
  spaCy/NLTK POS tagging, not just segmentation); Phase 1 hands it clean sentences already
  linked to their nearest page and division via foreign keys, via `_nearest_id` (bisect over
  sorted offsets) in `db.py`. Sentence segmentation uses the trained NLTK Punkt English
  model (not a blank tokenizer — a blank one mis-splits on ordinary abbreviations).
- **Dual division-detection strategy**: tries the corpus's real bracket-tag convention first
  (`<div title="...">` / `<chapter title="...">`), falls back to plain-text markers
  (`CHAPTER III` on its own line) only if a file has zero tag matches — a defensive path for
  any future decade that might use plain text instead.
- **QC log per novel** (`qc_log` table): every parsed novel that's missing a title, has no
  detected divisions, no page markers, or is suspiciously short gets a warning row instead of
  silently ingesting bad data. `verify.py` and `build_pipeline.py` both surface these — this
  directly satisfies the SOW's "clean and verify at least 10 test novels" step, and the
  warning list becomes ready-made content for the Phase 4 methodology doc's limitations
  section.
- **Idempotent re-ingest**: `insert_novel` deletes and re-inserts a novel's child rows on
  every run (keyed on `filename UNIQUE`), so re-running the pipeline after a regex fix in
  `config.py` doesn't create duplicate rows. Note this also resets `enrich_metadata.py`'s
  backfilled columns (`author_gender`, `author_birth_year`, `author_death_year`,
  `volume_note`) — re-run `enrich_metadata.py` after any re-ingest.
- **Scholarly apparatus removed, fiction kept** (Weeks 9-10, at Shawna's direction): every
  bracket-wrapped span the compilers used for title pages, imprints, dedications, prefaces,
  contents, footnotes, glossaries, and illustration captions is dropped from `cleaned_text`
  (640 spans, ~48,000 words, in 84 novels; all 659 were read before the rule was trusted).
  The 18 spans that belong to the fiction — The Last Man's Sibyl's-leaves introduction,
  Quatermain's and Pooter's prefaces, The Heavenly Twins' Proem, John Inglesant's fictional
  editor, Oldbuck's spoken asides — are listed in `config.FICTION_BRACKETS` and keep their
  text. The same rebuild fixed a Phase 1 offset drift: whitespace was collapsed *after*
  division/page offsets were recorded, so later chapter starts landed mid-sentence.

## The Phase 2 tables, and running the engine on part of the corpus

Requires the Phase 1 database above, plus spaCy's English model:

```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm

# 1. the 5 Phase 2 test novels (Fleetwood, Wuthering Heights, Alice,
#    Black Beauty, Dracula) -- under a minute
python -m src.analyze_temporal --test-slice
python -m src.verify_phase2

# 2. all 91 analysis-eligible novels -- 45 min to 1 h 50 min on one CPU core
python -m src.analyze_temporal
python -m src.verify_phase2 --require-full

# 3. corpus-level findings and figures
python -m src.analyze_temporal_corpus   # -> reports/data/temporal_*
python -m src.plot_phase2               # -> reports/figures/phase2/
python -m src.compare_middle_scale      # paragraph vs. passage -> reports/data/middle_scale_*
python -m src.analyze_gender_time       # gender and iterative/seasonal time -> reports/data/gender_time*

# other scopes: one novel, or the first N eligible novels
python -m src.analyze_temporal --novel 1847.txt
python -m src.analyze_temporal --limit 10
```

The 9 single-volume novels (`analysis_eligible = 0`) are skipped unless
`--include-partial` is passed. Results land in four tables:

- `sentence_features`: tense and temporal markers per sentence.
- `temporal_events`: the per-novel temporal event log (`tense_shift`,
  `explicit_marker`, `scene_boundary`, `flashback`, `flashforward`), each
  with a confidence in [0, 1] and its sentence, division, and original page.
  `duration_modifier = 'multi-unit'` marks iterative events (habitual cues
  such as "every Sunday", "used to", "of an evening"): their story-time
  span is unknown but likely more than one occasion.
- `granularity_units`: retrospection, prospection, marker density, and
  tense churn, measured per 25-word bin, author's paragraph (where the
  source kept paragraphs), 10-sentence passage, scene, and original page.
- `granularity_comparison`: for every event, whether it still stands out at
  each of those scales, or was washed out.

Re-running a novel replaces its previous results.
