---
name: character-design
description: "Design and polish 2D animation and game characters, especially characters an agent draws as code (SVG, canvas, CSS, or a jointed rig). It writes a design sheet before any drawing: role, style canon and head count, shape language, silhouette hook, value plan, palette and line plan. Then it builds big to small (silhouette, values, color, line, detail) and runs a render-and-look loop on every key pose. A standard-library Python script makes the silhouette, 3-value, thumbnail and head-ruler passes of a PNG and measures them, and the agent reads those images against a graded checklist. It fixes the item that hurts most first, and reports each verdict with its evidence. Use when creating a character, when a drawn character looks stiff, flat, cluttered or unappealing, when reviewing character art or poses, or when asked to 'make the character look better', 'polish the design' or 'give it more appeal'."
version: 1.0.0
tags: [character-design, art, animation, game, svg, appeal, silhouette, color, pose, review]
---

# Character design

## Overview

An agent that draws a character as code tends to build it from a parts list: ears, eyes, logo, tail, all present and all correct. The result passes every test and still looks bad. Nobody judged the whole figure, and the agent cannot see while it types coordinates. This skill fixes both problems:

1. **Design before drawing.** A one-page design sheet sets the targets: shape language, proportions, value plan, palette and the one or two features that make the silhouette unique. The parts list comes last.
2. **Look, measure, fix.** Every render goes through four passes (silhouette, values, thumbnail, head ruler). The agent opens each image and checks it against [references/checklist.md](references/checklist.md). It fixes the worst item first and repeats.

