---
name: chart-craft
description: "Choose, draw and present any chart so it is honest, readable and accessible. Covers the whole job in eight layers: the brief (one point, audience, medium); the form (the chart that fits the data types and the reader's task); honest encoding (zero baselines for bars, area-true symbols, no 3-D, uncertainty drawn for the task); legibility (text size and contrast, ticks, axes); color (safe for color-blind readers, grayscale and dark mode); guided reading (a takeaway title checked against the data, direct labels, annotations, emphasis); composition and medium (small multiples, dashboards, interaction, motion, small screens); and access (text alternative, data table, keyboard). Every rule carries its evidence grade from research, standards and style guides. A standard-library Python script checks an SVG or HTML chart, or a palette. Use when choosing, drawing or reviewing a chart, graph, plot or dashboard, or when asked which chart fits the data or how to make one clearer or more honest."
version: 1.1.1
tags: [visualization, charts, dataviz, design, accessibility, color, wcag, honesty, annotation, dashboards, svg]
---

# Chart Craft

Choose and draw a chart so that a reader gets its point quickly and the point is true. The skill covers the whole job: which chart fits the data and the reader's task, then scales, marks, text, color, emphasis, layout, motion, access and the final check.

`references/background.md` lists the sources behind every rule, with their grades, and the trade-offs made. Read it before you change the skill. You don't need it to use the skill.

## Hard rules

1. **Truth beats beauty.** No drawing choice may change what the data says. When honesty and looks conflict, honesty wins.
2. **One point per chart, for one reader.** Write the point (for an exploratory view, the question it serves) and the reader down before you draw. If one chart cannot carry the point, use two.
3. **Rules carry their grade.** Each rule below says how strong its evidence is. Treat **must** rules as defects when broken. Treat **should** rules as defaults that you may break for a stated reason. A number chosen for this skill (11 px, ΔE₀₀ 10) is a heuristic even inside a **must** rule: the defect it guards against is established, but the exact threshold is adjustable. Never present such a number as measured.
4. **Check the real artifact.** Judge the exported file at the size and on the background it will be seen, never the editor preview.
5. **Tool-agnostic and brand-neutral.** The rules apply to any library, language or medium. Do not copy another organization's brand colors, fonts or templates. Describe sources in your own words.
6. **Data in words too.** Every chart that carries data ships with a text alternative and a way to reach the numbers.

## Time log

Write two log lines, so a later usage study can measure how long this skill took. Write each one as plain text on a line of its own: not in a code block, and not through a tool. The code spans below only show the text; write it without the backticks.

- **Start:** before step 1, write `[skill-log] skill=chart-craft event=start`.
- **End:** after the chart or review is delivered, or when you stop early, write `[skill-log] skill=chart-craft event=end`.
- If the caller gave you a task id, add `task=<id>` to the end of both lines. Add no other fields.

---

## The model: eight layers and a check

Work through the layers in order. Each one answers one question. A later layer never undoes an earlier one: a beautiful annotation cannot fix a dishonest scale.

| # | Layer | Question it answers |
|---|---|---|
| 1 | **Brief** | What is the one point, who reads it, and where (page, slide, phone, print, dashboard, interactive)? |
| 2 | **Form** | Which chart shows these data types for this task, with the main comparison on the most accurate channel? |
| 3 | **Honest encoding** | Does the ink match the numbers, and is the uncertainty shown in a way readers read correctly? |
| 4 | **Legibility** | Can every word and number be read at the final size and contrast? |
| 5 | **Color** | Does each color carry meaning, and does it still work without full color vision, on every background, and (for ordered scales) in grayscale? |
| 6 | **Guided reading** | Does the reader see the point first: title, emphasis, labels, annotations, context? |
| 7 | **Composition and medium** | Do several views agree with each other, and does the chart fit its medium, including interaction and motion? |
| 8 | **Access** | Can a reader who cannot see the chart, or cannot use a mouse, get the same information? |
| ✓ | **Check** | Does the finished file pass the script and the review questions in step 8? |

