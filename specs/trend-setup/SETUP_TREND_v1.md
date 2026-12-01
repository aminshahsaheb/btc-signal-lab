# Trend Setup v1 (DRAFT, UNPROVEN): v0 with an explicit execution policy, missing-data policy and exact E0

Date: 2026-12-01 (third draft; the second draft of 2026-11-30 followed the second independent review). The third draft adds one rule (exchange close time, section 2 item 6) and two report outputs; nothing else in the rule changed. Status: DRAFT until the independent reviewer (GPT) has read it; nothing here is validated. v0 (`SETUP_TREND_v0.md`, `trendsetup.py`, its hashes, T0 = 2026-11-22 and its paper record) is **not edited and not replaced**: it stays as the descriptive record it always was.

## 0. Summary in Persian (for the owner)

**خلاصه:** بازبینی مستقل GPT (۲۹ نوامبر) دو جای واقعی پیدا کرد که ترک کاغذی v0 با قاعده یا روال دستی نمی‌خواند، و بازبینی دوم (۳۰ نوامبر) دو ایراد دیگر در خود v1 پیدا کرد. هر چهار مورد روی کد بازتولید و اصلاح شد.

1. وزن هر کوین فقط وقتی سیگنالش عوض می‌شود تنظیم می‌شود و تا تغییر بعدی ثابت می‌ماند، دقیقاً مثل کاری که دستی می‌کنی.
2. کوین بدون قیمت در یک روز، آن روز بازده صفر دارد. کوینی که روز تصمیم بار ندارد «بی‌داده» است: نقد می‌شود و سهم آن در مخرج می‌ماند، یعنی سهم بقیهٔ کوین‌ها خودبه‌خود بزرگ نمی‌شود.
3. **(جدید)** روز گمشده یک تغییر وضعیت رسمی است: کوین که برمی‌گردد از صفر شروع می‌کند و وزن تازه می‌گیرد (در جدول TRADE است). هزینهٔ خروج در اولین روز بی‌داده و هزینهٔ ورود در بازگشت حساب می‌شود.
4. **(جدید)** E0 لحظهٔ دقیق ادغام پیش‌ثبت (UTC، تا ثانیه) است نه فقط تاریخ. فقط روزی شمرده می‌شود که تصمیم آن (بسته‌شدن کندل قبلی) **بعد از** E0 باشد، و حساب کاغذی از صفر شروع می‌کند و وزن هر کوین در اولین تصمیم بعد از E0 تازه تعیین می‌شود.

5. **(جدید، ۱ دسامبر)** کندل روزانه‌ای که صرافی آن را زودتر بسته (زمان بسته‌شدن ≠ زمان باز شدن + یک روز − یک میلی‌ثانیه، مثلاً تعمیر) دیگر به‌عنوان «قیمت بسته‌شدن آن روز» استفاده نمی‌شود: حذف و شمرده می‌شود و آن روز طبق بند ۳ روز گمشده است. کندل روزانهٔ BTC در ۸ فوریهٔ ۲۰۱۸ چنین کندلی بود (حدود ۲۸ دقیقه پس از باز شدن بسته شد) و در دادهٔ v0 ماند. مقدار اثر آن روی عددهای تاریخی اندازه‌گیری نشده. خروجی کاغذی حالا میزان سرمایه‌گذاری روزانه و تعداد ورودها را هم می‌دهد (برای گزارش پیش‌ثبت).

بقیهٔ قاعده (Donchian، نوسان، سقف ۰٫۵، گرم‌شدن ۲۶۰ روز، ۲۶ کوین، هزینهٔ ۰٫۰۸٪ هر سمت) از کد v0 بدون تغییر می‌آید و هشِ آن قفل است. هنوز هیچ‌چیز اثبات نشده.

## 1. Why v1 exists

The independent review of 2026-11-29 (static review, nothing was run by the reviewer) raised five P1 findings. I reproduced each one on the code. Two concern the frozen v0 paper track:

- **P1-01, execution mismatch (reproduced).** v0 sets the weight to `signal x min(1, 0.50 / vol30)` every day, so the target changes with volatility although the signal is unchanged; the manual routine (v0 section 5) says "trade only coins whose signal changed", and the table's CHANGED flag compares signals only. A trader following the routine does not hold the portfolio the paper track holds. The size of the effect on real data is not measured.
- **P1-02, missing-day denominator (reproduced).** v0's spec says a missing day is treated as flat, but the code drops a coin from the denominator when its next open is missing, so a future price decides who is in the average. On a synthetic +1% day with 26 coins and one coin missing, the difference is +0.038 percentage points for that day; every one of the 26 coins has 0 missing days in the real history, so no reported v0 number changes.