Every verdict follows [evidence-driven-reasoning](https://github.com/pandazy/jankenpon/blob/main/skills/evidence-driven-reasoning/SKILL.md): name the image or the number that proves it, and label a taste call as a taste call. The principles, with their sources and how strong each source is, are in [references/principles.md](references/principles.md).

**Styles.** Each style file in `references/styles/` lists the style's traits as checks, its signs of off-model work, and its authoritative references (books by working professionals, studio records, historians), each graded:

| Style | File |
|---|---|
| American cartoon: theatrical shorts, mid-century (UPA), limited TV, modern TV | [american-cartoon.md](references/styles/american-cartoon.md) |
| Classic: 1920s–30s rubber hose, Disney features | [classic.md](references/styles/classic.md) |
| Storyboard drawing: characters in story panels | [storyboard.md](references/styles/storyboard.md) |
| Japanese animation (anime): production conventions | [anime.md](references/styles/anime.md) |
| Japanese animation (anime): an example reference set for the look (the skill author's picks), in four groups: realistic, old-school cute, alternative, modern | [anime-references.md](references/styles/anime-references.md) |

A style file's checks join the general checklist; where the two disagree (rubber-hose limbs have no joints; UPA has no modelled volume), the style file wins for that character.

`SKILL_DIR` below means the folder that holds this file. The script needs Python 3.8+ and the standard library only.

## When to use

- You are about to draw a new character, in any medium.
- A character already exists and the owner says it looks stiff, flat, cluttered, cheap or "off".
- You review character art, a pose set or a sprite sheet.
- A spec has a criterion such as "well drawn" or "appealing" that is "judged by eye". Turn it into the checklist items here.

## Step 1 — Write the design sheet (before any drawing)

Write a short table and get it agreed before you draw. Each row is a target you can check later.

Ask the owner which artists or works they want as references; for anime, offer the set in `anime-references.md` when they have none. Take the look from the style files and the references the owner names, never from earlier art in the project, unless the owner says that art is the model. Earlier art is at most a "before" sample to measure.

**References are inspiration, never a copy.** Use only publicly released material (official artbooks, illustrations, posters, key visuals). Take general traits from it: proportions, construction, line, shading, color and posing habits. The final design must be original: it must not reproduce, trace or closely imitate any existing character, face, costume, emblem, hairstyle, color scheme or pose that the owner does not hold the rights to. When you use outside references, take traits from at least two sources (two artists, or one artist plus a style file's traits), and design the specific features (face, hair, costume, emblem, palette) fresh for this character. Never put reference images in the project or the report; cite them. Checklist item O1 checks this.

The examples describe an invented character: a fox courier who delivers mail by bicycle.

| Row | What to decide | Example |
|---|---|---|
| Role | Who the character is, in 3 words. Every later choice must support them. | brave, quick, playful |
| Style canon | The style, its sub-style or era, and its height in heads (see principles §3). Pick one number. Load the style's file from [references/styles/](references/styles/) and add its trait checks to the checklist. | anime teen, 6 heads |
| Shape language | One main shape family that carries the role, and one secondary family. | triangles (quick, bold) over circles (friendly) |
| Silhouette hook | At most two features that make the silhouette unique. Everything else stays inside the body outline. | big ears, mail bag |
| Mass budget | The share of the silhouette each big part may take. An accessory must not out-weigh the head or the torso. | tail ≤ 1 leg's area; mail bag ≤ head |
| Value plan | 3 value groups (dark, mid, light) mapped to the big masses. Neighbouring masses get different groups. The face sits where the contrast is highest. | fur mid, scarf light, shorts dark, shoes dark |
| Palette | One dominant hue, one secondary and one accent, plus neutrals. Say which hue owns the focal point. | rust fur 60%, cream 30%, green scarf accent |
| Line plan | Outer contour thicker than inner lines; how thick each is at the final display size. | outer 3 px, inner 1.5 px, no lines under 1 px |
| Medium limits | What the medium can draw well (see "Design for the medium"). | flat cel shading, 1 shadow tone, no fur strands |

When the brief fixes some of these (brand colors, species, outfit), fit the rest around them. If two rows clash (a brand color that breaks the value plan), say so and propose a fix, such as a lighter tint of the same hue.

## Step 2 — Thumbnail the silhouette (cheap, before detail)

Draw two or three versions as flat filled shapes only: no face, no lines, no logos. Use the main idle pose and the most dynamic pose. Run the passes (Step 4) on each and keep the one that reads best in `thumb.png`. This costs minutes and saves rebuilding a detailed rig later.

## Step 3 — Build big to small

Build in this order, and finish each pass before you start the next:

1. **Masses and proportions.** The head, torso, hips and limbs as simple shapes, at the chosen head count. Give the torso a waist and the limbs a taper (wide at the root, narrow at the joint, then a small swell for the muscle).
2. **Pose.** A clear line of action. The weight is on one leg, the hips and shoulders tilt against each other, and the arms stand clear of the body where the pose allows (principles §4).
3. **Values.** Fill the masses with the value plan, in grey first if you can.
4. **Color.** Swap the greys for hues of the same value.
5. **Line.** Outer contour, then thinner inner lines.
6. **Detail.** Face details, logos, markings and highlights last. Every detail must survive the thumbnail pass, or merge into a bigger shape.

## Step 4 — Render, run the passes, look

For every key pose (idle, the most dynamic pose, and each pose the owner will judge):

1. **Render the character alone**, at the size the owner will see. Use a transparent background. In a browser, hide the background and screenshot with a transparent background (for example Playwright's `omitBackground: true`); in a game engine, export the frame with no scene. If you cannot use transparency, use one flat color that no part of the character uses (for example `#ff00ff`): a part close to the background color drops out of every pass.
2. **Run the passes**, with a new `--out` folder for each pose and each round (for example `passes/idle-r1/`). That keeps the before and after images, and stops two runs from overwriting each other's images:

   ```
   python3 -I -B SKILL_DIR/scripts/design_passes.py <render.png> --out <folder> [--head TOP,BOTTOM] [--bg auto|alpha|#rrggbb]
   ```

   `--head TOP,BOTTOM` takes two pixel rows of the PNG: TOP is the first row of the head (top of the skull or hair mass, not the ears, a hat or a ponytail), and BOTTOM is the last row of the chin. Both rows count as head. To find them, read the rows off the render, or take the head's coordinates in your drawing and multiply by the screenshot's scale (a 2x screenshot doubles them). The script draws a line every head height in `ruler.png`.

   The script writes `silhouette.png`, `values.png` and `thumb.png` (and `ruler.png` with `--head`), and prints the measures with hints. The largest-value-patch measure leaves out outlines and thin lines (dark strokes up to about 1.2% of the figure's height), so two dark parts joined only by an outline do not count as merged. Exit 2 means bad input or a bad option; exit 3 means the background is not flat or nothing was found: render again on transparency.
3. **Open every image and look.** Read each pass image yourself and answer each item in [references/checklist.md](references/checklist.md) as pass, fail or taste call. Cite the image (or the measure) for each answer. The script's flags are hints. They point your eye; they never replace it.

## Step 5 — Fix the worst item, then loop

1. List the failed items. An O1 (originality) fail comes first: change the copied feature before any other fix. Rank the rest by how much of the figure they spoil: silhouette and proportion first, then pose, values, color, line, detail. A detail fix cannot save a broken silhouette.
2. Fix the top item. Render again, run the passes again, and compare before and after side by side.
3. Repeat until every **must** item in the checklist passes, or until a gap is one you cannot close with this medium. Then state that gap and what would close it (principles §8).

Keep each round's before and after images; they are the evidence for the report.

## Step 6 — Report

Lead with one plain sentence: how the character reads now and what changed. Then:

- Before and after images for each key pose (render plus `values.png` or `thumb.png` when that pass carried the fix).
- The checklist, one line per item: pass, fail or taste call, with the image or number behind it. O1 (originality) comes first, with the list of references used and the general traits taken from each.
- The measures before and after (height in heads, largest value patch, value spread, main hues).
- Open gaps and taste calls the owner should decide.

## Design for the medium

Code-drawn art has a ceiling. Design to what the medium does well, not against it. The numbers below are rules of thumb (principles §8, grade H): use them as hints, not as pass or fail.

- **Fewer, bigger shapes.** One clean shape beats five small strokes. A detail under about 1/20 of the figure's height is noise at normal size. Merge it into a bigger shape or drop it.
- **Flat cel shading.** One shadow tone per material, with hard edges, from one light direction. Soft gradients and many tones look muddy in vector art.
- **No textures by strokes.** Suggest fur, hair strands or fabric with two or three shape cuts, not with many thin lines.
- **Overlap at joints.** Rigged limbs need round caps or overlapping shapes, so no seams or kinks show at any angle. Check the extreme poses, not just the idle pose.
- **Solve the face as one unit.** Eyes, brows and mouth together make the expression. Check the face at full size and at thumbnail size.

## Troubleshooting

- **Exit 3, "background is not flat".** The render has a scene behind it. Hide the scene, or pass `--bg #rrggbb` with the exact background color and raise `--tol` (0 to 254, default 32) if it has antialiased edges.
- **A flag says pixels are "near the background color".** Part of the character is close to the background and was counted as background. Check silhouette.png for a missing part, and render on transparency or on a color the character does not use. A soft drop shadow also raises this flag: render without it.
- **The largest value patch is high, but the parts look different.** They differ in hue, not in value. In grey they merge, and at a distance or in motion they merge too. Move one part to another value group.
- **The head count looks wrong.** Check `--head`: measure the skull and hair mass, not the ears, a hat or a ponytail. The height counts from the top of the head to the lowest pixel, so a raised foot or a tail below the feet changes it. Measure in a standing pose.
- **Fixes keep moving one problem to another.** Go back to the design sheet. A clash there (an outfit that breaks the value plan, or a hook that out-weighs the body) cannot be fixed in the drawing.
