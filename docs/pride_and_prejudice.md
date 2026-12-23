# *Pride and Prejudice* in depth: the novel's calendar against the engine

**Requested at:** the Weeks 13-14 supervisor meeting
**Status:** Weeks 15-16 (2026-12-22)
**Regenerate:** `python -m src.pride_and_prejudice`. Numbers are in `reports/data/pride_and_prejudice.json` and `pp_chapters.csv`; the hand coding is in `reports/data/pp_calendar.csv`.
**Final figures (PDF):**
- [timeline](../reports/figures/phase4/1813_timeline.pdf)
- [pace & density](../reports/figures/phase4/1813_pace.pdf)
- [flashback map](../reports/figures/phase4/1813_flashbacks.pdf)

## Why this novel, and what this study adds

The ten-novel case studies place each novel against the corpus and check
two extreme points against the text. *Pride and Prejudice* allows
something stronger: it dates itself so well that its story calendar can be
rebuilt by hand from its own words, and the engine's readings can then be
measured against that reconstruction.

The novel names, among others:
- Michaelmas;
- a letter of "15th October";
- Collins's arrival on "Monday, November 18th";
- the Netherfield ball of "the 26th of November";
- two Christmases;
- Easter at Rosings;
- "the second week in May";
- a letter of "Monday, August 2";
- "the first of September".

This is the project's first test of the engine against a full,
hand-made account of one novel's time. Until now it had a precision audit
(are the detections right?) but no **recall** (does it find what is
there?). Recall was listed as unmeasured in the methodology.

## Method

Every sentence that names a date, a holiday, a month, or a season was
found: 58 sentences, from the engine's markers and a month-name search.
Each one was read in context and hand-coded:

| Code | Meaning | Count |
|---|---|---|
| **present** | the story's own now ("Easter was approaching") | 15 |
| **past** | a look back to an earlier time ("We have not met since the 26th of November") | 22 |
| **future** | a look forward: a plan, hope, or prolepsis ("You are all to come to Pemberley at Christmas") | 18 |
| **generic** | habitual ("better worth looking at in the summer") | 3 |

Each look back, look forward, and present anchor was also given the story
month it names:
- months are counted from 1 September of the novel's first year, so 18
  November is month 2.57;
- the text never names a year, so the years are "year 1" and "year 2"
  rather than any calendar year.

The present between anchors is interpolated by chapter.

## 1. The story's year

![The story calendar of Pride and Prejudice](../reports/figures/weeks-15-16/pp_calendar.png)

The black line is the story's present: the 15 hand-coded present anchors.
Each orange stroke runs from the present to the earlier time a sentence
names; each blue stroke to a later one.

- **The dated present runs from 18 November of year 1 (ch. 13) to 2 August
  of year 2 (ch. 49): 8.5 months, about 258 days, over 36 chapters.** The
  novel opens before Michaelmas (late September). After chapter 49 the
  present is never dated again. The last chapters only look forward: to
  "the first of September", to Michaelmas, to "Pemberley at Christmas". The
  whole story therefore spans roughly fifteen months, from the autumn of
  year 1 to the end of year 2.
- **The three volumes move at very different speeds:**

| Volume | Chapters | Share of words | Dated present | What it covers |
|---|---|---|---|---|
| I | 1-23 | 34% | Sept (Michaelmas) to early Dec, year 1 | about 3 months: the Netherfield autumn |
| II | 24-42 | **28%** | Dec, year 1, to late July, year 2 | **about 7.8 months**: Christmas, Hunsford, the return home |
| III | 43-61 | 38% | August, year 2, then undated | Pemberley, the elopement, the resolution |

  Volume II carries about 92% of the dated story time in 28% of the
  words. Austen's summary is concentrated there:
  - "did January and February pass away" (ch. 27) is two months in one
    sentence;
  - chapters 39-42 move from the second week of May to late July.

  Volumes I and III are scene-dense: an autumn and a summer, told slowly.

## 2. Story time: the engine against the calendar

![Pride and Prejudice chapter by chapter](../reports/figures/weeks-15-16/pp_chapters.png)

The engine's stated story time is meant to be a lower bound: the dated
spans and quantified jump cues in each scene. Across the dated stretch
(chapters 14-49), here is how it compares with the calendar's 258 days:

| Reading | Story days, chapters 14-49 |
|---|---|
| the hand-made calendar | **258** |
| the engine, all cues | 491 |
| the engine, narration only (speech left out) | 488 |
| the engine, without chapter 37's "next year" | **126** (49% of the calendar) |

One cue breaks the lower bound. In chapter 37, Lady Catherine invites the
visitors "to come to Hunsford again next year", and the engine counts
"next year" as 365 days of story time. The invitation is *reported in
narration*, so leaving out quoted speech doesn't remove it. Without it,
the engine's figure is a true lower bound, and it states about half of the
novel's time.

The half it misses is the half Austen summarizes without a quantity.
Where the present moves by months, the engine sees days:

| Chapters | The calendar moves | Engine states | How the text moves time |
|---|---|---|---|
| 25-27 | 2.2 months (Christmas to March) | 29 days | "did January and February pass away" names months but no quantity |
| 39-42 | 2.5 months (May to late July) | 19 days | "by the middle of June", "a fortnight later in July": dated, but not as a span |

