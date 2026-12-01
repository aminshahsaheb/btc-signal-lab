# Preregistration draft: Trend Setup v1, roadmap Steps 2 and 3 (DRAFT, NOT REGISTERED)

Date: 2026-12-01 (third draft: evaluation script written, daily-bar close-time rule proposed; second draft 2026-11-30, after the second independent review). Status: **DRAFT.** It becomes a preregistration only when (a) the independent reviewer (GPT) has approved a version, (b) the owner has settled the open items in section 9, and (c) that version is merged to `main`. **E0 = the exact UTC instant of that merge** (the merge time GitHub shows, to the second), written to `specs/trend-setup/E0.txt` in the commit that follows the merge (section 2). Nothing decided before E0 enters any confirmatory comparison. The v0 paper record (T0 = 2026-11-22) stays descriptive. Written after the independent reviews of 2026-11-29 and 2026-11-30, which asked for exactly this separation.

Rule under test: the frozen v1 code (`trendsetup_v1.py`, hashes in `SETUP_TREND_v1.md` section 6). Nothing in the rule, the universe, the costs or the missing-data policy may change during a window; a change is a new version, a new hypothesis and a new E0.

## 1. Two records, never mixed

- **Paper record:** public Binance daily data, the fixed cost assumption (0.08% per side), policy A. Costs are assumptions, not measurements.
- **Live record:** the owner's real KCEX fills, fees, slippage and withdrawals. Withdrawal cost is recorded separately. Until the owner has capital this record does not exist, and no statement about real execution costs is made.
A three-year paper result is never described as a result "after real execution costs".

## 2. Common definitions (both steps)

- **E0 and the windows.** `E0.txt` has four lines: `E0=`, `STEP2_END_12M=`, `STEP2_END_24M=`, `STEP3_END=`, each an exact UTC timestamp `YYYY-MM-DDTHH:MM:SSZ`. `E0` is the merge instant. Each end is 00:00:00Z on the date obtained by adding 12, 24 or 36 calendar months to the date of E0 (29 February becomes 1 March) and is **exclusive**. So a window is a little shorter than its nominal length by the part of the E0 day after E0. No end may be edited after E0.txt is committed.
- **Which days count.** Day j is the return from the open of day j to the open of day j+1. Its weight is decided at the close of bar j-1, which is the instant `t[j]` (00:00 UTC of day j). Day j belongs to a window only if `E0 < t[j] < END`: the decision is strictly after E0 and the open time is strictly before the end. A decision taken before E0 never creates a counted return: the paper account starts flat at the first eligible decision and every coin's target is set afresh there (`SETUP_TREND_v1.md` section 2, item 4).
- **Returns:** the daily UTC returns of `trendsetup_v1.paper_track` over the same 26 coins and the same initial capital; policy A; the missing-data policy and fixed member denominator of v1. A coin that is stale or delisted is cash from its first stale day (exit cost once) and its slice stays in the denominator; nothing is redistributed. A day with fewer than 3 active coins is not counted.
- **Daily-bar close time (third draft, for the reviewer to confirm).** A daily bar whose exchange close time is not its open time + one day - 1 ms is dropped and counted, and the day is a missing day (`SETUP_TREND_v1.md` section 2 item 6). It is never used as a day's close.
- **Coverage.** Calendar days of a window = days j with `E0 < t[j] < END` and an open at j+1. Counted days = those that pass the 3-active-coin rule. If counted days are less than **95%** of calendar days the window result is **INCONCLUSIVE**; missing days are never filled with returns chosen after the event.
- **Maximum drawdown (MDD)** is a **positive fraction**: `max over counted days of (peak - equity) / peak`, with equity the cumulative product of `1 + R` over the counted days from 1.0 and the peak running from 1.0. It is the same formula the code uses (`_equity_stats`). Uncounted days are dropped from the equity curve; the coverage rule bounds this. All MDD ratios are `MDD_rule / MDD_benchmark`, both positive.
- Average exposure and cumulative return are reported next to every drawdown.
- **Delisting, per portfolio (fixed now).** *Rule and comparator 1:* the coin is cash from its first stale day, the exit cost is paid once, no loss before that day is modelled. *Comparator 2 (raw buy-and-hold):* a coin whose open is missing is marked at its last observed open and stays at that value with no further return and no exit cost; a fall towards zero after the data end is not modelled. This favours the benchmark: it lowers the benchmark's drawdown and can only make the Step 2 ratio harder for the rule.

