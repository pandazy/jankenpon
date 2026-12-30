# Pull request description

Write it with `crystal-clear`. The reviewer should understand what changed and why before reading any code. Save the draft as `<spec root>/<feature>/pr-description.md`.

If the project has a pull request template, the template wins: keep its headings and checkboxes, and put the content below into them.

## Template

```markdown
Closes #<issue>. <!-- or "Related: #<issue>", or drop the line -->

## What
One or two sentences: what the change does, from the user's point of view.

**Review focus:** <1–3 places that most need the reviewer's eyes, and why>.

## Why
One or two sentences: the problem or the request.

## How
- **<principle, as a short sentence>.** What behavior it creates, and why it is safe.

## Known limits
- <a risk or gap that the reviewer must know>

## Testing Done
- `<build command>`: M tests passed, 0 failed. New code: X% lines, Y% branches.
- <what else was run or looked at, and the result>

## Screenshots
How they were captured: environment, sample data, flags, viewport. Anything odd in them and why.

### 1. <view name>
**Flow:** how to reach it.
**Look for:** what is different between before and after.

| | Light | Dark |
|-|-|-|
| Before | ![<view>, before, light](<url>) | ![<view>, before, dark](<url>) |
| After | ![<view>, after, light](<url>) | ![<view>, after, dark](<url>) |

## Walkthrough video
**Flow:** step → step → step.

<url>
```

- Drop every part that has nothing to say. A small change needs only What, Why, one line under Testing Done, and its screenshots if someone can see the change.
- **Closes / Related:** `Closes #n` makes GitHub close the issue on merge. Use it only when the pull request fully delivers the issue; otherwise write `Related: #n`.
- **Review focus:** the riskiest or least obvious parts of the diff.
- **How:** what the change makes the system do, and why that is right. No code-level detail (class names, function names, line changes) unless the reviewer needs a name to find something.
- **Known limits:** never cut one to save space. A reviewer needs it to be able to say no.
- **Testing Done:** real numbers from the auditors' reports, not estimates. For an ASVS check, give the version, the level and the counts only. The full report is confidential, and on a public repository the pull request is public.
- **Screenshots / video:** every change that someone can see gets them, however small it is. Put in all the related ones from the evidence: before and after, for each view, state and theme that changed, and a video for anything that moves. Never leave one out to keep the text short: pictures don't count as words. Drop the theme columns the product doesn't have, and the "Before" row for a view that is new.

## The proof is in the record

- **Every claim in the description has its proof in the spec folder:** a file in `evidence/` or a place in `report-final.html`. Before the gate, go through the text claim by claim. If the proof is missing, get it, or take the claim out.
- **Write the text so that it stands alone.** Reviewers can't open your local files or servers, so don't point to them. Link only what they can open.

## Sharing evidence

The pull request needs all related screenshots and videos. The `gh` CLI cannot upload images into a pull request body, so pick one of these at the pull request gate and tell the commander which, with your recommendation:

| Option | How | Good for | Cost |
|---|---|---|---|
| **A. Drag and drop** (default) | Open the pull request with `<url>` placeholders. The commander drags each file onto the description in the browser; GitHub hosts it and inserts the link. | Every repository, images and video. | Manual step for the commander. Adds nothing to the repository. |
| **B. Evidence branch** | Commit the files to a separate orphan branch (for example, `dev-squad-evidence`, path `<feature>/<task_id>/`), push it, and link each file by commit SHA: `https://github.com/<owner>/<repo>/blob/<sha>/<path>?raw=true`. | Automation; images. | Adds a branch to the repository for good. On a private repository, only people with access see the images. Videos show as links, not players. |
| **C. Text only** | Put the test and coverage summaries in code blocks under "Testing Done". | Only for changes with no visual part. | None. |

Whatever the option: on a **public** repository, all evidence is public. Check every file for secrets and personal data first (rule 8).

To make the evidence branch (option B), use a separate worktree so the feature branch is not touched:

```sh
git worktree add --detach <tmp>/evidence
cd <tmp>/evidence
git switch --orphan dev-squad-evidence   # or: git switch dev-squad-evidence, if it already exists on the remote
# copy files to <feature>/<task_id>/, then:
git add <feature> && git commit -m "Evidence for <feature>"
git push -u origin dev-squad-evidence
```

## Posting order (after the pull request gate)

1. Push the feature branch: `git push -u origin <branch>` (or to the commander's fork).
2. Option B only: push the evidence branch, and put the SHA-pinned links into the draft.
3. Open the pull request:
   `gh pr create --base <base> --head <branch> --title "<title>" --body-file <spec root>/<feature>/pr-description.md`
   Add `--draft` if the commander chose a draft. Add `--reviewer`, `--label` or `--assignee` only with values the commander named.
4. Read it back: `gh pr view <n> --json url,title,body`. Confirm that every section and image link is present. Option A: send the commander the URL and the list of files to drag, with the place for each, and say that the pull request is not complete until they are in.
   Then record each image's link in the task's `evidence.md`, next to its file (`Attached: <link>`). The spec folder can then leave the binary copy out of git, and handoff notes can point to the link.
5. Watch the checks (SKILL.md, "Pull request", step 6).
6. Mark it ready (`gh pr ready <n>`) only if the commander asks.

## Updating the description later

`gh pr edit <n> --body-file <file>` **replaces** the whole body. First read the current body (`gh pr view <n> --json body`), keep anything a human added (images the commander dragged in, reviewer notes, checked boxes), then write the merged version. Read it back again.

On a new round of evidence, add the new files and replace only the images that changed.