Grades used below:

- **D**: a documented standard (for example WCAG 2.2).
- **E**: an empirical result (a controlled study or a coded corpus).
- **C**: canon (widely cited textbooks and frameworks, and the consensus of published style guides).
- **H**: a heuristic (practitioner advice, or a threshold chosen for this skill).

### 1. Brief

| ID | Rule | Level | Grade |
|---|---|---|---|
| B1 | Write the chart's point as one plain sentence before you draw. That sentence becomes the title (G1) and opens the text alternative (A2). For an exploratory view, write the question it serves instead. | must | C |
| B2 | Name the reader and the medium. A talk, a document, a phone, print, a dashboard and an exploratory tool need different choices (text size, density, motion, interaction). | must | E, C |
| B3 | Decide whether the chart **explains** (author-driven: it carries a message) or **explores** (reader-driven: it supports open questions). An explanatory chart needs a takeaway title (G1) and annotations. An exploratory one is titled by the question it serves and starts from an overview (M5). | should | C |
| B4 | Give every number a context: a target, an average, a prior period or a comparison group. A number alone does not tell the reader whether it is good or bad. | should | C |

### 2. Form: match the chart to the data and the task

| ID | Rule | Level | Grade |
|---|---|---|---|
| F1 | **Name the data and the task first.** For each variable, say its type: categories, ordered categories, quantities, time, places, or links (a network or hierarchy). Then say what the reader must do with it: compare, rank, see change, see a distribution, see a relation, see parts of a whole, find a place, follow a flow, or plan a schedule. The form follows from these two, not from habit or looks. | must | C |
| F2 | **Show all the facts and only those.** The form must not imply facts the data lacks: no line joining unordered categories, no ordered color scale for plain categories, no stacked total for values that do not add up, and no part-of-whole form for parts that do not make a whole. | must | C |
| F3 | **Put the main comparison on the most accurate channel.** Readers judge position on a shared axis best. Then come position on separate axes, length, angle and slope, area, and last volume, shade and hue. Give the comparison that carries the point to the best channel available, and leave the weaker channels for secondary facts. | should | E |
| F4 | **Prefer the familiar form** when two forms do the job equally well. An unfamiliar form needs a reading guide (G8). | should | C |
| F5 | **Count before you choose.** Many categories, series or facets change the answer: sort and trim long category lists, use small multiples for many series (M1), and aggregate or bin dense data before you plot it. | should | C, E |
| F6 | **Uncertainty is part of the form.** When the data has a range, choose the form from the uncertainty table in layer 3 (H9), not as an afterthought. | must | E |

Use this table as a starting point. Pick the row by the reader's task, then check F2 and F3.

| Task | Start with | Avoid |
|---|---|---|
| Compare amounts across categories | Bar (horizontal when labels are long) or dot plot, sorted unless the order is natural | Pie, 3-D, bubbles |
| Rank | Sorted bar or dot plot | An unsorted bar |
| See change over time | Line for continuous time; columns for a few separate periods; a slope chart for two points in time | A pie per period; stacked areas when non-bottom series must be compared |
| Compare with a reference (deviation) | Diverging bar, or a line around a baseline | Two lines left for the reader to subtract |
| See parts of a whole | One stacked bar, or a pie or donut for a few parts read against the whole; a treemap for many or nested parts | A pie when parts must be compared with each other (use a bar) |
| See a distribution | Histogram, strip or beeswarm dot plot, or a box or violin plot with the points | A bar of the mean |
| See a relation between two quantities | Scatterplot, with a trend line if one is claimed; a binned heatmap when points overlap heavily | A dual-axis line chart |
| See three or more variables | Small multiples, color or size on a scatterplot, a scatterplot matrix or parallel coordinates | Static 3-D. Use 3-D only for spatial data the reader can rotate |
| Find patterns across two categories | Heatmap (a table of colored cells) | Many grouped bars |
| Find a place | A choropleth of rates or shares (never raw counts); proportional symbols for counts | A choropleth of counts, which mostly shows where people live |
| Follow a flow or network | Sankey diagram for flows; node-link diagram for sparse networks; adjacency matrix for dense ones | A hairball of overlapping links |
| Plan a schedule or show phases | Gantt chart | A table of dates alone |
| Show one number | The number with its comparison (target, prior period or change), or a bullet chart | A gauge or dial |
| Show uncertainty | See the uncertainty table under layer 3 | Error bars on a bar |

