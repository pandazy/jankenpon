# Background: how and why chart-craft was built

This note records where the skill came from, the sources behind its rules, and the choices made along the way. You don't need it to use the skill. Read it before you change the skill, so a change doesn't undo a decision that was made on purpose.

Built on 2026-12-21 in one working session. Cut down and tested on 2026-12-24 (section 8).

Rule ids (H1, K5) and layers refer to `rules.md`. Sections 1 to 7 describe versions 1.0.0 to 1.1.1, when those tables were still in `SKILL.md`.

---

## 1. How it started

The `/evidence-driven-reasoning` skill had a section, C5 "Visualize", with two parts: a table that picks a chart type from the shape of the data, and one sentence on how to draw it (labels, units, a title, a color-blind-safe palette, contrast). A workflow skill pointed its reports at that section for both choosing and drawing.

The requester asked to split the drawing part out, because how to draw a chart is independent of what the data looks like. They asked for a skill built like the `/coupling-cohesion-review` and `/logic-gap-review` skills (hard rules, graded catalog, procedure, an optional standard-library script with tests, and a background note). They also asked it to draw on authoritative material, take a wider view than labels and colors, and stay generic.

After the first version, the requester asked the skill to own the choice of chart as well (the data affordance), so that evidence-driven-reasoning keeps only the instruction to chart each finding. Version 1.1.0 added the Form layer for that, and C5 pointed here. Since version 3.0.0 of that skill, the pointer is in its step 5.

---

## 2. How the sources were gathered

Five research passes ran in parallel, one per topic:

1. axes, scales, labels, titles, gridlines and legends;
2. color, contrast, color-vision deficiency and color maps;
3. decoration, 3-D, distortion and uncertainty, plus the theory of where "what to show" ends and "how to draw it" begins;
4. textbooks and published style guides;
5. narrative and annotation, composition, interaction and motion, accessibility beyond color, and honesty.

Each pass graded its sources and recorded how much of each it could open: full text, abstract, or catalog record only. Several publisher sites blocked automated access, so many papers were read at abstract level only. Any detail recalled rather than read was marked unverified. The skill cites no number that rests only on recall. Section 7 lists what is still unverified.

Grades: **D** documented standard; **E** empirical (a controlled study or a coded corpus); **C** canon (textbooks, frameworks, style-guide consensus); **H** heuristic.

---

## 3. Sources and what each one contributed

