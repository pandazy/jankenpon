---
name: chart-craft
description: "Choose, draw or review a chart so that its point is true, easy to see and readable by everyone. Covers the brief, the chart type, honest scales, uncertainty, titles and labels, color (including color blindness and dark mode), phone layouts and access for screen readers. A standard-library Python script checks an SVG or HTML chart, or a palette, for problems the eye misses. Use when choosing, drawing or reviewing a chart, graph, plot or dashboard, or when asked which chart fits the data, or how to make one clearer or more honest. Not for diagrams of systems or processes that carry no data."
version: 1.2.0
tags: [visualization, charts, dataviz, design, accessibility, color, wcag, honesty, annotation, dashboards, svg]
---

# Chart Craft

A good chart makes one true point that its reader gets quickly. When honesty and looks conflict, honesty wins. The advice fits any library or medium.

Read more only when you need it:

- `references/rules.md`: every rule with its evidence, and a table of chart types by task. Read the matching part for a chart type you rarely draw, a dashboard, a set of charts, interaction, motion or a log scale, or when someone asks why a rule holds.
- `references/script.md`: all script options and tags, and what the script cannot see.
- `references/background.md`: sources and design decisions, for changing this skill.

## Time log

Write two plain-text lines, each on its own line, without the backticks and not through a tool: `[skill-log] skill=chart-craft event=start` before step 1, and `[skill-log] skill=chart-craft event=end` when you deliver or stop early. If the caller gave you a task id, add `task=<id>` to both.

## Step 1: Find the true point

Write down the point in one sentence, the reader, and where they will see the chart (slide, page, phone, dashboard).

**Test the point against the data before you draw.** The user may ask for a claim that the data does not support. Check:

- **Is the difference larger than the noise?** Use the sample sizes and spreads. Work out the interval of the *difference*, not only of each value.
- **Could something else explain it?** Look for another event at the same time, a part period, a missing value or a changed definition.
- **Does it survive a small change?** Drop the most extreme point, or change the period or the grouping.

If the claim is partly true, keep the user's message and add the limit that makes it true: "fastest growing since early 2025". If it fails, draw the strongest claim that holds. Either way, tell the user first what you changed and why.

## Step 2: Choose the form

Decide what the reader must do, then put that comparison on a shared position axis, which people read most accurately.

- **Compare or rank:** sorted bars or dots.
- **Change over time:** a line; columns for a few separate periods.
- **Parts of a whole:** one stacked bar, or a pie with a few parts.
- **Distribution:** a histogram or the raw points, not a bar of the mean.
- **Relation between two quantities:** a scatterplot.
- **Two different units over time:** two aligned panels, not two y-axes. The scales of a dual axis are arbitrary, so it can suggest any link you like.
- **One number:** the number with its comparison, not a gauge.

The form must not imply facts the data lacks: no line across unordered categories or a gap in the data. Draw a part period lighter or dashed, and say that it is partial.

**When the data has uncertainty, draw what the reader must judge:**

| The reader must | Draw |
|---|---|
| Decide whether A beats B | The difference with its own interval, with A ahead on the positive side. Two separate intervals leave the reader to guess. |
| Read one estimate | A dot with an interval line, never a bar with an error bar |
| Judge a chance | A small number of countable dots, each an equal share |

Say what every interval is (for example "95% confidence interval"). Prefer one view that answers the question. Keep the values the title rests on visible in it, and put the other statistics in the table.

## Step 3: Draw it honestly

- **Bars and filled areas start at zero.** A broken-axis mark does not repair a cut baseline. Lines and dots may start elsewhere: choose the range on purpose, and say so.
- **Size means value.** Scale circles by area, not by radius.
- **Keep marks flat:** no 3-D, shadows, or gradients for decoration.
- **Print the unit, the period, the source and the known gaps** on the chart.

## Step 4: Make the point easy to see

- **The title states the takeaway** in measured words, with the number that matters: "Sales rose 12% after March", not "Sales by month". Check each number in it against the data.
- **On a web page, put the title, subtitle, notes and source in HTML around the SVG,** inside the same `<figure>`. There they wrap. Inside the SVG they get cut off, or shrink on a phone.
- **Gray the context and give the point one accent color.** The same thing keeps the same color everywhere.
- **Label lines and marks directly** instead of using a legend.
- **Label only the values that carry the point.** The rest belong in the table; a number on every point is clutter.
- **Mark the events that explain the shape,** next to where they happen.
- **Keep the axis, the baseline and a few round ticks.** Make gridlines faint, or drop them when the values are labeled.

## Step 5: Make it work for every reader

- **Text** is at least 11 px at the final size, with contrast of 4.5:1. Marks have 3:1 against the background.
- **Color is never the only cue.** Add a label, a shape, a dash or a position. Avoid rainbow scales for ordered data.
- **Dark mode** needs its own colors, checked against its own background.
- **Phone:** give narrow screens their own drawing with fewer ticks and shorter labels. An SVG that scales down shrinks its text too: 12 px in a 760 px drawing becomes 6 px on a phone. Keep the title, the key label and the highlighted series.
- **Screen readers:** give the chart a name (`<svg role="img">` with a `<title>`), a short description of the trend with two or three key numbers, and a real table of the data, which may sit in `<details>`.
- **Interaction and motion:** everything on hover also works with a keyboard, and motion respects `prefers-reduced-motion`.

Skip what the medium cannot use, such as a phone layout for a slide.

## Step 6: Check the finished file

1. **Run the script** at each width the chart will have, for example 640 and 350 for a page that people also read on a phone. `SKILL_DIR` is the folder that holds this file.

   ```bash
   python3 -I SKILL_DIR/scripts/check_chart.py chart.html --width 640
   python3 -I SKILL_DIR/scripts/check_chart.py --palette "#0072B2,#D55E00" --bg "#ffffff" --bg "#121212"
   ```

   It checks marks only when they are tagged: put `data-series="name"` on each data mark or its group and on its direct label, `data-value="12.5"` on each bar, `data-axis="x"` or `"y"` on each axis group, and `data-role="interval"` on each interval. Give marks that share one color on purpose, such as gray context lines, one shared name (`data-series="others"`). Fix every `FAIL`. Fix each `WARN` or have a reason to leave it. The script reads the default theme and layout only. Check the dark colors with `--palette`. If the page has a separate phone drawing, run the script at the wide width only, and check the phone drawing by eye.

2. **Look at the rendered chart** at each width and in each theme. The script cannot see text that touches a line or other text, clutter or a wrong chart type. If you cannot render it, say so.
3. **Read it as a stranger.** Is the point the first thing you see? Would a skeptic agree with the title?

## Reviewing a chart

Check in this order, because a later fix cannot save an earlier fault: the claim, the form, the scales, the missing facts (unit, period, source), then text, color and access. Recalculate the claims, and measure the drawn sizes against the values.

Report in plain words:

1. **Answer:** whether the chart can be used, its worst problem, and the fix that helps most.
2. **Must change,** worst first: what is wrong, how it misleads or whom it shuts out, and the fix.
3. **Should change,** in a line each.
4. **Keep,** and what you did not check.

The script's rule ids, such as `H1`, are for you. Leave them out of the report, because the reader has no list to look them up in. State what you measured, and mark anything you only suspect.
