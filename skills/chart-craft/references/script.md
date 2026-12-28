# The chart checker

`check_chart.py` lives in this skill's `scripts/` folder. In the commands below, `SKILL_DIR` means the folder that holds `SKILL.md`. The script needs Python 3.8+ and the standard library only, and writes nothing except the `--json` file. `-I` runs Python in isolated mode, so files in the current folder cannot change its behavior.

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
| `data-series="name"` | each data mark, or the group that holds a series. Marks that share one color on purpose (gray context) share one name, or the script reports them as too similar | mark contrast, series color difference, color count, effects on marks |
| `class="mark"` | data marks that do not belong to a named series | mark contrast and effects on marks (all such marks count as one series) |
| `data-encodes="scale"` | cells colored by a continuous scale (heatmaps) | exempts them from mark contrast (K4) |
| `data-value="12.5"` | each bar `<rect>` or symbol `<circle>` | bar lengths proportional to values, symbol area (bars drawn as `<path>` are not measured) |
| `data-axis="x"`, `"y"`, `"y2"` | each axis group | tick format and steps, rotated tick labels, dual axes |
| `data-role="interval"` | each interval mark (whisker, band) | interval names, interval drawn on a bar |
| `data-encodes="uncertainty"` | a mark whose gradient shows uncertainty | exempts it from the no-gradient rule |
| `data-scale="log"` | a log-scaled group or axis | skips the bar-length and tick-step checks |
| `data-values-shown="true"` | the `<svg>`, when every value is also shown as text | lowers low mark contrast to a warning |
| `<text data-series="name">` | a direct label | counts as the series' non-color cue |

The script's findings use the rule ids in `rules.md`. It checks:

- **Honest encoding:** H1 bar length against `data-value`, H3 symbol area, H4 3-D transforms, skew, filters, gradients and squashed circles on marks, H5 decorative images, H8 two axes in one direction, and H9 intervals with no name or drawn on a bar.
- **Legibility:** L1 font size, L2 text contrast against each background, L3 missing text and rotated tick labels, and L4 tick format and steps.
- **Color:** K2 rainbow-like color scales, K4 mark contrast, K5 series difference under normal and simulated vision, and K6 color count.
- **Guided reading:** G3 a source line.
- **Access:** A1 name, A2 description, A3 table or download link (on HTML pages), and A5 reduced motion.

**What the script cannot see.** It reads the file, not a rendered image:

- It does not judge the choice of form (layer 2). Only one form mistake shows in the file: an interval drawn on a bar (H9).
- It has no layout engine, so it cannot find overlapping text, labels on top of marks, or contrast against anything other than the background.
- It reads CSS variables and selectors made of tags, classes, ids and `:root`, joined by a space or `>`. It ignores other selectors (such as `[data-theme="dark"]` or `:hover`), linked style sheets, and rules inside `@media` and `@container` blocks. So it sees a page's default theme and layout only. To check another theme, run `--palette` with that theme's colors and background, or save a copy of the page with that theme as the default.
- When it cannot read a color (an unknown variable, or a function such as `color-mix()`), it skips the color checks for it and prints one `WARN CSS`.
- A page with a wide and a narrow drawing hides one of them by default. The hidden one gets `WARN L3` and `WARN TAG`, which you can ignore, but it also goes unchecked.
- It does not follow `<use>` references or read canvas or raster images. Bars drawn as `<path>` (common in Vega and d3) get no bar-length check.
- It treats any `@keyframes`, and any `animation` or `transition` with a non-zero length, inside the `<svg>`, and any d3 `.transition()` call on the page, as motion.
- The ΔE₀₀ 10 and 20 thresholds come from calibrating a few well-known palettes. They are heuristics, not measured limits.
- The protan and deutan simulation (Machado et al. 2009) is a good red-green screen. Its tritan results are less certain, so they only warn.

Everything it cannot see needs a look at the rendered chart (step 6 of the skill).

**Testing the script.** If you change it, run its tests first. They use the standard library only and run in about a second. They include the 34 published CIEDE2000 reference pairs.

```bash
python3 -I -m unittest discover -s SKILL_DIR/scripts/tests -t SKILL_DIR/scripts/tests

# Same tests, plus line coverage and the uncovered line numbers.
# Exits 1 if a test fails, 2 if coverage is below --fail-under.
python3 -I SKILL_DIR/scripts/tests/coverage_report.py --fail-under 99
```

The coverage runner runs the command-line tests inside its own process, so their lines count too. The only line it cannot see is the final `sys.exit(main())`, which the normal test run covers.
