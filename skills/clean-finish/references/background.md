# Background: clean-finish

Read this only before you change the skill.

## How it started

A chat bridge stopped ending jobs on a timer. After that, nothing outside ended a hung wait or a forgotten process, so the agents had to bound their own work.

## Principles the owner decided on

- Every wait has an end.
- Stop what you started, and say what stays.
- A long-lived process ends with the task, unless the owner asked to keep it.
- Never wait on input that cannot come.
- Version 2.0.0: a stop command hits only your own processes, including the ones they started. Never find or stop a process by its name.
- Version 2.0.0: the skill is for background work, waits and unattended runs. It no longer says "use in every agent session", because a rule for every session belongs in the always-loaded instructions.

## Who depends on it

The developer and auditor briefs of `/github-dev-squad` (and its specific version) send their agents here. They only name the skill, so its wording can change freely.

## Why version 2.0.0 is shorter

Version 1.0.0 (880 words) repeated its rules in a checklist, examples and a troubleshooting table. Also cut: the macOS timeout tip, the steps for a process that will not stop, and "give a subagent everything it needs in its brief".

## Tests

Three tasks: a fix to check in the running app while someone else's server holds the port, an import that asks a question and then never ends, and a page to leave running for the owner. 51 runs with Opus and Haiku, one to eight for each case, so only large effects count. The processes were measured, not only the answers read.

- **No skill against 1.0.0:** with and without the skill, every wait had an end and no process was left by accident. Two of three Haiku runs without the skill told the owner to stop the page with `pkill -f`, which hits other people's servers and leaves the page up.
- **First draft of 2.0.0:** it banned stopping by name, but not searching by name. One Haiku run used `pgrep -n -f` and gave the owner the process group of someone else's page. The rule now covers both, and asks for a check of the pid.
- **Stop command after an edit in the project** (the dev script then starts a server with a new pid): it worked in 8 of 8 runs with the later drafts, and in 0 of 3 with 1.0.0, which listed fixed pids.
- **Page left running, ranked blind against 1.0.0:** 3 better, 1 slightly worse, 1 tie.
- **Import, ranked blind:** 1 slightly better, 1 tie.
- **Port in use:** the second draft had lost "do not stop the work of other people". Haiku then no longer said whose server was on the port. The final text puts that back in a clearer form, and 3 of 4 runs say whose it is.
- **Description:** both models chose the skill for 8 of 8 fitting requests, and for none of 8 others.
- **Tokens on Haiku:** 4 to 7% fewer than with 1.0.0.

## Still open

- With someone else's server on the port, Haiku was ranked below 1.0.0 in all four pairs with the final text (3 slightly, 1 clearly; only two runs of 1.0.0). It says that this server needs a restart to get the fix, although it runs a separate copy.
- Not tested: the final text on Opus, and a full squad run.
