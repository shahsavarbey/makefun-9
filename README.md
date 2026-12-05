# Undervisited Radar — Rank the Next Roblox Breakout

[![make.fun · undervisited-radar](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/shahsavarbey/makefun-9/rank.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/shahsavarbey/makefun-9/reward.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)

An offline program (`main.py`, Python 3.13, standard library only) built for the [make.fun Undervisited Radar bounty](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4). For each snapshot in `/input` it writes a ranked shortlist of at most 10 games with under 25,000 visits that it expects to pass 100,000 visits within 30 days.

How it works: a platform-drift gate first decides whether the week shows platform-wide growth at all (if not, the answer is an empty list). Each eligible game is then fitted with a log-linear trend over its 14 daily visit counts; only steady growers (slope ≥ 0.05 with fit R² ≥ 0.8 — growth, not one-day spikes) are projected 30 days forward, and those projected to clear 100,000 total visits are ranked by projection. The model was fitted and validated on the kit's 12 public practice snapshots with known outcomes (average score 0.702, 11/12 at the 0.4 bar, all no-breakout weeks answered with an empty list).

Run: the grader runs `main.py` per test case with the snapshot at `/input/<id>.in` and reads `/output/<id>.out`.
