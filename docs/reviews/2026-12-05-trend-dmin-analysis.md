# Trend Setup v1: D_min analysis (research only, descriptive) — 2026-12-05

**Status (corrected 2026-12-07): HISTORICAL DESCRIPTIVE DIAGNOSTIC — NOT A FORWARD PERFORMANCE OUTCOME. The analysis was reviewed by the independent reviewer (a static review of code, log and outputs) and is NOT APPROVED, neither as a research result nor as a reusable tool. The F4 numerical conclusion is NOT VERIFIED. UNPROVEN.**

**The mechanical output and the owner's decision are two different things.** The predeclared F1 to F3 procedure in the script returned **0.35**. `D_MIN` stays **0.30** because of the owner's and the independent reviewer's recorded instruction, not because this analysis found 0.30. That is not a claim that 0.30 is statistically optimal. The historical analysis must not be used to optimise D_min, and no new D_min value is being proposed. `D_MIN.txt`, the preregistration, the evaluator and every strategy hash are unchanged.

*Correction log. 2026-12-06: the first version of the headline said that D_min "cannot change after E0 in any case"; under outcome B (the first registration was not complete at E0) that reason no longer held and was removed. 2026-12-07: the headline "no better value than 0.30 was found" was replaced because it blurred the mechanical output (0.35) and the owner's decision (0.30); items 2 and 3 of "Reading of the output" were corrected; the correction note below was added. 2026-12-08: the wording of the F4 conversion was made exact (NaN becomes zero; positive and negative infinity become large finite values); no conclusion changed. The original program output further down is preserved unchanged.*

Same author as the code (Claude). The reviewer's static review does not approve it, and the reviewer did not execute the script. UNPROVEN: this describes the benchmark's drawdown in history; it is not a result about the rule.

## Correction note 2026-12-07 (reviewer's static review, relayed by the owner)

1. **Classification.** `POST-E0 HISTORICAL DESCRIPTIVE DIAGNOSTIC — NOT A FORWARD PERFORMANCE OUTCOME`. It is historical descriptive analysis. It must never be used as confirmatory evidence in `TREND-V1-REG2`, and it is not a result of the frozen test.
2. **Timeline.**

   | Event | Value |
   |---|---|
   | Original E0 (a historical registration attempt, `NOT_REGISTERED_AT_E0`) | `2026-12-04T11:03:16Z` |
   | Workflow run | `47433410458` |
   | Workflow execution | approximately `2026-12-04T21:56Z` (GitHub: created 21:56:27Z, finished 21:58:18Z) |
   | Input grid, last date | `2026-12-03` |
   | Daily bars closed after the original E0 present in the input | **none** |
   | Time between E0 and the run | approximately **10 hours 53 minutes** |

   The run therefore used no post-E0 daily bar. The loaded grid ended with the bar of 2026-12-03, which closed at 2026-12-04T00:00Z, before E0.
3. **Technical detail, stated exactly.** The script calls `V.paper_track(...)`. That function computes historical arrays such as `R` and `Rb` in memory (over history before E0). The script uses `np.isfinite(res["R"])` and `np.isfinite(res["Rb"])` **only** to build a validity mask for the average-exposure calculation (script lines 172 to 180). It does not use the return values themselves to calculate or report strategy performance. According to the reviewer's inspection of the artifact, the artifact holds aggregate exposure, benchmark drawdown statistics and the random-timing simulation output, and holds **no** daily strategy return series and **no** cumulative return or drawdown of the rule. (This author did not inspect the artifact bytes: the download is blocked from the environment in which this record was written.) This is not a statement that no return was computed anywhere: `R` and `Rb` existed in memory; they were not reported.
4. **F4 issue (code level, found by the reviewer).** The F4 random-timing simulation contains `RO = np.nan_to_num(RO)` (script line 190). `np.nan_to_num(RO)` applies NumPy's default conversion: NaN becomes zero, while positive and negative infinity become large finite values (the largest and smallest finite values representable by the array dtype). The simulated strategy equity and drawdown are then calculated from the converted returns. That is not consistent with the strict missing-data principle. No claim is made that any infinity was present in the historical input: its presence and count have not been established. A source comment states that only stale or delisted days are touched, but the code does not prove that every non-finite value is one of those; the number of affected observations and the size of the effect were **not measured**, and they can change the F4 pass rates. Consequences:
   - the F4 pass rates are **NOT VERIFIED**; the 100% pass result must not be used as evidence;
   - no claim is made that a random-timing strategy passes Step 2, and no claim that the script passed an independent review;
   - the analysis is **not re-run**, D_min is **not changed** because of this finding, and the frozen Trend v1 code is not modified;
   - the original artifact and the program output below are preserved unchanged; the F4 numerical conclusion is not accepted as independently verified.
