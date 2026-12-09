# Style: Japanese TV and feature animation (anime)

Grades use the shared scale in [principles.md](../principles.md): **D** documented, **C** canon or consensus, **U** unverified (a taste call). Gathered December 2026. Most D rows rest on Japanese and English Wikipedia pages that cite the Association of Japanese Animations (AJA) manual or academic sources; none of the books' own text was read. Where a Wikipedia page's own sourcing is thin, the row says so.

**The look.** This file covers how anime is produced. For the look itself, use the reference artists the owner names, or the example set in [anime-references.md](anime-references.md) when they name none.

## The design pack comes first

Anime production gives every character a design pack, because many animators draw the same character across many cuts. Make one for any anime-style character before you rig it:

- **Settei (settei-ga):** a three-view turnaround (sanmenzu, front, side and back), an expression sheet (hyōjō-shū) and basic action poses. **D** (Japanese Wikipedia "キャラクターデザイン", citing the AJA manual, 2020).
- **Color models (iro shitei):** a separate sheet with the base, shadow and highlight color of each part. Color staff check each cut for "iro-paka", a wrong color that flickers between frames. **D** (Japanese Wikipedia "色彩設計").

For a code-drawn character, render the turnaround and the expression sheet from the rig, and check each against the design sheet. That is the anime version of checklist H1 (proportions stay the same in every pose).

## Traits to check on a render

| # | Trait | Check | Grade |
|---|---|---|---|
| AN1 | The design is simple enough to draw by hand across many cuts. | Count the parts and lines a model sheet needs; cut what does not carry the design. | D (Japanese Wikipedia "キャラクターデザイン") |
| AN2 | Proportions: most characters are about 5 to 8 heads tall; super-deformed (SD) characters are about 2 heads tall, with the head 1/3 to 1/2 of the height, small details dropped, and signature hair and props exaggerated. | The script's height in heads matches the chosen type. | D (English Wikipedia "Anime", uncited, for 5–8; Japanese Wikipedia "デフォルメ" and English Wikipedia "Super deformed", citing *How to Draw Manga* vol. 18, for SD) |
| AN3 | Large eyes are common but not required; Miyazaki's films use realistic eyes. Eye shading layers a light tone, the base color and a dark shade. | The eye size fits the design sheet; the iris shows the three layers. | D (English Wikipedia "Anime", citing Brenner 2007 and Poitras) |
| AN4 | Hair has strong shapes and expressive motion ("hair actions"). | Hair reads as a few big shapes in silhouette.png and moves as follow-through. | D (English Wikipedia "Anime") |
| AN5 | Hair is drawn as clumped locks, not separate strands. | No strand lines; locks end in clear points. | C |
| AN6 | One shadow tone (kage) per material, hard-edged, with an optional highlight. | One shadow color per part on the color model. | U (widely described; not found in an authoritative source) |
| AN7 | One uniform clean line, with few lines, because every line is redrawn in each frame. | Inner lines are few; the line weight is even. | U (plausible; not found stated as a rule) |
| AN8 | Drawing stays consistent across cuts. Different animators draw different cuts; the animation director (sakkan) corrects mainly faces and close-ups, and on TV a chief animation director (sō-sakkan) unifies the series. | Faces match the settei in every pose. | D (Japanese Wikipedia "作画監督"; thin sourcing) |
| AN9 | Limited-animation acting: shooting on threes (about 8 drawings per second) is the norm; lip-flap moves only the mouth (kuchi-paku); parts move on separate layers; "bank" footage is reused. Key animation (genga) sets the key poses, and in-betweens (dōga) fill the frames. | For a rig: strong key poses with holds, and mouth swaps over a held head, fit the style. Smooth motion on every frame is a different style. | D (Japanese Wikipedia "リミテッド・アニメーション", citing academic sources; "アニメーター") |
| AN10 | Layout is a detailed composition drawing for each cut. AJA's layout paper standard "AJA Fr01" uses an A4 sheet, a 16:9 frame of 254 × 142.875 mm, a 90% safe frame and a 110% scan frame. | When you render layout frames, keep the action inside the safe frame. | D (AJA page) |

## Signs of off-model or amateur work

The Japanese term is **sakuga hōkai** ("drawing collapse"): broken drawing and perspective, unnatural motion, and color errors, often caused by tight schedules. **D**, though the source is otaku-term dictionaries, so the grade is weak.

These further signs are **C** only:

- The face drifts from the settei between poses or cuts.
- The head-to-body ratio changes between poses.
- Too many lines, or uneven line weight.
- Several shadow tones, or soft gradients.
- Hair drawn as strands, not locks.
- On a three-quarter view, the eyes do not follow the head's turn (the far eye is not narrowed, or both eyes sit as in a front view).

## Authoritative references

- **AJA (日本動画協会)**, *TVアニメシリーズ制作における制作進行のマニュアル* (2020); English edition, *A Manual for TV Anime Series Production Assistants* (2021). Free; based on material from Trigger staff; covers production steps and staff roles. The PDF was not opened.
- **AJA**, *アニメーターの課題集 – 動きの法則を理解するための第一歩* (2021). A free 124-page animator workbook on 3D form, physics and motion, supervised by credited studios. Japanese.
- **AJA layout paper standard "AJA Fr01"**. Japanese.
- **Yasuo Ōtsuka**, *Sakuga Asemamire* (作画汗まみれ) (Tokuma Shoten, 1982; expanded edition, Tokuma Shoten/Studio Ghibli, 2001; Bunshun Ghibli Bunko, 2013). A Toei animator who worked on *Lupin III* and mentored Miyazaki and Takahata. A memoir and production history of the 1960s and 70s, not a technique manual. Japanese only.
- **Studio Ghibli Layout Designs** exhibition (Museum of Contemporary Art Tokyo, 2008, then touring to 2018). About 1,300 layouts.
- **Mamoru Oshii**, *METHODS 押井守「パトレイバー2」演出ノート* (Kadokawa Shoten, 1994). A director's layout and direction notes. Japanese.
- ***How to Draw Manga*** series (Graphic-sha, English edition 1999–2008, various authors). Volume 18 covers SD figures and volume 29 perspective. About manga, not anime production: use it for proportions and SD only.
- **Robin E. Brenner**, *Understanding Manga and Anime* (2007). History, cited for eyes and Tezuka.
- **JAniCA** (Japan Animation Creators Association) ran the government's young-animator project in 2010 and published a labor white paper (2009). No JAniCA training textbook was found.
