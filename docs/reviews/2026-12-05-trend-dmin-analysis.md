# Trend Setup v1: D_min analysis (research only, descriptive) — 2026-12-05

**Result: no better value than 0.30 was found; D_min stays 0.30.** *Correction 2026-12-06: this line first said that D_min "cannot change after E0 in any case". Under the independent reviewer's outcome B (the first registration was not complete at E0, see the reconciliation record) that reason no longer holds. D_min stays 0.30 because the reviewer instructed it, and the owner may change it only by a separate decision; this analysis must not be used to optimise it, and it needs an independent review before any claim rests on it.* Same author as the code; not independently reviewed (the reviewer said on 2026-12-05 that it did not review this analysis). UNPROVEN: this describes the benchmark's drawdown in history; it says nothing about the rule's returns.

**خلاصه‌ی فارسی:** روی داده‌ی واقعی Binance (۲۶ کوین) دیدیم که افت سبد «فقط‌نگه‌داشتن» در هر پنجرهٔ ۱۲ماههٔ تاریخی حداقل ۳۰٪ و در هر پنجرهٔ ۲۴ماهه حداقل ۴۳٪ بوده؛ پس ۰٫۳۰ هرگز مانع تصمیم نمی‌شد. قاعدهٔ از‌پیش‌نوشته ۰٫۳۵ را می‌دهد که عملاً با ۰٫۳۰ یکی است. تست Step 2 با یک استراتژی بدون مهارت و هم‌اندازه از نظر سرمایه‌گذاری هم پاس می‌شود، پس Step 2 فقط بررسی کنترل ریسک است و شاهد مهارت در Step 3 است.

## What was run

- Tool: `research/trend-setup/dmin_analysis.py`, SHA-256 `bf45df1539ebf7d1cc88f8281791077592f6a8e0b4bfe59519b42f702e0fc63b`. It imports the frozen `trendsetup.py` and `trendsetup_v1.py` (hash-checked by the workflow) and changes nothing in them. Three windows of its comparator-2 drawdown were checked against `paper_track` itself before anything was reported (equal to 1e-12; see the output).
- Run: GitHub Actions workflow "D_min analysis (research only, descriptive…)", run 47433410458, commit `ec8c9f3f56cc527122cb8c314c8f203696fc1198` on the branch `research/trend-setup-dmin-analysis` (a workflow file that existed only on that branch; the script is added to `main` by the pull request that carries this record). Data: Binance spot daily klines, all 26 coins loaded, grid 2017-08-17 to 2026-12-03, numpy 2.5.3. Single run, no re-run.
- Filters, written in the script before the first run: F1 at least 90% of start days decidable by 24 months; F2 at least 70% by 12 months; F3 plateau (the 24-month share changes by at most 5 points between D−0.05 and D+0.05); F4 the pass rate of an exposure-matched no-skill strategy, reported; choice = the largest grid value that passes F1 to F3. The rule's own historical returns and drawdown were **not** an input and are not printed (only its average exposure, 0.222, which is needed to size the no-skill comparison).

## Reading of the output

1. **0.30 never binds.** In all 2,483 12-month windows starting 2019-02-16 to 2025-12-03 the benchmark's maximum drawdown was at least 0.30 (median 0.58); in all 24-month windows at least 0.43. So with D_min = 0.30 every historical window would have been decidable.
2. **The pre-declared rule gives 0.35, not 0.30**, because 0.35 passes F1 to F3, 0.40 fails F3 (the 24-month decidable share moves 10 points in U8 and 17 in U26 per ±0.05), and from 0.45 F1 also fails in U26 (83% at 24 months). The difference between 0.30 and 0.35 is 4 to 5 points of 12-month decidability and none at 24 months. The tie-breaker's premise (a higher D means a more meaningful test) is not supported by F4, where the no-skill pass rate does not change between 0.10 and 0.35. Since D_min cannot change after E0 and the gain is immaterial, 0.30 stays; this departs from the written tie-breaker and is recorded as such.
3. **F4: Step 2 is a risk-control check, not a skill test.** A random-timing strategy with the rule's own average exposure (matched in-position probability 0.324, average exposure 0.22) passes `MDD_null / MDD_hold < 0.6` in 100% of the simulated windows at every D. With average exposure 0.42 it still passes 92% to 100%; with 0.56 about half. The constant-mix reference agrees (a constant fraction of about 0.56 of the benchmark is the largest that passes at D = 0.30). The preregistration already says that a strategy sitting in cash passes a drawdown test and labels a pass "risk-control result"; this puts a number on it. The evidence about skill rests on Step 3.
4. **Limits.** Overlapping windows: about 7 independent 12-month and about 3 independent 24-month windows in U8 (U8 starts 2019-02-16, when 8 coins are active), fewer in U26 (starts 2021-07-03: about 4 and 2). Survivorship: the 26 coins are the ones still listed, so the historical drawdowns of this basket are smaller than those of a basket picked in the past; the decidable shares are therefore conservative. The no-skill simulation uses one persistence (mean in-position spell 30 days) and one seed.