5. **F1 to F3 stay separately described.** The historical benchmark drawdown analysis (the windows, the decidable shares, the F1 to F3 screen that returned 0.35) is not automatically invalidated by the F4 issue. It has not been reproduced at data level by anyone other than its author (item 6).
6. **Missing raw input.** The artifact does not contain raw candle data. The exact market-data input of the run is therefore not preserved, and a full independent data-level reproduction has **not** been completed. The reviewer's work was a static review of the code, the exact job log and the output; the reviewer did not execute the script.
7. **Source status and preservation.** The source is **not merged into `main`** and is **not approved as a reusable research tool**. It is not part of pull request #48 (removed from the pull request on 2026-12-07 at the reviewer's request). It stays traceable at: branch `research/trend-setup-dmin-analysis`; commit `ec8c9f3f56cc527122cb8c314c8f203696fc1198`; source SHA-256 `bf45df1539ebf7d1cc88f8281791077592f6a8e0b4bfe59519b42f702e0fc63b`; workflow run `47433410458`; artifact ID `15895496089` (`dmin-analysis`, 4,442 bytes, GitHub retention 90 days, so it expires about 2027-03-04). Nothing was deleted, the script is not run again, no new D_min experiment is started, and no separate pull request for the script is opened now.

**خلاصه‌ی فارسی:** این تحلیل یک «تشخیص توصیفیِ تاریخی» است، نه نتیجهٔ عملکرد forward. اجرا حدود ۱۰ ساعت و ۵۳ دقیقه بعد از E0 اول بود، ولی آخرین کندل ورودی ۲۰۲۶-۱۲-۰۳ بود و هیچ کندل روزانهٔ بعد از E0 در آن نبود. غربالگری از‌پیش‌نوشتهٔ F1 تا F3 عدد ۰٫۳۵ را داد؛ `D_MIN` همچنان ۰٫۳۰ است چون مالک و بازبین چنین دستور داده‌اند، نه چون تحلیل ۰٫۳۰ را پیدا کرده یا بهینه بودنش ثابت شده. نتیجهٔ عددی F4 تأیید‌نشده است (در شبیه‌سازی `np.nan_to_num` با رفتار پیش‌فرض NumPy اجرا می‌شود: NaN صفر می‌شود و بی‌نهایت مثبت و منفی به مقدارهای محدود و بزرگ تبدیل می‌شوند؛ تعداد مشاهدات درگیر و اثر آن اندازه‌گیری نشده و وجود بی‌نهایت در داده‌ی ورودی ادعا نمی‌شود)، پس عدد «۱۰۰٪ پاس» شاهد نیست و نباید گفته شود Step 2 با زمان‌بندی تصادفی پاس می‌شود. داده‌ی خام کندل‌ها در artifact نیست و بازتولید مستقل کامل انجام نشده. کد اسکریپت ادغام و تأیید نشده و فقط روی شاخهٔ `research/trend-setup-dmin-analysis` (کامیت `ec8c9f3`) نگه داشته شده است.

## What was run

