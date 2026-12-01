# Results: strategy tester v2 (gap-aware rerun), GitHub Actions run 46498315493

Description of the past on public Binance spot data. **Not evidence of any future return.** Same author for code and tests; no independent review of v2 yet. The Alert B and trend rules were both seen on (parts of) this history.

Run on commit `20cf3c9` (request `STRATEGY_REQUEST_V2.txt`, rerun note 1), tool sha256 `ca07edcb23b2e846c6aa81078e40396d0a7e4cfc5e3eb1769de5b356963aca99` (`CODE_SHA256_STRATEGY_V2.txt`), fixed data end `--now-ms 1795395600000 --asof-ms 1795392000000`, 41 synthetic v2 tests passed first. The full JSON is `research/trend-setup/STRATEGY_RESULT_v2_run.json.gz` (gzip of the tool's JSON). A first run (Actions run 46497867410, commit `064bd94`) stopped on a bar with a non-standard close time and produced no statistic. The workflow re-ran by itself when the commit that recorded these results touched the request file (Actions run 46547505198, commit `29fc7a9`, same tool, same fixed data end): its decoded JSON is identical to the stored file, so the result reproduces from public Binance data a day later.

## 1. Data (what the new close-time check found)

| series | v1 run 3 | v2 run | note |
|---|---|---|---|
| BTCUSDT 1h bars | 81,109, 128 missing, sha `633a20b4efe40168` | 81,095, 142 missing, sha `1b6aeacdd22cc2b1` | 14 bars dropped for a close time that is not open + 1 h - 1 ms |
| BTCUSDT 1d bars (tester, Alert B) | 3,385, 0 missing, sha `ceaffead16b48874` | 3,384, 1 missing, sha `a4dd9862d73bb4ba` | 1 bar dropped: the 2018-02-08 daily bar closed about 28 minutes after it opened (close time 1518049694788, expected 1518134399999) |

The 14 hourly bars (2017-09-06, 2017-12-18, 2018-01-04, 2018-02-08, 2018-07-04, 2019-06-07, 2020-02-19, 2020-03-04, 2020-12-21, 2021-02-11, 2021-04-25, 2021-08-13, 2021-12-24, 2023-03-24) are listed in the JSON with their close times; each closed before its nominal end (by 1 second up to a full hour; the 2017-09-06 bar has close time equal to its open time), so its high and low may not cover the whole hour. **Deviation from the pre-stated rule:** the request said the v1 comparison would not be made if the data hashes differ. They differ, but exactly and only by the dropped bars (81,109 - 14 = 81,095 hourly; 3,385 - 1 = 3,384 daily), so the comparison below is made and flagged here.

## 2. Alert B (BTCUSDT, 455 alerts, rules ALERT_RULES_v1)

- **17 of 455 alerts (3.7%) are UNKNOWN_GAP**: a missing hour sits before the first observed touch, so whether the stop or the target came first cannot be known. They are excluded from every statistic and counted. By year: 2017 2, 2018 3, 2019 2, 2020 4, 2021 6. None after 2021, so none in the 2023-onwards period.
- Of the 17, the v1 tester had called 5 a STOP, 4 a TARGET and 8 an EXPIRED, so v1 had been counting guesses among its resolved alerts.
- 438 alerts resolved. All periods, both sides: **mean +0.124 R (v1 printed +0.134), sum +54.1 R, 42% profitable, profit factor 1.21**. If the 17 unknown alerts were all stops the mean over 455 would be +0.081 R, if all targets +0.193 R, so the sign does not depend on them.
- **From 2023 (195 alerts, 0 unknown): mean +0.024 R, unchanged**; LONG -0.005 R (125), SHORT +0.075 R (70).
- 52 further resolved alerts have a different number from v1 (ATR for 50 of them, net R for 39, at most 0.015 R) but the same outcome class and exit time, all between 2018-02-20 and 2019-05-27. Cause: the dropped 2018-02-08 daily bar was in the ATR14 chain that sets the stop and target distance; the effect fades by itself. In total 69 of 455 alerts differ from v1 (17 + 52).
- Baseline (entries unrelated to any signal, same exits): v1 mean -0.011 R over 3,357 trades; v2 mean -0.022 R over 3,258 resolved (98 unknown).
- Reproduction of the live alerts is unchanged from v1: the Telegram-screenshot alert is reproduced (TARGET in the replay); the alert-log row of 2026-11-20 is not reproduced with the 24 h cooldown (an alert at 2026-11-19 21:00 UTC blocks it) but its break is found without the cooldown, and its replay outcome is PENDING because the 168 h window was not complete at the data end.

**Reading.** The qualitative picture does not change: over the whole history a small positive mean R, and about zero from 2023. A naive 95% interval (mean +/- 1.96 standard errors, treating alerts as independent) is -0.005 to +0.252 R for all 438 resolved alerts and -0.164 to +0.212 R for the 195 alerts from 2023. It is naive: alerts overlap in time (a 168 h window can hold several), and the Alert B rule was seen on this very history, so a fair interval is wider. It is shown only so the scale of the noise is visible. The v1 numbers are replaced for reading by the v2 numbers with their unknown count. Neither is a test of anything.

## 3. Trend episodes and portfolio equity (Part B)

No episode touched a missing day: `invalid_gap` is 0 for BTC, the 7 coins and the 26 coins, and every episode list and equity number is identical to v1 and the episode statistics differ only by the new `invalid_gap` field (BTC CAGR 25.5% with max drawdown 43.6%; 7 coins 24.0% / 35.3%; 26 coins 20.5% / 29.0%; 940 closed episodes over 26 coins, mean +5.2%). This is expected: all 26 coins have 0 missing days.

## 4. Remaining limitations and one new finding

- **Alert detection still reads array rows.** `replay_alert_b` takes the previous 1h row as "previous close" and the last 20 daily rows as the 20-day range even across a gap. Only outcomes (P1-03) and episodes (P1-04) were made calendar-aware. A missing hour right before a break can create or hide an alert; not measured.
- **The Trend loader does not check the exchange close time.** The v0 loader (`trendsetup.validate_rows`, imported unchanged by v1) accepts daily bars without looking at the close-time field. The tester's own fetch dropped the shortened 2018-02-08 BTCUSDT daily bar, while the Trend loader's BTCUSDT series in the same run (`data_notes`) still has 3,385 bars with sha `ceaffead16b48874`, identical to the v1 tester's data, so that bar is in the Trend data. The Part B numbers did not change, but that is because Part B uses the Trend series. Effect of the bar on any reported Trend number: not measured. For the forward record a daily bar that closed early (exchange maintenance) would feed a partial close into the signal. This needs a decision before E0 (see the open items in `PREREG_TREND_STEPS_v1.md`).
- Everything in the v1 results file about the Alert B statistics stays flagged; this file replaces it for reading.