### 3. Honest encoding

| ID | Rule | Level | Grade |
|---|---|---|---|
| H1 | **Bars and filled areas start at zero** on a linear scale. A note or a broken-axis mark does not undo a cut baseline: readers still overrate the difference. | must | E |
| H2 | For **lines and dots**, choose the value range on purpose so the slope matches the size of the effect that matters, and say where the axis starts. Neither "always zero" nor "fit tight to the data" is a rule. When the measure has a known spread, a range of about 1.5 standard deviations served readers best in one study. | should | E |
| H3 | **Ink is proportional to value.** The drawn ratio between two marks equals the data ratio (Tufte's lie factor stays at 1; the script allows 5%). Size symbols by **area** (radius ∝ √value), never by radius, and add a size key with two or three reference circles. | must | E, C |
| H4 | **No 3-D, depth, tilt, extrusion, shadow, glow or gradient on data marks.** Depth slows reading and costs accuracy, and a tilted pie misleads. The one exception is a gradient that encodes uncertainty. | must | E |
| H5 | **Images only as data.** A pictogram may be the mark itself (one icon = N units, repeated at one size, never stretched). Pictures beside or behind the data distract. | should | E |
| H6 | **The value axis runs the usual way** (up or right means more). Invert it only when the convention demands it (depth, rank) and the label says so. | must | C |
| H7 | **Aspect ratio is a claim about slope.** Do not stretch or squash a line chart to make a trend look steeper or flatter. Where slope matters, aim for an average segment angle near 45°. When long trends and short cycles both matter, use one panel per scale. | should | E |
| H8 | **No two value axes with different units** in one plot. Use two aligned charts, or index both series to a common base (for example 100 = first year). The exception is one quantity in two units (°C and °F). | should | C |
| H9 | **Uncertainty is drawn for the reader's task** (see the table below). Every interval says what it is (SD, SE, or a % confidence, credible or prediction interval), and whether comparisons are paired. | must | E |
| H10 | **State the data's limits on the chart:** source, date, exclusions, smoothing and known gaps (for example "2020 onward only" or "gender recorded as binary in source"). The window, filter and baseline frame the reading, so name them. | must | C |

**Drawing uncertainty.** Pick the form by what the reader must do. Hard-edged boxes and bands make readers treat the edge as a real limit, so use fades or layered intervals (50/80/95%) unless the edge is real.

| Reader's task | Draw | Avoid |
|---|---|---|
| Read one estimate and its range | A dot with an interval line, or layered intervals | A filled bar with error bars: readers judge values inside the bar as more likely (the within-the-bar bias) |
| Judge whether A beats B | The difference with its interval, or many sampled outcomes (a static ensemble, or animated draws where motion is allowed) | Two separate intervals left for the reader to compare |
| Turn a forecast into a probability (lay readers) | A quantile dot plot (a small, countable number of equal dots, for example 50, each one a fixed share) or a cumulative curve | Only text such as "±5 min" |
| See the spread of raw data | The raw points (strip, beeswarm), or a violin with the points | A bar of the mean |

### 4. Legibility

| ID | Rule | Level | Grade |
|---|---|---|---|
| L1 | **Text is legible at the final display size:** at least 11 px by default (the script's `--min-font`), tick labels about 12 px or more, and the title the largest text. Too-small chart text is a defect all the style guides name; WCAG sets no minimum, so the 11 px floor itself is a heuristic. Shrink the chart to its published size and look again. | must | C, H |
| L2 | **Text contrast is at least 4.5:1** against what is directly behind it, or 3:1 for large text (≥ 24 px, or ≥ 18.66 px bold). Do not round: 4.49 fails. A label on a bar is measured against the bar. | must | D |
| L3 | **Text is horizontal and real.** Draw labels as text, not outlined paths. Before you rotate tick labels, shorten them, abbreviate (K, M), thin the ticks or swap the axes. A rotated y-axis title is acceptable; better, put the unit in the subtitle or at the top of the axis. | should | H, D |
| L4 | **Ticks are round and even:** steps of 1, 2, 2.5 or 5 × 10ᵏ, one number format per axis (same decimals, same suffix), thousands separators, and a range that the data fills without much empty space. | should | H |
| L5 | **Every axis says its unit** (in the axis title, the subtitle or the tick format), unless the labels are self-explaining (years, category names). | must | C |
| L6 | **Context is quiet:** gridlines and axes are thin, light, behind the data and lighter than the marks. Use fewer gridlines than the tool's default, on the value axis only, and none when the values are labeled. Keep a stronger zero line. | should | E, C |
| L7 | **Nothing overlaps:** no text on text, and no label hiding a mark. | must | C |
| L8 | **Keep the structure readers expect.** Bars keep their bodies, and at least one axis or baseline and its labels stay. Minimalism that strips these makes charts harder to read, not easier. | should | E |

### 5. Color

| ID | Rule | Level | Grade |
|---|---|---|---|
| K1 | **Color carries meaning or nothing.** Use different colors only for data that means different things. | must | C |
| K2 | **Match the scheme to the data:** distinct hues for categories, one hue from light to dark for ordered values, two hues around a meaningful midpoint for divergence. Lightness changes evenly along an ordered scale with no reversals, so it reads in grayscale. **No rainbow or jet maps** for ordered data. | must | E, C |
| K3 | **Never color alone.** Every color-coded series also differs by a direct label, marker shape, dash pattern or position. A color-only legend does not meet this. | must | D |
| K4 | **Marks contrast with the background at 3:1 or more** (lines, bars, points). Neighboring filled segments (pie slices, stacks) are 3:1 apart, or separated by a background-colored gap. Exception: the values are also shown as text. | must | D |
| K5 | **Series stay apart under color-vision deficiency.** About 1 in 12 men of European descent have red-green deficiency. Test the palette with a simulator: the script flags pairs closer than ΔE₀₀ 10 under simulated protan or deutan vision. Thin lines and small dots need more separation than large areas, mostly in lightness. | must | E, H |
| K6 | **Few categorical colors:** about 5 or fewer is comfortable and more than 8 is too many. Beyond that, highlight a few, gray the rest, group into "Other", or use small multiples. | should | C, H |
| K7 | **Check every theme.** Run the contrast and difference checks once per background (light and dark). A palette that passes on white can fail on near-black, and the reverse. On dark backgrounds, drop near-black series and lighten deep blues and reds. | must | D, H |
| K8 | **Same thing, same color,** across every chart in a set, and no color reused for two meanings. | must | E, C |

A color-blind-safe palette is not automatically a high-contrast one. For example, the Okabe-Ito palette stays well apart under all three simulated deficiencies, but its orange, sky blue and yellow fall below 3:1 on white. Fix that with darker variants, outlines or value labels. Distinct grayscale steps cannot cover more than about three categories, so for categories rely on K3, not grayscale.

### 6. Guided reading

| ID | Rule | Level | Grade |
|---|---|---|---|
| G1 | **The title states the takeaway** as a short active sentence that the data supports, for example "Sales rose 12% after March" rather than "Sales by month". Use measured words ("rose 12%", not "soared"). A skeptic who reads the chart should agree with the title. An exploratory view (B3) has no single takeaway, so its title names the question it serves. | must | E |
| G2 | **Check every number in the title and annotations against the data.** The title steers what readers take from the same chart, so a title the data does not support misleads. A mismatch is a defect. | must | E |
| G3 | **A subtitle says what was measured, where and when.** Notes give definitions and methods. A source line gives who collected the data and when. | must | C |
| G4 | **Emphasize by subtraction:** draw context in a neutral gray and the point in one accent color. Use one emphasis channel at a time. | should | E, C |
| G5 | **Label directly** at line ends or next to marks instead of using a legend. If a legend cannot be avoided, put it near the data in the same order as the data (for example, by each line's last value). | should | E, H |
| G6 | **Annotate the point:** explain the surprise, mark events, thresholds and benchmarks, and state relations or numbers ("doubled since 2015"), not encodings ("blue is 2024"). Put each annotation next to its mark. Readers in one study preferred the most annotated version, so do not cap annotations by count. Cap clutter instead: no overlaps, and remove what does not help reading. | should | E |
| G7 | **Order categories meaningfully:** by value, unless they have a natural order (time, size bands, a scale). | should | C |
| G8 | **Add a reading guide** to any chart form the audience may not know ("How to read this chart"). | should | C |

### 7. Composition and medium

| ID | Rule | Level | Grade |
|---|---|---|---|
| M1 | **Overlay or small multiples:** overlay a few series when the values compared sit close together. Use small multiples when there are many series or the compared values sit far apart. About 4–5 lines is a common point to switch. | should | E, H |
| M2 | **Small multiples share scales,** mark types, colors and order. A panel with its own scale says so on that panel. Values that must be compared share one aligned axis. | must | E, C |
| M3 | **Views agree:** in a set of charts, the same field has the same scale and color, and different fields do not share palette colors. Flag any deliberate exception in a note. | must | E |
| M4 | **A dashboard has a stated purpose and reader** (monitor, decide, learn, communicate). A monitoring dashboard fits one screen, and every number on it carries a comparison (target, prior period, range). | should | C, E |
| M5 | **Interaction starts with an overview** of all the data. Detail on demand (tooltips, drill-down, filters) sits on top of the overview, never instead of it. Add an interaction only when it serves a stated task. Linked views highlight the same items together. | should | C |
| M6 | **Motion explains change in place,** about 1 s per stage, at most two stages (for example axes first, then marks). Each mark keeps its identity, and no frame shows false values. Never show a trend only through animation: give a static view (lines, traces or small multiples) for analysis. | should | E |
| M7 | **Small screens keep the message, not the density:** keep the title, the key annotation and the highlighted series. Fit by cutting ticks, shortening labels, aggregating or transposing, never by shrinking text under L1. | must | E |
| M8 | **The title lives where the medium expects it:** in the caption for a paper, as a page heading next to the image for an accessible web page, and inside the image for a standalone graphic or slide. | should | C |
| M9 | **One house style:** apply one reusable theme (text, axes, grid, palette roles for context, normal and highlight) to every chart in a set. | should | C |

### 8. Access

| ID | Rule | Level | Grade |
|---|---|---|---|
| A1 | **The chart has an accessible name** that says what it shows: `<svg role="img">` with a `<title>` child (first child is safest), `aria-label` or `aria-labelledby`, or `<img alt>`. "Chart" or a file name is not a name. | must | D |
| A2 | **A long description** (`<desc>`, `aria-describedby` or a caption) opens with one short clause on the chart's form, gives the main trend in plain words and two or three key numbers, and keeps interpretation in a separate, labeled sentence. Describe the data ("sales fell from 40 to 25"), not the picture ("the blue bar is shorter"). | must | D, E |
| A3 | **The numbers are reachable:** a real HTML `<table>` with header cells and units (it may sit in `<details>`), or a data download link. Never only an image of a table. | must | D, E |
| A4 | **Keyboard and focus:** every interactive mark, legend toggle or control can be reached with Tab or the arrow keys and shows a visible focus style. Anything shown on hover is also shown on focus. | must | D |
| A5 | **Reduced motion:** every animation and transition has a `prefers-reduced-motion` branch, and auto-playing motion longer than 5 s can be paused. | must | D |

### Go back to the form

Some drawing problems can only be fixed with a different form. Stop and go back to layer 2 when:

- a mean or estimate with an interval is drawn as a bar (use a dot and interval, or the raw data);
- readers must compare the parts of a pie with each other rather than with the whole (bars read better than angles and areas);
- 3-D seems needed for three or more abstract variables (use position plus color or size, small multiples or a scatterplot matrix; real 3-D only for spatial data, and only when it can be rotated);
- two different units seem to need two y-axes (use two charts or an index);
- one chart cannot carry the point at the medium's size (split it).

### When rules conflict

| Conflict | Resolve it this way |
|---|---|
| Faint gridlines (preferred in studies) versus WCAG 3:1 for graphics readers need | Make gridlines unnecessary by labeling the values (or giving a table). Then they may be faint. Otherwise give them 3:1 and keep them thin and behind the data. |
| Declutter versus heavy annotation | Both hold. Remove decoration and repeated labels; add explanatory text. |
| A takeaway title versus a neutral title | State the takeaway in measured, checkable words (G1, G2). |
| Log scales: right for ratios, misread by general readers | Use a log scale for ratio or growth questions with a technical audience, or with a note. Otherwise use an indexed or percentage-change chart. |
| A color-blind-safe palette with low-contrast members | Keep the hues, then darken or outline the weak members, or label the values. |
| WCAG 2 contrast versus newer perceptual contrast models in dark mode | WCAG 2 decides pass or fail. A newer model may be reported as advice only. |

---

## Evidence for review findings

When you review a chart, grade each finding:

- **Reproduced:** confirmed by running something (the script, a render at the final size, a simulator).
- **Strong:** you read the file or the rendered chart at the cited place.
- **Weak:** a proxy, such as a tool's claim or a file name.
- **Guess:** no supporting observation. Say what would confirm it.

A **must** finding needs reproduced or strong evidence. (This follows the `/evidence-driven-reasoning` skill.)

---

## Procedure

### Step 1: Brief

Write down the point (B1), the reader, the medium and explain-or-explore (B2, B3), and the comparison that gives the numbers meaning (B4).

### Step 2: Choose the form

Name the data types and the task (F1), pick a row from the task table, then check that the form shows only the data's facts (F2) and puts the main comparison on the best channel (F3). Count categories and series (F5). If the data has a range, choose the uncertainty form now (F6).

### Step 3: Encode honestly

Set the scales (H1, H2, H6, H7, H8). Size marks by length, position or area (H3). Draw marks flat (H4, H5). Draw the uncertainty form chosen in step 2, and name every interval (H9). Write the source and data-limits line (H10).

### Step 4: Make it legible

Set the text sizes for the final display size, the contrast, the ticks, the units and the quiet context (L1–L8).

### Step 5: Color

Pick the scheme by data type (K2), limit the count (K6), and add a non-color cue (K3). Run the palette check for each background:

```bash
python3 -I SKILL_DIR/scripts/check_chart.py --palette "#0072B2,#D55E00,#009E73" --bg "#ffffff" --bg "#121212"
```

### Step 6: Guide the reading

Write the title from the step 1 sentence (G1), and check its numbers (G2). Add the subtitle and source (G3). Gray the context and color the point (G4). Label directly (G5). Annotate (G6). Order the categories (G7).

### Step 7: Compose for the medium

Apply M1–M9 when there are several views, a dashboard, interaction, motion or several screen sizes.

### Step 8: Check

1. **Run the script** on the exported SVG or HTML (see "Script") at the real display width. Fix every `FAIL`. Fix each `WARN` too, or write down why it stays.
2. **Look at the rendered result** at its final size, on each background, and once in grayscale or through a color-vision simulator.
3. **Stress the claim:** shuffle the category order, drop the most extreme point, double one value and, where it applies, change the aggregation (sum or mean) or the bin width. A mark should move only when its own value changes. If the title's claim reverses, weaken the claim or show how sensitive it is.
4. **Ask the review questions** the script cannot answer:
   - Does the title state a takeaway the data supports, in measured words (G1, G2)?
   - Is the point the most prominent thing on the chart (G4)?
   - Do the annotations state numbers or relations next to their marks (G6)?
   - Does the description talk about the data, not the picture (A2)?
   - Would a reader who has not seen the data get the point? If you can, ask one.

---

## Script

`check_chart.py` lives in this skill's `scripts/` folder. In the commands below, `SKILL_DIR` means the folder that holds this `SKILL.md`. The script needs Python 3.8+ and the standard library only, and writes nothing except the `--json` file. `-I` runs Python in isolated mode, so files in the current folder cannot change its behavior.

```bash
# A chart file (SVG, or HTML with inline SVG), at its real display width.
python3 -I SKILL_DIR/scripts/check_chart.py chart.svg --width 640

# Both themes, warnings treated as failures, full result saved.
python3 -I SKILL_DIR/scripts/check_chart.py page.html --bg "#ffffff" --bg "#121212" --strict --json result.json

# A palette on its own: contrast per background, color difference per pair under
# normal and simulated protan, deutan and tritan vision, and the lightness of each color.
python3 -I SKILL_DIR/scripts/check_chart.py --palette "#0072B2,#D55E00,#009E73,#CC79A7"

python3 -I SKILL_DIR/scripts/check_chart.py --help
```

| Option | Use it when |
|---|---|
| `--bg COLOR` | You want a background other than the one the chart sets (a full-size first `<rect>`, or the `<svg>` style), or several themes. Repeat it once per theme. The default is the chart's own background, or else white. |
| `--width PX` | The SVG has a `viewBox` and is shown at a width the file does not state. Font sizes are scaled to this width. |
| `--min-font PX` | The medium needs a different text floor (default 11). |
| `--strict` | A `WARN` should fail the run too. |
| `--json PATH` | You want every finding, with rule ids and line numbers, in a file. |
| `--palette LIST` | You are choosing colors before drawing. |

Each finding prints as `FAIL` or `WARN` with its rule id and source line. Some **must** rules can only be guessed from the file (A2 description, A3 table, G3 source), so the script warns about them rather than failing. Use `--strict` when they should block. The exit code is `0` when nothing failed (with `--strict`, nothing failed or warned), `1` otherwise, and `2` for bad input (a missing file, no `<svg>`, a value that is not a color, a file the parser cannot handle, or a `--json` path that cannot be written). A `prefers-reduced-motion` rule counts for a chart when it sits in that chart's own `<svg>` or in page-level styles and scripts, not inside another chart.

**Tag the chart so the script can find the data.** Most libraries let you add attributes. Without tags, the mark, color and honesty checks are skipped (`WARN TAG`).

| Tag | Put it on | Enables |
|---|---|---|
| `data-series="name"` | each data mark, or the group that holds a series | mark contrast, series color difference, color count, effects on marks |
| `class="mark"` | data marks that do not belong to a named series | mark contrast and effects on marks (all such marks count as one series) |
| `data-encodes="scale"` | cells colored by a continuous scale (heatmaps) | exempts them from mark contrast (K4) |
| `data-value="12.5"` | each bar `<rect>` or symbol `<circle>` | bar lengths proportional to values, symbol area (bars drawn as `<path>` are not measured) |
| `data-axis="x"`, `"y"`, `"y2"` | each axis group | tick format and steps, rotated tick labels, dual axes |
| `data-role="interval"` | each interval mark (whisker, band) | interval names, interval drawn on a bar |
| `data-encodes="uncertainty"` | a mark whose gradient shows uncertainty | exempts it from the no-gradient rule |
| `data-scale="log"` | a log-scaled group or axis | skips the bar-length and tick-step checks |
| `data-values-shown="true"` | the `<svg>`, when every value is also shown as text | lowers low mark contrast to a warning |
| `<text data-series="name">` | a direct label | counts as the series' non-color cue |

The script's findings use the rule ids from the layer tables. It checks:

- **Honest encoding:** H1 bar length against `data-value`, H3 symbol area, H4 3-D transforms, skew, filters, gradients and squashed circles on marks, H5 decorative images, H8 two axes in one direction, and H9 intervals with no name or drawn on a bar.
- **Legibility:** L1 font size, L2 text contrast against each background, L3 missing text and rotated tick labels, and L4 tick format and steps.
- **Color:** K2 rainbow-like color scales, K4 mark contrast, K5 series difference under normal and simulated vision, and K6 color count.
- **Guided reading:** G3 a source line.
- **Access:** A1 name, A2 description, A3 table or download link (on HTML pages), and A5 reduced motion.

**What the script cannot see.** It reads the file, not a rendered image:

- It does not judge the choice of form (layer 2). Only one form mistake shows in the file: an interval drawn on a bar (H9).
- It has no layout engine, so it cannot find overlapping text, labels on top of marks, or contrast against anything other than the background.
- It understands simple CSS only (tag, class and id selectors). It ignores rules inside `@media` blocks, so to check a dark theme, pass that theme's background with `--bg` and export the dark version.
- It does not follow `<use>` references or read canvas or raster images. Bars drawn as `<path>` (common in Vega and d3) get no bar-length check.
- It treats any `@keyframes`, and any `animation` or `transition` with a non-zero length, inside the `<svg>`, and any d3 `.transition()` call on the page, as motion.
- The ΔE₀₀ 10 and 20 thresholds come from calibrating a few well-known palettes. They are heuristics, not measured limits.
- The protan and deutan simulation (Machado et al. 2009) is a good red-green screen. Its tritan results are less certain, so they only warn.

Everything it cannot see belongs to step 8's visual look and review questions.

**Testing the script.** If you change it, run its tests first. They use the standard library only and run in about a second. They include the 34 published CIEDE2000 reference pairs.

```bash
python3 -I -m unittest discover -s SKILL_DIR/scripts/tests -t SKILL_DIR/scripts/tests

# Same tests, plus line coverage and the uncovered line numbers.
# Exits 1 if a test fails, 2 if coverage is below --fail-under.
python3 -I SKILL_DIR/scripts/tests/coverage_report.py --fail-under 99
```

The coverage runner runs the command-line tests inside its own process, so their lines count too. The only line it cannot see is the final `sys.exit(main())`, which the normal test run covers.

---

## Report

When you review a chart, or hand one over, write in plain words: the answer first, short active sentences, one term per idea, and each technical term defined the first time it appears. (This follows the `/crystal-clear` skill.)

For a review:

1. **Answer:** two or three sentences on whether the chart is honest and readable, its worst problem, and the one fix that helps most.
2. **Must fix:** broken **must** rules, worst first, each with its rule id, where it is, its evidence grade and the fix.
3. **Should fix:** broken **should** rules, each with the fix, or the stated reason to keep it.
4. **Good:** what works and should stay.
5. **Limits:** what was not checked (for example interaction never tried, or no dark theme exported).

## Anti-patterns

- **Form by habit:** a pie for a trend, a line through unordered categories, a choropleth of raw counts, or bars for a mean with an interval.
- **Prettiness over truth:** a cut bar baseline, radius-scaled bubbles, 3-D or a shine on marks.
- **A label for a title:** "Revenue by quarter" when the point is "Revenue fell for the first time in five years".
- **A title the data does not support,** or numbers in it that do not match the chart.
- **Color-only meaning:** a legend of colored squares as the only way to tell series apart.
- **The preview as the proof:** checking in the editor at full size instead of the export at its real size.
- **A rainbow for ordered data.**
- **Error bars on bars for means,** and intervals with no name.
- **A rule enforced beyond its evidence:** for example a hard cap on annotations, or "every line chart starts at zero".
- **Accessibility added last:** a chart with no name, no description and no table.
- **Animation as the only way to see a trend.**
