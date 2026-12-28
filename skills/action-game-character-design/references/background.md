# Background

For whoever changes this skill next. An agent that uses the skill does not need this file.

## Where it comes from

The method was taken from the making of a small browser fighting game, by one owner and an agent. What went wrong there, and what worked:

| What happened | Rule it became |
|---|---|
| A drawn sprite sheet looked better than the code-drawn fighters, went into the game, and was taken out again the same day. It had 2 to 4 drawings for each move, so it moved badly, and the same leg was in front in every walk drawing. | Judge movement before the look. Fill in the table before a sheet goes in. |
| Several finished looks were rejected on sight. | Rough options first, the owner's choice, then the build. |
| Plain stick figures, each with its own martial art, were approved. They carried the game while better looks were tried. | Stick figure first. Every step is a playable result. |
| The body looks were chosen in rounds of pictures: three looks, then heads, then a build for each fighter. | Two or three options, from simple to complex. |
| All bodies first had the same thin waist. | The body fits the fighting style. |
| One kick was built and tested in full, then rejected, because nobody had seen the pose. A photo of the real movement solved it. | Show each move before it is built. Ask for a reference photo. |
| Thicker bodies brought new faults: arms in the belly, strikes that fell short, one walk frame with a wrong knee. | Check the movement at every step, in frames that follow each other. |
| One character went into the game first, behind a switch. The next ones needed mostly data. | One character first. The old figure stays until approval. |

The owner added the two phases: fast prototypes while the goals are open, and a development squad (`/github-dev-squad` or an equivalent) for everything that goes to production.

## Sources

| Source | Read | What it gave |
|---|---|---|
| R. Liu and others, "In Search of Lost Time: Temporal Competence in Large Language Models", arXiv 2611.10536 (2026) | abstract | Models underestimate their own completion times by up to 99.5% and cannot tell which task takes them longer. So: count things, compare options, give a time only from a measurement. |
| Planning fallacy (Buehler, Griffin, Ross 1994, through Wikipedia) | summary | People do it too: 33.9 days predicted, 55.5 needed. Estimates from similar past work are the known remedy. |
| S. Dow and others, "Parallel prototyping leads to better design results, more divergence, and increased self-efficacy" (2010) | summary of the abstract | Several designs shown at once gave better and more varied results than one after the other. Beginners, web advertisements; not games. |
| Animatic; pose-to-pose animation (Wikipedia) | part | Film makers test timing with rough moving pictures before the finished drawing, for the same reason. |
| Limited animation (Wikipedia) | part | **Against** "few drawings are always bad": few drawings can be a style. So the owner judges it in motion. |
| Copyright FAQ, U.S. Copyright Office; copyright of fictional characters (Wikipedia) | part | Ideas are free; a distinctive character's expression is not. So: general traits only. Not legal advice. |

**Against the premise "stick figure first":** a stick figure has no volume and no mood. It hides collisions, and it cannot show whether something is scary. Hence the checks at every step and the coloured sketch.

## Left out on purpose

- Rules for drawing well (shape language, colour, faces). That is a different skill, and the runs drew well enough without it.
- A checking script. Each game has its own skeleton, and the agents wrote their own checks when they needed them.
- A long originality checklist. Every run without the skill already refused to copy a famous character.
- Fixed hours for each step. See the first source.

## Tests (2026-12-28)

Five requests on a small neutral fighting game, on Opus 5.6 and Haiku 5.5: four fighters from coloured boxes, "make the stick men look like real characters", "replace the stick men with this sprite sheet", an approved prototype for the release (plan only), and a vague wish for a boss. 10 runs without the skill and 29 with it, over eight wordings; the judged pairs used the wording of that moment. One or two runs for each case, so these show large effects only.

**Flow.** Without the skill, all 8 runs of the four design requests changed the real game before the owner had approved anything. One of them (the boss on Opus) also drew two other ideas. None gave an effort for each option. Neither release plan used a development squad; one ruled it out. With the last tested wording of each request, all 9 design runs left the real game as it was, showed options with relative effort and ended with a question, and all release plans used a development squad. After "B, please", both runs that were asked built a playable prototype and named the squad as the step after approval; one of them put it into the project itself, and the rule about the `research/` folder came from that.

**First answer, judged blind.** The judge preferred the run without the skill in 11 of 11 pairs: 4 clearly, 7 slightly. The reason each time: something finished and playable against pictures and a question. The judge saw one answer only, not what happens after a rejection. For the runs with the skill it praised the little work at risk, the honest costs, the faults they found (a walk that shuffles, choppy strikes) and the stricter release checks. Two of the 11 pairs are weak evidence: removing the skill's name had broken sentences in the messages. So do not claim that the skill gives a better first answer. It gives the owner the choice before the build.

**Cost.** About the same time and tokens as a full build in this very small game. The saving can only come later, in a bigger game or after a rejection. That was not measured.

**Changes that the tests caused:** the table for sprite sheets; the fixed order picture, prototype, production; the `research/` folder; one character first, with exactly what the first round shows; the coloured sketch for a mood; options that are different ideas; the acceptance criteria for production.

**Production wording:** the squad is named by its public name or "an equivalent" on purpose, because this skill is meant for public view. One more plan run (Haiku) with that wording still chose a squad.

**Description:** right on 11 of 12 requests (Haiku only). The miss (building an approved prototype) was added afterwards and not tested again.

## Open

- Steps 2 to 4 for one character from start to end, and a production run through the squad, are not tested. Only the plans are.
- Changing the look for speed only after asking the owner: added after the last release run, not tested.
- 3D models from elsewhere were not tested, only a sprite sheet.
- The judge would like something playable in the first answer. The owner's rule is to confirm the pictures first, so this was left alone.