| Source | Grade | Opened | What it gave the skill |
|---|---|---|---|
| W3C, WCAG 2.2: relative luminance, contrast ratio, SC 1.4.1, 1.4.3, 1.4.11, 1.1.1, 2.1.1 and their Understanding pages | D | Full | L2, K3, K4, A1–A4; the exact contrast formula and the "do not round" rule; the exemption for graphics whose values are shown as text |
| Machado, Oliveira & Fernandes (2009), physiologically based simulation of color-vision deficiency, *IEEE TVCG* | E | Full (author page) | The protan, deutan and tritan matrices used by the script (severity 1.0, applied to linear RGB) |
| Sharma, Wu & Dalal (2005), CIEDE2000 implementation notes and test data | D | Full (data file) | The color-difference formula and the 34 reference pairs in the tests |
| Birch (2012), worldwide prevalence of red-green deficiency, *JOSA A* | E | Abstract | "About 1 in 12 men of European descent" (8% of men, 0.4% of women) |
| Harrower & Brewer (2003), ColorBrewer; Kovesi (2015), good color maps; van der Walt & Smith (2015), viridis; Crameri et al. (2020), misuse of color; Borland & Taylor (2007), rainbow maps | C, E | Abstracts and project pages | K2: scheme by data type, even lightness, no rainbow maps; fine marks are read by lightness |
| Okabe & Ito, Color Universal Design | H | Full | Direct labels, redundant cues, the Okabe-Ito palette as a test case |
| Stone, Szafir & Setlur (2014); Szafir (2018), color difference by mark size | E | Abstracts | K5: thin and small marks need more separation |
| Correll, Bertini & Franconeri (2020), truncating the y-axis, CHI | E | Full | H1, H2: cut baselines inflate perceived effects for bars and lines alike; break marks do not undo it |
| Yang et al. (2021), truncated bars persistently mislead | E | Abstract | H1: warnings do not undo a cut bar baseline |
| Witt (2019), setting the range of the y-axis | E | Abstract | H2: a range of about 1.5 standard deviations |
| Cleveland, McGill & McGill (1988), banking to 45°; Heer & Agrawala (2006), multi-scale banking | E, C | Abstracts | H7 |
| Cleveland & McGill (1984), graphical perception; Heer & Bostock (2010) replication (metadata only, details unverified) | E | Abstract | The ranking of position, length, angle, area and volume behind F3, H3, H4 and "go back to the form" |
| Talbot, Lin & Hanrahan (2010), tick labeling; Heckbert (1990), nice numbers | H, C | Full | L4: nice steps, one format per axis, horizontal labels |
| Bartram & Stone (2011), grids and transparency | E | Abstract | L6: gridlines lighter than tool defaults |
| Isenberg et al. (2011), dual-scale charts; Few (2008), dual-scaled axes | E, H | Full | H8. No study of two-unit dual axes was found; the rule rests on argument and style-guide consensus |
| Tufte (1983, 2001): data-ink, lie factor, small multiples | C | Publisher page | H3's lie factor, M2. Treated as canon, not evidence (see Kosara) |
| Kosara (2016), "An empire built on sand" | C | Abstract | Rules carry their grade, and a heuristic is not enforced like a standard |
| Inbar et al. (2007), minimalism; Bateman et al. (2010), "useful junk"; Borkin et al. (2013, 2016), memorability; Haroz et al. (2015), ISOTYPE | E | Abstracts | H5, L8: images only as data; strip decoration, not structure; titles and text drive recall |
| Siegrist (1996); Zacks et al. (1998); Fischer (2000): depth cues on bars and pies | E | Abstracts | H4. Zacks also found that nearby elements bias bar reading far more than depth does |
| Skau & Kosara (2016), pies and donuts | E | Abstract and author summary | H4: flat, unexploded pies; readers read arcs and areas, not angles |
| Flannery (1971), graduated circles | E | Abstract | H3: area scaling with a size key |
| Pandey et al. (2015), deceptive visualizations | E | Abstract | H1, H3, H6, H7 in support. The four techniques and the sample size are unverified |
| Newman & Scholl (2012), within-the-bar bias; Correll & Gleicher (2014), error bars considered harmful | E | Metadata; partial full text | H9 and the uncertainty table: no bar for a mean with an interval |
| Belia et al. (2005), researchers misread error bars | E | Abstract | H9: every interval is named |
| Hullman, Resnick & Adar (2015), hypothetical outcome plots | E | Full | The "A beats B" row of the uncertainty table |
| Kay et al. (2016); Fernandes et al. (2018), quantile dot plots | E | Abstracts | The probability row of the uncertainty table |
| Padilla, Kay & Hullman (2021), uncertainty visualization review | C | Abstract | Hard edges read as real limits; choose the form by task |
| Munzner (2009), nested model; Munzner (2014), *Visualization Analysis and Design*; Mackinlay (1986), APT; Kindlmann & Scheidegger (2014), algebraic process; Moritz et al. (2019), Draco | C | Abstracts; Kindlmann full | Layer 2, Form (F1–F3), why choosing and drawing share one skill (section 4), the "go back to the form" list, and the "small change" test in step 1 |
| Kong, Liu & Karahalios (2018, 2019), slanted and misaligned titles | E | Abstract; metadata | G1, G2 (the 2018 result only; the 2019 recall findings are unverified) |
| Stokes et al. (2022, 2023), text and annotation | E | Abstracts | G6: annotate relations and numbers; no evidence for an annotation cap |
| Ajani et al. (2022), declutter and focus | E | Abstract | G4, G1: declutter plus a focus color and headline helped recall |
| Huestegge & Philipp (2011); Riechelmann & Huestegge (2018), legend placement | E | Abstracts | G5: legend order matches the data. The preference for direct labels is an inference (H) |
| Segel & Heer (2010), narrative visualization; Hullman & Diakopoulos (2011), framing; Ren et al. (2017), ChartAccent | C, H | Full; abstracts | B3, H10, G6 |
| Javed, McDonnel & Elmqvist (2010), multiple time series | E | Abstract | M1 |
| Qu & Hullman (2018), consistency across views | E, H | Abstract | M3 |
| Few (2004, 2013), dashboards; Sarikaya et al. (2019), dashboard genres | C, E | Full; metadata | M4 |
| Shneiderman (1996); Heer & Shneiderman (2012): interaction | C | Abstract; full | M5 |
| Heer & Robertson (2007), animated transitions; Robertson et al. (2008), animation for trends | E | Full | M6 |
| Kim, Moritz & Hullman (2021), responsive visualization | E | Abstract | M7 |
| Lundgard & Satyanarayan (2022), four levels of description; Jung et al. (2022), alt text; Zong et al. (2022), screen-reader experiences; Elavsky et al. (2022), Chartability | E, H | Abstracts | A2, A3 |
| Lo et al. (2022), misinformative visualizations; McNutt et al. (2020), visualization mirages; Cairo (2019); D'Ignazio & Klein (2020) | E, C | Abstracts; metadata | H10 and the claim checks in step 1: many misleading charts are drawn correctly but reason badly |
| Textbooks: Wilke (2019), Munzner (2014), Cairo (2012–2023), Few (2012, 2013), Kirk (2024), Schwabish (2021), Knaflic (2015), Healy (2018), Wilkinson (2005), Wickham (2010), Ware (2020) | C | Wilke chapters full; others publisher pages | The layer order, B1–B4, G3, G7, G8, M8, M9, and the "within reason" view of minimalism |
| Style guides: FT Visual Vocabulary, BBC cookbook, Urban Institute, UK Government Analysis Function, ONS service manual, Royal Statistical Society, Datawrapper | C (as consensus) | Full | The consensus behind G1, G3–G7, L4–L6, M2, M8, M9 and the "when rules conflict" table |

