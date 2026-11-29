# Trend Setup v1 (DRAFT, UNPROVEN): v0 with an explicit execution policy and missing-data policy

Date: 2026-11-30. Status: DRAFT until the independent reviewer (GPT) has read it; nothing here is validated. v0 (`SETUP_TREND_v0.md`, `trendsetup.py`, its hashes, T0 = 2026-11-22 and its paper record) is **not edited and not replaced**: it stays as the descriptive record it always was.

## 0. Summary in Persian (for the owner)

**خلاصه:** بازبینی مستقل GPT (۲۹ نوامبر) دو جای واقعی پیدا کرد که ترک کاغذی v0 با قاعده یا روال دستی نمی‌خواند، و من هر دو را روی کد بازتولید کردم. v1 فقط همین دو را رسمی می‌کند: (۱) وزن هر کوین فقط وقتی سیگنالش عوض می‌شود تنظیم می‌شود و تا تغییر بعدی ثابت می‌ماند، دقیقاً مثل کاری که دستی می‌کنی؛ (۲) کوینِ بدون قیمت در یک روز، آن روز بازده صفر دارد ولی از مخرج حذف نمی‌شود. بقیهٔ قاعده (Donchian، نوسان، سقف ۰٫۵، گرم‌شدن ۲۶۰ روز، ۲۶ کوین، هزینهٔ ۰٫۰۸٪ هر سمت) از کد v0 بدون تغییر می‌آید و هشِ آن قفل است. رکورد v1 از E0 شروع می‌شود، یعنی روز انتشار پیش‌ثبت، نه از ۲۲ نوامبر. هنوز هیچ‌چیز اثبات نشده.

## 1. Why v1 exists

The independent review of 2026-11-29 (static review, nothing was run by the reviewer) raised five P1 findings. I reproduced each one on the code. Two concern the frozen v0 paper track:

- **P1-01, execution mismatch (reproduced).** v0 sets the weight to `signal x min(1, 0.50 / vol30)` every day, so the target changes with volatility although the signal is unchanged; the manual routine (v0 section 5) says "trade only coins whose signal changed", and the table's CHANGED flag compares signals only. A trader following the routine does not hold the portfolio the paper track holds. The size of the effect on real data is not measured.
- **P1-02, missing-day denominator (reproduced).** v0's spec says a missing day is treated as flat, but the code drops a coin from the denominator when its next open is missing, so a future price decides who is in the average. On a synthetic +1% day with 26 coins and one coin missing, the difference is +0.038 percentage points for that day; every one of the 26 coins has 0 missing days in the real history, so no reported v0 number changes.

The other three P1 findings concern the Strategy Tester (hourly resolver, trend episodes) and the Zero-Pip workflow. They are not about this rule and are handled outside v1.

## 2. What v1 changes (and only this)

1. **Execution policy A.** For each coin, the target weight in its own slice is set to `signal x scale` on the first ready bar and on every bar where the signal differs from the previous bar's signal. On all other bars the previous target is kept. Not ready: 0. If `scale` is 0 at a change (vol30 missing or zero), the target is 0 until the next change.
2. **Missing-data policy.** The active set of day j is fixed at the decision time: coins whose previous bar (j-1) exists and is past warm-up. A coin in that set with no open price for the return interval earns 0 for the interval and stays in the denominator. A coin with no bar at j-1 is stale: flat and not in the denominator, exactly as the daily table already treats it. A day with fewer than 3 active coins is not counted.
3. **Exact comparator names, and a second comparator.** (a) *Always-long, volatility-scaled*: weight = `scale` every day, same coins and costs (v0's `Rb`). (b) *Raw equal-weight buy-and-hold*: the coins active at the first counted decision, bought equally once, never rebalanced, no scaling, entry cost once. Comparator (a) must not be called buy-and-hold.

## 3. What stays exactly as v0

The Donchian states N = 10, 20, 30, 55, 100 with strict comparisons (entry: close > max of the previous N highs; exit: close < min of the previous N//2 lows), signal = mean of the five states, vol30 = population standard deviation of the last 30 simple returns x sqrt(365), cap 0.50, 260-bar warm-up (0-based index >= 260), the 26-coin universe, daily UTC bars, decision at the close and fill at the next open, cost 0.08% per side charged on each coin's own-slice weight change divided by the number of active coins. v1 imports these from `trendsetup.py` and refuses to run unless that file's SHA-256 is the pinned one below.

## 4. Dates

- **T0 (v0) = 2026-11-22 00:00 UTC.** The v0 paper record continues unchanged and is *descriptive only*.
- **E0 (v1) = the UTC date on which the preregistration of Steps 2 and 3 is published.** It is an input (`--e0`), stored in `specs/trend-setup/E0.txt` when published, and is not part of the code hash. Nothing observed before E0 enters any confirmatory comparison; a preregistration written after T0 was never "registered before T0".

## 5. Revised daily routine for the manual trader

1. At or after 03:30 Tehran, read the v1 table for the last closed bar.
2. **TRADE** rows: the signal changed; set the position to the "target weight in own slice" (slice = journal capital / M). **HOLD** rows: keep what you set at the last change; do not resize for today's volatility. If a change is below the exchange minimum, skip it and log that.
3. Record per fill: reference price (open of the new bar), actual fill, fee. Deviations are logged with a reason and are excluded from any later claim about the rule.

## 6. Hashes (frozen for v1 before E0)

- `trendsetup.py` (v0 primitives, pinned): `e5e17e3de5d8ed36b33712726cfe81256a0ee7ec8ad66cf87f2885fd3fc2bc6f`
- `trendsetup_v1.py`: `01f7020a42c36825dae476215c4d014b8b27ae4cf8a94eb2b1403e63642ac0d8`

## 7. Known limitations (stated before E0)

- Same author for code and tests; the 12 synthetic tests were mutation-checked by me (7 seeded bugs, all caught), which is not an independent review. No independent review of v1 exists yet.
- Policy A holds a stale weight between signal changes: if volatility rises after a change, the real risk is above the 0.50 target until the next change. v1 adds no extra rebalancing rule because that would be a new parameter; the drawdown overlay (v0 section 6: review at 35%, stop at 40%) is the only guard.
- The paper track uses fixed cost assumptions and contains no measured KCEX fills, spread, slippage or withdrawal cost. It must never be described as a result after real execution costs.
- When a coin goes stale, its exit/re-entry cost is not charged and the denominator shrinks that day (as in the table); all 26 coins have 0 missing days in the history used so far.
- Every limitation in v0 section 8 still applies (survivorship, strong 2023-26 rally, Binance spot as a proxy, no taxes or exchange risk).

## 8. Change log

- 2026-11-30: first draft of v1 after the 2026-11-29 review. v0 untouched. Items from that review addressed here: P1-01, P1-02, P2-01 (exact-equality boundary tests added in `test_trendsetup_v1.py`), P2-02 (comparator names). Not addressed here: P1-03, P1-04 (Strategy Tester), P1-05 (Zero-Pip workflow), P2-03, P2-04.
