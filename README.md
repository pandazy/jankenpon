# jankenpon

This repo holds skills for AI agents. Each skill is a folder in `skills/`:

- **action-game-character-design**: Design a character for an action game in small steps, from a stick figure to the full character, and get the owner's choice before each build.
- **asvs-verification**: Check an app against the OWASP ASVS security standard at a chosen level, and back each verdict with evidence from the code.
- **chart-craft**: Choose and draw each chart so it is honest, easy to read and accessible, and check it with a script.
- **clean-finish**: Give every wait an end, and stop the shells, agents and servers you started before you hand off.
- **coding-principles**: Write code in the simplest way that works, and follow the style the project already uses.
- **coupling-cohesion-review**: Rate how much the parts of the code depend on each other and how well each part keeps to one job, then suggest fixes.
- **critical-research**: Research a question, have a separate critic attack the conclusion, then show which critiques changed it and why the others were rejected.
- **crystal-clear**: Write answers in plain words so any reader understands them the first time.
- **devils-advocate**: Attack a claim you make with every objection that holds up, each with its evidence, then say whether the claim still stands.
- **evidence-driven-reasoning**: Support every conclusion with evidence, and check its weak points before anyone acts on it.
- **github-dev-squad**: Plan, build, test and open a pull request for a GitHub task with a team of agents, and get a person's approval at each step.
- **jest-import-mock**: Mock imported modules in Jest or Vitest so each test gets the mock it expects and nothing leaks between tests.
- **logic-gap-review**: Find bugs in the cases the code does not handle, and give an input that triggers each bug.
- **performance-review**: Find what makes the code slow or use too much memory, rank each problem, and show the code that causes it.
- **race-condition-review**: Find bugs that depend on timing, rank each one, and show the order of events that triggers it.
- **skill-craft**: Create or rework a skill, and compare fresh runs with and without it to see whether it really helps.

## Download

Each [release](https://github.com/pandazy/jankenpon/releases) has a `jankenpon-skills-<version>.zip` with every skill folder at its top level, for agents that cannot fetch from GitHub. Unzip it into your agent's skills folder, for example:

```sh
unzip jankenpon-skills-v1.0.0.zip -d ~/.claude/skills
```

To publish a release, push a version tag: `git tag v1.0.0 && git push origin v1.0.0`.