The style guides are cited for the ideas they share, never for their brand colors, fonts or templates.

---

## 4. Why choosing and drawing live in one skill

The research tested the first premise, that drawing is independent of choosing. The answer was **mostly yes, but not fully**:

- **For the split.** Munzner's nested model separates the data and task abstraction (what and why) from the encoding (how). Many studies hold the chart type fixed and vary only the drawing (3-D or flat, a cut or zero baseline, plain or decorated, area or radius scaling), so drawing choices have effects of their own.
- **Against a clean split.** Chart type and drawing sit at the same level of Munzner's model. Some drawing findings overturn a type choice: a mean with an interval should not be a bar. Mackinlay's expressiveness test ("show all the facts and only the facts") has to be re-run on the drawn result.

Version 1.0.0 took the type as input and had a "go back to the type" list. Because the two sit at the same level and drawing findings keep reaching back into the choice, version 1.1.0 moved the choice into the skill as layer 2, Form. Its rules come from the same sources: name the data types and the task (Munzner), show all the facts and only those (Mackinlay's expressiveness), put the main comparison on the most accurate channel (Cleveland & McGill's ranking, Mackinlay's effectiveness), and a task table built from the consensus of the textbooks and style guides (Wilke, Munzner, the FT Visual Vocabulary's grouping by relationship). The "go back" list is now an internal loop back to layer 2.

The same research corrected three statements in the old C5 type table: the 3-D row, the pie row, and the uncertainty row. The Form table carries the corrected versions: uncertainty is a dot with an interval or a band around a line (not error bars on a bar), a pie is for parts read against the whole, and 3-D is only for spatial data the reader can rotate. The choropleth row (rates, not counts) is cartographic canon.

---

## 5. Trade-off decisions