## 3. Step 2: risk claim (12 months from E0, one fixed extension to 24 months)

- **Question:** does the rule reduce drawdown relative to owning the same assets?
- **Benchmark (fixed now):** comparator 2, raw equal-weight buy-and-hold (no rebalancing, no scaling, entry cost once).
- **D_min** (minimum drawdown of the benchmark for the test to mean anything): **__OPEN: owner must write one number here before the merge; proposal 30%__**. It is never changed after E0.
- **Result at the 12-month end** (`STEP2_END_12M`): if coverage holds and `MDD_hold >= D_min`, compute `MDD_rule / MDD_hold`: **PASS if < 0.6, otherwise NOT PROVEN.** If coverage holds and `MDD_hold < D_min` the result is **INCONCLUSIVE** and the window continues, once, to `STEP2_END_24M`, judged by the same rule on the longer window. If it is still < D_min there, the result stays INCONCLUSIVE and there is no further extension: the market has not produced the wanted condition. The extension exists only for D_min: a coverage failure at 12 months is INCONCLUSIVE and closed (clarification added in the third draft; the earlier text was silent).
- A pass is labelled **"risk-control result"**, never "successful strategy": a strategy that sits in cash passes a drawdown test.

## 4. Step 3: return claim (exactly three calendar years)

- **Window:** `E0 < t[j] < STEP3_END`. It is **not extended** because the result is weak or because it is inconclusive; a window that fails coverage is INCONCLUSIVE and is closed.
- **Primary question:** does the rule earn positive net return in excess of its own comparator? `D_t = R_rule,t - R_alwayslong-volscaled,t` (comparator 1, v1 `Rb`), on days counted in both series (they are counted on the same days).
- **Both conditions are required (no "or"):** (i) the one-sided 95% lower bound of `mean(D_t)` is > 0; (ii) the one-sided 95% lower bound of `mean(R_rule,t)` is > 0.
- **Bootstrap (fixed now, exact):**
  1. Index the window by calendar day `k = 0 .. L-1` (L = calendar days of the window). `D[k]` and `R[k]` hold the values of counted days; uncounted days hold "missing". Uncounted days keep their position: they are never removed so that the remaining days become neighbours.
  2. Circular block bootstrap with block length 30 calendar days. Let `m = ceil(L / 30)`. With `numpy.random.default_rng(20261201)` draw `starts = rng.integers(0, L, size=(10000, m))` (numpy version pinned in the CI workflow). Resample `r` is the positions `(starts[r, b] + i) mod L` for `i = 0..29`, blocks concatenated and truncated to L positions.
  3. The **same positions** are used for `D` and for `R` in each resample (paired). The resampled statistic is the mean over the counted days among the resampled positions; missing positions are skipped (not zero).
  4. One-sided 95% **lower bound = the 5th percentile** and **upper bound = the 95th percentile** of the 10,000 resampled means (`numpy.percentile`, linear interpolation).
- **Report next to the verdict:** number of counted and calendar days, number of entries (a coin going from flat to long; `entries` of the paper track), average exposure (the mean over counted days of the invested fraction of equity; comparator 2 is fully invested by construction), cumulative return and MDD of the rule and of both comparators.
- **Verdict, in this order:** coverage below 95% gives **INCONCLUSIVE**; else if the upper bound of `mean(D_t)` is < 0 the verdict is **FAIL** (the filter hurt); else **PASS** only if (i) and (ii) both hold; otherwise **NOT PROVEN**. **Expect NOT PROVEN or INCONCLUSIVE most of the time:** with a true Sharpe of 0.5 to 1.0 a 3-year window is usually too short to separate it from zero (about 11 to 15 years at Sharpe 0.5, about 3 to 4 years at 1.0).
- Capital is increased only after a PASS here, and only with the owner's money he can lose entirely.

## 5. No optional stopping, no rescue

There is no peeking: the only reviews are the dates above. No change of benchmark, window, D_min, block length, seed, percentile or coverage rule after E0. A window that is NOT PROVEN or FAIL is closed; it is not re-run with a different threshold on the same data.