Both rows are the methodology's known limitation made concrete. A month
named as a *date* ("by the middle of June") is a position, not a
duration. Only a stated span ("a month passed") or two calendar dates in
the same scene give the engine a quantity.

## 3. Recall: what the detectors find of the novel's looks back and forward

This is the first recall measurement in the project. The question: of the
hand-coded references to other times, how many does the engine mark in
the same sentence?

| Hand-coded | Items | Flagged by the matching detector (any confidence) | At confidence ≥ 0.8 |
|---|---|---|---|
| looks back → flashback detector | 22 | **1** (5%) | 0 |
| looks forward → flash-forward detector | 18 | **0** | 0 |

The detectors miss almost all of Austen's dated references to other times.
This does not contradict the precision audit; it complements it.
- **Precision** says that what the flashback detector flags at confidence
  1.0 is usually a real return to the past (71%).
- **Recall** says that it flags only one kind of return: past perfect in
  past-tense narration ("Sir William Lucas had been formerly in trade").

Austen's dated looks back are mostly another kind:
- 13 of the 22 are in characters' speech;
- they use the simple past or the present perfect, with an adverb doing
  the work: "when he went to town **last November**", "**We have not
  met since** the 26th of November", "your advice to me **last May**".

There is no past perfect to reverse, so the detector has nothing to fire
on. The looks forward are plans and hopes in speech and letters ("You are
all to come to Pemberley at Christmas"). The flash-forward detector, built
on "would", never sees them.

What this means:
- **The flashback map shows one kind of retrospection.** It shows the
  narrator's past perfect, and the high-confidence events are those
  marked by a cue phrase. It does not show characters remembering aloud
  with "last spring". In this novel, that is most of its dated looking
  back.
- **The fix is not in the tense rules.** It is a cue family: deictic
  past-time expressions ("last November", "since the winter", "a year
  ago"). The taxonomy lists "last" + season only as seasonal and
  "years ago" as retrospective. A small "relative past" family would let
  the flashback detector's cue signal fire on these. It is added to the
  methodology's recommendations.
- **The sample has limits.** The 40 items are the novel's *dated*
  references only, and recall for undated retrospection ("she remembered
  that he had boasted") would be higher: the detector found 7 such
  flashbacks in Darcy's-letter chapters alone. Recall for dated references
  is the hardest case for a past-perfect detector, and the most important
  for a reader's calendar.

## 4. Reach: how far the novel looks back, and when

Genette calls the distance between the present and the time an analepsis
names its *reach*.

- **Looks back reach a median of 6.75 months.** Six of the 22 reach
  before the story begins: Ramsgate "last summer", Collins's ordination
  "at Easter", and the summer Darcy and Bingley spent together. The other
  16 reach events inside the story. The longest is Colonel Fitzwilliam's
  "the whole of last summer", about 10 months back.
- **Looks forward reach a median of 1.2 months.** Plans run to the next
  visit, the next season.
- **The novel increasingly looks back on itself:**

| Volume | Looks back (hand-coded) | Looks forward | Flashbacks detected per 10k words | High-confidence flashbacks |
|---|---|---|---|---|
| I | 3 | 6 | 18.8 | 3 |
| II | 7 | 7 | 24.9 | 15 |
| III | **12** | 5 | 28.0 | 8 |

All 12 of Volume III's looks back reach events of Volumes I and II:
- the ball of 26 November;
- "a certain event of last November" (Elizabeth's refusal of Collins);
- "your feelings last April" (the first proposal);
- "my information last spring".

The last volume is a re-reading of the first two: its characters revisit
and revise what happened, and what they thought of it. That is exactly
the novel's subject, and it fits the title Austen first gave it, *First
Impressions*. Both measures agree on the direction: the detector's
flashback density rises volume by volume, and so do the hand-coded looks
back. The detector's high-confidence events peak in Volume II, where
Elizabeth rereads Darcy's letter (chapters 35-36: 7 high-confidence
flashbacks, all visible at scene scale).

## Summary

| Question | Answer |
|---|---|
| How long is the story? | About 15 months; dated from 18 November, year 1, to 2 August, year 2 (258 days), with plans running to Christmas, year 2 |
| Where does time pass? | Volume II: about 92% of the dated time in 28% of the words |
| Is the engine's story time a lower bound? | Yes, once one invitation counted as a year is removed: it states 126 of 258 days (49%) |
| What does it miss? | Months named as dates rather than spans ("by the middle of June") |
| Flashback recall on dated looks back | 1 of 22: characters say "last November", not "had" |
| Flash-forward recall on dated looks forward | 0 of 18 |
| How does the novel use its past? | Increasingly: Volume III's looks back all return to the events of Volumes I-II |

## What this changes elsewhere

- **The methodology** (§2.5 and §6) now reports recall alongside
  precision, and recommends a relative-past cue family ("last November",
  "since the winter").
- **The case study of *Pride and Prejudice*** points here.
- **The calendar coding** (`reports/data/pp_calendar.csv`) is reusable.
  It is a small gold standard of one novel's time, against which any
  future version of the engine can be re-scored by running the same
  script.
