"""Synthetic tests for trendsetup_v1.py (no network). Same author as the code: NOT independent evidence. Run: python -I -B research/trend-setup/test_trendsetup_v1.py"""
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trendsetup as T  # noqa: E402
import trendsetup_v1 as V  # noqa: E402

DAY = T.DAY_MS
BASE = 1_700_000_000_000 // DAY * DAY
C = T.C_SIDE


def series(n, ret, skip=None, symbol="X"):
    """Daily bars from a return vector (open = previous close). skip = list of bar indices removed (missing days)."""
    c = 100.0 * np.cumprod(1.0 + ret[:n])
    o = np.r_[c[0], c[:-1]]
    h = np.maximum(o, c) * 1.001
    l = np.minimum(o, c) * 0.999
    t = BASE + DAY * np.arange(n, dtype=np.int64)
    if skip:
        k = np.ones(n, bool)
        k[list(skip)] = False
        t, o, h, l, c = t[k], o[k], h[k], l[k], c[k]
    return dict(symbol=symbol, t=t, o=o, h=h, l=l, c=c, missing_days=len(skip or []))


def calm_uptrend(n, seed):
    rng = np.random.default_rng(seed)
    return 0.01 + 0.001 * rng.standard_normal(n)


def volshift(n, seed=1):
    rng = np.random.default_rng(seed)
    return 0.004 + np.where(np.arange(n) < 300, 0.01, 0.03) * rng.standard_normal(n)


def cut(d, last_index):
    return {k: (v[: last_index + 1] if isinstance(v, np.ndarray) else v) for k, v in d.items()}


