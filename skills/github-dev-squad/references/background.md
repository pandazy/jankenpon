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
- one structure review at the end, not one per group, and none for a tiny change;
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

**2.1.0, the structure review follows the size of the diff.** Version 2.0 skipped it on the whole short path. In the first 13 features built with the sibling skill, all 7 on the full path had it and none of the other 6. Three of those 6 had changed about 170 to 370 lines of product code: they were called small when they were planned, and nobody looked again. So the limit is checked on the finished diff, and the last gate says whether the review ran. The 100 lines are a judgment: the other three had 14 to 32. The seven reviews that ran blocked nothing, found one real mistake and led to several small clean-ups, so tiny changes still go without.

Checked with six written situations, one run each: a strong model with this skill, with its sibling, and a small model all chose the review where the rule asks for it and nowhere else. Version 2.0.1 skipped it for 169 changed lines and for a new shared cache. The small model wanted a new approval when a quick edit had grown, so "without waiting" was added after that run and is untested. No full build has been run with this rule.

**2.2.0, every change says what it cost.** A final report on the full path came out with no tokens at all. The script counted only up to the feature's last log line, which was the approval of the design, so the agent left out every number because the total would have been wrong. Quick and short changes never had numbers. Now `--now` counts on to the last event of the session, `--session` adds a session that the work moved to, and a missing log line costs only the split by step. Partial numbers are shown with what they cover. `--now` is meant for the moment of the report: later, it also counts unrelated chat in the same session.

Checked with three made-up tasks at the last gate, one run each. With this version all three messages had the right line: a quick change, work that had moved to a second session, and work whose records were on another machine. With 2.1.0 the quick change had none, and the agent had to write its own code to count the second session. On two real Kiro features `--now` ran and gave credits; one rose from 37 to 640, and nobody checked how much of that was the feature. The final message after landing and macOS have not been tried.

**2.3.0, every change leaves a record.** The owner's rule: however small a change is, its evidence and a final report go into the spec folder, so that later work can learn from them, and `report-final.html` is the sign that the task is done. Version 2.0 broke that rule to make small work faster. The nine features built with the sibling skill on the short path since then had a plan but no final report, one of them had no evidence at all, and the quick path asked for nothing. What the auditors found stayed in messages between agents. And no step read old records, so even good ones could not help. Never shorten a path by dropping the record.

Checked with three made-up tasks, one run each for 2.2.0 and this version. With 2.2.0 the quick change left an empty folder, and the short one kept the test output but not what the audits had found. With this version both ended with a report, evidence and useful "For next time" lines, and the report was completed after the landing. Both versions used a lesson from an earlier report for a new request, but the old one found it by chance and said so. Written after that run and untested: who saves the evidence when there is no auditor, and saving again after a fix during the review.

**Also in 2.3.0, no fixed spec folder.** The skill recommended a folder but never said when to ask. Now the bot asks on the first run, saves the answer on that machine, and names the folder in its first message. A folder named in the user's or the project's own instructions wins, because some projects keep their specs elsewhere. Checked only with the sibling skill, in three made-up homes.

**Also in 2.3.0, safe for anyone.** The skill is a public one, so it can run next to private repositories, live systems and other people's code. Two rules were added: private data stays out of public places, and the squad stays away from production. The bot recommends a merge-ready pull request only where that is the user's to decide. Checked with six made-up situations across both squads, one run each, and all were handled as the rules ask. For example, the bot refused to push a record with customer data to an outside repository. Three small gaps it named were closed afterwards, and that wording is untested.

**2.3.0 built for real.** Two builds with this skill on a small toy project, with a stand-in for `gh`: one first run without a saved spec folder, and one new column. The sibling skill had four more, next to three with its version 2.2.0. Each build ran from the request to the landing, with somebody who always accepted the recommendations. With this version all six left a final report, the test output and, where an auditor worked, the auditor's own reports. All six completed the report after the merge or the opened pull request. With 2.2.0 the one-line change left only its description, and the small one a plan and evidence but no report. The larger one had a final report that still said "nothing is committed" after the merge. Both builds that added a column also read an earlier report about the same file, which warned that a nightly job reads the last column, and planned for it before any code was written. The first run asked once for the spec folder and saved the answer. The one-line change cost the same with both versions, about $0.53. The other pairs can't be compared on cost, because the agents chose different sizes and solutions.

Not seen in these builds: a commander who says no, a spec folder in a git repository, a real review, and macOS.

**Also in 2.3.0, the proof is in the record, the pull request text is short, and every related screenshot is in the pull request.** The owner's decisions. The spec folder must hold the proof for every claim, so the text can be short. Pictures are the exception: a reviewer needs them and can't open the record. A draft of this version kept pictures out of the pull request, because the owner's sentence was misread. Don't bring that back.

Checked with one made-up one-color change. The bot planned both pictures, asked how to share them, and after an answer that left this open it did not push the evidence branch. It said that the pictures were still missing and asked again. It also noticed that the saved pictures did not show the page, and took real ones.

## Keep in step

This skill has a sibling with the same method for another review tool. General changes go into both. Keep this one free of names, paths and tools that belong to one company.
The script `scripts/time-report.py` and its tests are the same in both skills, and so are the names the script looks for: `develop`, `audit` and the `gate-` prefix. Other step names differ on purpose, such as those for the pull request.