## 6. Hypothesis budget (proposed rule for the whole programme)

At most **2 active hypotheses**. Each needs: a unique ID, a frozen spec and code hash, one primary outcome, one fixed benchmark, an expiry date, written kill criteria, a data policy, and a statement of what counts as failure. A change of universe, signal, cost model, missing-data policy or selection rule counts as a new hypothesis when it creates a new chance of a favourable result. A hypothesis that reaches its kill condition is marked CLOSED and its data is not reopened with a slightly different threshold. Current status: Zero-Pip v2 is CLOSED (NO_CANDIDATE); D-LIQ is set aside; this Trend hypothesis (id TREND-V1) is active.

## 7. What this preregistration does not claim

It claims nothing about future returns. The code and tests are by one author and are not independently reviewed (the reviewer has read v0 and the first v1 draft only). KCEX execution, spread, slippage, funding, taxes, law and exchange risk are not modelled in the paper record.

## 8. Live use is separate

Policy A does not keep the 0.50 volatility target between signal changes (`SETUP_TREND_v1.md` section 7). The owner must accept that risk in writing before any real-money use of v1 sizing. A paper result here never substitutes for that decision.

## 9. Open items before registration

1. **D_min** (section 3): owner writes one number (proposal 30%).
2. Independent reviewer's approval of this text and of `SETUP_TREND_v1.md` (second draft).
3. **Evaluation script: written, awaiting the reviewer.** `research/trend-setup/evaluate_trend_steps.py` implements sections 2 to 4 exactly (coverage rule, MDD as a positive fraction, the D_min test and ratio, the calendar-indexed circular 30-day block bootstrap with seed 20261201, 10,000 resamples, 5th and 95th percentiles, the verdict order). Its SHA-256 is in section 10. 33 synthetic tests, including a plain-Python transcription of section 4 that the vectorised bootstrap must equal, and 22 seeded bugs, all caught; same author, not independent. D_min is passed with `--d-min` and must equal the number in section 3. `REHEARSAL_E0.txt` (a PAST window from 2023-06-01) is used by the snapshot workflow to check the plumbing on real data; its output carries a banner and is not a result. First rehearsal (snapshot run 46642675458, commit c827f28): the loader, `paper_track` and the evaluator ran end to end on the 26 real coins, 1,095 of 1,095 calendar days counted for Step 3 and 365 of 365 for the 12-month Step 2; 5 coins (BTCUSDT, ETHUSDT, BNBUSDT, LTCUSDT, NEOUSDT) each had one early-closed daily bar dropped. The job log also prints the rehearsal verdicts and the author saw them; they are not recorded here as results, and no code or text was changed because of them.
4. **Daily-bar close time: proposed in v1 third draft, awaiting the reviewer.** The tester found one early-closed BTCUSDT daily bar (2018-02-08, closed about 28 minutes after it opened) in the Trend loader's series (`RESULTS_STRATEGY_v2.md` section 4). v1 now drops such bars and counts them (`SETUP_TREND_v1.md` section 2 item 6). The alternative is to accept the v0 behaviour and document it; the reviewer should confirm one of the two before E0. A bar that closed early must never be used as a day's close in the forward record.
5. The E0 merge also carries the v1 paper-track workflow run (`run-trend-setup-v1.yml` reads `E0.txt`); `E0.txt` is committed right after the merge with the merge time of that very commit, and the reviewer checks it against GitHub.

## 10. Frozen analysis code (hashes)

- `evaluate_trend_steps.py`: `29f7d636fd7631cfff20d0c15db95b04017c04e6405e95b7c65b2bdccde4c06e`
- `trendsetup_v1.py`: `a29bd47a7911c4b4de289ef815f2dd6b89e82ea454cdf190d576d3773668e863` (see `SETUP_TREND_v1.md` section 6)
- `trendsetup.py` (v0 primitives, pinned): `e5e17e3de5d8ed36b33712726cfe81256a0ee7ec8ad66cf87f2885fd3fc2bc6f`
- numpy 2.5.3 (pinned in the workflows). A different numpy version could change the random stream, so a confirmatory run uses this version.
