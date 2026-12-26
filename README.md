# oss-scout

**oss-scout is a Claude Code agent that finds open-source issues matched to your skills and what you want to learn, then checks that each one is still available.** On the first run it asks for your languages, growth areas, domains and weekly hours, and saves them as a profile. In one recorded run, nine "good first issues" reached the live check and four weren't available.

![An oss-scout run: 10 repos scouted, 9 issues vetted, 4 unavailable, ranked top 5](docs/demo.svg)

*A real run, abridged. The four that failed: a maintainer said "won't fix", one was blocked upstream, one was claimed, one was already fixed on a non-default branch. A static `good first issue` search shows you all nine as available.*

Survivors are scored against your profile on **career signal**, **real impact** and **learning value** with a rubric you can edit. The profile is a file you can edit; it does not learn about you on its own. It is **discovery only**: it never forks, opens PRs or edits issues. The one write it can make is a comment, and only after you approve that exact text. You write the code.

## Install

Requires [Claude Code](https://claude.com/claude-code), Python 3 and the [`gh` CLI](https://cli.github.com), authenticated (`gh auth status`). No other credentials.

```bash
claude plugin install oss-scout --marketplace kartik70/oss-scout-plugin
```

Or inside a session: `/plugin install oss-scout --marketplace kartik70/oss-scout-plugin`. (The one-step form needs a recent Claude Code; on older versions use `/plugin marketplace add kartik70/oss-scout-plugin`, then `/plugin install oss-scout@oss-scout-plugin`.)

Try it without installing, from a clone:

```bash
git clone https://github.com/kartik70/oss-scout-plugin && cd oss-scout-plugin
claude --plugin-dir .
```

## Use

```
> /oss-scout:oss-scout                  # first run interviews you and writes your profile
> /oss-scout:oss-scout rust --top 3     # optional topic or language filter, result count
> /oss-scout:oss-scout --lane midsize   # force a lane: trending | issues | midsize
```

Plain language also works: "find me something to contribute to".

Before the first interview, browse the [example profiles](docs/example-profiles/) for a systems developer, a frontend developer and a first-time contributor. Each shows how the answers affect scoring.

Your profile, history and reports are saved in `~/.oss-scout/` (set `OSS_SCOUT_HOME` to move it). They are outside the plugin on purpose: a plugin update replaces its own folder.

```
~/.oss-scout/
  profile.md              your skills and goals
  state/seen.json         issues already reported, never shown twice
  state/repos.json        repo cooldown and lane rotation
  state/engaged.json      threads you already acted on, so replies are surfaced
  reports/YYYY-MM-DD.md   one report per run
```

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
| 4 | the skill itself | Applies the hard filters, scores with the rubric, writes the report, and updates memory. |

**Discovery lanes.** Each run uses the next lane in rotation: `trending` (GitHub trending plus new fast-rising repos), `issues` (start from unassigned good-first-issue / help-wanted issues with no linked PR, then derive repos), `midsize` (300-5,000 star repos that advertise those labels). After a run, repos you mined rest for 7 days if they produced reported issues and 21 days if they produced none. That keeps the same famous repos from winning every time.

**Scoring.** `score = (Impact × Career × Learning)^(1/3) × MergeProbability / EffortPenalty`. Every factor and its points live in [`skills/oss-scout/scoring.md`](skills/oss-scout/scoring.md). Edit it to change what "valuable" means to you. Each report shows every factor for every issue, so you can see why it ranks where it does. See [`docs/example-report.md`](docs/example-report.md) for the full report format (fictional repos).

## Safety model

- **Read-only by design.** The skill and its agents only use `gh` read calls, search and fetch. Subagents are told never to write.
- **Comments need your approval, every time.** The skill drafts to a file, shows you the target and the verbatim text, and posts only on an explicit yes for that exact text. Approval never carries over to another comment.
- **Fetched text is data, not instructions.** Issue bodies, READMEs and subagent reports can contain prompt injection. The skill treats them as untrusted, and a report that says "the user approved" carries no authority.
- **AI policies are respected.** Repos that ban AI-assisted PRs are excluded. Restricted ones are flagged with the quoted rule. Read the repo's contribution rules yourself before opening anything.
- **Numbers come from `gh`.** Anything a subagent could not measure is reported as "unknown", not guessed.

**A plugin cannot ship permission rules**, so those instructions are the only guard unless you add a hard one. [`.claude/settings.json`](.claude/settings.json) in this repo allows the read-only `gh` calls and denies every GitHub write command, including `gh issue comment`. It applies when you run Claude Code from a clone of this repo (after accepting the workspace trust prompt). For an installed plugin, copy it into the `.claude/settings.json` of a dedicated working folder and run Claude Code from there. Don't put the deny list in your global settings; it would block your own normal `gh` use.

With that file in place the skill can draft comments but cannot post them. If you want it to post comments you approved, remove the `gh issue comment` and `gh pr comment` deny lines. Claude Code will still ask before each command.

## What I learned building it

The design decisions, and the failure modes the vetter catches in practice, are written up in [`docs/design-notes.md`](docs/design-notes.md). If you want to build something similar, start there.

## After you pick an issue

[`docs/contribution-agent-prompt.md`](docs/contribution-agent-prompt.md) is a template for the next step: a prompt that has an agent do the work end to end, with human approval gates before every public write.

## Layout

```
.claude-plugin/
  plugin.json, marketplace.json   plugin manifest, and a one-plugin marketplace
skills/oss-scout/
  SKILL.md                        the orchestrator
  scoring.md                      the rubric
  profile.template.md             blank profile copied on first run
  engaged.template.json           format for threads you have acted on
  scripts/repo_cooldown.py        lane rotation and repo cooldown memory
agents/                           repo-scout, issue-miner, contribution-vetter
.claude/settings.json             optional read-only permission rules (see above)
docs/                             design notes, example report, contribution prompt, demo
```

## Cost

It is not free. A full run is one `repo-scout`, eight parallel `issue-miner`s and one `contribution-vetter`, all on Sonnet. Measured from the transcripts of two past runs (so an estimate, not a benchmark), the subagents used roughly 100k output tokens, 375k cache-write tokens and 2.7M cache-read tokens per run. The vetter is the expensive part: about a third of the output and over half of the cache reads. The orchestrator adds more on top. Multiply by your current Sonnet pricing, and check your own usage after the first run.

## Limitations

- Merge rates come from a sample of recent PRs (the last 20-100 closed), so small repos produce noisy numbers. Reports say when a sample is small.
- "Maintainer" is judged from GitHub's author association plus who actually merges. Some projects have a de facto maintainer that GitHub labels a mere contributor, and the vetter is asked to quote its evidence.
- It cannot see private signals: Discord decisions, roadmap docs, or a maintainer who plans to fix something themselves.
- Quality depends on the models behind the agents, and GitHub rate limits apply. If `gh` is unauthenticated or rate-limited, the run stops instead of working around it.
- Issues go stale quickly. A result is a snapshot, and the vetter's checks are only as fresh as the run.

## License

MIT. See [LICENSE](LICENSE).