The other three P1 findings concern the Strategy Tester (hourly resolver, trend episodes) and the Zero-Pip workflow. They are not about this rule and are handled outside v1.

The second review (2026-11-30) found two defects in the first v1 draft; both were reproduced on commit `9e3c22f` before any change:

- **Gap state (reproduced).** After a missing calendar day the two neighbouring observed bars are adjacent in the indicator arrays, so a returning coin with an unchanged signal showed HOLD and kept the weight set before the gap (table action HOLD, weight 0.6 in the reproduction) although the stale-coin policy says it was flat.
- **E0 timing (reproduced).** The filter looked at the open time of the return interval, but the weight of that interval is decided at the close of the previous bar. With E0 at 00:00 UTC of the merge day the first counted return used a decision taken before the merge, and, under policy A, possibly a weight set by a signal change long before E0.

## 2. What v1 changes (and only this)

1. **Execution policy A.** For each coin, the target weight in its own slice is set to `signal x scale` on the first ready bar, on every bar where the signal differs from the previous bar's signal, on the first bar after a calendar gap and on the first decision after E0. On all other bars the previous target is kept. Not ready: 0. If `scale` is 0 at a change (vol30 missing or zero), the target is 0 until the next change.
2. **Missing-data policy (fixed denominator).** A coin is *active* on day j if its previous bar (j-1) exists and is past warm-up; this is known at the decision time. A *member* is a coin that has been ready at least once up to bar j-1. The portfolio return of day j is the sum over coins of `weight x return - 0.08% x |change of weight|`, divided by the number of members. An active coin with no open price for the interval earns 0. A member that is not active (stale, or delisted) is cash: it earns 0, it is not replaced and its slice is **not** redistributed to the other coins, so no other position is up-sized. A day with fewer than 3 active coins is not counted.
3. **Gap state.** A coin that was active on day j-1 and is stale on day j pays the exit cost on day j (weight to 0). When it is active again its weight is reset to `signal x scale` (a TRADE row) and the entry cost is paid. The indicators (v0 primitives) keep running on the observed bars as in v0; v1 does not repair or interpolate missing bars.
4. **Exact E0.** E0 is an exact UTC instant (`YYYY-MM-DDTHH:MM:SSZ`; a date without a time is refused). A day j counts only if its decision time `t[j]` (the close of bar j-1, equal to the open of day j) is strictly after E0, and, if an end is given, `t[j]` is strictly before it (the end is exclusive). The paper account starts flat; every coin's target is set afresh at the first eligible decision, so no weight from an earlier decision is carried in and the entry cost is paid once on the whole book.
5. **Exact comparator names, and a second comparator.** (a) *Always-long, volatility-scaled*: weight = `scale` every day, same coins, same denominator and costs (v0's `Rb`). (b) *Raw equal-weight buy-and-hold*: the coins active at the first counted decision, bought equally once, never rebalanced, no scaling, entry cost once. A coin whose open is missing is marked at its last observed open (forward fill) and stays at that value with no further return and no exit cost; a delisting to a price near zero is **not** modelled. This favours the benchmark: it can only make a drawdown comparison in Step 2 harder for the rule. Comparator (a) must not be called buy-and-hold.

6. **Exchange close time (third draft).** A daily bar is used only if its exchange close time (kline field 6) equals its open time + one day - 1 ms. Any other close time means the bar was cut short (or is malformed in time), so its high, low and close do not cover the day: the bar is dropped, counted per coin (`early_close_dropped` in the data table) and the day is a missing day under item 3 (the coin is cash that day, exit cost on that day, entry cost on return). v0's loader never looked at this field; v1 does it in its own loader (`fetch_klines_v1`, `load_universe_v1`) and does not change v0. The paper track also returns, per counted day, the invested fraction of equity (sum of held slice weights divided by the number of members) and, for the rule, the number of entries (a coin going from flat to a positive weight; the first counted day starts flat, so the initial positions count). Both are report items of the preregistration and change no return.

## 3. What stays exactly as v0

The Donchian states N = 10, 20, 30, 55, 100 with strict comparisons (entry: close > max of the previous N highs; exit: close < min of the previous N//2 lows), signal = mean of the five states, vol30 = population standard deviation of the last 30 simple returns x sqrt(365), cap 0.50, 260-bar warm-up (0-based index >= 260), the 26-coin universe, daily UTC bars, decision at the close and fill at the next open, cost 0.08% per side charged on each coin's own-slice weight change divided by the number of members. v1 imports these from `trendsetup.py` (the loader excepted, item 6) and refuses to run unless that file's SHA-256 is the pinned one below.

## 4. Dates

- **T0 (v0) = 2026-11-22 00:00 UTC.** The v0 paper record continues unchanged and is *descriptive only*.
- **E0 (v1) = the exact UTC instant at which the preregistration of Steps 2 and 3 is merged to `main`** (the merge time shown by GitHub, to the second). It is an input (`--e0`), stored in `specs/trend-setup/E0.txt` when published, and is not part of the code hash. The end dates are fixed in the same file (format and rule in `PREREG_TREND_STEPS_v1.md` section 2). Nothing decided before E0 enters any confirmatory comparison; a preregistration written after T0 was never "registered before T0".

## 5. Revised daily routine for the manual trader

1. At or after 03:30 Tehran, read the v1 table for the last closed bar.
2. **TRADE** rows: the signal changed, the coin just became ready, or the coin came back after a missing day (it starts flat). Set the position to the "target weight in own slice" (slice = journal capital / M, where M is the table's slice denominator). **HOLD** rows: keep what you set at the last change; do not resize for today's volatility. **FLAT** rows (stale coin): the slice stays in cash; do not give it to other coins. If a change is below the exchange minimum, skip it and log that.
3. Record per fill: reference price (open of the new bar), actual fill, fee. Deviations are logged with a reason and are excluded from any later claim about the rule.

## 6. Hashes (frozen for v1 before E0)

- `trendsetup.py` (v0 primitives, pinned): `e5e17e3de5d8ed36b33712726cfe81256a0ee7ec8ad66cf87f2885fd3fc2bc6f`
- `trendsetup_v1.py`: `a29bd47a7911c4b4de289ef815f2dd6b89e82ea454cdf190d576d3773668e863`

## 7. Known limitations (stated before E0)

- Same author for code and tests; the 37 synthetic tests were mutation-checked by me (12 seeded bugs in the second draft and 10 more for the third-draft code, all caught), which is not an independent review. No independent review of v1 exists yet. All tests are synthetic; none compares v1 with a second implementation or with real exchange data.
- **Policy A does not keep the 0.50 volatility target between changes.** If volatility rises after a change, the real risk of that position is above the 0.50 target until the next change. The 35% review and the 40% stop are portfolio drawdown controls; they do not hold each position under 0.50. v1 adds no extra rule because that would be a new parameter. **v1 must not be used as live position sizing until the owner has explicitly accepted this risk or a later version resolves it** (a possible later version: reduce a weight when volatility pushes it above the cap, never increase it before the next signal change; it needs its own version, tests and E0).
- The paper track uses fixed cost assumptions and contains no measured KCEX fills, spread, slippage or withdrawal cost. It must never be described as a result after real execution costs.
- A delisted or stale coin is cash from its first stale day, with the exit cost paid once; a delisting loss before that day is not modelled. All 26 coins had 0 missing days in the history used under v0, so the missing-data rules have not been exercised on real data; the close-time check can create missing days (at least BTCUSDT 2018-02-08), and its effect on any historical v1 number is not measured. On real data (snapshot run 46642675458) five coins (BTCUSDT, ETHUSDT, BNBUSDT, LTCUSDT, NEOUSDT) each lost one bar to the check; the table does not print the date (the tester found 2018-02-08 for BTCUSDT), so they are probably the same exchange event, which is not verified.
- The buy-and-hold benchmark keeps a coin whose data ended at its last observed open (section 2, item 5).
- Indicators run on the observed bars across a gap, as in v0.
- Every limitation in v0 section 8 still applies (survivorship, strong 2023-26 rally, Binance spot as a proxy, no taxes or exchange risk).

## 8. Change log

- 2026-12-01 (third draft): open item 4 of the preregistration. Exchange close-time check in a v1 loader (section 2 item 6), exposure and entries as report outputs of `paper_track`. 37 tests, 10 further seeded bugs caught. v1 hash changed (see section 6); v0 hash unchanged. The independent reviewer has read the first and the second draft only; this third draft is a proposal for the reviewer to confirm or reject, not a decision.
- 2026-11-30 (first draft): v1 after the 2026-11-29 review. v0 untouched. Items addressed: P1-01, P1-02, P2-01 (exact-equality boundary tests), P2-02 (comparator names). Not addressed here: P1-03, P1-04 (Strategy Tester), P1-05 (Zero-Pip workflow), P2-03, P2-04.
- 2026-11-30 (second draft): after the second review. P1-01 (gap state: reset, exit and entry cost, TRADE row), P1-02 (E0 as an exact instant, decision strictly after E0, account starts flat with fresh targets), P2-02 (fixed member denominator; stale coin is cash), P2-03 (buy-and-hold marking of a coin whose data ends). P2-01 (policy A and the 0.50 target) is kept as a documented limitation with the live-use condition above. 26 tests, 12 seeded bugs caught. v1 hash changed; v0 hash unchanged.
