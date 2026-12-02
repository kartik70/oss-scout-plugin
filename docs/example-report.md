# oss-scout report 2026-01-15

> Illustrative output with fictional repos and issues. It shows the format and how the scores are computed.

Filter: none | Lane: issues | Profile: Python and TypeScript, developer tools, balanced weights | Repos scanned: 8 (3 on cooldown, skipped) | Issues vetted: 6 | Excluded: 3 (reasons below)

## 1. example-org/upload-client#123: Add retry with backoff to the upload client   (score 3.76)
- Link: https://github.com/example-org/upload-client/issues/123
- Repo: 2,400 stars, velocity unknown, external-PR merge rate 0.81 (17 of 21 recent external PRs), median time-to-merge 2.1 days
- Scores: Impact 5 | Career 6 | Learning 6 | MergeProb 0.80 | Effort penalty 1.2
- Why it matters: Uploads fail on flaky networks with no retry. 7 reactions, and a maintainer confirmed the want ("yes, we'd take a PR for this").
- Suggested approach: Wrap the request in `client/transport.py` with bounded exponential backoff; add tests next to `tests/test_transport.py`. (Files named only if the vetter opened them.)
- Effort: 5-8 h, CI low
- Risks / process: AI policy none found. DCO required (`git commit -s`). No claim bot; say you're working on it in the issue.
- Confidence: high

## 2. example-org/trace-viewer#88: Span preview shows the wrong field for streamed responses   (score 2.74)
- Link: https://github.com/example-org/trace-viewer/issues/88
- Repo: 900 stars, external-PR merge rate 0.70 (small sample, 7 PRs), median time-to-merge 3.4 days
- Scores: Impact 3 | Career 4 | Learning 5 | MergeProb 0.70 | Effort penalty 1.0
- Why it matters: A narrow, reproducible bug with a clear failing payload in the issue.
- Effort: 2-4 h, CI low
- Risks / process: needs a quick comment first to confirm the intended fallback behaviour.
- Confidence: medium

## Runners-up (not vetted)
- example-org/cli-tool#412: add a `--json` flag to the list command. Feature request, output shape not agreed.

## Excluded and why
- example-org/upload-client#98: vetter `unavailable`. A maintainer wrote "hold off, this is being redone in #140".
- example-org/trace-viewer#71: already has an open PR (#90).
- example-org/db-sync#15: miner `blocked: true`. "Open the PR once #12 merges."

## Your open threads
- example-org/cli-tool#390: a maintainer replied to your question on 2026-01-12.

---

How a score is computed, using #1: `(5 × 6 × 6)^(1/3) = 5.65`, times MergeProb `0.80` = `4.52`, divided by effort penalty `1.2` (5-10 h) = **3.76**. The weights and tables are in `.claude/skills/oss-scout/scoring.md`.