## Program output (copied from the job log of run 47433410458, nothing edited)

# D_min analysis (research only, descriptive, UNPROVEN)

as of 2026-12-04; 26 coins loaded; grid 2017-08-17 to 2026-12-03; U8 starts from 2019-02-16, U26 starts from 2021-07-03

## Self-check against paper_track (comparator 2)

- start 2019-02-21, 8 coins: MDD here 0.625209, paper_track 0.625209, equal=True
- start 2023-01-09, 26 coins: MDD here 0.389385, paper_track 0.389385, equal=True
- start 2024-03-18, 26 coins: MDD here 0.496246, paper_track 0.496246, equal=True

## Benchmark MDD_hold over historical windows

| set | n starts | first | last | min | p5 | p25 | median | p75 | p95 | max |
|---|---|---|---|---|---|---|---|---|---|---|
| 12m_U8 | 2483 | 2019-02-16 | 2025-12-03 | 0.30 | 0.36 | 0.48 | 0.58 | 0.69 | 0.79 | 0.81 |
| 12m_U26 | 1615 | 2021-07-03 | 2025-12-03 | 0.30 | 0.35 | 0.45 | 0.56 | 0.59 | 0.79 | 0.81 |
| 24m_U8 | 2118 | 2019-02-16 | 2024-12-03 | 0.43 | 0.44 | 0.57 | 0.64 | 0.81 | 0.87 | 0.88 |
| 24m_U26 | 1250 | 2021-07-03 | 2024-12-03 | 0.43 | 0.44 | 0.50 | 0.58 | 0.65 | 0.82 | 0.84 |

## Share of windows with MDD_hold >= D

| D | 12m_U8 | 12m_U26 | 24m_U8 | 24m_U26 |
|---|---|---|---|---|
| 0.10 | 100% | 100% | 100% | 100% |
| 0.15 | 100% | 100% | 100% | 100% |
| 0.20 | 100% | 100% | 100% | 100% |
| 0.25 | 100% | 100% | 100% | 100% |
| 0.30 | 100% | 100% | 100% | 100% |
| 0.35 | 96% | 95% | 100% | 100% |
| 0.40 | 84% | 80% | 100% | 100% |
| 0.45 | 81% | 76% | 90% | 83% |
| 0.50 | 68% | 55% | 85% | 75% |
| 0.60 | 42% | 19% | 61% | 34% |
| 0.70 | 19% | 17% | 41% | 22% |

## Quarterly starts (U8): MDD_hold if E0 had been this day

| start | coins | 12m | 24m |
|---|---|---|---|
| 2019-04-01 | 10 | 0.70 | 0.70 |
| 2019-07-01 | 11 | 0.68 | 0.68 |
| 2019-10-01 | 11 | 0.66 | 0.66 |
| 2020-01-01 | 14 | 0.64 | 0.64 |
| 2020-04-01 | 17 | 0.36 | 0.72 |
| 2020-07-01 | 19 | 0.67 | 0.87 |
| 2020-10-01 | 19 | 0.70 | 0.88 |
| 2021-01-01 | 19 | 0.69 | 0.87 |
| 2021-04-01 | 19 | 0.68 | 0.85 |
| 2021-07-01 | 23 | 0.81 | 0.83 |
| 2021-10-01 | 26 | 0.79 | 0.82 |
| 2022-01-01 | 26 | 0.74 | 0.74 |
| 2022-04-01 | 26 | 0.72 | 0.72 |
| 2022-07-01 | 26 | 0.46 | 0.46 |
| 2022-10-01 | 26 | 0.38 | 0.45 |
| 2023-01-01 | 26 | 0.40 | 0.44 |
| 2023-04-01 | 26 | 0.36 | 0.50 |
| 2023-07-01 | 26 | 0.37 | 0.57 |
| 2023-10-01 | 26 | 0.48 | 0.58 |
| 2024-01-01 | 26 | 0.47 | 0.56 |
| 2024-04-01 | 26 | 0.49 | 0.57 |
| 2024-07-01 | 26 | 0.57 | 0.58 |
| 2024-10-01 | 26 | 0.58 | 0.61 |
| 2025-01-01 | 26 | 0.53 |  |
| 2025-04-01 | 26 | 0.57 |  |
| 2025-07-01 | 26 | 0.58 |  |
| 2025-10-01 | 26 | 0.57 |  |

