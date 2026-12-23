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
| **ASVS 5.0 text, "Assessment and Certification"** | **Primary** | Reports must state the scope and the level, give evidence, disclose the testing methods, cover every requirement checked rather than only the failures, and note requirements that do not apply. OWASP certifies no software. These became Step 1, the "Method" section, the full tables in Step 7, and the "never call it a certification" line. |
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
| **A partial review makes no level claim.** | The standard links a level claim to a stated scope. A chapter-only review cannot show that a level is met. | Claiming the level for the chapters checked. |
| **Confidential report, with the redaction rules in hard rule 5.** | A list of missing controls tells an attacker where to look, and readers of the report may not be cleared for the business details. Citing `file:line` instead of quoting code keeps the report useful for those who can see the code and harmless for those who cannot. | Quoting code and naming systems: easier to read, risky if the report leaks. |
| **The checker scans for secret-shaped text, emails, URLs and IPs.** | Those are the leaks a pattern can catch. Business and proprietary names can't be told apart from ordinary words by a pattern, so the skill tells the agent to check them by hand. | A word list of sensitive terms: it would have to be specific to an organisation, and the skill must stay generic. |
| **Local checks only, no attack payloads.** | Verifying a control does not need an attack. A test or a harmless probe shows that the control works. Probing live systems risks harm and needs permission the agent may not have. | Live testing of deployed systems. |
| **Requirement text is printed, not stored in the report.** | The report stays short and focused on verdicts. The requirement IDs and the pinned file let any reader look up the text. | Copying each requirement into the report. |

---

## 4. Known limits

- The script reads the CSV and `.flat.json` release files only. If a future release changes the column names, `load_standard` will refuse the file with a message, and the script needs an update.
- The sensitive-text scan is a backstop, not a guarantee. It can flag harmless text, such as a version number with four parts that looks like an IP address. File paths (`dir/File.ext`, `path:line`) are removed before the key check, because long paths mix cases and digits the way keys do; a long folder path with no file name or line can still be flagged. It cannot see business terms.
- The skill was built and checked against ASVS 5.0.0. Earlier versions use the same idea, but their files have other shapes.
