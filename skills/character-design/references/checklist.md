# Character design checklist

Answer each item for each key pose: **pass**, **fail** or **taste call**. Cite the image or the measure that shows it. **Must** items block the "done" verdict. **Should** items are fixed when they are cheap, or listed for the owner.

The Basis column gives the section of [principles.md](principles.md) behind each item and its grade on the shared scale there (E, D, C, H, U). A must item is a check against the design sheet (it fails when the render does not do what the sheet says), rests on an E, D or C principle, or is the IP rule (O1). H and U numbers are hints: never fail an item on an H or U number alone.

## O. Originality (every key pose, first)

| # | Level | Check | How to see it | Basis |
|---|---|---|---|---|
| O1 | must | The design is original: no face, hairstyle, costume, emblem, color scheme or pose would make a viewer name an existing character or work that the owner does not hold the rights to. If you used outside references, the traits come from at least two sources (two artists, or one artist plus a style file's traits), and the specific features were designed for this character. With no outside references, O1 checks only that no existing design was copied. When the task is to polish or storyboard the owner's own or licensed character, O1 checks only that no third-party design was copied into it. | Compare the render with each reference you used (from the cited artbook or official page; do not copy those images into the project). List each reference and what you took from it: only general traits (proportions, line, shading, posing habits), never a specific feature. If any feature is close to a referenced design, change it and check again. | IP rule; a fail blocks "done" whatever else passes |

## A. Silhouette (silhouette.png, thumb.png)

| # | Level | Check | How to see it | Basis |
|---|---|---|---|---|
| A1 | must | The pose reads from the silhouette alone: you can say what the character is doing. | silhouette.png. Cover the render and describe the pose from the black shape. | §1, C |
| A2 | must | The character is recognisable in the thumbnail, by the silhouette hook from the design sheet. | thumb.png. The hook shows as a clear shape, not a blur. | §1, C; design sheet |
| A3 | must | Each big part keeps to the mass budget in the design sheet. | silhouette.png. Compare the areas by eye: tail, hair mass and props against the head and the torso. | design sheet; the default budget is §3, H |
| A4 | should | Arms and legs show as shapes with gaps of background (negative space) between them and the body, where the pose allows. | silhouette.png. Arms pressed into the torso vanish into one blob. | §1, C |
| A5 | should | The silhouette mixes big, medium and small shapes, and straights against curves. No region is all spikes or all bumps. | silhouette.png, and the edge busyness compared between versions. | §2, C |

## B. Proportion and anatomy (ruler.png, render)

| # | Level | Check | How to see it | Basis |
|---|---|---|---|---|
| B1 | must | The height in heads matches the design sheet within ±0.5 head. | The script's "Height: N heads", in a standing pose. | design sheet; §3, C |
| B2 | should | Landmarks sit near the canon for an adult figure: crotch near the middle of the height, elbows near the waist, wrists near the crotch with arms down. Stylised types (chibi, cartoon types) set their own landmarks in the style file. | ruler.png. Read the landmark rows against the head lines. | §3, H |
| B3 | must | The torso has a waist and the hips have width; limbs taper and show where the muscle swells. No straight tubes (unless the style file says so, as rubber hose does). | Render at full size. | §3, C; §4 solid drawing, C |
| B4 | should | Hands and feet are big enough to read: a hand is about the length of the face (chin to hairline). | Render and ruler.png. Small claw hands read as unfinished. | §3, H |
| B5 | should | One feature carries the style's exaggeration (eyes, hair, or a hook), and the rest stays restrained. | Render. Many exaggerated features at once read as noise. | §3, C; §4 exaggeration, C |

## C. Pose (render, silhouette.png)

| # | Level | Check | How to see it | Basis |
|---|---|---|---|---|
| C1 | must | A clear line of action runs through the body: you can draw one C or S curve from the head through the spine to the weight-bearing foot. | Render. A straight vertical line means a stiff pose, unless stiffness is the point. | §4, C |
| C2 | must | The idle pose has a weight shift: the hips and shoulders tilt against each other, and the weight foot sits under the neck. | Render. Level hips and shoulders over two straight legs read as a mannequin. | §4 contrapposto, C |
| C3 | must | The pose is not twinned: left and right arms and legs do different things. | Render and silhouette.png. | §4 twins, C |
| C4 | should | Head, chest and pelvis turn by different amounts (the head turns most), so the body has depth. Mixed views (a face at three-quarter view on a body in strict side view) are avoided unless planned. | Render. | §4 solid drawing, C |
| C5 | should | Each action pose pushes past the comfortable middle: anticipation is lower, extension is longer, impact is harder. | Compare poses side by side. | §4 exaggeration, C |

## D. Value (values.png)

| # | Level | Check | How to see it | Basis |
|---|---|---|---|---|
| D1 | must | Neighbouring big masses (hair against face, jacket against trousers, trousers against boots) fall in different value groups. | values.png, and the "largest value patch" measure (outlines and thin lines are left out of it). Over about 35% is a strong hint of a merge: confirm in values.png that the parts really touch. | §5, C; design sheet value plan |
| D2 | must | The highest contrast is at the face, the focal point, or wherever the design sheet puts it. | values.png. Squint: where does the eye land first? | §5, C |
| D3 | should | The value spread is wide (about 0.45 or more) and the groups have a clear leader. | The script's spread and group shares. | §5, C (the number is H) |
| D4 | should | Shading follows one light direction, with the same shadow side on every part. | Render. | §4 solid drawing, C |

## E. Color (render, measures)

| # | Level | Check | How to see it | Basis |
|---|---|---|---|---|
| E1 | must | The palette matches the design sheet: its dominant hue covers the most area of any hue, and its accent stays small. | The script's main hues, and the render. Two hues with near-equal areas compete. | design sheet; shares like 60-30-10 are §5, H |
| E2 | should | Saturation is highest at the focal point and on the accent; large areas are calmer. Shadows lean cool, not toward black. | Render. | §5, C |
| E3 | should | Hues share a temperature or harmony scheme, and the shadow tone of each material shifts hue a little, not only darkness. | Render. A taste call; name the scheme you aimed for. | U |

## F. Line (render at display size)

| # | Level | Check | How to see it | Basis |
|---|---|---|---|---|
| F1 | should | The outer contour is thicker than the inner lines (start at about 1.5 to 2 times). | Render at 2x. Uniform line weight reads as flat clip-art. | §6, C (the ratio is H) |
| F2 | should | No line or mark is so thin or small that it turns to noise at display size. | Render at 1x and thumb.png. | §8, C (pixel sizes H) |
| F3 | should | Inner lines describe form (folds, overlaps, muscle) and echo directions in the outline; they are not decoration. | Render. Random stripes in hair or cloth read as scribbles. | §1, C |

## G. Face and appeal (render, face close-up)

| # | Level | Check | How to see it | Basis |
|---|---|---|---|---|
| G1 | must | The face shows the intended expression at full size and at thumbnail size. | Face close-up and thumb.png. | §4 staging, C |
| G2 | should | Eyes, brows and mouth agree on one emotion. | Face close-up. | §4 staging, C |
| G3 | taste | The character matches the three role words on the design sheet. | Show the render to the owner. Say this is a taste call. | §2 and §4 appeal, C; judged by taste |

## H. Consistency across poses (every key pose)

| # | Level | Check | How to see it | Basis |
|---|---|---|---|---|
| H1 | must | Proportions stay the same in every pose: no limb grows, shrinks or bends where it has no joint. | Run the passes on each pose. Compare the renders side by side. | §9 model sheet, C |
| H2 | must | No seams, gaps or kinks show at the joints in the most extreme poses. | Close-ups of the joints in the most bent pose. | §4 solid drawing, C |
| H3 | should | The silhouette hook stays readable in every pose. | thumb.png of each pose. | §1, C |
