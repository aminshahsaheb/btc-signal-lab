# Preregistration draft: Trend Setup v1, roadmap Steps 2 and 3 (DRAFT, NOT REGISTERED)

Date: 2026-11-30. Status: **DRAFT.** It becomes a preregistration only when (a) the independent reviewer (GPT) has approved a version, (b) the owner has settled the open items in section 8, and (c) that version is merged to `main` together with `specs/trend-setup/E0.txt`. **E0 = the UTC date of that merge.** Nothing observed before E0 enters any confirmatory comparison. The v0 paper record (T0 = 2026-11-22) stays descriptive. Written after the 2026-11-29 independent review, which asked for exactly this separation.

Rule under test: the frozen v1 code (`trendsetup_v1.py`, hashes in `SETUP_TREND_v1.md` section 6). Nothing in the rule, the universe, the costs or the missing-data policy may change during a window; a change is a new version, a new hypothesis and a new E0.

## 1. Two records, never mixed

- **Paper record:** public Binance daily data, the fixed cost assumption (0.08% per side), policy A. Costs are assumptions, not measurements.
- **Live record:** the owner's real KCEX fills, fees, slippage and withdrawals. Withdrawal cost is recorded separately. Until the owner has capital this record does not exist, and no statement about real execution costs is made.
A three-year paper result is never described as a result "after real execution costs".

## 2. Common definitions (both steps)

Daily UTC returns of `trendsetup_v1.paper_track` from E0; same 26 coins, same initial capital; missing-data policy of v1; coins that delist are treated as stale (flat) from the first missing day and stay out of the denominator; average exposure and cumulative return are reported next to every drawdown. A day with fewer than 3 active coins is not counted; the window needs >= 95% of calendar days counted or the result is INCONCLUSIVE.

## 3. Step 2: risk claim (12 months from E0, one extension to 24 months)

- **Question:** does the rule reduce drawdown relative to owning the same assets?
- **Benchmark (fixed now):** comparator 2, raw equal-weight buy-and-hold (no rebalancing, no scaling, entry cost once).
- **D_min (minimum holding drawdown for the test to mean anything): __OPEN: proposed 30%__, set by the owner before E0 and never after.
- **Result at 12 months:** if the benchmark's maximum drawdown in the window is >= D_min, compute `MDD_rule / MDD_hold` and record the result: **PASS if < 0.6, otherwise NOT PROVEN.** If the benchmark's maximum drawdown is < D_min the result is **INCONCLUSIVE** and the window continues to the single fixed review at 24 months from E0, judged by the same rule. If it is still < D_min at 24 months the result stays INCONCLUSIVE; no further extension is allowed because the market has not produced the wanted condition.
- A pass is labelled **"risk-control result"**, never "successful strategy": a strategy that sits in cash passes a drawdown test.

## 4. Step 3: return claim (at least 3 years from E0)

- **Primary question:** does the rule earn positive net return in excess of its own comparator? `D_t = R_rule,t - R_alwayslong-volscaled,t` (comparator 1, v1 `Rb`).
- **Both conditions are required (no "or"):** (i) the one-sided 95% lower confidence bound of mean(`D_t`) is > 0; (ii) the one-sided 95% lower bound of mean(`R_rule,t`) is > 0.
- **Method (fixed now):** circular block bootstrap, 30-day blocks, 10,000 resamples, seed 20261201, on the daily series over the exact window E0 to E0 + 3 years (the end date is written into `E0.txt` at registration). Also report: number of counted days, number of independent trading episodes, average exposure.
- **Verdict:** PASS only if (i) and (ii) hold. Otherwise NOT PROVEN. If the one-sided 95% upper bound of mean(`D_t`) is < 0, the verdict is FAIL (the filter hurt). **Expect NOT PROVEN or INCONCLUSIVE most of the time:** with a true Sharpe of 0.5 to 1.0 a 3-year window is usually too short to separate it from zero (about 11 to 15 years at Sharpe 0.5, about 3 to 4 years at 1.0).
- Capital is increased only after a PASS here, and only with the owner's money he can lose entirely.

## 5. No optional stopping, no rescue

There is no peeking: the only reviews are the dates above. No change of benchmark, window, D_min, block length, seed or coverage rule after E0. A window that is NOT PROVEN or FAIL is closed; it is not re-run with a different threshold on the same data.

## 6. Hypothesis budget (proposed rule for the whole programme)

At most **2 active hypotheses**. Each needs: a unique ID, a frozen spec and code hash, one primary outcome, one fixed benchmark, an expiry date, written kill criteria, a data policy, and a statement of what counts as failure. A change of universe, signal, cost model, missing-data policy or selection rule counts as a new hypothesis when it creates a new chance of a favourable result. A hypothesis that reaches its kill condition is marked CLOSED and its data is not reopened with a slightly different threshold. Current status: Zero-Pip v2 is CLOSED (NO_CANDIDATE); D-LIQ is set aside; this Trend hypothesis (id TREND-V1) is active.

## 7. What this preregistration does not claim

It claims nothing about future returns. The code and tests are by one author and are not independently reviewed (the reviewer has so far read v0 only). KCEX execution, spread, slippage, funding, taxes, law and exchange risk are not modelled in the paper record.

## 8. Open items before registration

1. **D_min** (section 3): owner to choose; proposal 30%.
2. Independent reviewer's approval of this text and of `SETUP_TREND_v1.md`.
3. Whether the E0 merge also carries the v1 paper-track workflow run (yes: `run-trend-setup-v1.yml` reads `specs/trend-setup/E0.txt`).