| Decision | Chosen | Given up | Why |
|---|---|---|---|
| Scope | The whole job: choosing the form, then drawing, composition, interaction, motion and access | Only axes, labels and color; or drawing only, with the choice left to another skill | The requester asked for a wider view. The research showed that medium and purpose change what "good" means (the same animation helps a talk and hurts analysis). |
| Order of the layers | Brief first, access last but planned from the start, then a check | Brief last (the first draft) | Medium and purpose decide the rest. The text alternative reuses the title's takeaway, so access is written along with guided reading. |
| Rule strength | **must** and **should**, each with a grade | One flat checklist | Much received wisdom is untested (Kosara). A heuristic enforced like a standard creates false defects. |
| Zero baseline | Must for bars and areas; a deliberate, stated range for lines and dots | Zero for every chart | Truncation inflates perceived effects for lines too, but a range of about 1.5 SD beat both zero and a tight fit. Bars encode by length, so they must start at zero. |
| Annotation | Encouraged, with no count cap; clutter capped instead | "At most N annotations" | Readers preferred the most annotated version. No study supports a count. |
| Titles | A takeaway in measured words, checked against the data | Neutral titles, or bold claims | Takeaway titles aid recall, and slanted ones steer readers. Measured words keep both benefits. |
| Minimalism | Remove what does not help reading; keep conventional structure | Maximize data-ink | Tests of strict minimalism are mixed, and readers preferred conventional charts. |
| Uncertainty | A form chosen by the reader's task, and every interval named | "Error bars or a band" | Error bars on bars mislead, researchers misread SE and CI, and discrete outcomes help lay readers decide. |
| Color thresholds | WCAG ratios as must; ΔE₀₀ 10 (fail) and 20 (warn) as heuristics; tritan warn-only | Published perception constants | No perception study gives a single categorical threshold. 10 separates the palette designed for color-vision deficiency (Okabe-Ito, worst pair 10.9 under simulation) from common 10-color library defaults (worst pairs below 2). |
| Color-blind safe versus contrast | Both required, fixed by darker variants, outlines or value labels | Trusting a "safe" palette | A color-blind-safe palette can still fail 3:1 on white. |
| Grayscale | Required for ordered scales, not for categories | Grayscale for everything | Distinct grayscale steps cannot cover more than about three categories. |
| Script scope | Static checks on the file; marks found through tags | A renderer or headless browser | Standard library only means it runs anywhere. What it cannot see (overlap, text on marks) goes to the visual check and review questions. |
| Tags | Opt-in `data-*` attributes | Guessing which shapes are data | Guessing would mix gridlines and axes with data and give false findings. Untagged charts get one clear `TAG` warning. |
| Script rule ids | The same ids as the tables in `rules.md` | A separate numbering | One id means one rule, in the tables and in the script output. |

---

## 6. How it was checked when built

- **Color maths against published data:** the CIEDE2000 code reproduces all 34 Sharma reference pairs to 4 decimal places, in both directions. The WCAG contrast of white on black is 21.
- **Against the research's own calculation:** the color research pass computed palette scores separately. The script reproduces them: Okabe-Ito's worst simulated pairs are 12.2 (protan), 11.6 (deutan) and 10.9 (tritan), and its orange, sky blue and yellow score 2.25, 2.31 and 1.32 contrast on white. Matplotlib's default 10-color cycle fails: its orange and green are ΔE₀₀ 1.3 apart under simulated protan vision.
- **Sample charts:** a clean chart passed with no findings. A chart built to break the rules raised every intended finding: a cut baseline, radius-scaled bubbles, a perspective transform, a shadow and a gradient on marks, a rainbow scale, small and low-contrast text, two y-axes, an unnamed interval, motion without a reduced-motion branch, a generic name and no source.
- **Unit tests:** 61 tests; line coverage 99.9%. The only uncovered line is the `sys.exit(main())` entry point.
- **Independent audit:** a fresh reviewer probed the skill with realistic exports and found ten problems, all fixed with regression tests: a misspelled `aria-labelledby` (introduced by a spelling pass), a crash on HTML tables without end tags, stroke-only lines read by their fill, `pt` widths and the CSS `font` shorthand ignored, heatmap cells treated as separate series, hatching patterns banned, `transition: none` and page-wide CSS counted as motion, invisible tooltips failing contrast, and four claims stated more firmly than their sources allow.
- **Code review bot:** it found five more problems, fixed with tests: a zero-length `transition: 0s` in a style block counted as motion; an unwritable `--json` path crashed instead of exiting with code 2; one chart's reduced-motion rule excused every chart on the page; bold set through the `font` shorthand was missed; and the exit-code list was incomplete.
- **Deliberate breaks:** eight changes to the script (the linearization threshold, the text contrast test, the bar proportion tolerance, area scaling, the color difference threshold, the simulated-vision level, a CIEDE2000 term, the reduced-motion test). Two survived at first. Boundary tests were added for them (text at 4.48:1 against 4.54:1, and a pair at ΔE₀₀ 5.8), so that each break now makes a test fail.