class Pin(unittest.TestCase):
    def test_v0_pin_matches_the_repository_file(self):
        self.assertEqual(V.check_v0_pin(), V.V0_SHA256)

    def test_modified_v0_is_refused(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "trendsetup.py"
            p.write_bytes(Path(T.__file__).read_bytes() + b"\n# changed\n")
            with self.assertRaises(V.PinError):
                V.check_v0_pin(p)


class PolicyA(unittest.TestCase):
    def test_weight_is_held_between_signal_changes(self):
        sig = np.array([0, 0, 0.2, 0.2, 0.2, 0.4, 0.4, 0.0, 0.0, 0.2])
        scale = np.array([1.0, 1.0, 0.8, 0.7, 0.9, 0.6, 0.5, 0.9, 0.9, 0.5])
        ready = np.ones(10, bool)
        w = V.held_weight(sig, scale, ready)
        np.testing.assert_allclose(w, [0, 0, 0.16, 0.16, 0.16, 0.24, 0.24, 0.0, 0.0, 0.10])

    def test_not_ready_is_zero_and_first_ready_bar_sets_the_weight(self):
        sig = np.full(6, 0.6)
        scale = np.array([1.0, 1.0, 0.5, 0.4, 0.9, 0.3])
        ready = np.array([False, False, True, True, True, True])
        np.testing.assert_allclose(V.held_weight(sig, scale, ready), [0, 0, 0.3, 0.3, 0.3, 0.3])

    def test_reset_flag_sets_a_fresh_target_even_when_the_signal_is_unchanged(self):
        sig = np.full(6, 0.6)
        scale = np.array([0.5, 0.4, 0.9, 0.3, 0.8, 0.7])
        ready = np.ones(6, bool)
        reset = np.array([False, False, False, True, False, False])
        np.testing.assert_allclose(V.held_weight(sig, scale, ready, reset), [0.3, 0.3, 0.3, 0.18, 0.18, 0.18])

    def test_v0_rescales_daily_but_v1_does_not(self):
        n = 400
        d = series(n, volshift(n))
        cc = V.coin_calc_v1(d)
        idx = np.arange(280, 399)
        sig_same = np.abs(np.diff(cc["sig"][idx])) <= 1e-9
        v0_move = np.abs(np.diff(cc["w"][idx])) > 1e-9
        v1_move = np.abs(np.diff(cc["wh"][idx])) > 1e-9
        self.assertGreaterEqual(int((v0_move & sig_same).sum()), 1, "fixture must show v0 re-scaling without a signal change")
        self.assertEqual(int((v1_move & sig_same).sum()), 0, "v1 must not move the weight when the signal is unchanged")


class BoundaryEquality(unittest.TestCase):
    """The rule is strict: entry needs close > max(previous N highs), exit needs close < min(previous N//2 lows). Equality changes nothing."""

    def test_entry_at_equality_stays_flat_and_above_enters(self):
        c = np.array([5, 5, 5, 5, 5, 6, 6, 6, 6, 6], float)
        st = T.donchian_state(c, c, c, 4)
        self.assertEqual(st[4], 0.0)  # 5 == max(previous 4 highs) = 5: no entry
        self.assertEqual(st[5], 1.0)  # 6 > 5

    def test_exit_at_equality_stays_long_and_below_exits(self):
        c = np.array([5, 5, 5, 5, 5, 6, 7, 6, 5.9, 5.9], float)
        st = T.donchian_state(c, c, c, 4)
        self.assertEqual(st[6], 1.0)
        self.assertEqual(st[7], 1.0)  # 6 == min(l[5:7]) = 6: no exit
        self.assertEqual(st[8], 0.0)  # 5.9 < min(l[6:8]) = 6: exit


class GapState(unittest.TestCase):
    """Second review P1-01: a calendar gap is a state transition. A coin that returns starts flat and gets a fresh target (TRADE), even if its signal is unchanged."""

    n = 400

    def setUp(self):
        self.ret = volshift(self.n)
        self.full = series(self.n, self.ret)
        self.cc = V.coin_calc_v1(self.full)

    def pick(self, same_signal, length):
        """A gap start g such that, with bars g..g+length-1 removed (indicators are recomputed on the observed bars, as in v0), the first bar after the gap has the same (or a different)
        signal as the last bar before it AND a fresh target that differs from the weight held before the gap."""
        for g in range(T.WARMUP_BARS + 5, self.n - 12):
            d = series(self.n, self.ret, skip=list(range(g, g + length)))
            cg = V.coin_calc_v1(d)
            k = int(np.where(d["t"] == BASE + (g + length) * DAY)[0][0])
            same = abs(cg["sig"][k] - cg["sig"][k - 1]) <= 1e-9
            fresh = cg["sig"][k] * cg["scale"][k]
            if cg["wh"][k - 1] > 0 and cg["sig"][k] > 0 and same == same_signal and abs(fresh - cg["wh"][k - 1]) > 1e-4:
                return g
        self.fail("fixture has no suitable gap position")

    def check_table(self, g, length):
        d = series(self.n, self.ret, skip=list(range(g, g + length)))
        cg = V.coin_calc_v1(d)
        k = int(np.where(d["t"] == BASE + (g + length) * DAY)[0][0])  # first observed bar after the gap
        self.assertTrue(cg["reset"][k])
        self.assertTrue(cg["changed"][k], "the first bar after a gap is a TRADE bar")
        fresh = cg["sig"][k] * cg["scale"][k]
        self.assertAlmostEqual(cg["wh"][k], fresh, places=12, msg="the returning coin gets a fresh target, not the weight held before the gap")
        self.assertGreater(abs(fresh - cg["wh"][k - 1]), 1e-4, "fixture must separate the fresh target from the old held weight")
        row = lambda last, asof_bar: V.table_rows({"X": cut(d, last)}, BASE + (asof_bar + 1) * DAY)[0][0]
        r_back = row(k, g + length)
        self.assertEqual(r_back["action"], "TRADE")
        self.assertAlmostEqual(r_back["w_coin"], fresh, places=12)
        r_next = row(k + 1, g + length + 1)
        self.assertEqual(r_next["action"], "HOLD")
        self.assertAlmostEqual(r_next["w_coin"], fresh, places=12)
        r_stale = row(k - 1, g)  # the data ends at the last bar before the gap; the last closed day has no bar
        self.assertEqual(r_stale["action"], "FLAT")
        self.assertEqual(r_stale["w_coin"], 0.0)

    def test_one_day_gap_same_signal(self):
        self.check_table(self.pick(True, 1), 1)

    def test_one_day_gap_changed_signal(self):
        self.check_table(self.pick(False, 1), 1)

    def test_multi_day_gap_same_signal(self):
        self.check_table(self.pick(True, 4), 4)

    def test_multi_day_gap_changed_signal(self):
        self.check_table(self.pick(False, 4), 4)

    def test_paper_track_charges_exit_on_first_stale_day_and_entry_on_return(self):
        # five calm uptrend coins: every weight is 1.0 and constant, so the cost difference isolates the coin with the gap
        N, g, length = 340, 310, 3  # coin 0 has no bars 310, 311, 312
        datas = {f"C{i}": series(N, calm_uptrend(N, 10 + i), skip=list(range(g, g + length)) if i == 0 else None, symbol=f"C{i}") for i in range(5)}
        e0 = BASE + 300 * DAY
        r_cost = V.paper_track(datas, e0_ms=e0, start_flat=False)
        r_free = V.paper_track(datas, e0_ms=e0, c_side=0.0, start_flat=False)
        diff = r_free["R"] - r_cost["R"]
        for j in range(301, 330):
            if j in (g - 1, g):  # the coin is held but its open of bar g (and g+1) is missing: UNPRICED, not zero (fourth draft), so neither series counts the day
                self.assertTrue(np.isnan(r_cost["R"][j]) and np.isnan(r_free["R"][j]), f"day {j}")
                continue
            expect = 0.0
            if j == g + 1:
                expect = C * 1.0 / 5  # first day without a decision bar (bar g missing at decision time): exit, weight 1.0 -> 0 on coin 0
            if j == g + length + 1:
                expect = C * 1.0 / 5  # first day after the return bar (bar g+length) is the decision bar: entry from flat to the fresh target 1.0
            self.assertAlmostEqual(diff[j], expect, places=12, msg=f"cost difference on day {j}")
        # no exit and no entry cost is charged on any other day: the sum of all cost differences is exactly one round trip on one slice
        self.assertAlmostEqual(float(np.nansum(diff[301:330])), 2 * C / 5, places=12)


class FixedDenominator(unittest.TestCase):
    """Second review P2-02: a stale coin is cash and stays in the denominator; the other coins are not up-sized."""

    N = 340

    def datas(self, skip, stale_coins=(0,)):
        return {f"C{i}": series(self.N, calm_uptrend(self.N, 10 + i), skip=skip if i in stale_coins else None, symbol=f"C{i}") for i in range(5)}

    def test_missing_open_of_a_held_coin_is_unpriced_never_zero_and_a_stale_coin_is_cash_with_the_denominator_unchanged(self):
        datas = self.datas([310, 311])  # coin 0 has no bars 310 and 311
        G = V.grid(datas)
        res = V.paper_track(datas, e0_ms=BASE + 300 * DAY, c_side=0.0, start_flat=False)
        O = G["O"]
        ro = lambda j: np.nan_to_num(O[j + 1] / O[j] - 1.0)
        # day 309: coin 0 is active at the decision (bar 308 exists) and held; its open of bar 310 is missing -> UNPRICED: no return, not a zero return
        # day 310: bar 309 exists (held), opens 310 and 311 missing -> UNPRICED
        for j in (309, 310):
            self.assertTrue(np.isnan(res["R"][j]) and res["unpriced"][j], f"day {j}")
            self.assertTrue(np.isnan(res["Rb"][j]) and res["unpriced_comp1"][j], f"day {j}")
        # day 311: decision bar 310 is missing -> coin 0 is stale: cash, still in the denominator (5, not 4), so the day is priced
        self.assertFalse(res["unpriced"][311])
        self.assertAlmostEqual(res["R"][311], float(ro(311)[1:].sum() / 5), places=12)
        self.assertNotAlmostEqual(res["R"][311], float(ro(311)[1:].sum() / 4), places=6)
        # day 312: decision bar 311 missing -> still stale
        self.assertAlmostEqual(res["R"][312], float(ro(312)[1:].sum() / 5), places=12)
        # day 313: decision bar 312 exists -> back, fresh target 1.0, return O[314]/O[313]-1
        self.assertAlmostEqual(res["R"][313], float(ro(313).sum() / 5), places=12)
        self.assertEqual((res["unpriced_days"], res["unpriced_days_comp1"], res["thin_days"]), (2, 2, 0))
        self.assertEqual(res["calendar_days"] - res["counted_days"], 2)

    def test_unpriced_depends_on_the_series_a_flat_rule_position_has_no_missing_price_problem(self):
        # coin 4 falls steadily: the rule is flat on it, comparator 1 (always long) holds it; its open of bar 311 is missing
        N = 340
        datas = {f"C{i}": series(N, calm_uptrend(N, 10 + i), symbol=f"C{i}") for i in range(4)}
        datas["C4"] = series(N, -0.01 + 0.001 * np.random.default_rng(99).standard_normal(N), skip=[311], symbol="C4")
        res = V.paper_track(datas, e0_ms=BASE + 300 * DAY, start_flat=False)
        self.assertFalse(res["unpriced"][310] or res["unpriced"][311], "a flat rule position needs no price")
        # day 310 uses opens 310 and 311, day 311 uses opens 311 and 312: the always-long comparator holds the coin on both days (decision bars 309 and 310 exist), so both are unpriced for it
        for j in (310, 311):
            self.assertTrue(np.isfinite(res["R"][j]) and np.isnan(res["Rb"][j]) and res["unpriced_comp1"][j], f"day {j}")
        self.assertTrue(np.isfinite(res["Rb"][312]), "day 312: decision bar 311 is missing, the coin is stale (cash) for the comparator too")
        self.assertEqual((res["unpriced_days"], res["unpriced_days_comp1"]), (0, 2))

    def test_day_with_fewer_than_three_active_coins_is_thin_not_counted_and_not_skipped_from_the_books(self):
        datas = self.datas([320], stale_coins=(0, 1, 2))  # three of five coins miss bar 320 -> two active at decision bar 320 (day 321)
        res = V.paper_track(datas, e0_ms=BASE + 300 * DAY, start_flat=False)
        self.assertTrue(res["thin"][321] and np.isnan(res["R"][321]) and np.isnan(res["Rb"][321]))
        self.assertTrue(np.isfinite(res["R"][322]))
        self.assertTrue(res["unpriced"][319] and res["unpriced"][320], "the three held coins have no open of bar 320")
        self.assertEqual(res["thin_days"], 1)
        self.assertEqual(res["calendar_days"] - res["counted_days"], 3)

    def test_exactly_three_active_coins_is_enough_and_two_is_thin(self):
        three = self.datas([320], stale_coins=(0, 1))  # bar 320 missing for two of five coins -> three active at day 321
        res = V.paper_track(three, e0_ms=BASE + 300 * DAY, start_flat=False)
        self.assertFalse(res["thin"][321])
        self.assertTrue(np.isfinite(res["R"][321]) and np.isfinite(res["Rb"][321]))
        G = V.grid(three)
        ro = np.nan_to_num(G["O"][322] / G["O"][321] - 1.0)
        free = V.paper_track(three, e0_ms=BASE + 300 * DAY, c_side=0.0, start_flat=False)
        self.assertAlmostEqual(free["R"][321], float(ro[2:].sum() / 5), places=12, msg="three active coins earn, the two stale ones are cash in a denominator of five")
        self.assertAlmostEqual(free["R"][321] - res["R"][321], 2 * C / 5, places=12, msg="the two coins exit on this first stale day")
        two = self.datas([320], stale_coins=(0, 1, 2))
        self.assertTrue(V.paper_track(two, e0_ms=BASE + 300 * DAY, start_flat=False)["thin"][321])

    def test_a_thin_first_decision_is_still_the_first_eligible_day(self):
        datas = self.datas([300], stale_coins=(0, 1, 2))  # day 301 (decision bar 300) has two active coins
        res = V.paper_track(datas, e0_ms=BASE + 300 * DAY)
        self.assertEqual(res["first"], 301)
        self.assertTrue(res["thin"][301] and np.isnan(res["R"][301]))
        self.assertEqual(res["entries"], 5, "2 coins entered on the thin first day, 3 returned on the next")

    def test_entry_on_a_thin_day_is_counted(self):
        # coin 3 returns from a two-day gap on the very day that is thin (coins 0,1,2 miss bar 320 and coin 3 missed 318, 319): its entry on day 321 must be counted
        N = 340
        skips = {0: [320], 1: [320], 2: [320], 3: [318, 319], 4: None}
        datas = {f"C{i}": series(N, calm_uptrend(N, 10 + i), skip=skips[i], symbol=f"C{i}") for i in range(5)}
        res = V.paper_track(datas, e0_ms=BASE + 300 * DAY)
        self.assertTrue(res["thin"][321])
        self.assertEqual(res["entries"], 5 + 1 + 3, "initial 5, coin 3 on thin day 321, coins 0-2 on day 322")

    def test_delisted_coin_stays_cash_and_exit_cost_is_charged_once(self):
        N = self.N
        datas = {f"C{i}": series(N if i else 315, calm_uptrend(N, 10 + i)) for i in range(5)}  # coin 0 ends at bar 314
        datas = {f"C{i}": dict(d, symbol=f"C{i}") for i, d in enumerate(datas.values())}
        e0 = BASE + 300 * DAY
        r_cost = V.paper_track(datas, e0_ms=e0, start_flat=False)
        r_free = V.paper_track(datas, e0_ms=e0, c_side=0.0, start_flat=False)
        diff = r_free["R"] - r_cost["R"]
        self.assertAlmostEqual(float(np.nansum(diff[301:338])), C * 1.0 / 5, places=12)  # one exit, no entry, nothing else
        G = V.grid(datas)
        for j in (320, 330):
            ro = np.nan_to_num(G["O"][j + 1] / G["O"][j] - 1.0)
            self.assertAlmostEqual(r_free["R"][j], float(ro[1:].sum() / 5), places=12, msg="the delisted slice stays in the denominator and earns zero")

    def test_no_missing_data_equals_a_plain_equal_weight_average(self):
        datas = self.datas(None)
        G = V.grid(datas)
        res = V.paper_track(datas, e0_ms=BASE + 300 * DAY, c_side=0.0, start_flat=False)
        j = 309
        ro = G["O"][j + 1] / G["O"][j] - 1.0
        self.assertAlmostEqual(res["R"][j], float((np.nan_to_num(G["W"][j - 1]) * ro).sum() / 5), places=12)


class OpenOnlyPrices(unittest.TestCase):
    def test_an_open_only_price_never_replaces_the_open_of_a_kept_bar(self):
        N = 330
        d = series(N, calm_uptrend(N, 3))
        d["open_only"] = {int(d["t"][310]): 12345.0}  # defensive: the loader never produces this (a kept time is excluded), but the grid must not let it win
        G = V.grid({"X": d})
        self.assertEqual(float(G["O"][310, 0]), float(d["o"][310]))

    def test_open_only_price_fills_a_missing_day_for_accounting_but_gives_no_signal(self):
        N = 330
        d = series(N, calm_uptrend(N, 3), skip=[310])
        d["open_only"] = {BASE + 310 * DAY: 77.0}
        G = V.grid({"X": d})
        self.assertEqual(float(G["O"][310, 0]), 77.0)
        self.assertTrue(np.isnan(G["W"][310, 0]) and np.isnan(G["B"][310, 0]) and G["ready"][310, 0] != 1.0)


class TableWithE0(unittest.TestCase):
    """Third review P1-01: the daily table must apply the same E0 as the paper track."""

    n = 400

    def setUp(self):
        self.full = series(self.n, volshift(self.n))
        self.cc = V.coin_calc_v1(self.full)
        cc = self.cc
        self.b = next(b for b in range(T.WARMUP_BARS + 40, self.n - 5) if cc["sig"][b] > 0 and abs(cc["wh"][b] - cc["sig"][b] * cc["scale"][b]) > 1e-3 and not cc["changed"][b] and not cc["changed"][b + 1])
        self.fresh = cc["sig"][self.b] * cc["scale"][self.b]

    def row(self, bar, e0=None):
        rows, _ = V.table_rows({"X": cut(self.full, bar)}, BASE + (bar + 1) * DAY, e0)
        return rows[0]

    def test_without_e0_the_old_weight_is_held_with_e0_the_first_decision_is_a_fresh_trade(self):
        b, e0 = self.b, BASE + self.b * DAY  # the first decision strictly after E0 is the close of bar b
        pre = self.row(b)
        self.assertEqual(pre["action"], "HOLD")
        self.assertAlmostEqual(pre["w_coin"], self.cc["wh"][b], places=12)
        reg = self.row(b, e0)
        self.assertEqual(reg["action"], "TRADE")
        self.assertAlmostEqual(reg["w_coin"], self.fresh, places=12)
        self.assertGreater(abs(reg["w_coin"] - pre["w_coin"]), 1e-3)
        nxt = self.row(b + 1, e0)  # from the next decision on, policy A again
        self.assertEqual(nxt["action"], "HOLD")
        self.assertAlmostEqual(nxt["w_coin"], self.fresh, places=12)

    def test_a_decision_at_or_before_e0_is_a_preview_and_equals_the_table_without_e0(self):
        b, e0 = self.b, BASE + self.b * DAY
        for bar in (b - 1, b - 5):  # decision times BASE + b*DAY (== E0, not strictly after) and earlier
            self.assertEqual(self.row(bar, e0), self.row(bar))

    def test_the_table_and_the_paper_track_grid_give_the_same_weight(self):
        b, e0 = self.b, BASE + self.b * DAY
        G = V.grid({"X": self.full}, e0)
        for bar in (b, b + 1, b + 7):
            self.assertAlmostEqual(self.row(bar, e0)["w_coin"], float(G["W"][bar, 0]), places=12, msg=f"bar {bar}")

    def test_the_rendered_table_says_whether_it_is_registered_or_a_preview(self):
        b, e0 = self.b, BASE + self.b * DAY
        notes = [dict(symbol="X", status="OK", bars=self.n, missing_days=0, early_close_dropped=0, last="2024-01-01", sha256="ab")]
        asof = BASE + (b + 1) * DAY
        rows, n = V.table_rows({"X": cut(self.full, b)}, asof, e0)
        self.assertIn("Registered execution table", V.render_table(rows, n, asof, 10_000, notes, "s" * 64, e0_ms=e0))
        self.assertIn("PREVIEW: no E0", V.render_table(rows, n, asof, 10_000, notes, "s" * 64))
        self.assertIn("is not strictly after E0", V.render_table(rows, n, asof, 10_000, notes, "s" * 64, e0_ms=asof))

    def test_the_daily_table_shows_16_characters_of_the_full_digest(self):
        b, e0 = self.b, BASE + self.b * DAY
        full = "0123456789abcdef" * 4
        notes = [dict(symbol="X", status="OK", bars=self.n, missing_days=0, early_close_dropped=0, last="2024-01-01", sha256=full)]
        asof = BASE + (b + 1) * DAY
        rows, n = V.table_rows({"X": cut(self.full, b)}, asof, e0)
        txt = V.render_table(rows, n, asof, 10_000, notes, "s" * 64, e0_ms=e0)
        self.assertIn(f"| {full[:16]} |", txt)
        self.assertNotIn(full, txt)


class E0Timing(unittest.TestCase):
    """Second review P1-02: a day counts only if the decision that created its weight (the close of the previous bar) is strictly after the exact E0 instant."""

    N = 340

    def datas(self):
        return {f"C{i}": series(self.N, calm_uptrend(self.N, 10 + i), symbol=f"C{i}") for i in range(5)}

    def test_first_counted_day_follows_the_decision_strictly_after_e0(self):
        datas = self.datas()
        t300 = BASE + 300 * DAY
        # the decision for day j is made at t[j] (the close of bar j-1); it must be > E0
        for e0, first in ((t300 - 1, 300), (t300, 301), (t300 + 1, 301), (t300 + 5 * 3600 * 1000, 301), (t300 + DAY - 1, 301), (t300 + DAY, 302)):
            res = V.paper_track(datas, e0_ms=e0)
            self.assertEqual(res["first"], first, f"E0 = t300 + {e0 - t300} ms")
            self.assertTrue(np.isnan(res["R"][first - 1]) and np.isfinite(res["R"][first]))

    def test_account_starts_flat_with_a_fresh_target_at_the_first_eligible_decision(self):
        n = 400
        datas = {f"C{i}": series(n, volshift(n, 1 + i), symbol=f"C{i}") for i in range(5)}
        cc = V.coin_calc_v1(datas["C0"])
        b = next(b for b in range(T.WARMUP_BARS + 40, n - 5) if cc["sig"][b] > 0 and abs(cc["wh"][b] - cc["sig"][b] * cc["scale"][b]) > 1e-3 and not cc["changed"][b])
        e0 = BASE + b * DAY  # the first decision strictly after E0 is the close of bar b
        G = V.grid(datas, e0)
        a = G["names"].index("C0")
        self.assertAlmostEqual(G["W"][b, a], cc["sig"][b] * cc["scale"][b], places=12, msg="fresh target at the first eligible decision")
        self.assertGreater(abs(G["W"][b, a] - cc["wh"][b]), 1e-3, "it is NOT the weight held from a pre-E0 decision")
        res = V.paper_track(datas, e0_ms=e0)
        self.assertEqual(res["first"], b + 1)
        # the first counted day enters from cash: entry cost on the fresh weights of all five coins
        r_free = V.paper_track(datas, e0_ms=e0, c_side=0.0)
        w = np.nan_to_num(G["W"][b])
        self.assertAlmostEqual(r_free["R"][b + 1] - res["R"][b + 1], C * float(np.abs(w).sum() / 5), places=12)

    def test_exact_utc_timestamp_is_required(self):
        with self.assertRaises(SystemExit):
            V.parse_ts("2026-12-01")
        self.assertEqual(V.parse_ts("2026-12-01T09:13:22Z"), 1796116402000)

    def test_end_is_exclusive_and_counts_the_decision_day(self):
        datas = self.datas()
        e0 = BASE + 300 * DAY
        end = BASE + 320 * DAY
        res = V.paper_track(datas, e0_ms=e0, end_ms=end)
        self.assertTrue(np.isfinite(res["R"][319]))
        self.assertTrue(np.isnan(res["R"][320]), "a day whose open time equals the end is outside the window")
        self.assertEqual(res["counted_days"], 19)
        self.assertEqual(res["calendar_days"], 19)


class Causality(unittest.TestCase):
    def test_day_j_does_not_change_when_later_data_is_removed(self):
        N = 330
        datas = {f"C{i}": series(N, 0.002 + 0.02 * np.random.default_rng(100 + i).standard_normal(N), skip=[305] if i == 1 else None, symbol=f"C{i}") for i in range(6)}
        full = V.paper_track(datas, e0_ms=BASE + 290 * DAY)
        for j in (295, 306, 312):
            part = V.paper_track({s: cut(d, int(np.searchsorted(d["t"], BASE + (j + 2) * DAY, side="right")) - 1) for s, d in datas.items()}, e0_ms=BASE + 290 * DAY)
            for key in ("R", "Rb", "Rh"):
                self.assertAlmostEqual(full[key][j], part[key][j], places=12, msg=f"{key} day {j}")


class BuyAndHold(unittest.TestCase):
    def test_raw_equal_weight_hold_with_entry_cost_once(self):
        n = 300
        flat = np.zeros(n)
        up = np.zeros(n)
        up[280:] = 0.0373  # grows during the counted window
        datas = {"A": series(n, up, symbol="A"), "B": series(n, flat, symbol="B"), "C": series(n, flat, symbol="C")}
        e0 = BASE + 280 * DAY
        res = V.paper_track(datas, e0_ms=e0)
        first = res["first"]
        G = V.grid(datas)
        O = G["O"]
        last_open = O[len(G["t"]) - 1]
        final = float(np.nanprod(1.0 + res["Rh"]))
        expected = (1.0 - C) * float((last_open / O[first]).sum() / 3)
        self.assertAlmostEqual(final, expected, places=9)

    def test_a_coin_whose_data_ends_is_marked_at_its_last_observed_open(self):
        n = 300
        up = np.zeros(n)
        up[250:] = 0.01
        a, b, c = series(n, up, symbol="A"), series(n, up, symbol="B"), series(n, np.zeros(n), symbol="C")
        b = dict(cut(b, 289), symbol="B")  # B stops after bar 289
        datas = {"A": a, "B": b, "C": c}
        e0 = BASE + 280 * DAY
        res = V.paper_track(datas, e0_ms=e0)
        first = res["first"]
        final = float(np.nanprod(1.0 + res["Rh"]))
        # B's last observed open is its bar 289 open; it stays at that value (no further return, no exit cost, no loss modelled)
        expected = (1.0 - C) * ((a["o"][-1] / a["o"][first - 0]) + (b["o"][-1] / b["o"][first - 0]) + (c["o"][-1] / c["o"][first - 0])) / 3
        self.assertAlmostEqual(final, expected, places=9)


class TableRows(unittest.TestCase):
    def test_trade_on_change_hold_after_stale_is_flat(self):
        n = 400
        full = series(n, volshift(n))
        cc = V.coin_calc_v1(full)
        ch = [i for i in range(T.WARMUP_BARS + 1, n - 2) if cc["changed"][i] and not cc["changed"][i + 1]]
        self.assertTrue(ch, "fixture needs a signal change followed by a quiet day")
        i = ch[0]

        def row(last_index, asof_bar):
            rows, nact = V.table_rows({"X": cut(full, last_index)}, BASE + (asof_bar + 1) * DAY)
            return rows[0]

        self.assertEqual(row(i, i)["action"], "TRADE")
        self.assertEqual(row(i + 1, i + 1)["action"], "HOLD")
        self.assertAlmostEqual(row(i + 1, i + 1)["w_coin"], row(i, i)["w_coin"], places=12)
        stale = row(i, i + 3)  # the data ends three bars before the as-of day: no bar for the last closed day
        self.assertFalse(stale["fresh"])
        self.assertEqual(stale["action"], "FLAT")
        self.assertEqual(stale["w_coin"], 0.0)

    def test_slice_denominator_counts_members_not_only_active_coins(self):
        n = 330
        datas = {f"C{i}": series(n, calm_uptrend(n, 10 + i), symbol=f"C{i}") for i in range(4)}
        datas["C3"] = cut(datas["C3"], n - 4)  # C3 stale for the as-of day
        rows, nact = V.table_rows(datas, BASE + n * DAY)
        self.assertEqual(nact, 3)
        self.assertTrue(all(r["n_members"] == 4 for r in rows))
        live = [r for r in rows if r["ready"]]
        for r in live:
            self.assertAlmostEqual(r["w_eq"], r["w_coin"] / 4, places=12)  # not /3: the stale coin's slice is cash, nobody is up-sized
        self.assertEqual([r["w_eq"] for r in rows if not r["ready"]], [0.0])


def kline(t_open, o, h, l, c, close_ms=None):
    ct = t_open + DAY - 1 if close_ms is None else close_ms
    return [int(t_open), str(o), str(h), str(l), str(c), "1", int(ct), "1", 1, "1", "1", "0"]


def rows_of(d, early=None):
    """Raw kline rows of a series; early = {bar index: close time in ms} overrides the exchange close time of those bars."""
    early = early or {}
    return [kline(d["t"][i], d["o"][i], d["h"][i], d["l"][i], d["c"][i], close_ms=early.get(i)) for i in range(len(d["t"]))]


def fake_http(rows_by_symbol):
    import json as _json
    import re

    def get(url):
        sym = re.search(r"symbol=(\w+)", url).group(1)
        a, b = int(re.search(r"startTime=(\d+)", url).group(1)), int(re.search(r"endTime=(\d+)", url).group(1))
        return _json.dumps([r for r in rows_by_symbol[sym] if a <= r[0] <= b][:1000])

    return get


class CloseTime(unittest.TestCase):
    """Open item 4: a daily bar that the exchange closed early must never be used as a day's close; it is dropped, counted, and becomes a missing day."""

    N = 40

    def test_split_keeps_standard_bars_and_drops_any_other_close_time(self):
        d = series(self.N, calm_uptrend(self.N, 3))
        t = int(d["t"][5])
        rows = rows_of(d, early={5: t + 1_694_788, 9: int(d["t"][9]), 12: int(d["t"][12]) + DAY})  # 28 min after open; close == open (zero length); one ms past the day end region
        keep, dropped = V.split_early_close("X", rows)
        self.assertEqual(dropped, [int(d["t"][5]), int(d["t"][9]), int(d["t"][12])])
        self.assertEqual(len(keep), self.N - 3)
        self.assertTrue(all(int(r[6]) == int(r[0]) + DAY - 1 for r in keep))

    def test_exact_nominal_close_is_kept_and_one_ms_off_is_dropped(self):
        d = series(self.N, calm_uptrend(self.N, 3))
        rows = rows_of(d, early={3: int(d["t"][3]) + DAY - 2, 4: int(d["t"][4]) + DAY})
        keep, dropped = V.split_early_close("X", rows)
        self.assertEqual(dropped, [int(d["t"][3]), int(d["t"][4])])

    def test_malformed_close_time_is_a_data_error(self):
        d = series(self.N, calm_uptrend(self.N, 3))
        rows = rows_of(d)
        rows[2][6] = "not-a-number"
        with self.assertRaises(T.DataError):
            V.split_early_close("X", rows)
        rows = rows_of(d)
        rows[2] = rows[2][:5]
        with self.assertRaises(T.DataError):
            V.split_early_close("X", rows)

    def test_fetch_drops_the_early_bar_and_the_day_becomes_missing(self):
        d = series(self.N, calm_uptrend(self.N, 3))
        rows = rows_of(d, early={20: int(d["t"][20]) + 1_694_788})
        got = V.fetch_klines_v1("X", http_get=fake_http({"X": rows}), start_ms=BASE, end_ms=BASE + self.N * DAY, sleep=lambda s: None)
        self.assertEqual(got["early_close_dropped"], [int(d["t"][20])])
        self.assertEqual(got["missing_days"], 1)
        self.assertEqual(len(got["c"]), self.N - 1)
        self.assertNotIn(int(d["t"][20]), [int(x) for x in got["t"]])
        # the dropped bar's prices are not used anywhere
        self.assertNotIn(float(d["c"][20]), [float(x) for x in got["c"]])

    def test_v0_loader_would_have_kept_the_early_bar(self):
        d = series(self.N, calm_uptrend(self.N, 3))
        rows = rows_of(d, early={20: int(d["t"][20]) + 1_694_788})
        got = T.fetch_klines("X", http_get=fake_http({"X": rows}), start_ms=BASE, end_ms=BASE + self.N * DAY, sleep=lambda s: None)
        self.assertEqual(len(got["c"]), self.N)  # documents the v0 behaviour that v1 changes

    def test_load_universe_v1_lists_the_drop_in_the_notes(self):
        syms = tuple(f"S{i}USDT" for i in range(8))
        by = {}
        for i, s in enumerate(syms):
            d = series(self.N, calm_uptrend(self.N, 30 + i))
            by[s] = rows_of(d, early={20: int(d["t"][20]) + 1_000} if i == 0 else None)
        datas, notes = V.load_universe_v1(BASE + self.N * DAY, http_get=fake_http(by), sleep=lambda s: None, symbols=syms)
        self.assertEqual(len(datas), 8)
        n0 = [x for x in notes if x["symbol"] == "S0USDT"][0]
        self.assertEqual((n0["status"], n0["early_close_dropped"], n0["missing_days"]), ("OK", 1, 1))
        self.assertTrue(all(x["early_close_dropped"] == 0 for x in notes if x["symbol"] != "S0USDT"))

    def _early_universe(self, k=310, ms=5_000):
        n = 340
        syms = tuple(f"S{i}USDT" for i in range(8))
        full = {s: series(n, calm_uptrend(n, 50 + i), symbol=s) for i, s in enumerate(syms)}
        by = {s: rows_of(full[s], early={k: int(full[s]["t"][k]) + ms} if i == 0 else None) for i, s in enumerate(syms)}
        loaded, _ = V.load_universe_v1(BASE + n * DAY, http_get=fake_http(by), sleep=lambda s: None, symbols=syms)
        return n, syms, full, loaded

    def test_the_dropped_day_is_a_stale_day_for_the_signal_but_its_open_is_a_valid_price(self):
        n, syms, full, loaded = self._early_universe()
        k = 310
        manual = dict(full)
        manual[syms[0]] = series(n, calm_uptrend(n, 50), skip=[k], symbol=syms[0])
        e0 = BASE + 300 * DAY
        # the loader kept the open of the early-closed bar
        self.assertEqual(loaded[syms[0]]["open_only"], {int(full[syms[0]]["t"][k]): float(full[syms[0]]["o"][k])})
        # without that open (manual series) the held coin is unpriced on days k-1 and k; with it (the loaded series) both days are priced
        b = V.paper_track(manual, e0_ms=e0)
        a = V.paper_track(loaded, e0_ms=e0)
        self.assertTrue(b["unpriced"][k - 1] and b["unpriced"][k])
        self.assertFalse(a["unpriced"][k - 1] or a["unpriced"][k])
        self.assertTrue(np.isfinite(a["R"][k - 1]) and np.isfinite(a["R"][k]))
        # from the stale day on, the two are identical: the early bar gives no signal, so the coin is flat on day k+1 and later until it is ready again (same exit cost)
        for j in range(k + 1, 330):
            self.assertEqual(float(a["R"][j]), float(b["R"][j]), f"day {j}")
        # and the early bar's own high, low and close never reach the indicators: the weight set by bar k-1 is not replaced by anything from bar k
        G = V.grid(loaded, e0)
        a0 = G["names"].index(syms[0])
        self.assertTrue(np.isnan(G["W"][k, a0]) and np.isfinite(G["O"][k, a0]))

    def test_a_dropped_bar_with_an_unusable_open_stays_unpriced(self):
        rows = [kline(BASE + 5 * DAY, 100, 101, 99, 100, close_ms=BASE + 5 * DAY + 10), kline(BASE + 6 * DAY + 3600_000, 100, 101, 99, 100, close_ms=BASE + 6 * DAY + 10),
                kline(BASE + 7 * DAY, "nan", 1, 1, 1, close_ms=BASE + 7 * DAY + 10), kline(BASE + 8 * DAY, 0, 1, 1, 1, close_ms=BASE + 8 * DAY + 10), kline(BASE + 9 * DAY, -3, 1, 1, 1, close_ms=BASE + 9 * DAY + 10),
                kline(BASE + 10 * DAY, 100, 101, 99, 100)]
        keep, dropped = V.split_early_close("X", rows)
        got = V.early_close_opens(rows, dropped, {int(r[0]) for r in keep})
        self.assertEqual(got, {BASE + 5 * DAY: 100.0}, "only a finite positive open at a UTC day boundary is kept")
        self.assertEqual(V.early_close_opens(rows, dropped, {BASE + 5 * DAY}), {}, "a time that is also a kept bar is not taken from the dropped row")


class DataHashV1(unittest.TestCase):
    """Fourth review P2-04: the retained open of an early-closed bar changes returns, so the displayed data hash must cover it (v0's data_hash does not)."""

    def base(self):
        return series(330, calm_uptrend(330, 3))

    def test_v0_hash_ignores_the_retained_open_and_the_v1_hash_does_not(self):
        d = self.base()
        a = dict(d, early_close_dropped=[BASE + 400 * DAY], open_only={BASE + 400 * DAY: 10.0})
        b = dict(d, early_close_dropped=[BASE + 400 * DAY], open_only={BASE + 400 * DAY: 20.0})
        self.assertEqual(T.data_hash(a), T.data_hash(b), "this is the gap the review found")
        self.assertNotEqual(V.data_hash_v1(a), V.data_hash_v1(b))

    def test_v1_hash_covers_the_dropped_times_the_ohlc_arrays_and_ignores_dict_order(self):
        d = self.base()
        x = dict(d, early_close_dropped=[BASE + 400 * DAY, BASE + 300 * DAY], open_only={BASE + 400 * DAY: 10.0, BASE + 300 * DAY: 5.0})
        y = dict(d, early_close_dropped=[BASE + 300 * DAY, BASE + 400 * DAY], open_only={BASE + 300 * DAY: 5.0, BASE + 400 * DAY: 10.0})
        self.assertEqual(V.data_hash_v1(x), V.data_hash_v1(y))
        self.assertNotEqual(V.data_hash_v1(x), V.data_hash_v1(dict(x, early_close_dropped=[BASE + 300 * DAY])))
        self.assertNotEqual(V.data_hash_v1(x), V.data_hash_v1(dict(x, open_only={BASE + 300 * DAY: 5.0})))
        self.assertNotEqual(V.data_hash_v1(x), V.data_hash_v1(dict(x, c=d["c"] * 1.0000001)))
        self.assertEqual(len(V.data_hash_v1(x)), 64)
        self.assertNotEqual(V.data_hash_v1(dict(d, early_close_dropped=[], open_only={})), T.data_hash(d))

    def test_the_loader_notes_show_the_v1_hash(self):
        n = 340
        syms = tuple(f"S{i}USDT" for i in range(8))
        full = {s: series(n, calm_uptrend(n, 50 + i), symbol=s) for i, s in enumerate(syms)}
        by = {s: rows_of(full[s], early={310: int(full[s]["t"][310]) + 5_000} if i == 0 else None) for i, s in enumerate(syms)}
        got, notes = V.load_universe_v1(BASE + n * DAY, http_get=fake_http(by), sleep=lambda s: None, symbols=syms)
        for note in notes:
            d = got[note["symbol"]]
            self.assertEqual(note["sha256"], V.data_hash_v1(d), "the loader keeps the full 64-hex digest (the daily table shows 16 characters, the evaluator report the full digest)")
            self.assertEqual(len(note["sha256"]), 64)
            self.assertNotEqual(note["sha256"], T.data_hash(d))
        by2 = dict(by)
        by2[syms[0]] = rows_of(full[syms[0]], early={310: int(full[syms[0]]["t"][310]) + 5_000})
        by2[syms[0]][310][1] = str(float(by2[syms[0]][310][1]) * 1.5)  # only the retained open differs
        got2, notes2 = V.load_universe_v1(BASE + n * DAY, http_get=fake_http(by2), sleep=lambda s: None, symbols=syms)
        self.assertEqual(T.data_hash(got[syms[0]]), T.data_hash(got2[syms[0]]))
        self.assertNotEqual(notes[0]["sha256"], notes2[0]["sha256"])


class ExposureAndEntries(unittest.TestCase):
    """The paper track also reports the invested fraction per counted day and the number of entries (for the preregistered report)."""

    def test_exposure_is_the_held_slice_weight_sum_over_members(self):
        N, g, length = 340, 310, 3
        datas = {f"C{i}": series(N, calm_uptrend(N, 10 + i), skip=list(range(g, g + length)) if i == 0 else None, symbol=f"C{i}") for i in range(5)}
        res = V.paper_track(datas, e0_ms=BASE + 300 * DAY)
        for j in range(301, 330):
            if j in (g - 1, g):  # held coin without its open: unpriced day, no exposure reported
                self.assertTrue(np.isnan(res["E"][j]) and np.isnan(res["Eb"][j]), f"day {j}")
                continue
            expect = 0.8 if g + 1 <= j <= g + length else 1.0  # coin 0 is cash while its decision bar is missing; its slice is not redistributed
            self.assertAlmostEqual(res["E"][j], expect, places=9, msg=f"day {j}")
            self.assertAlmostEqual(res["Eb"][j], expect, places=9, msg=f"day {j}")

    def test_entries_count_the_initial_positions_and_a_return_after_a_gap(self):
        N = 340
        plain = {f"C{i}": series(N, calm_uptrend(N, 10 + i), symbol=f"C{i}") for i in range(5)}
        self.assertEqual(V.paper_track(plain, e0_ms=BASE + 300 * DAY)["entries"], 5)
        gap = {f"C{i}": series(N, calm_uptrend(N, 10 + i), skip=[310, 311, 312] if i == 0 else None, symbol=f"C{i}") for i in range(5)}
        self.assertEqual(V.paper_track(gap, e0_ms=BASE + 300 * DAY)["entries"], 6)

    def test_exposure_is_nan_on_uncounted_days(self):
        N = 340
        datas = {f"C{i}": series(N, calm_uptrend(N, 10 + i), symbol=f"C{i}") for i in range(5)}
        res = V.paper_track(datas, e0_ms=BASE + 300 * DAY)
        self.assertTrue(np.isnan(res["E"][299]) and np.isnan(res["E"][300]) and np.isfinite(res["E"][301]))
        self.assertEqual(int(np.isfinite(res["E"]).sum()), res["counted_days"])


class RenderNotes(unittest.TestCase):
    def test_data_table_shows_the_early_close_column_and_tolerates_notes_without_it(self):
        N = 340
        datas = {f"C{i}": series(N, calm_uptrend(N, 10 + i), symbol=f"C{i}") for i in range(5)}
        res = V.paper_track(datas, e0_ms=BASE + 300 * DAY)
        notes = [dict(symbol="C0", status="OK", bars=340, missing_days=1, early_close_dropped=1, last="2024-01-01", sha256="ab"), dict(symbol="C1", status="OK", bars=340, missing_days=0, last="2024-01-01", sha256="cd")]
        txt = V.render_paper(res, BASE + 300 * DAY, "x" * 64, notes)
        self.assertIn("| early-close dropped |", txt)
        self.assertIn("| C0 | OK | 340 | 1 | 1 | 2024-01-01 | ab |", txt)
        self.assertIn("| C1 | OK | 340 | 0 |  | 2024-01-01 | cd |", txt)

    def test_the_paper_report_shows_16_characters_of_the_full_digest(self):
        N = 340
        datas = {f"C{i}": series(N, calm_uptrend(N, 10 + i), symbol=f"C{i}") for i in range(5)}
        res = V.paper_track(datas, e0_ms=BASE + 300 * DAY)
        full = "fedcba9876543210" * 4
        notes = [dict(symbol="C0", status="OK", bars=340, missing_days=0, early_close_dropped=0, last="2024-01-01", sha256=full)]
        txt = V.render_paper(res, BASE + 300 * DAY, "x" * 64, notes)
        self.assertIn(f"| {full[:16]} |", txt)
        self.assertNotIn(full, txt)


if __name__ == "__main__":
    unittest.main(verbosity=1)
