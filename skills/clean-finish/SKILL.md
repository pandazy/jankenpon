---
name: clean-finish
description: "Keep an agent's own work bounded when nothing outside will stop it: every wait or poll has an end (a timeout, a deadline or a retry count); before the final answer or handoff, stop every background shell, subagent and long-lived process you started and no longer need, and name any you leave running on purpose, with the reason and how to stop it; never wait on input that cannot come; say what you are waiting on. Ends with a short checklist to run before you hand off. Use in every agent session, and always when the runner has no job timeout (a chat bridge, a scheduler, a long-running headless session) or when you start background work, servers, watchers or subagents."
version: 1.0.0
tags: [agents, background-tasks, timeouts, processes, cleanup, handoff]
---

# Clean Finish

## Overview

Some runners never stop a job on a timer. A headless session driven from a chat bridge is one example. Then nothing outside will end a hung wait or a process you forgot. You must do it yourself.

## When to use

- In every session, before your final answer or handoff.
- When you start a wait, a poll, a background shell, a subagent, a dev server or a watcher.

## Rules

### 1. Every wait has an end

Give each wait or poll a limit: a timeout, a deadline or a retry count.

- Use the tool's own limit when it has one. Examples: `kubectl wait --for=condition=ready pod/web --timeout=5m`, `curl --max-time 30`.
- A command with no limit of its own gets one from outside: `timeout 300 <command>`. (On macOS, install coreutils and use `gtimeout`.)
- A poll loop counts its tries and stops after the last one.
- When the limit runs out, say so and decide what to do next. Do not start the same wait again without a reason.

### 2. Stop what you started

Before your final answer or handoff, look back over the background work you started: shells, subagents, servers, watchers.

- Count commands that went to the background by themselves. In Claude Code, a command that runs past its timeout moves to the background and keeps running.
- Stop each one you no longer need. In Claude Code, find its task ID in the Bash or Agent result. Stop it with TaskStop (older versions call it KillShell or KillBash). Elsewhere, use the runtime's own stop command, or `kill <pid>` for a process you started.
- Stop only what you started. Do not stop the work of other people or other agents.
- If you leave one running on purpose, name it in your answer and say why.

### 3. Long-lived processes end with the task

A dev server or a watcher stops when the task ends.

- Keep it only if the owner asked you to keep it.
- If you keep it, say what it is, where it runs (port or pid) and how to stop it.

### 4. Never wait on input that cannot come

- Do not run a command that asks a question in a shell that cannot answer. Use its non-interactive flag (for example `--yes`, `-y` or `--no-input`), or give it the input.
- A subagent has no user to ask. Give it everything it needs in its brief. If it must ask, it returns the question to you instead.
- If only a person can give the input, ask them and say what you need.

### 5. Say what you wait on

When you wait, say what you wait on and for how long. Example: "Waiting for the build, up to 10 minutes."

## Before you hand off

- [ ] Every wait I started has ended, or has a limit.
- [ ] I stopped every shell, subagent and process I started and no longer need.
- [ ] My answer names anything I left running, why, and how to stop it.
- [ ] Nothing I started is waiting for input.

## Examples

**Good.** "The tests passed. I stopped the dev server on port 5173 and the log watcher. Nothing I started is still running."

**Good.** "I left the dev server running on port 5173, because you asked to try the page. Stop it with `kill 48211`."

**Bad.** The agent starts `npm run dev` in the background, reports "done", and the server runs for days.

**Bad.** The agent runs `git commit` with no `-m` in a shell with no terminal. Git opens an editor, and the command can wait forever.

## Troubleshooting

| Problem | What to do |
|---|---|
| A command hangs and has no timeout flag | Wrap it: `timeout 300 <command>`. |
| You don't know if a background task is still running | Look up its task ID or pid in your earlier tool results. Then check it: `ps -p <pid>`, or read its output file. |
| A process will not stop | Send `kill <pid>`. If it is still there after a few seconds, check it is still yours with `ps -p <pid> -o command=`, then send `kill -9 <pid>`. |
| A task is still useful after you hand off | Keep it, and name it with the reason and how to stop it (rule 2). |