---

## 7. Open items

Unverified details that the skill does not cite as numbers, to check against the full texts:

- Tufte's 0.95–1.05 lie-factor band: recalled, not read. The skill states only that the lie factor stays at 1, and the script's 5% tolerance is its own heuristic.
- Pandey et al. (2015): the four distortion techniques and the sample size.
- Kong et al. (2019): effect sizes for misaligned titles.
- Borkin et al. (2016): title fixation details.
- Kay et al. (2016): the 20-dot against 100-dot comparison. The skill gives 50 dots (Fernandes et al. 2018) as its example.
- Szafir (2018): the fitted color-difference constants by mark size. These would replace the ΔE₀₀ heuristics.
- The Economist style guide and its 2019 "mistakes" article, which could not be opened.
- Sarikaya et al. (2019): the corpus size and the clusters.

Ideas for later, none of them decided:

- an optional render step (a headless browser) for overlap and text-on-mark contrast;
- Brettel (1997) simulation for tritan checks;
- a worked example chart in `SKILL.md`.

---

## 8. The cut to a short version (1.2.0, 2026-12-24)

**Why.** Version 1.1.1 had never been compared with an agent that had no skill. A first check (Opus 5.6, three requests, one run each, blind judge) gave one small win with the skill, one without and one tie, for about 20% more tokens and 50% more time. `SKILL.md` was about 6,400 words long.

**What changed.**

- `SKILL.md` went from about 6,400 to about 1,500 words. The rule tables moved word for word to `rules.md`, and the script manual to `script.md`.
- The claim check moved to the front, because every test request contained a claim the data did not fully support.
- Reviews no longer show rule ids. A reader who has only the review cannot look them up.
- The script now reads CSS variables and nested selectors. Before, it read such colors as black and failed good charts with a color difference of 0. A color it cannot read now gives one `WARN CSS`.

**How it was tested.** Four requests: a survey difference inside the noise, a causal claim with a second cause, a review of a misleading chart, and a growth claim for a phone newsletter (new, so the short version could not be fitted to it). One run each on Opus 5.6 and Haiku 5.5. Fresh judges compared screenshots without knowing the source.

| Comparison | Opus 5.6 | Haiku 5.5 |
|---|---|---|
| First short version against 1.1.1 | Better on 3, worse on 1 (small) | Better on 4 |
| First short version against no skill | Not run | Worse on 2 of 2 (one small, one moderate) |
| Revised short version against 1.1.1 | Better on 2 of 2 (small) | Better on 2, worse on 1 (small) |
| Revised short version against no skill | Better on 1 of 1 (small) | Better on 2 (one large), worse on 1 (moderate) |

**What the first round showed, and the rule it led to:**

| Mistake | Rule |
|---|---|
| The title dropped the user's message although a limited form of it was true | Keep the message and add the limit |
| Titles, notes and sources inside the SVG collided, were cut off, or shrank to 6 px on a phone | Put them in HTML around the SVG; draw phones separately; check each width |
| A difference was labeled in the wrong direction | A ahead is positive |
| A second panel of statistics crowded a slide | Prefer one view |
| The script failed charts whose context marks were all gray on purpose | Give those marks one shared `data-series` name |

The revised version took "one view" too far on the survey request: the chart left out the scores themselves. The rule now says to keep the values the title rests on visible. One more Haiku run with that wording did so; it was looked at, not judged blind. The sentence in step 6 about checking a separate phone drawing by eye was added last and has not been tested.

**Cost against 1.1.1 on the same requests** (one run each, so small differences are noise): the first short version used 19% fewer tokens and 18% less time on Opus, and 6% fewer tokens and 4% more time on Haiku. The revised version gave most of that back, because it makes agents draw for the phone and look at every width: 3% fewer tokens and 3% more time on Opus, 4% more tokens and 30% more time on Haiku. **The gain is better charts, not a cheaper run.**

**Limits.** One run per cell shows large effects only. No request covered dashboards, maps, networks, interaction or motion, so whether agents open `rules.md` when they need it is untested.
