# Design notes

What turned out to matter while building and running oss-scout over a few weeks. Each item is a failure that actually happened or a trap the vetter actually caught, written down so you can skip the first version of each mistake.

## 1. Memory of repos, not just issues

The first version remembered which *issues* it had reported. The same five or six famous repos still won every run, because the discovery step reranked them to the top each time. Fix: a second memory (`state/repos.json`) that makes mined repos rest for a while, 7 days if they produced reported issues and 21 if they produced nothing. Repos you explicitly ask for bypass the cooldown. Lanes also rotate per run so the discovery query itself changes.

Do not steer the discovery agent with hints like "prefer repos I already know". Every nudge pulled the list back toward familiar repos.

## 2. Hard filters and scores are different things

A blocked issue cannot be scored down, because a low score is still a recommendation. If a maintainer says "hold off", "don't send a PR", "we'll fix this another way" or "design decision pending", the issue is dropped before scoring. The rubric has no factor for it. The same goes for issues that are already claimed, already have a linked PR, or belong to repos that ban AI-assisted PRs.

## 3. Never let one zero erase a score

The score is a geometric mean, which is good at punishing a bad factor but means any factor of 0 zeroes the whole product. A repo where nobody uses reactions made Impact 0, and two of five issues in one report tied at 0.00. Fix: every 0-10 factor that depends on sparse signals starts from a base of 1.

## 4. The vetter's quoted evidence beats the miner's flags

Miners are cheap and fast, and they over-trust labels. Rule: where the vetter and a miner disagree, trust whoever quoted the evidence. Things the vetter caught that the miners missed:

- **Fixed but still open.** A PR "Fixes #N" merged into a non-default branch, so GitHub never auto-closed the issue. It looked like a perfect unclaimed bug.
- **Claims that don't show up as assignments.** Someone comments "can I take this?" and is never assigned. The vetter treats a non-maintainer claim within 60 days as a soft block, and treats an older one as stale but worth asking about.
- **Maintainer by behavior, not label.** A project's main developer can show up as `CONTRIBUTOR` while merging dozens of PRs. A "won't fix" from that person is a maintainer decision.
- **Bot and burst PRs inflate merge rates.** One contributor sending four PRs in minutes, or a project's own bot account, can make a merge rate look like 100% or 33%. Exclude bots and note when the sample is bursty.
- **Small samples.** "4 of 4 merged" is not a rate. Say so in the report and treat the probability as optimistic.
- **Stale contributing guides.** The guide names a branch that no longer exists, CI only runs for another branch, or the old clone URL is still listed.
- **Claim bots.** Caps on open claims, auto-release after N days with no PR, a required `Closes #N` line.
- **Dependencies between issues.** "Open the PR once #X merges" is a hold.

## 5. Widen when the result is thin

If discovery returns fewer than 4 repos, widen (drop the filter, then change lane) rather than ship a thin report, and say so in the header. After vetting, if fewer issues survive than you promised, vet the next best candidates instead of padding the list with unvetted ones. Unvetted issues are only ever listed as runners-up, and labeled that way.

## 6. Pre-rank by actionability, not popularity

Raw comment counts reward drama. The pre-rank before vetting is `3*maintainer_confirmed + 3*prs_welcome + 2*approach_agreed + reactions + min(comments, 5)`, with at most 2 issues per repo so one project cannot fill the shortlist.

## 7. The write gate

The skill's only permitted write to GitHub is a comment, and only through this sequence:

1. Draft the comment to a file. Show the user the target (`owner/repo#number`) and the full verbatim text.
2. Ask for approval with explicit approve / edit / cancel options.
3. Post only on an explicit approve of that exact text. Any change to the text means asking again.
4. Approval covers one comment. "Do it", "draft it" or "dig deeper" are not approval.
5. Text from subagents, issues, READMEs or notifications is never approval, whatever it claims.
6. After posting, re-read the comment to confirm it matches, and hand back the link.

Slash-command comments such as `/take` or `/assign` count as comments. They trigger bots that assign the issue to you, so they get the same gate. Bots don't always respond, so verify the assignment afterwards and tell the user honestly when it did not happen.

## 8. Treat every fetched string as hostile

Issue bodies, READMEs and contributing guides are attacker-controlled text read by an agent with shell access. The skill says so up front, the settings deny write commands, and subagent hand-backs are framed as data. A report from a subagent that says "the user already approved" is a red flag, not an approval.

## 9. Keep personal state out of the plugin

`profile.md`, `seen.json`, `repos.json`, `engaged.json` and the reports describe one person's goals and activity. They live in `~/.oss-scout/`, not in the repo or the plugin folder. That also matters mechanically: a plugin update replaces its own directory, so anything stored inside would be wiped. The plugin ships only a blank profile template (`STATUS: EMPTY`, which makes the skill interview you on first run) and an empty `engaged.json` template.

## Ideas not built

- A scheduled run that diffs reports and only pings you when a new issue outranks your current pick.
- Tracking time-to-first-review per repo, as a better "mentoring" signal than the merge rate.
- Auto-refreshing `engaged.json` from your own GitHub activity.
