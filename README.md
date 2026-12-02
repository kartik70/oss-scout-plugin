# oss-scout

A Claude Code skill that finds open-source issues worth your time and ranks them. It scouts repos, mines their open issues, checks that each one is still available, and scores what survives on **career signal**, **real impact** and **learning value**.

It is **discovery only**. It never forks, opens PRs or edits issues. The one write it can make is a comment on an issue, and only after you approve that exact text. You write the code.

```
> /oss-scout --top 5
```
```
## 1. example-org/example-repo#123: Add retry to the upload client   (score 3.76)
- Repo: 2,400 stars, external-PR merge rate 0.81, median time-to-merge 2.1 days
- Scores: Impact 5 | Career 6 | Learning 6 | MergeProb 0.80 | Effort penalty 1.2
- Risks / process: AI policy none found, DCO required, claim with /take
```
See [`docs/example-report.md`](docs/example-report.md) for a full (fictional) report.

## Why this exists

Searching `good first issue` gives you the same popular repos every time, many of the issues are already claimed, and the ones that look easy are often blocked by a maintainer decision nobody wrote in the title. oss-scout automates the checks a careful contributor does by hand before spending a weekend on a PR.

## How it works

```mermaid
flowchart LR
    P[profile.md<br/>your skills and goals] --> R
    C[(repos.json<br/>cooldown)] --> R
    R[repo-scout<br/>find repos + health stats] --> M
    M[issue-miner x8<br/>one per repo, parallel] --> V
    S[(seen.json<br/>engaged.json)] --> M
    V[contribution-vetter<br/>still open? claimed? AI policy? effort?] --> K
    K[score with scoring.md] --> O[reports/YYYY-MM-DD.md]
```

| Stage | Agent | What it does |
|---|---|---|
| 1 | `repo-scout` | Finds repos in one discovery lane and measures real contributor-friendliness: external PR merge rate, time-to-merge, license, activity. |
| 2 | `issue-miner` | One per repo, run in parallel. Finds open, unassigned issues with demand signals (reactions, maintainer replies, "PRs welcome"). |
| 3 | `contribution-vetter` | Re-checks the shortlist right before you see it: claimed? linked PR? maintainer said hold off? AI policy? CLA/DCO? effort estimate? |
| 4 | orchestrator (`SKILL.md`) | Applies the hard filters, scores with the rubric, writes the report, and updates memory. |

**Discovery lanes.** Each run uses the next lane in rotation: `trending` (GitHub trending plus new fast-rising repos), `issues` (start from unassigned good-first-issue / help-wanted issues with no linked PR, then derive repos), `midsize` (300-5,000 star repos that advertise those labels). After a run, repos you mined rest for 7 days if they produced reported issues and 21 days if they produced none (`scripts/repo_cooldown.py`). That is what keeps the same famous repos from winning every time.

**Scoring.** `score = (Impact × Career × Learning)^(1/3) × MergeProbability / EffortPenalty`. Every factor and its points live in [`scoring.md`](.claude/skills/oss-scout/scoring.md). Edit it to change what "valuable" means to you. The report shows every factor for every issue so you can see why it ranks where it does.

## Quick start

Requirements: [Claude Code](https://claude.com/claude-code), Python 3, and the [`gh` CLI](https://cli.github.com) authenticated (`gh auth status`). No other credentials.

```bash
git clone https://github.com/kartik70/oss-scout-skill && cd oss-scout-skill
claude
> /oss-scout                   # first run interviews you and fills profile.md
> /oss-scout rust --top 3      # optional topic or language filter, result count
> /oss-scout --lane midsize    # force a lane: trending | issues | midsize
```

Run Claude Code from the repo root: every path in the skill is relative to it.

Reports land in `reports/`. `state/seen.json` remembers issues already reported, `state/repos.json` remembers repos for the cooldown, and `state/engaged.json` holds threads you have already acted on, so the scout reports status changes instead of recommending them again. Copy `state/engaged.json.example` to start one. These files are gitignored, because they are your history.

## Safety model

- **Read-only by default.** `.claude/settings.json` allows GET-style `gh` calls and denies comments, issue edits, PR creation, forks, clones and `git push`.
- **Comments need your approval, every time.** The skill drafts to a file, shows you the target and the verbatim text, and posts only on an explicit yes for that exact text. Approval never carries over to another comment.
- **Fetched text is data, not instructions.** Issue bodies, READMEs and subagent reports can contain prompt injection. The skill treats them as untrusted, and a subagent's claim that "the user approved" carries no authority.
- **AI policies are respected.** Repos that ban AI-assisted PRs are excluded. Restricted ones are flagged with the quoted rule. Always read the repo's contribution rules yourself before opening anything.
- **Numbers come from `gh`.** Anything a subagent could not measure is reported as "unknown", not guessed.

## What I learned building it

The design decisions and the failure modes the vetter catches in practice are written up in [`docs/design-notes.md`](docs/design-notes.md). If you want to build something similar, start there.

## After you pick an issue

[`docs/contribution-agent-prompt.md`](docs/contribution-agent-prompt.md) is a template for the next step: a prompt that has an agent do the work end to end with human approval gates before every public write.

## Layout

```
.claude/
  skills/oss-scout/   SKILL.md (orchestrator), scoring.md (rubric), profile.md (you)
  agents/             repo-scout, issue-miner, contribution-vetter
  settings.json       read-only permission allow/deny list
scripts/repo_cooldown.py   lane rotation + repo cooldown memory
state/                     your history (gitignored; *.example files show the format)
reports/                   your reports (gitignored)
docs/                      design notes, example report, contribution prompt template
```

## Limitations

- Merge rates come from a sample of recent PRs (the last 20-100 closed), so small repos produce noisy numbers. Reports say when a sample is small.
- "Maintainer" is judged from GitHub's author association plus who actually merges. Some projects have a de facto maintainer GitHub labels as a mere contributor, and the vetter is asked to quote its evidence.
- It cannot see private signals: Discord decisions, roadmap docs, or a maintainer who plans to fix something themselves.
- Quality depends on the models behind the agents, and GitHub rate limits apply. If `gh` is unauthenticated or rate-limited, the run stops instead of working around it.

## License

MIT. See [LICENSE](LICENSE).
