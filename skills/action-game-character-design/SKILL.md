---
name: action-game-character-design
description: "Design a character for an action or fighting game in small steps that the owner approves by eye: a stick figure first to get the movement right, then a plain mannequin, a shaped one, and the full character. At each step it shows two or three rough options side by side, from simple to complex, each with its effort, and waits for a choice before anything is built. While the goals are open it makes fast prototypes; once they are settled, production work goes through /github-dev-squad or an equivalent process. Covers movement checks (walk, strikes, reach, single bad frames), honest effort estimates and original designs. Use when creating, restyling or replacing a playable character, fighter, enemy or boss, when adding moves, when putting a sprite sheet or 3D model into an action game, when an approved prototype is built for release, or when someone says 'make the stick man a real character' or 'the animation looks choppy'. Not for still illustrations, balance and damage numbers, backgrounds or menus."
version: 1.0.0
tags: [game, character-design, animation, fighting-game, stick-figure, mannequin, prototyping, effort-estimate]
---

# Action Game Character Design

"The owner" is the person you work for. In an action game a character is judged by how it moves. A look that is great in a still picture can fail in the first walk, and a finished character that the owner dislikes is wasted work. So find the movement first with the cheapest figure, add looks one step at a time, and let the owner see each step before you build it.

**The one hard rule: rough picture, effort, the owner's choice, and only then the build.** A request such as "get it going" or "replace it" starts this process; it does not skip it.

## The steps

| Step | Figure | What the owner approves |
|---|---|---|
| 1 | **Stick figure:** lines and a round head | Movement: fighting style, key poses, rhythm |
| 2 | **Plain mannequin:** simple solid limbs and trunk, one colour | Build and weight: tall, wiry, heavy |
| 3 | **Shaped mannequin:** head or mask, main clothing shapes, flat colours | Identity: who it is, seen at game size |
| 4 | **Full character:** face, loose cloth or hair, light, outlines, effects | Finish |

- Start where the project is. Movement that the owner already likes counts as step 1 done: do not change it. The options of one round may cover two steps, such as a plain mannequin next to two shaped ones.
- The owner may stop at any step. Each one is a playable result.
- **A group of characters:** take **one** first. The first round shows two things: one still picture of the whole group, one pose each, so that they differ; and the movement options A, B, C for the first character only. Draw no other moves for the rest until the owner has played and approved the first one. Then do the rest together: they cost less, because the method is known.
- A creature or machine takes the same steps, with its own skeleton.

## Two phases

**Research, while any goal is open.** Fast and rough, without a development squad and without full tests. Put everything in a new `research/<name>/` folder. When a prototype needs the game, copy the game into that folder and change only the copy. Every file of the real game stays as it is, even behind a switch.

1. **Make rough options.** Two or three, from simple to complex, in the same poses and at game size, next to the figure of today. Include the most extreme strike, not only the standing pose. A stick figure cannot show a mood: when the owner asks for a feeling ("scary", "cool"), add one quick coloured sketch of the look to each movement option. Each option is a different idea that the owner could pick: another character or another way to move. One design at three levels of finish, the same figure in other colours, or a list of next steps is not a choice.
2. **Look at them yourself.** Open every picture and fix what is plainly broken.
3. **Show, estimate, ask, stop.** Send the message below and end your turn. Give the reason for stopping in one plain sentence; the owner does not need to hear about this skill.
4. **Prototype the choice,** after the owner has made it, in the copy, and give the exact command or address that opens it. The owner plays it. A choice made from a picture is not approval of the movement, so this step always comes before production.
5. **Go on or go back.** Take the next step with a new round, or, after a rejection, ask what is wrong or for a reference photo of the movement. Then change the idea. Do not polish a rejected one.

**Production, when every goal is settled.** That means: the owner has played the prototype and approved both look and movement, and you both know which moves and characters are included, what must not change, and the speed it has to reach. If one of these is open, name it and stay in research.

