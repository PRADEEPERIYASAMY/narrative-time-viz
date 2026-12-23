# Thirteen novels, analysed: case studies in narrative time

**Deliverable:** SOW Phase 4, "5-10 fully analyzed novels with final visualizations"
**Status:** Weeks 15-16 (2026-12-22): the ten novels of Weeks 13-14, plus *The Last Man* (1826), *Oliver Twist* (1837), and *Westward Ho!* (1855), added at the supervisor meeting so that every decade of the century is represented
**All figures, linked directly:** [figure index](figures.md) (PDF version: [figures.pdf](pdf/figures.pdf))
**Regenerate:** `python -m src.deep_analysis`. Numbers are in `reports/data/deep_analysis.json`, figures in `reports/figures/phase4/`.

Each case study gives:
- **form:** how the novel tells time;
- **profile:** its most distinctive measures, as percentiles among the 91
  novels;
- **scenes:** duration labels and pace;
- **flashbacks:** how many there are, and how many survive at each scale;
- **reading:** what the figures say about the novel, and where the figures
  were checked against the text.

Every novel has three final figures (timeline, pace/density, flashback map)
in SVG, PDF, and PNG, linked as PDFs at the head of its section: no
database or dashboard needed to open them. The same views are live in the
dashboard: `/?novel=<year>.txt&view=...`.

Conventions used throughout:
- **Percentiles** compare the novel with all 91.
- **Pace** is the median scene's story days per 1,000 words.
- **"Survive"** counts high-confidence (≥ 0.8) flashbacks still visible at
  the stated scale.
