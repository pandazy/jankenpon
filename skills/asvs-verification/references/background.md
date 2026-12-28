# Background: how and why asvs-verification was built

This note records where the skill came from, which sources shaped it, and the choices made along the way. You don't need it to run the skill. Read it before you change the skill, so a change doesn't undo a decision that was made on purpose.

Built on 2026-12-23 in one working session.

---

## 1. How it started

The requester asked whether an existing skill verifies code against the OWASP standard. A search found many security review skills that cite OWASP lists as references. None of them checked the ASVS requirement by requirement: pick a level, give every requirement a verdict, and show the evidence. The requester then asked for one with three constraints:

- **Generic.** Like the OWASP standard itself, it must not be tied to any company, product, toolchain or internal system.
- **No sensitive material in the skill.** No attack payloads, exploit steps or internal references.
- **Redaction.** The reports it produces must not carry business, proprietary or other sensitive details.

---

## 2. Sources and what each one contributed

Evidence grades: **Primary** means the source itself was read or run during the session. **Recalled** means it was cited from memory and not re-read.

| Source | Grade | What it gave the skill |
|---|---|---|
| **OWASP ASVS 5.0.0 release files** (CSV and `.flat.json`, release tag `v5.0.0_release`) | **Primary** (downloaded and loaded by the script) | The data format the script reads: columns `chapter_id, chapter_name, section_id, section_name, req_id, req_description, L`. 345 requirements in 17 chapters, V1 to V17. Level counts are cumulative: 70 at L1, 253 at L2, 345 at L3. The CSV and the JSON load to the same list. |
| **ASVS 5.0 text, "What is the ASVS"** | **Primary** | The level definitions used in the skill's introduction: L1 is the minimum, L2 is what "most applications should be striving to achieve", and L3 is for the highest assurance. The standard prescribes no level, and its advice is to start at L1. The citation form `v<version>-<chapter>.<section>.<requirement>`, with a lowercase `v`. Leaving out unused chapters and sections, such as OAuth or WebRTC when they are not used. |
| **ASVS 5.0 text, "Assessment and Certification"** | **Primary** | Reports must state the scope and the level, give evidence, disclose the testing methods, cover every requirement checked rather than only the failures, and note requirements that do not apply. OWASP certifies no software. These became step 1, the "How you checked" part and the full tables in the report, and the "never call it a certification" line. |
| **ASVS 5.0 frontispiece** | **Primary** | License: Creative Commons Attribution-ShareAlike 4.0, which asks that reuse states the license. The Markdown output ends with an attribution line for that reason. |
| `/evidence-driven-reasoning`, `/logic-gap-review` (companion skills) | Read | The evidence grades and the "weak evidence cannot carry a strong verdict" rule. The shape of the stdlib script with its tests and coverage runner. The JSON-first report printed by the script. |

---

## 3. Decisions

