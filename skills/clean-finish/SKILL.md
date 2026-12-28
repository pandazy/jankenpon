---
name: clean-finish
description: "Keep an agent's own background work under control when nothing outside will stop it: every wait has an end, everything you started is stopped before you hand off, whatever stays on purpose is named with a safe stop command, and nothing waits for input that cannot come. Use when you start background work, a server, a watcher or subagents, when you wait for or poll something slow, and when nobody is there to answer or no timer ends the job (a chat bridge, a scheduler, a headless session). Not needed for a question or a few quick commands."
version: 2.0.0
tags: [agents, background-tasks, timeouts, processes, cleanup, handoff]
---

# Clean Finish

Some runners, such as a chat bridge or a scheduler, never stop a job on a timer. Then nothing outside ends a hung wait or a forgotten process, so you must do it yourself.

1. **Every wait has an end.** Use the tool's own limit (`curl --max-time 30`), put one around the command (`timeout 300 <command>`), or count the tries of a poll loop. When the limit runs out, say so and decide what to do next. Do not start the same wait again without a reason.

2. **Stop what you started.** Before your final answer or handoff, look back over the shells, subagents, servers and watchers you started. Include commands that moved to the background by themselves, as Claude Code does with a command that runs past its timeout.
   - Stop each one you no longer need, with the runtime's stop command (TaskStop in Claude Code) or `kill <pid>`.
   - Stop only what you started. Note the task ID or pid when you start it. Never find or stop a process by its name (`pgrep`, `pkill`, `killall`), because someone else may run the same program.
   - Leave the work of other people and other agents alone. If it is in your way, for example on a port you need, find out what it is and whose (its working folder, what it answers), work around it, and tell the owner. Do not assume that it is yours or the owner's.
   - Check that the processes it started are gone too. Stopping a dev script can leave its server running.

3. **Long-lived processes end with the task.** Keep a server or a watcher only if the owner asked for it. For anything you leave running on purpose, say what it is, why, where it runs (port or pid) and how to stop it. Give a shell command that stops only your processes, including the ones they started. On Linux, start it with `setsid`, and `kill -- -<pid>` stops the whole group. Before you hand that command over, check that the pid is yours, by its port or its working folder (`readlink /proc/<pid>/cwd`).

4. **Never wait on input that cannot come.** Use the non-interactive flag (`--yes`, `--no-input`, `git commit -m`), or give the input. A subagent has no user to ask, so it returns its question to you. If only a person can answer, ask them.

5. **Say what you wait on, and for how long.** "Waiting for the build, up to 10 minutes."