- **Precision.** The hand audit (see [methodology §2.5](methodology.md#25-flashbacks-and-flash-forwards-temporalflashback_detectorpy))
  found 53% of such flashbacks to be real returns to an earlier time (77%
  counting passing back-references), over 102 judged detections from all
  thirteen novels. Flash-forward counts are not interpreted: only 2 of 21
  audited were real prolepses.

![Temporal fingerprints of the thirteen novels](../reports/figures/weeks-15-16/deep_fingerprint.png)

![How each novel's flashbacks wash out](../reports/figures/weeks-15-16/deep_survival.png)

---

## 1. *Fleetwood: or, The New Man of Feeling* (William Godwin, 1805)

**Form.** A first-person memoir, told from old age.

**Final figures (PDF):** [timeline](../reports/figures/phase4/1805_timeline.pdf) ·
[pace & density](../reports/figures/phase4/1805_pace.pdf) ·
[flashback map](../reports/figures/phase4/1805_flashbacks.pdf)

**Profile.**

| Measure | Percentile |
|---|---|
| recollection cues | 96th |
| first-person narration | 95th |
| high-confidence flashbacks | 90th |
| dialogue | 1st (2% of sentences) |

**Scenes.** 54 scenes: 23 jump, 17 iterative, 6 continuous, 4 anchored, 4
unmarked. The opening is iterative. Pace is 0.69 (55th percentile).

**Flashbacks.** 437 detections in all; 31 high-confidence.

| Scale | Survive |
|---|---|
| word | 23 / 31 |
| paragraph | 11 / 31 |
| passage | 14 / 31 |
| scene | **1 / 31** |

**Reading.** *Fleetwood* is the corpus's clearest case of retrospection as
a medium rather than an event. Its characteristic verb is "recollected"
(12 of the 31), and nearly every scene has some. That is exactly why
almost none stands out at scene scale: when the whole telling looks back,
no single return to the past is unusual. The densest cluster falls in
Volume I, **pp. 161-230 of the original edition** (6 high-confidence
flashbacks). There the narrator's recollections crowd his account of his youth ("I
remembered with insupportable anguish the manner in which my absence had
been employed").

*Fleetwood* is one of the five reliably paginated novels, so its events
can be cited by page, as the SOW envisaged. Its two fastest scenes (Vol. I, ch. X
and Vol. II, ch. XII) are honest summary, each a twelve-month gap
("about twelve months after the death of my father").

![Fleetwood: flashback map](../reports/figures/weeks-13-14/1805_flashbacks.png)

## 2. *Pride and Prejudice* (Jane Austen, 1813)

**Form.** Third person, free indirect discourse, with letters.

**In depth:** [*Pride and Prejudice* in depth](pride_and_prejudice.md)
(Weeks 15-16) rebuilds the novel's whole calendar by hand from its own
dates and measures the engine against it, including the project's first
recall measurement.

**Final figures (PDF):** [timeline](../reports/figures/phase4/1813_timeline.pdf) ·
[pace & density](../reports/figures/phase4/1813_pace.pdf) ·
[flashback map](../reports/figures/phase4/1813_flashbacks.pdf)

**Profile.**

| Measure | Percentile |
|---|---|
| recollection | 93rd |
| forward jumps | 92nd ("the next morning" 17 times) |
| seasonal cues | 88th |
| high-confidence flashbacks | 86th |

**Scenes.** 61 scenes: 43 jump, 8 iterative, 6 continuous, 4 anchored. Pace
is 0.85 (66th percentile), and 38 of the 61 scenes state a story time.

**Flashbacks.** 292 in all; 26 high-confidence. Survival: 18 / 26 at
word scale, 11 / 26 at passage, **9 / 26** at scene.

**Reading.** The flashback map finds the novel's turning point unaided.
Seven high-confidence flashbacks fall within 1% of the novel, at 52-53%,
and all seven stay visible at scene scale. This is Elizabeth reading and
rereading Darcy's letter (chs. 35-36):
- "she began his account of what had happened at Netherfield";
- "as she recalled his very words";
- "She remembered that he had boasted of having no fear of seeing Mr.
  Darcy".

Austen's retrospection is a character's revision of her own past
judgments, and it is gathered into one scene, so it survives aggregation.
A second, sparser band (60-68%) follows Elizabeth to Pemberley, where
"hatred had vanished long ago".

The novel's forward movement is the day-by-day "next morning" of a
social calendar, and its seasons (Christmas, the summer tour) are
named more often than in 88% of the corpus. **A check against the
text:** the fastest scene (ch. 37, a 367-day stated span) is not a year
passing. It is Lady Catherine inviting the guests "to come to Hunsford
again next year". It is a reminder to read pace peaks with the hover open.

![Pride and Prejudice: pace and density](../reports/figures/weeks-13-14/1813_pace.png)

## 3. *The Last Man* (Mary Shelley, 1826)

**Form.** First person from the future: Lionel Verney's account of the
plague that ends humanity in the 2090s, written by the last survivor and
framed as Sibylline leaves found near Naples in 1818.

**Final figures (PDF):** [timeline](../reports/figures/phase4/1826_timeline.pdf) ·
[pace & density](../reports/figures/phase4/1826_pace.pdf) ·
[flashback map](../reports/figures/phase4/1826_flashbacks.pdf)

**Profile.**

| Measure | Percentile |
|---|---|
| dialogue | 6th (11% of sentences) |
| seasonal cues | 86th |
| iterative cues | 82nd |
| past perfect | 74th |
| present tense | 17th |

**Scenes.** 31 scenes: 25 jump, 5 iterative, 1 anchored. Pace is 0.41
(22nd percentile), and 20 of the 31 scenes state a story time.

**Flashbacks.** 429 in all; 25 high-confidence.

| Scale | Survive |
|---|---|
| word | 22 / 25 |
| passage | 9 / 25 |
| scene | **8 / 25** |

**Reading.** A novel of retrospect told almost without dialogue: Verney
writes alone, so the past perfect (74th percentile) carries his whole
account. Its seasons (86th percentile) are the plague's calendar: each
summer the disease returns, each winter brings hope. As Adrian says,
"Next summer will decide the fate of the human race."

The flashback map's densest cluster comes at the very end, 8
high-confidence flashbacks between 89% and 99%. Six of the 8 stay visible
at scene scale. Here the story catches up with its narrator: alone in Rome,
he looks back on "twenty-five long, weary days … a part of the past", and
remembers "the sweet partner of my youth". The narrated past has run into
the narrating present, and retrospection becomes the scene itself. That
is why this novel's survival at scene scale (8 of 25) is among the set's
highest.

Its fastest scene is honest summary: "Five months after their arrival in
England, he committed suicide."

**Checked against the text, a limitation.** The engine reads the novel's
future dates only in part. It finds "the year 2073", "the year 2090", and
"the year 2092", but not "in 2094" or "this year 2096". The year pattern
accepts a bare year after "in" only in the eighteenth and nineteenth
centuries. Only a novel set in the future exposes this; the fix (any
four-digit year after "in" or "of", near a time word) is noted in the
methodology.

## 4. *Oliver Twist* (Charles Dickens, 1837)

**Form.** Third-person omniscience, written for monthly serial parts.

**Final figures (PDF):** [timeline](../reports/figures/phase4/1837_timeline.pdf) ·
[pace & density](../reports/figures/phase4/1837_pace.pdf) ·
[flashback map](../reports/figures/phase4/1837_flashbacks.pdf)

**Profile.** *Oliver Twist* is the set's most typical novel: none of its
measures falls outside the 26th-57th percentiles.

| Measure | Percentile |
|---|---|
| past perfect | 26th |
| pace | 28th (0.42) |
| iterative cues | 30th |
| seasonal cues | 30th |
| dialogue | 52nd (37% of sentences) |

**Scenes.** 53 scenes: 25 jump, 15 iterative, 7 continuous, 6 anchored.
The opening is anchored. 21 of the 53 scenes state a story time.

**Flashbacks.** 262 in all; 18 high-confidence. Survival: 15 / 18 at
word scale, 7 / 18 at passage, **2 / 18** at scene.

**Reading.** Dickens tells forward. The serial's chapters advance by
"next morning" and "next day" (25 times), and the past is withheld, not
revisited. The novel's mystery, Oliver's parentage, is
kept back until near the end.

The flashback map finds the two places where it surfaces:
- the dying pauper's secret, reported by the matron at 68% ("She spoke of
  a young creature who had brought a child into the world some years
  before"), which stays visible at scene scale;
- the final revelation, 93-97% ("she told us often, long ago, that the
  young mother had told her..."), as Oliver returns to the town he
  remembers, where Sowerberry's shop is "smaller and less imposing in
  appearance than he remembered it".

Everywhere else, its high-confidence detections are mostly "previously"
in subordinate clauses ("where it had previously rested"). In the audit
only 1 of 7 was a real return to the past, the lowest of the thirteen.
Dickens's narrator uses the past perfect for comic precision, not for
memory.

The two longest stated spans are honest summary, at either end of the
book:
- "For the first six months after Oliver Twist was removed, the system
  was in full operation" (ch. II);
- "Before three months had passed, Rose Fleming and Harry Maylie were
  married" (ch. LIII).

## 5. *Wuthering Heights* (Emily Brontë, 1847)

**Form.** A nested frame: Lockwood's diary around Nelly Dean's telling.

**Final figures (PDF):** [timeline](../reports/figures/phase4/1847_timeline.pdf) ·
[pace & density](../reports/figures/phase4/1847_pace.pdf) ·
[flashback map](../reports/figures/phase4/1847_flashbacks.pdf)

**Profile.**

| Measure | Percentile |
|---|---|
| past perfect | 8th |
| first-person narration | 91st |
| seasonal cues | 90th |
| iterative cues | 84th |
| present tense | 79th |

**Scenes.** 39 scenes: 27 jump, 6 iterative. The opening is iterative.
Pace is 0.55, and 26 scenes state a time. The novel states 2,068 story
days in all, one of the largest totals in the set.

**Flashbacks.** 114 in all; 13 high-confidence. Survival: 13 / 13 at
word scale, 9 / 13 at passage, **1 / 13** at scene.

**Reading.** The novel is one long analepsis, yet it is among the
corpus's lowest in past perfect. Nelly tells the past *in the simple
past*, as her present story, so the grammar of looking back is scarcely
needed. The detector therefore sees few flashbacks, and those few dissolve
into the chapters around them. The novel's time is instead carried by:
- seasons and habit ("how old Earnshaw used to come in when all was
  tidied");
- the frame's present tense;
- jumps that are real summary: ch. IV compresses Heathcliff's first two
  years at the Heights ("two years after").

The one scene-scale survivor comes late, 89% of the way through. The
clearest return in the text is Edgar's library, "the same
room into which he had been ushered, as a guest, eighteen years before",
which the detector found (confidence 1.0) but which washes out within its
chapter. That is the multi-granularity point in a single sentence.

## 6. *Westward Ho!* (Charles Kingsley, 1855)

**Form.** Third-person historical romance of the 1570s and 1580s, told by
a Victorian narrator who addresses the reader from 1855.

**Final figures (PDF):** [timeline](../reports/figures/phase4/1855_timeline.pdf) ·
[pace & density](../reports/figures/phase4/1855_pace.pdf) ·
[flashback map](../reports/figures/phase4/1855_flashbacks.pdf)

**Profile.**

| Measure | Percentile |
|---|---|
| scenes stating a story time | 84th |
| dialogue | 79th |
| forward jumps | 68th |
| flashbacks surviving at scene scale | 19th |
| flash-forwards | 17th |

**Scenes.** 42 scenes: 33 jump, 3 iterative, 3 continuous, 3 anchored.
Pace is 1.05 (75th percentile), and 30 of the 42 scenes state a story
time. At 251,201 words it is the longest novel in the set.

**Flashbacks.** 403 in all; 38 high-confidence, the most in the set.

| Scale | Survive |
|---|---|
| word | 37 / 38 |
| paragraph | 22 / 38 |
| passage | 13 / 38 |
| scene | **5 / 38** |

**Reading.** Two times run through the novel: the story's, from 1575 to
the Armada of 1588 (the engine finds 28 dated years, from 1526 to 1688),
and the narrator's, in 1855. Each misleads one of the detectors in an
instructive way.

- **The narrator's distance reads as flashback.** The commonest
  high-confidence cue is "in those days" (9 times): "known well in those
  days as Sir Richard Grenville", "as was the word in those days". These
  are not returns to an earlier time within the story. They are the
  Victorian narrator measuring his distance from the Elizabethan present
  he narrates, and they are spread through the book. That is why so few
  survive at scene scale (5 of 38).
- **The narrator's prolepses read as elapsed time.** The engine states
  59,186 story days for the novel, more than 160 years. The reason is
  that Kingsley's narrator glances forward across a lifetime: "even
  thirty years after, when old, worn out, and ruined"; "fifty years had
  elapsed". He also offers counterfactuals: "had he even lived thirty
  years later than he did, he might have written frantic tragedies". Each is a real prolepsis or an aside, not time
  that passes in the scene, but the jump-cue reading adds them all as
  duration (chapter XXI alone states 20,078 days). And the flash-forward
  detector, which listens for "would", misses them all: this is the
  novel's richest store of prolepses, and the 17th percentile for
  flash-forwards.

*Westward Ho!* is therefore the clearest case in the set for the
methodology's recommendation (§6): a jump cue governed by "even … after",
"had he lived", or a narrator's aside should count as a prolepsis, not as
scene duration. Read by its median scene pace (1.05, which resists such
outliers), the novel moves briskly, as an adventure chronicle should.

## 7. *Lady Audley's Secret* (Mary Elizabeth Braddon, 1862)

**Form.** Third-person sensation plot: a detective's inquiry and a
confession.

**Final figures (PDF):** [timeline](../reports/figures/phase4/1862_timeline.pdf) ·
[pace & density](../reports/figures/phase4/1862_pace.pdf) ·
[flashback map](../reports/figures/phase4/1862_flashbacks.pdf)

**Profile.**

| Measure | Percentile |
|---|---|
| dates, years, clock times | 97th |
| flashbacks surviving at scene scale | 89th |
| "suddenly" | 83rd |
| iterative cues | 19th |

**Scenes.** 41 scenes: 27 jump. Pace is 1.04 (74th percentile).

**Flashbacks.** 332 in all; 24 high-confidence.

| Scale | Survive |
|---|---|
| word | 19 / 24 |
| paragraph | 15 / 24 |
| passage | 12 / 24 |
| scene | **11 / 24** |

**Reading.** The opposite of *Wuthering Heights*. The past is the secret,
and the plot withholds it and then delivers it whole: 7 high-confidence
flashbacks fall between 75% and 85%, in the confession and its aftermath.
- Sir Michael "remembered that summer's evening, nearly two years ago";
- my lady's ambition "had pointed ever since I was a child".

Ch. XXXIV, "My Lady Tells the Truth", compresses years into pages ("three
years had passed"). It is genuinely among the novel's fastest scenes.

Braddon's time is the detective's time: hours, dates, train departures
(97th percentile for absolute time). Habit hardly appears (19th
percentile for iterative cues), since the sensation plot doesn't dwell on
the way things used to be. **Checked against the text:** the fastest scene
(ch. XIX, "The Writing in the Book", 1,825 days) is a book inscription
"dated five years later". It is a document, not elapsed story time.

![Lady Audley's Secret: flashback map](../reports/figures/weeks-13-14/1862_flashbacks.png)

## 8. *Alice's Adventures in Wonderland* (Lewis Carroll, 1865)

**Form.** Third-person dream fantasy for children.

**Final figures (PDF):** [timeline](../reports/figures/phase4/1865_timeline.pdf) ·
[pace & density](../reports/figures/phase4/1865_pace.pdf) ·
[flashback map](../reports/figures/phase4/1865_flashbacks.pdf)

**Profile.**

| Measure | Percentile |
|---|---|
| dialogue | 99th |
| "suddenly" | 91st |
| scenes stating a story time | 2nd |
| forward jumps | 4th |
| seasonal cues | 4th |

**Scenes.** 12 scenes: 7 iterative, 2 jump, and one each continuous,
anchored, and unmarked. Only 1 of the 12 states any story time.

**Flashbacks.** 34 in all; 6 high-confidence. Survival: 6 / 6 at word
scale, 4 / 6 at passage, 1 / 6 at scene.

**Reading.** Dream time has no calendar. Wonderland states almost no
elapsed time, and its one timed scene owes its "next day" to the Footman
("--or next day, maybe"). Its time is abrupt ("suddenly", 91st percentile)
and habitual, because Alice reasons from how things usually go. Its
flashbacks are Alice's lessons, remembered to no purpose: "she remembered
having seen in her brother's Latin Grammar, 'A mouse--of a mouse'".
They cluster in the first 15% of the book, where she tests what she still
knows.

The detector's limits show here too. "She remembered how small she was
now" is a realization, not a recollection. The audit marked it incorrect.

## 9. *Red as a Rose is She* (Rhoda Broughton, 1870)

**Form.** Third person in the present tense.

**Final figures (PDF):** [timeline](../reports/figures/phase4/1870_timeline.pdf) ·
[pace & density](../reports/figures/phase4/1870_pace.pdf) ·
[flashback map](../reports/figures/phase4/1870_flashbacks.pdf)

**Profile.**

| Measure | Percentile |
|---|---|
| present tense | 99th |
| dialogue | 98th |
| seasonal cues | 97th |
| past perfect | 1st |
| high-confidence flashbacks | 1st (none) |
| pace | 5th (0.23) |

**Scenes.** 55 scenes: 19 iterative, **17 anchored**, 11 jump, 7
continuous. Only 8 of the 55 state any story time.

**Flashbacks.** 1 in all, and no high-confidence flashbacks.

**Reading.** Broughton's present tense removes the grammar the flashback
detector relies on: with almost no past perfect, there is nothing to
reverse. The novel is the slowest-told in the set, and among the five
slowest in the corpus. Its scenes are anchored in a season or an hour
rather than moved forward, and its one "fast" scene is a character's
remark about "next year". This is not a failure of the method. It
measures what the novel does: it stays in a dilated present. But a reader
should know that a present-tense novel's retrospection, if any, can't be
seen this way.

## 10. *Black Beauty* (Anna Sewell, 1877)

**Form.** First-person animal autobiography.

**Final figures (PDF):** [timeline](../reports/figures/phase4/1877_timeline.pdf) ·
[pace & density](../reports/figures/phase4/1877_pace.pdf) ·
[flashback map](../reports/figures/phase4/1877_flashbacks.pdf)

**Profile.**

| Measure | Percentile |
|---|---|
| iterative cues | **98th** |
| forward jumps | 94th |
| seasonal cues | 92nd |
| high-confidence flashbacks | 12th |
| flashbacks surviving at scene scale | 87th |

**Scenes.** 49 scenes: 23 jump, 19 iterative. The opening is iterative.
Pace is 1.08.

**Flashbacks.** 92 in all; 4 high-confidence.

**Reading.** A horse's life is told as routine punctuated by events.
Iterative time ("we used to", "every day") alternates with "the next day"
almost chapter by chapter; its 19 iterative scenes tie *Red as a Rose is
She* for the most in the set. Its high-confidence "flashbacks" are mostly "what had
happened": the audit judged these passing back-references to accidents
just narrated, not returns to the past.

The real analepsis is the embedded tale. Old Captain tells his Crimean war
story ("I had heard the cries and groans of the dying"), detected at
confidence 0.6. The stated story time is short: Beauty's life runs in
weeks and seasons ("next spring", "three weeks after"). Its fastest scene
rests on a prediction, "worth twenty pounds next spring", in speech.

## 11. *A Phantom Lover* (Vernon Lee, 1886)

**Form.** A first-person supernatural tale, a painter's recollection.

**Final figures (PDF):** [timeline](../reports/figures/phase4/1886_timeline.pdf) ·
[pace & density](../reports/figures/phase4/1886_pace.pdf) ·
[flashback map](../reports/figures/phase4/1886_flashbacks.pdf)

**Profile.**

| Measure | Percentile |
|---|---|
| "suddenly" | **99th** |
| iterative cues | 95th |
| absolute time | 86th |
| recollection | 2nd (none at all) |

**Scenes.** 10 scenes: 6 jump, 4 iterative. Pace is 0.81.

**Flashbacks.** 40 in all; 3 high-confidence. Survival: 2 / 3 at word,
2 / 3 at passage, 1 / 3 at scene.

**Reading.** The whole tale is a recollection that never says
"remembered". It opens on its frame ("You remember, three years ago, my
telling you I had let myself in for painting a couple of Kentish
squireen?"), the one flashback that survives at scene scale. After that,
the past it is obsessed with, the seventeenth-century Alice Oke, is
never told as analepsis. It is re-enacted in the present, abruptly
("suddenly", 16 times per 10k words, the corpus maximum), against a texture
of the Okes' habits. The figures catch the supernatural tale's own
temporal logic: the past returns as an event, not as memory.

## 12. *The Diary of a Nobody* (George and Weedon Grossmith, 1892)

**Form.** A comic diary in dated entries.

**Final figures (PDF):** [timeline](../reports/figures/phase4/1892_timeline.pdf) ·
[pace & density](../reports/figures/phase4/1892_pace.pdf) ·
[flashback map](../reports/figures/phase4/1892_flashbacks.pdf)

**Profile.**

| Measure | Percentile |
|---|---|
| dates, years, clock times | **99th** |
| first-person narration | 94th |
| scenes stating a story time | 93rd |
| pace | 93rd (3.9) |
| past perfect | 9th |

**Scenes.** All 24 scenes are jump, the only novel in the set with a
single label.

**Flashbacks.** 47 in all; 4 high-confidence, and **0 / 4** survive at
scene scale.

**Reading.** The diary is the form in which story time is always stated:
every entry is dated, so nearly every chapter can be timed. Its pace is
honest. Ch. VII runs from 22 August to 3 November. Pooter lives
day by day, and the grammar of retrospect hardly appears. His few
flashbacks are local ("as I had put my foot down on Spiritualism years
ago, so I would again") and vanish at chapter scale. The diary's dates
make it the corpus's best check on pace: the pace plot's steps are the
diary's own gaps between entries.

## 13. *Dracula* (Bram Stoker, 1897)

**Form.** Documents: journals, letters, newspaper cuttings, a phonograph
diary.

**Final figures (PDF):** [timeline](../reports/figures/phase4/1897_timeline.pdf) ·
[pace & density](../reports/figures/phase4/1897_pace.pdf) ·
[flashback map](../reports/figures/phase4/1897_flashbacks.pdf)

**Profile.**

| Measure | Percentile |
|---|---|
| dates, years, clock times | 98th |
| scenes stating a story time | 94th |
| present tense | 88th |
| past perfect | 12th |

**Scenes.** 27 scenes: 26 jump, 1 anchored. Pace is 1.19 (78th
percentile).

**Flashbacks.** 174 in all; 12 high-confidence. Survival: 12 / 12 at
word scale, **0 / 12 at paragraph**, 5 / 12 at passage, 1 / 12 at scene.

**Reading.** The documents are written close to the events, in a present
of dated entries, so retrospection is brief: what "had happened in the
night", told the next morning. None of the 12 high-confidence flashbacks
survives at paragraph scale. *Dracula*'s blank-line
blocks are plausibly long diary entries rather than paragraphs, long
enough to absorb a single look back. That is a reminder that a
"paragraph" means different things in different novels (methodology
§2.6).

Its dates make it the corpus's chief case for the dated-span reading of
story time, which avoids double-counting overlapping diarists. **Checked
against the text:** its fastest scene (ch. VI, 427 days) owes a year to
old Swales reading drowned sailors off the Whitby tombstones ("drowned off
Cape Farewell a year later"). That is the clearest instance of a cue
that dates something outside the story.

---

## What the thirteen show together

1. **How a novel holds its past decides whether its flashbacks
   survive.**
   - Pervasive retrospection washes out at scene scale: *Fleetwood*,
     *Wuthering Heights*, and the narrator's "in those days" in *Westward
     Ho!*.
   - Gathered retrospection survives: *Lady Audley's Secret*,
     Elizabeth's letter in *Pride and Prejudice*, and the end of *The
     Last Man*, where the story reaches its narrator.

   The multi-granularity comparison is a measure of narrative form, not
   just of noise.
2. **Form is legible in a single row of percentiles.** Each novel's form
   shows up in its measures:

| Form | Novel | Where it shows |
|---|---|---|
| present tense | *Red as a Rose is She* | 99th for present tense |
| diary | *The Diary of a Nobody* | 99th for absolute time |
| animal autobiography | *Black Beauty* | 98th for iterative cues |
| supernatural tale | *A Phantom Lover* | 99th for "suddenly" |
| dream | *Alice* | 2nd for scenes stating a time |
| solitary retrospect | *The Last Man* | 6th for dialogue, 74th for past perfect |
| serial omniscience | *Oliver Twist* | no measure outside the 26th-57th percentiles |

3. **The figures earn trust by being checked.** The clusters examined
   here are real: Darcy's letter, Lady Audley's confession, Oliver's
   parentage revealed, the last man alone. Several pace peaks are not,
   and each is now documented as a limitation with a proposed rule
   (methodology §6):
   - an invitation;
   - a prediction;
   - an inscription;
   - a tombstone;
   - in *Westward Ho!*, a narrator's prolepses across a lifetime.
4. **Every decade is now represented.** The three novels added for the
   1820s, 1830s, and 1850s widen the set's range in both directions:
   - *Oliver Twist* is its most typical member;
   - *The Last Man* and *Westward Ho!* are two of its most unusual
     relations between the time of telling and the time told: one from
     the future, one from three centuries on.
