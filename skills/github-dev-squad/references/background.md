# Background: why the squad works this way

For whoever changes this skill next. An agent that runs the skill does not need it.

## Where it came from

Version 1 grew by adding a rule after each problem. By the end, the instructions were more than 11,000 words. Fresh agents were then given situations from real squad work, with the skill and without it, and a judge who did not know which was which compared the answers. Without the skill, a strong model already planned, tested and reported well. The long version added gates, passes and pauses that did not change the result.

Version 2.0.0 keeps what a model does not do by itself, or what is a choice of the commander:

- one owner of each decision ("Who decides"), so that small fixes need no approval and changes of behaviour always do;
- a process that fits the size (quick, small, full);
- an auditor who is not the developer, a full audit after every fix, and a search for the same mistake elsewhere;
- proof that each new test can fail;
- approval of motion in motion, because a still picture hid a problem once;
- one structure review at the end, not one per group;
- a pause only for the work that a serious problem touches.

## Results

Three sets of situations, answered by a strong model as a plan and messages. **No full build has been run with this version.** One run per cell shows large effects only.

| Set | Order given by the blind judge, best first |
|---|---|
| A: seven known situations | the sibling skill, no skill, this skill (all close); then the two older versions, far behind |
| B: six unseen situations | no skill, the older sibling, then the two new versions, which asked for needless approvals |
| C: six more unseen, after the fixes | the sibling skill, no skill close behind; then this skill and the older sibling, tied |

Set B led to the quick path, to "no gate without an open decision", and to "work that every answer needs may start". Set C tested those three. The older GitHub version was compared in set A only.

Tokens per set, this version: about 64,000, against 81,000 for the older version (set A) and 48,000 for no skill.

## Seen in set C, not fixed

- An answer asked for permission to run a check that only reads. Nothing in the skill requires that.
- This skill had no plan for a commander who stays silent until a deadline has passed.

## Changed after the tests

The review of this version led to small clarifications that no comparison has tested: what the yes at the last gate covers, the mode field in both briefs, how to choose the audit checks on the quick and short paths, and the `gate-feedback` step in the time log.

## Keep in step

This skill has a sibling with the same method for another review tool. General changes go into both. Keep this one free of names, paths and tools that belong to one company.
The script `scripts/time-report.py` and its tests are the same in both skills, and so are the names the script looks for: `develop`, `audit` and the `gate-` prefix. Other step names differ on purpose, such as those for the pull request.
