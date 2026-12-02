# oss-scout scoring rubric

Tune the numbers here, not in SKILL.md. Every factor is scored 0-10.

```
score = (Impact * Career * Learning) ^ (1/3) * MergeProbability / EffortPenalty
```

MergeProbability is 0-1. EffortPenalty is 1.0 or higher. The result runs roughly 0-10.

## Impact (1-10)
Start at 1 so a repo where nobody uses reactions cannot zero the whole product (this happened on 2026-11-20: two of five issues scored 0.00 and tied).
| Signal | Points |
|---|---|
| Base | 1 |
| Reactions: 0 / 1-4 / 5-14 / 15+ | 0 / 2 / 4 / 6 |
| Comments: 10+ (people care) | +1 |
| Maintainer confirmed the bug or want | +2 |
| Reproduced or confirmed by 2+ non-maintainer users | +1 |
| Label `bug` affecting many users, or `roadmap` / `priority` | +1 |
Cap at 10.

"Maintainer confirmed" means a maintainer (OWNER/MEMBER/COLLABORATOR) said the bug is real or they want the feature, or applied a `confirmed` / `accepted` label. A `collecting-feedback` label, a suggested workaround, or a skeptical reply is not confirmation.

## Career (0-10)
Based on the repo, not the issue.
- Stars (log scale): <1k = 2, 1k-5k = 4, 5k-20k = 6, 20k-50k = 8, 50k+ = 9.
- Rising fast (star velocity high or created < 6 months ago with strong stars): +1.
- Matches the domain the user wants to be known for (`profile.md`): +1 (or -2 if unrelated).
Cap at 10.

## Learning (0-10)
Based on `profile.md`.
- Uses a language or domain the user wants to grow in: 4-6.
- Slightly outside the comfort zone (a stretch): +2.
- Fully inside the comfort zone with nothing new: 3.
- Far outside, with no realistic path to finish: 2.
- Maintainers who mentor or review thoughtfully (fast, detailed review comments): +2.

## MergeProbability (0-1)
Start at the repo's `external_pr_merge_rate` (use 0.3 if null), then adjust:
- Median external time-to-merge under 7 days: +0.1.
- `prs_welcome` or maintainer-confirmed approach: +0.15.
- `needs_discussion_first`: -0.15.
- `ai_policy` restricted: -0.1.
- Confidence `low`: -0.1.
Clamp to 0.05-0.95.

## EffortPenalty (>= 1.0)
| Estimated hours | Penalty |
|---|---|
| <= 4 | 1.0 |
| 5-10 | 1.2 |
| 11-20 | 1.5 |
| 21-40 | 2.0 |
| 40+ | 3.0 |
Multiply by 1.2 if `ci_complexity` is high. If the estimate exceeds the user's weekly hours in `profile.md`, multiply by 1.3.

## Hard filters (excluded, not scored)
- `status: unavailable`. This includes a maintainer saying to hold off or not to send a PR, that it will be fixed another way (for example upstream), or that an owner design decision is pending. The rubric has no factor for a blocked issue, so it must be filtered here, not scored.
- miner flag `blocked: true`
- `ai_policy: banned`
- already in `state/seen.json`

Flag but keep: `ai_policy: restricted`, CLA/DCO required, `needs_discussion_first`.

## Reporting
Show the three value scores, MergeProbability, EffortPenalty, and the final score for every entry, so the user can see why it ranks where it does.