## Filters F1 (>=90% decidable by 24m), F2 (>=70% by 12m), F3 (plateau <=5pp per +-0.05)

| D | U8 24m | U8 12m | U8 plateau pp | U26 24m | U26 12m | U26 plateau pp | F1,F2,F3 all |
|---|---|---|---|---|---|---|---|
| 0.10 | 100% | 100% | 0 | 100% | 100% | 0 | PASS |
| 0.15 | 100% | 100% | 0 | 100% | 100% | 0 | PASS |
| 0.20 | 100% | 100% | 0 | 100% | 100% | 0 | PASS |
| 0.25 | 100% | 100% | 0 | 100% | 100% | 0 | PASS |
| 0.30 | 100% | 100% | 0 | 100% | 100% | 0 | PASS |
| 0.35 | 100% | 96% | 0 | 100% | 95% | 0 | PASS |
| 0.40 | 100% | 84% | 10 | 100% | 80% | 17 | no |
| 0.45 | 90% | 81% | 15 | 83% | 76% | 25 | no |
| 0.50 | 85% | 68% | 6 | 75% | 55% | 10 | no |
| 0.60 | 61% | 42% | 37 | 34% | 19% | 49 | no |
| 0.70 | 41% | 19% | 19 | 22% | 17% | 10 | no |

Value chosen by the pre-declared rule (largest D passing F1, F2, F3): **0.35**

## Exposure (rule's returns and drawdown are deliberately not printed)

- rule average exposure 0.222, always-long scaled comparator 0.685, matched no-skill in-position probability p = 0.324

## F4: no-skill random-timing strategy, pass rate of MDD_null / MDD_hold < 0.6 among U26 12-month windows with MDD_hold >= D

231 windows x 40 simulations, mean in-position spell 30 days

| p (avg exposure) | D=0.10 | D=0.15 | D=0.20 | D=0.25 | D=0.30 | D=0.35 | D=0.40 | D=0.45 | D=0.50 | D=0.60 | D=0.70 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.2 (0.14) | 100% (n=9240) | 100% (n=9240) | 100% (n=9240) | 100% (n=9240) | 100% (n=9240) | 100% (n=8800) | 100% (n=7400) | 100% (n=7040) | 100% (n=5080) | 100% (n=1760) | 100% (n=1600) |
| 0.324 (0.22) | 100% (n=9240) | 100% (n=9240) | 100% (n=9240) | 100% (n=9240) | 100% (n=9240) | 100% (n=8800) | 100% (n=7400) | 100% (n=7040) | 100% (n=5080) | 100% (n=1760) | 100% (n=1600) |
| 0.6 (0.42) | 92% (n=9240) | 92% (n=9240) | 92% (n=9240) | 92% (n=9240) | 92% (n=9240) | 92% (n=8800) | 98% (n=7400) | 98% (n=7040) | 97% (n=5080) | 100% (n=1760) | 100% (n=1600) |
| 0.8 (0.56) | 49% (n=9240) | 49% (n=9240) | 49% (n=9240) | 49% (n=9240) | 49% (n=9240) | 51% (n=8800) | 59% (n=7400) | 59% (n=7040) | 52% (n=5080) | 46% (n=1760) | 44% (n=1600) |

Constant-mix reference: the largest constant fraction p of the benchmark that still passes the ratio test, by D (a constant mix of p benchmark and 1-p cash, rebalanced continuously: drawdown 1-(1-D)^p):

| D | 0.10 | 0.15 | 0.20 | 0.25 | 0.30 | 0.35 | 0.40 | 0.45 | 0.50 | 0.60 | 0.70 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| p* | 0.59 | 0.58 | 0.57 | 0.56 | 0.56 | 0.55 | 0.54 | 0.53 | 0.51 | 0.49 | 0.45 |

runtime 96.5 s