- Source (**not merged into `main`, not approved as a reusable research tool; preserved on its branch**): `research/trend-setup/dmin_analysis.py` on branch `research/trend-setup-dmin-analysis`, commit `ec8c9f3f56cc527122cb8c314c8f203696fc1198`, SHA-256 `bf45df1539ebf7d1cc88f8281791077592f6a8e0b4bfe59519b42f702e0fc63b`. It imports the frozen `trendsetup.py` and `trendsetup_v1.py` (hash-checked by the workflow) and changes nothing in them. Three windows of its comparator-2 drawdown were checked against `paper_track` itself before anything was reported (equal to 1e-12; see the output).
- Run: GitHub Actions workflow "D_min analysis (research only, descriptive…)", run 47433410458, commit `ec8c9f3f56cc527122cb8c314c8f203696fc1198` on the branch `research/trend-setup-dmin-analysis` (the workflow file and the script exist only on that branch), artifact ID `15895496089`. Data: Binance spot daily klines, all 26 coins loaded, grid 2017-08-17 to 2026-12-03, numpy 2.5.3. Single run, no re-run. The run was approximately 10 h 53 min after the original E0; see the correction note.
- Filters, written in the script before the first run: F1 at least 90% of start days decidable by 24 months; F2 at least 70% by 12 months; F3 plateau (the 24-month share changes by at most 5 points between D−0.05 and D+0.05); F4 the pass rate of an exposure-matched no-skill strategy, reported; choice = the largest grid value that passes F1 to F3. The rule's own historical returns and drawdown are not reported: `paper_track` computes `R` and `Rb` in memory and the script uses only their finiteness as a validity mask for the average exposure (0.222) that sizes the no-skill comparison (correction note, item 3).

## Reading of the output (the author's reading; items 2 and 3 corrected 2026-12-07)

1. **0.30 never binds.** In all 2,483 12-month windows starting 2019-02-16 to 2025-12-03 the benchmark's maximum drawdown was at least 0.30 (median 0.58); in all 24-month windows at least 0.43. So with D_min = 0.30 every historical window would have been decidable.
2. **The pre-declared rule gives 0.35, not 0.30**, because 0.35 passes F1 to F3, 0.40 fails F3 (the 24-month decidable share moves 10 points in U8 and 17 in U26 per ±0.05), and from 0.45 F1 also fails in U26 (83% at 24 months). The difference between 0.30 and 0.35 is 4 to 5 points of 12-month decidability and none at 24 months. The existing D_min of 0.30 stays by the owner's and the independent reviewer's recorded instruction, not because of this analysis; this departs from the written tie-breaker and is recorded as such. The earlier remark that the tie-breaker's premise is "not supported by F4" is withdrawn, because the F4 numbers are not verified (item 3).
3. **F4: NOT VERIFIED (corrected 2026-12-07).** The program printed no-skill pass rates (100% at the matched exposure and about half at the highest exposure tested) and a constant-mix reference. The reviewer found that the simulation applies `RO = np.nan_to_num(RO)`, NumPy's default conversion: NaN becomes zero, while positive and negative infinity become large finite values, that the number of affected observations and the effect were not measured, and that the pass rates can therefore change (correction note, item 4). They are **not evidence**, and nothing here supports a claim that a random-timing strategy passes Step 2. The sentence that the preregistration labels a pass a "risk-control result" is the preregistration's own statement and does not rest on F4; what the evidence about skill needs is Step 3 of a valid registration.
4. **Limits.** Overlapping windows: about 7 independent 12-month and about 3 independent 24-month windows in U8 (U8 starts 2019-02-16, when 8 coins are active), fewer in U26 (starts 2021-07-03: about 4 and 2). Survivorship: the 26 coins are the ones still listed, so the historical drawdowns of this basket are smaller than those of a basket picked in the past; the decidable shares are therefore conservative. The no-skill simulation uses one persistence (mean in-position spell 30 days) and one seed. The artifact holds no raw candles, so the exact input cannot be re-created from it (correction note, item 6).

## Program output (copied from the job log of run 47433410458, nothing edited; the F4 section is NOT VERIFIED, see the correction note)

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