| Decision | Why | Alternative rejected |
|---|---|---|
| **Load the standard at run time. Don't bundle it.** | Requirement numbers and levels change between versions (4.0 to 5.0 renumbered everything). A bundled copy goes stale without anyone noticing. Bundling would also put about 65 KB of licensed text in the skill. | A built-in requirement list: stale, and checklists recalled from memory are often wrong. |
| **Pin the version and the SHA-256 hash in the report.** | A report has to say exactly which text it was checked against. The checker refuses a report built from a different file, so verdicts cannot be checked against the wrong version. | Version string only: two files can carry the same version name. |
| **Four verdicts, with "not verified" as its own verdict.** | Much of ASVS depends on runtime, deployment or process facts that code alone cannot show. Without a separate verdict, those turn into a guessed pass or a guessed fail. | Pass or fail only: this forces guesses. |
| **A pass or a fail needs evidence read or observed.** | The whole value of a verification is that a pass means something. Absence of evidence is not evidence of a control. | Allowing an inferred pass: this inflates results. |
| **No severity scale. Order by level.** | ASVS does not rate severity. Inventing one would make the skill a different standard. Level is the standard's own ordering: L1 is the baseline. | A made-up severity rubric. |
| **A partial review never says that a level is met, but one fail says that it is not met.** | A level needs every requirement. A few chapters cannot show that all are met, and one failed requirement already shows that they are not. | Version 1 made no level claim at all in a partial review. Readers were left without an answer although the fails had settled it. |
| **Confidential report, with the redaction rules in hard rule 5.** | A list of missing controls tells an attacker where to look, and readers of the report may not be cleared for the business details. Citing `file:line` instead of quoting code keeps the report useful for those who can see the code and harmless for those who cannot. | Quoting code and naming systems: easier to read, risky if the report leaks. |
| **The checker scans for secret-shaped text, emails, URLs and IPs.** | Those are the leaks a pattern can catch. Business and proprietary names can't be told apart from ordinary words by a pattern, so the skill tells the agent to check them by hand. | A word list of sensitive terms: it would have to be specific to an organisation, and the skill must stay generic. |
| **The answer is one page; the tables go to a file.** | Answers from version 1 had up to 3,900 words, and readers had to look for what to fix first. The script writes the tables with `--tables`, so nobody retypes them. | The full report in the chat. |
| **Fixes are ordered by who can reach the gap, marked as own judgment.** | People asked what to fix first, and ASVS does not say. Reach can be read from the code. | A severity scale (see above). |
| **An outside reader gets a letter without the gap list.** | A customer who can use a gap should not learn about it from the report. The owner decides what to tell them. | One report for everybody. |
| **A rule that only the owner can set is a question, not a fail.** | A run on a smaller model failed an app for sharing files that were meant to be shared. Another customer's private data stays a fail. | Guessing the rule. |
| **One topic means one topic's chapters.** | The same run checked six chapters for a question about files. | Adding every chapter that touches the topic. |
| **The script refuses the unfinished build.** | The project's `latest` build has the same file name as the 5.0.0 release but other texts, and some runs took it. Its texts carry marks such as `[P:GRAMMAR]`. | A fixed hash: it would block later releases. |
| **Local checks only, no attack payloads.** | Verifying a control does not need an attack. A test or a harmless probe shows that the control works. Probing live systems risks harm and needs permission the agent may not have. | Live testing of deployed systems. |
| **Requirement text is printed, not stored in the report.** | The report stays short and focused on verdicts. The requirement IDs and the pinned file let any reader look up the text. | Copying each requirement into the report. |

---

## 4. Known limits

- The script reads the CSV and `.flat.json` release files only. If a future release changes the column names, `load_standard` will refuse the file with a message, and the script needs an update.
- The sensitive-text scan is a backstop, not a guarantee. It can flag harmless text, such as a version number with four parts that looks like an IP address. File paths (`dir/File.ext`, `path:line`) are removed before the key check, because long paths mix cases and digits the way keys do; a long folder path with no file name or line can still be flagged. It cannot see business terms.
- The skill was built and checked against ASVS 5.0.0. Earlier versions use the same idea, but their files have other shapes.

---

## 5. Version 2.0.0 (2026-12-27)

Version 1.0.0 was compared with no skill, then with a shorter draft. Fresh agents on a strong and a small model answered four requests about four small sample apps: a full level 1 check, login and sessions at level 2, a customer who asks for a certificate, and a question about files only. Other fresh agents compared the answers without knowing which was which.

- **1.0.0 against no skill:** it found about the same gaps, and its answers were liked slightly less, because they were long and a partial review gave no verdict. The flow was steadier: every requirement had a verdict, and no report held a password.
- **What 2.0.0 changed:** the decisions in section 3 about the level, the page, the order, the letter, the owner's rules, the topic and the unfinished build. Repetition went, with the anti-pattern list and the report template. All seven hard rules and the four verdicts stayed.
- **2.0.0 against both:** a first draft won 6 of 8 comparisons with 1.0.0 and 6 of 8 with no skill. It lost the question about files, where it checked too many chapters or left out open questions. After the rules about one topic and about the owner's rules were added, six of the eight cases ran again: 6 of 6 won against 1.0.0 (five slightly, one clearly), 5 of 6 against no skill. The one slight loss was the login check. Tokens in those six: about 12% fewer than 1.0.0 and about 12% more than no skill. Two late wording changes were not run again: the letter says that an AI agent did the check, and the tables stay out of the chat.
- **Weak spots:** on the small model, the answer to a full check can still be longer than a page. The numbers of runs are small and show large effects only.

The script's tests run with `python3 -B -m unittest discover -s scripts/tests`. `scripts/tests/coverage_report.py` reports the coverage. Run both after a change to the script.
