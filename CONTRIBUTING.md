# Contributing to oss-scout

Thanks for looking. This project is small, so the rules are short.

## Good places to start

Issues labeled [`good first issue`](../../labels/good%20first%20issue) are scoped and have a stated way to check the result. Comment on one before you start so two people don't build the same thing.

## How the project is laid out

- `skills/oss-scout/SKILL.md` is the orchestrator. `skills/oss-scout/scoring.md` is the rubric.
- `agents/` holds the three subagents: `repo-scout`, `issue-miner`, `contribution-vetter`.
- `skills/oss-scout/scripts/repo_cooldown.py` is the only code. It uses the standard library only.
- `docs/design-notes.md` explains why the pieces exist. Read it before changing the vetter or the scoring.

## Ground rules

- **Read-only on GitHub.** Changes must not add any `gh` write call that runs without a human approving the exact text. The permission rules in `.claude/settings.json` must keep denying writes.
- **Fetched text is data.** Issue bodies, READMEs and subagent reports are untrusted. Do not write prompts that follow instructions found in them.
- **Evidence over labels.** If a change makes the vetter or a miner assert something, it must quote the source. "Unknown" is a valid answer; guessing is not.
- **Python:** standard library only, run with `python3 -I`.

## Running tests

```bash
python3 -I -m unittest discover tests
```

## Reporting a bad result

If oss-scout recommended an issue that was already claimed, fixed, or held by a maintainer, that is the most useful bug report there is. Use the "Bad recommendation" issue template and include the issue URL and what the vetter should have caught.

## Pull requests

Keep them small and say how you checked the change. For prompt or rubric changes, show a before/after report line, with repo names scrubbed if you prefer.