From here you **must** use `/github-dev-squad`, or the equivalent for the place where the code lives: a plan that the owner approves, one agent that builds, a separate one that looks for faults, tests, and a review before the merge. Tell the owner in one sentence what that adds. Build the character again properly; do not ship the prototype's code. Give the squad these acceptance criteria: it matches the approved prototype frame by frame in every move, facing both ways; the movement checks below pass; the speed is measured, and you say how and on which machine; everything else in the game looks and plays as before. If the speed needs a visible change, show it to the owner first. The new character sits behind a switch, and the old figure stays until the owner has played the new one in the real game and approved it.

## The message to the owner

- **The pictures,** with labels A, B, C. For movement: a short clip, or a strip of frames that follow each other.
- **For each option, one line:** what it looks like or how it moves, its effort, and its main risk.
- **Your recommendation,** with the reason.
- **What comes next,** with a rough size. After a choice from pictures, that is the playable prototype.
- **One question:** which one?

## Effort

Your feeling for how long you will take is unreliable, so estimate from things you can count:

- **To make:** key poses, body parts, drawings, times the number of characters.
- **To redo:** what a later change costs. A jointed figure needs new numbers for a changed move. Drawn frames need new drawings.
- **Rounds:** how many times the owner will have to look.

Give every option a size relative to the smallest one ("B is about three times A: 14 parts instead of 5"). Give a time only from something you measured in this project, and say what it was. Note what the first character really took, and use that for the next.

## Check the movement

Check at **every** step: a thicker body brings back problems that the stick figure did not have. Look at frames that follow each other, because one bad frame is visible in play.

- **Walk:** the legs swap. The same leg in front in every frame is a shuffle.
- **Strike:** wind-up, hit and return each have their own pose. On the hit tick, the hand or foot is where the hit area is.
- **Body:** no limb goes through the trunk or head. Knees and elbows bend the right way. Feet stay on the floor.
- **Joints:** no jump from one frame to the next, except where a hit should snap.
- **Style:** a viewer can name the fighting style from one move. The eyes stay on the opponent.
- **Build:** the body fits the style. Do not give everybody the same waist.

When the drawing and the rules disagree, change the drawing. Hit areas, timing, speed and damage stay as they are unless the owner asks.

## A sprite sheet or model from elsewhere

The owner may love the picture and still dislike how it moves. Before you put it into the game or delete anything, open it and fill in this table, one row for each move in the game:

| Move | Drawings in the sheet | Length in the game | Problem |
|---|---|---|---|
| walk | 4 | loop | same leg in front in all four |
| kick | 3 | 26 ticks (0.4 s) | about 0.15 s for each drawing: will look choppy |
| jump | none | | missing |

Then treat it as a round of research. Show one walk and one strike in motion next to the present figure, for the first two options at least:

- **As it is:** the sheet's drawings, with stand-ins for the missing moves. Cheapest. A few strong poses, held on purpose, can be a style, so let the owner judge.
- **Its look on the present skeleton:** the same head, clothes and colours as jointed parts, moved by the figure that already moves well.
- **More drawings:** say how many, move by move, and who makes them.

Do not delete the old figure yet, even if the request says so. Until the new one is approved, it is the only smooth version. Tell the owner that it goes at the end.

## Original and safe to share

- Design an original character. When the owner names a famous one, take only general traits (fast, kicks a lot) and make the name, face, costume, colours and signature moves new. Say so in one line.
- Use logos, marks, fonts and reference pictures only when the owner has the right to use them.
- Do not send private project material to an outside image service without the owner's yes.

## When you cannot follow it

- **The owner cannot be asked, or said "don't ask":** prototype only the next step, take your recommended option, and show the ones you did not take.
- **You cannot make pictures or clips:** say so, and give the command that opens the options in the game's own drawing code.
- **A small fix** to an approved character (a colour, one bad frame): show before and after. It needs no options and no phases.
