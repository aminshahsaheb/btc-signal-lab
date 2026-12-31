"""Synthetic tests for evaluate_trend_steps_reg2.py (no network). Same author as the code: NOT independent evidence. Run: python -I -B research/trend-setup/test_evaluate_trend_steps_reg2.py"""
import contextlib
import io
import json
import math
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import evaluate_trend_steps_reg2 as E  # noqa: E402
import trendsetup as T  # noqa: E402
import trendsetup_v1 as V  # noqa: E402

DAY = T.DAY_MS
BASE = 1_700_000_000_000 // DAY * DAY
REPO = Path(__file__).resolve().parents[2]


def make_res(R, Rb=None, Rh=None, thin=()):
    """A paper_track-shaped result for a window that exactly covers the series: grid positions 0, 1 (warm-up), then len(R) calendar days, then one closing position.
    e0 = t[1] and end = t[-1] (exclusive) reproduce the calendar days."""
    R = np.asarray(R, float)
    L = len(R)
    n = L + 3
    t = BASE + DAY * np.arange(n, dtype=np.int64)
    Rb = np.asarray(Rb, float) if Rb is not None else R * 0.0
    Rh = np.asarray(Rh, float) if Rh is not None else R * 0.5
    full = {}
    for k, x in (("R", R), ("Rb", Rb), ("Rh", Rh), ("E", np.where(np.isfinite(R), 0.7, np.nan)), ("Eb", np.where(np.isfinite(R), 0.9, np.nan))):
        a = np.full(n, np.nan)
        a[2:2 + L] = x
        full[k] = a
    last = 2 + L  # position of the closing grid point
    flags = {}
    for k, bad in (("unpriced", ~np.isfinite(R)), ("unpriced_comp1", ~np.isfinite(Rb)), ("thin", np.zeros(L, bool))):
        a = np.zeros(n, bool)
        a[2:2 + L] = bad
        flags[k] = a
    for k in thin:  # days listed in thin are explained as thin instead of unpriced (for both series)
        flags["thin"][2 + k] = True
        flags["unpriced"][2 + k] = flags["unpriced_comp1"][2 + k] = False
    res = dict(t=t, entries=7, first=2, calendar_days=L, counted_days=int(np.isfinite(R).sum()), thin_days=int(flags["thin"].sum()), unpriced_days=int(flags["unpriced"].sum()),
               unpriced_days_comp1=int(flags["unpriced_comp1"].sum()), **flags, **full)
    e0 = int(t[1])
    end = int(t[last])
    return res, e0, end


def ref_bootstrap(D, R, n_boot, block, seed):
    """Plain-Python transcription of the preregistration (section 4, step 2): independent of the vectorised implementation."""
    L = len(D)
    m = math.ceil(L / block)
    starts = np.random.default_rng(seed).integers(0, L, size=(n_boot, m))
    out_d, out_r = [], []
    for r in range(n_boot):
        pos = []
        for b in range(m):
            for i in range(block):
                pos.append((int(starts[r, b]) + i) % L)
        pos = pos[:L]
        vd = [D[p] for p in pos if not math.isnan(D[p])]
        vr = [R[p] for p in pos if not math.isnan(R[p])]
        out_d.append(sum(vd) / len(vd))
        out_r.append(sum(vr) / len(vr))
    return np.array(out_d), np.array(out_r)


class E0File(unittest.TestCase):
    GOOD = "E0=2026-12-03T10:15:30Z\nSTEP2_END_12M=2027-12-03T00:00:00Z\nSTEP2_END_24M=2028-12-03T00:00:00Z\nSTEP3_END=2029-12-03T00:00:00Z\n"

    def test_valid_file_is_parsed_to_milliseconds(self):
        got = E.parse_e0_file(self.GOOD)
        self.assertEqual(E._iso(got["E0"]), "2026-12-03T10:15:30Z")
        self.assertEqual(E._iso(got["STEP3_END"]), "2029-12-03T00:00:00Z")

    def test_leap_day_becomes_the_first_of_march(self):
        ends = E.expected_ends(E._parse_ts("2028-02-29T12:00:00Z"))
        self.assertEqual([E._iso(ends[k]) for k in ("STEP2_END_12M", "STEP2_END_24M", "STEP3_END")], ["2029-03-01T00:00:00Z", "2030-03-01T00:00:00Z", "2031-03-01T00:00:00Z"])
        ends = E.expected_ends(E._parse_ts("2028-03-01T00:00:00Z"))
        self.assertEqual(E._iso(ends["STEP3_END"]), "2031-03-01T00:00:00Z")
        ends = E.expected_ends(E._parse_ts("2028-12-31T23:59:59Z"))  # a December date rolls the year correctly
        self.assertEqual(E._iso(ends["STEP2_END_12M"]), "2029-12-31T00:00:00Z")

    def test_wrong_end_extra_line_missing_line_date_only_and_bad_key_are_refused(self):
        bad = [self.GOOD.replace("2029-12-03T00:00:00Z", "2029-12-04T00:00:00Z"),
               self.GOOD.replace("2029-12-03T00:00:00Z", "2029-12-03T00:00:01Z"),
               self.GOOD + "EXTRA=1\n",
               "\n".join(self.GOOD.splitlines()[:3]),
               self.GOOD.replace("E0=2026-12-03T10:15:30Z", "E0=2026-12-03"),
               self.GOOD.replace("STEP2_END_24M", "STEP2_END_12M"),
               self.GOOD.replace("E0=", "E1="),
               self.GOOD.replace("=2026-12-03T10:15:30Z", " 2026-12-03T10:15:30Z")]
        for txt in bad:
            with self.assertRaises(E.E0FileError, msg=txt):
                E.parse_e0_file(txt)


class WindowAndMdd(unittest.TestCase):
    def test_calendar_days_equal_paper_track_and_a_different_end_is_refused(self):
        N = 900
        datas = {f"C{i}": _series(N, 10 + i) for i in range(5)}
        end = BASE + 700 * DAY
        for e0, first_day in ((BASE + 400 * DAY + 5000, 401), (BASE + 400 * DAY, 401), (BASE + 400 * DAY - 1, 400)):  # E0 exactly on a decision time excludes that decision
            res = V.paper_track(datas, e0_ms=e0, end_ms=end)
            w = E.window(res, e0, end)
            self.assertEqual(w["L"], res["calendar_days"])
            self.assertEqual(w["n_counted"], res["counted_days"])
            self.assertEqual(w["L"], 700 - first_day)  # decisions t[first_day] .. t[699]: the end is exclusive
            self.assertTrue(w["complete"])
        e0 = BASE + 400 * DAY + 5000
        res = V.paper_track(datas, e0_ms=e0, end_ms=end)
        with self.assertRaises(ValueError):
            E.window(res, e0, end + 10 * DAY)

    def test_window_is_incomplete_until_the_grid_reaches_the_exclusive_end(self):
        N = 700
        datas = {f"C{i}": _series(N, 10 + i) for i in range(5)}
        e0, end = BASE + 400 * DAY, BASE + 700 * DAY
        res = V.paper_track(datas, e0_ms=e0, end_ms=end)  # the last grid position is bar 699, whose open is end - 1 day
        self.assertFalse(E.window(res, e0, end)["complete"])
        self.assertEqual(E.evaluate_step2(res, e0, end, 0.3, False)["status"], "WINDOW_NOT_COMPLETE")
        self.assertEqual(E.evaluate_step3(res, e0, end)["status"], "WINDOW_NOT_COMPLETE")

    def test_mdd_is_a_positive_fraction_over_counted_days_from_a_unit_peak(self):
        R = np.array([0.10, -0.20, 0.05, -0.10, 0.30])
        eq = np.cumprod(1 + R)
        peak = np.maximum.accumulate(np.r_[1.0, eq])[1:]
        expect = float(((peak - eq) / peak).max())
        self.assertGreater(expect, 0)
        self.assertAlmostEqual(E._series_stats(R)["maxdd"], expect, places=12)
        # a series that never falls below its first value has a drawdown of exactly 0, and one that starts with a loss counts it against the initial peak of 1.0
        self.assertEqual(E._series_stats(np.array([0.1, 0.1]))["maxdd"], 0.0)
        self.assertAlmostEqual(E._series_stats(np.array([-0.25, 0.1]))["maxdd"], 0.25, places=12)

    def test_uncounted_days_are_dropped_from_the_equity_curve(self):
        R = np.array([0.1, np.nan, -0.2, np.nan, 0.05])
        Rh = np.array([0.0, -0.9, 0.0, 0.0, 0.0])  # a crash on an uncounted day must not enter any statistic
        res, e0, end = make_res(R, Rb=np.where(np.isfinite(R), 0.0, np.nan), Rh=Rh)
        w = E.window(res, e0, end)
        nums = E._report_numbers(w)
        self.assertEqual(nums["comparator2_buyhold"]["maxdd"], 0.0)
        self.assertAlmostEqual(nums["rule"]["maxdd"], E._series_stats(np.array([0.1, -0.2, 0.05]))["maxdd"], places=12)
        self.assertEqual(nums["rule"]["days"], 3)

    def test_a_day_is_counted_only_if_rule_comparator1_and_comparator2_all_have_a_return(self):
        R = np.array([0.1, 0.1, 0.1, 0.1, 0.1])
        Rb = np.array([0.0, np.nan, 0.0, 0.0, 0.0])  # unpriced for comparator 1 on day 1
        Rh = np.array([0.0, 0.0, np.nan, 0.0, 0.0])  # comparator 2 without a return on day 2
        res, e0, end = make_res(R, Rb=Rb, Rh=Rh)
        w = E.window(res, e0, end)
        self.assertEqual((w["L"], w["n_counted"]), (5, 3))
        self.assertEqual(list(w["counted"]), [True, False, False, True, True])
        self.assertTrue(np.array_equal(np.isfinite(w["D"]), w["counted"]), "D is defined exactly on the counted days")
        self.assertEqual((w["unpriced_days_comp1"], w["comparator2_missing_days"], w["unpriced_days"], w["thin_days"]), (1, 1, 0, 0))

    def test_a_day_without_a_return_and_without_a_reason_is_refused(self):
        R = np.array([0.1, np.nan, 0.1, 0.1])
        res, e0, end = make_res(R, Rb=np.where(np.isfinite(R), 0.0, np.nan), Rh=R * 0)
        res["unpriced"][3] = False  # the paper track would never produce this: the evaluator must not accept a silently lost day
        with self.assertRaises(ValueError):
            E.window(res, e0, end)
        res2, e02, end2 = make_res(R, Rb=np.where(np.isfinite(R), 0.0, np.nan), Rh=R * 0, thin=(1,))
        self.assertEqual(E.window(res2, e02, end2)["thin_days"], 1)

    def test_a_finite_return_with_a_thin_or_unpriced_flag_is_refused(self):
        R = np.array([0.1, 0.1, 0.1, 0.1])
        for key, series_name in (("thin", "R"), ("unpriced", "R"), ("thin", "Rb"), ("unpriced_comp1", "Rb")):
            res, e0, end = make_res(R, Rb=R * 0, Rh=R * 0)
            res[key][2 + 1] = True  # the paper track would never write this: a finite return that is also flagged
            with self.assertRaises(ValueError, msg=f"{key}/{series_name}"):
                E.window(res, e0, end)
        # the other direction is legal: the rule may be unpriced while comparator 1 is not (and the other way round), as long as the flagged series has no return
        res, e0, end = make_res(np.array([0.1, np.nan, 0.1]), Rb=np.array([0.0, 0.0, 0.0]), Rh=np.zeros(3))
        w = E.window(res, e0, end)
        self.assertEqual((w["n_counted"], w["unpriced_days"], w["unpriced_days_comp1"]), (2, 1, 0))

    def test_the_real_paper_track_always_explains_an_uncounted_day(self):
        N, g = 900, 600
        datas = {f"C{i}": _series(N, 10 + i) for i in range(5)}
        datas["C0"] = dict(datas["C0"], **{k: np.delete(datas["C0"][k], [g, g + 1]) for k in ("t", "o", "h", "l", "c")}, missing_days=2)
        e0, end = BASE + 400 * DAY + 5000, BASE + 800 * DAY
        res = V.paper_track(datas, e0_ms=e0, end_ms=end)
        w = E.window(res, e0, end)  # raises if a day lost its flag
        self.assertGreater(w["L"] - w["n_counted"], 0)
        self.assertEqual(E.evaluate_step3(res, e0, end)["status"], "INCONCLUSIVE")
        self.assertEqual(E.evaluate_step2(res, e0, end, 0.3, True)["status"], "INCONCLUSIVE")


def _series(n, seed):
    rng = np.random.default_rng(seed)
    ret = 0.01 + 0.001 * rng.standard_normal(n)
    c = 100.0 * np.cumprod(1.0 + ret)
    o = np.r_[c[0], c[:-1]]
    h, l = np.maximum(o, c) * 1.001, np.minimum(o, c) * 0.999
    return dict(symbol="X", t=BASE + DAY * np.arange(n, dtype=np.int64), o=o, h=h, l=l, c=c, missing_days=0)


class Step2(unittest.TestCase):
    def test_the_reported_coverage_is_counted_over_calendar_days(self):
        R = np.array([0.0, 0.01, -0.01, 0.02, 0.0, 0.01, 0.0, 0.01, 0.0, 0.01])
        res, e0, end = make_res(R)
        out = E.evaluate_step2(res, e0, end, 0.3, False)
        self.assertEqual((out["calendar_days"], out["counted_days"], out["coverage"]), (10, 10, 1.0))
        R2 = R.copy()
        R2[3] = np.nan
        res2, e0, end = make_res(R2, Rb=np.where(np.isfinite(R2), 0.0, np.nan))
        out2 = E.evaluate_step2(res2, e0, end, 0.3, False)
        self.assertEqual((out2["calendar_days"], out2["counted_days"], out2["coverage"], out2["status"]), (10, 9, 0.9, "INCONCLUSIVE"))

    def run_step(self, rule_ret, hold_ret, d_min=0.3, final=False, nan_days=()):
        R = np.array(rule_ret, float)
        Rh = np.array(hold_ret, float)
        for k in nan_days:
            R[k] = np.nan
        res, e0, end = make_res(R, Rb=np.where(np.isfinite(R), 0.0, np.nan), Rh=Rh)
        return E.evaluate_step2(res, e0, end, d_min, final)

    def test_pass_when_the_rule_drawdown_is_under_0_6_of_a_deep_enough_benchmark_drawdown(self):
        out = self.run_step([0.0, -0.10, 0.02], [0.0, -0.50, 0.01])
        self.assertEqual(out["status"], "PASS")
        self.assertAlmostEqual(out["ratio"], 0.1 / 0.5, places=9)

    def test_not_proven_when_the_ratio_is_above_the_threshold(self):
        out = self.run_step([0.0, -0.40, 0.0], [0.0, -0.50, 0.0])
        self.assertEqual((out["status"], round(out["ratio"], 6)), ("NOT PROVEN", 0.8))

    def test_ratio_exactly_at_the_threshold_is_not_a_pass(self):
        fake = {("rule",): dict(days=3, cum=0.0, maxdd=0.3), ("hold",): dict(days=3, cum=0.0, maxdd=0.5)}
        calls = []

        def stats(x):
            calls.append(1)
            return fake[("rule",)] if len(calls) == 1 else fake[("hold",)] if len(calls) == 3 else dict(days=3, cum=0.0, maxdd=0.0)

        R = np.array([0.0, 0.0, 0.0])
        res, e0, end = make_res(R, Rb=R, Rh=R)
        with mock.patch.object(E, "_series_stats", stats):
            out = E.evaluate_step2(res, e0, end, 0.3, False)
        self.assertEqual(0.3 / 0.5, 0.6)
        self.assertEqual((out["status"], out["ratio"]), ("NOT PROVEN", 0.6))

    def test_benchmark_drawdown_exactly_d_min_is_enough_and_just_below_is_not(self):
        calls = []

        def stats(hold_dd):
            def f(x):
                calls.append(1)
                return dict(days=3, cum=0.0, maxdd=0.1 if len(calls) % 3 == 1 else hold_dd if len(calls) % 3 == 0 else 0.0)
            return f

        R = np.array([0.0, 0.0, 0.0])
        res, e0, end = make_res(R, Rb=R, Rh=R)
        with mock.patch.object(E, "_series_stats", stats(0.30)):
            self.assertEqual(E.evaluate_step2(res, e0, end, 0.30, False)["status"], "PASS")
        calls.clear()
        with mock.patch.object(E, "_series_stats", stats(0.2999)):
            self.assertEqual(E.evaluate_step2(res, e0, end, 0.30, False)["status"], "INCONCLUSIVE")

    def test_shallow_benchmark_at_12_months_extends_once_and_at_24_months_stays_inconclusive(self):
        first = self.run_step([0.0, -0.01, 0.0], [0.0, -0.05, 0.0], d_min=0.30, final=False)
        self.assertEqual((first["status"], first["reason"], first["extend"]), ("INCONCLUSIVE", "d_min", True))
        last = self.run_step([0.0, -0.01, 0.0], [0.0, -0.05, 0.0], d_min=0.30, final=True)
        self.assertEqual((last["status"], last["reason"], last["extend"]), ("INCONCLUSIVE", "d_min", False))

    def test_every_calendar_day_must_be_counted_and_a_coverage_failure_never_extends(self):
        L = 100
        rule = [0.0] * L
        rule[10], rule[11] = -0.1, 0.0
        hold = [0.0] * L
        hold[10] = -0.5
        ok = self.run_step(rule, hold)  # 100 of 100
        self.assertEqual((ok["counted_days"], ok["status"]), (100, "PASS"))
        low = self.run_step(rule, hold, nan_days=[3])  # 99 of 100: one unpriced day is enough to make the window INCONCLUSIVE
        self.assertEqual((low["status"], low["reason"], low["extend"], low["uncounted_days"], low["unpriced_days_rule"]), ("INCONCLUSIVE", "coverage", False, 1, 1))
        self.assertNotIn("ratio", low)
        res, e0, end = make_res(np.array(rule, float), Rb=np.zeros(L), Rh=np.array(hold, float), thin=())
        res["R"][2 + 5] = res["Rb"][2 + 5] = np.nan  # a thin day has no return in any series
        res["thin"][2 + 5] = True
        thin_out = E.evaluate_step2(res, e0, end, 0.3, False)
        self.assertEqual((thin_out["status"], thin_out["reason"], thin_out["thin_days"], thin_out["extend"]), ("INCONCLUSIVE", "coverage", 1, False))

    def test_invalid_d_min_is_refused(self):
        for bad in (0.0, 1.0, -0.1, 30.0):
            with self.assertRaises(ValueError):
                self.run_step([0.0, -0.1, 0.0], [0.0, -0.5, 0.0], d_min=bad)


class Bootstrap(unittest.TestCase):
    def arrays(self, L=47, seed=3, nan_idx=(4, 5, 30)):
        rng = np.random.default_rng(seed)
        D = 0.001 + 0.01 * rng.standard_normal(L)
        R = 0.002 + 0.02 * rng.standard_normal(L)
        for k in nan_idx:
            D[k] = np.nan
            R[k] = np.nan
        return D, R

    def test_vectorised_means_equal_the_plain_transcription(self):
        D, R = self.arrays()
        for block in (30, 7):
            mD, mR = E.bootstrap_means(D, R, n_boot=120, block=block, seed=11, chunk=17)
            rD, rR = ref_bootstrap(D, R, 120, block, 11)
            np.testing.assert_allclose(mD, rD, rtol=0, atol=1e-13)
            np.testing.assert_allclose(mR, rR, rtol=0, atol=1e-13)

    def test_same_seed_same_result_other_seed_other_result(self):
        D, R = self.arrays()
        a, _ = E.bootstrap_means(D, R, 200, 30, 5)
        b, _ = E.bootstrap_means(D, R, 200, 30, 5)
        c, _ = E.bootstrap_means(D, R, 200, 30, 6)
        np.testing.assert_array_equal(a, b)
        self.assertFalse(np.array_equal(a, c))

    def test_chunking_does_not_change_the_result(self):
        D, R = self.arrays(L=95)
        a, _ = E.bootstrap_means(D, R, 300, 30, 9, chunk=300)
        b, _ = E.bootstrap_means(D, R, 300, 30, 9, chunk=13)
        np.testing.assert_array_equal(a, b)

    def test_pairing_uses_the_same_positions_for_d_and_r(self):
        rng = np.random.default_rng(2)
        R = 0.01 * rng.standard_normal(90)
        R[[3, 50]] = np.nan
        D = 2.0 * R  # same NaN positions: every resample must give exactly twice the R mean
        mD, mR = E.bootstrap_means(D, R, 150, 30, 4)
        np.testing.assert_allclose(mD, 2.0 * mR, rtol=0, atol=1e-14)

    def test_a_constant_series_has_equal_bounds(self):
        D = np.full(120, 0.004)
        mD, mR = E.bootstrap_means(D, D, 200, 30, 4)
        self.assertTrue(np.allclose(mD, 0.004) and np.allclose(mR, 0.004))

    def test_uncounted_days_keep_their_position_instead_of_closing_the_gap(self):
        L = 60
        D = np.arange(L, dtype=float)
        D[10:20] = np.nan
        D2 = D[np.isfinite(D)]  # what "removing the uncounted days" would resample instead
        a, _ = E.bootstrap_means(D, D, 300, 30, 8)
        b, _ = E.bootstrap_means(D2, D2, 300, 30, 8)
        self.assertFalse(np.allclose(a, b))
        rD, _ = ref_bootstrap(D, D, 300, 30, 8)
        np.testing.assert_allclose(a, rD, atol=1e-12)

    def test_block_wraps_around_the_end_of_the_window(self):
        D = np.zeros(35)
        D[0] = 1.0  # position 0 is reached by a block that starts near the end and wraps
        starts_that_wrap = 0
        rng = np.random.default_rng(1)
        starts = rng.integers(0, 35, size=(200, 2))
        for s in starts.ravel():
            if s + 30 > 35:
                starts_that_wrap += 1
        self.assertGreater(starts_that_wrap, 0)
        a, _ = E.bootstrap_means(D, D, 200, 30, 1)
        rD, _ = ref_bootstrap(D, D, 200, 30, 1)
        np.testing.assert_allclose(a, rD, atol=1e-13)

    def test_resamples_are_truncated_to_the_window_length(self):
        # L = 61 with block 30 gives m = 3 blocks = 90 positions, cut to 61: the mean is over 61 positions, not 90
        D = np.arange(61, dtype=float)
        mD, _ = E.bootstrap_means(D, D, 50, 30, 2)
        rD, _ = ref_bootstrap(D, D, 50, 30, 2)
        np.testing.assert_allclose(mD, rD, atol=1e-12)


class Step3(unittest.TestCase):
    L = 730

    def case(self, mean_r, mean_d, sd_r=0.002, sd_d=0.0, seed=1, nan_days=(), n_boot=1500):
        rng = np.random.default_rng(seed)
        R = mean_r + sd_r * rng.standard_normal(self.L)
        Rb = R - (mean_d + sd_d * rng.standard_normal(self.L))
        for k in nan_days:
            R[k] = np.nan
        Rb = np.where(np.isfinite(R), Rb, np.nan)
        res, e0, end = make_res(R, Rb=Rb, Rh=np.where(np.isfinite(R), 0.0005, 0.0))
        return E.evaluate_step3(res, e0, end, n_boot=n_boot)

    def test_pass_needs_both_lower_bounds_above_zero(self):
        out = self.case(0.003, 0.002)
        self.assertEqual(out["status"], "PASS")
        self.assertGreater(out["lower_D"], 0)
        self.assertGreater(out["lower_R"], 0)

    def test_a_positive_difference_with_a_non_positive_return_bound_is_not_proven(self):
        out = self.case(0.0003, 0.001, sd_r=0.03)
        self.assertGreater(out["lower_D"], 0)
        self.assertLessEqual(out["lower_R"], 0)
        self.assertEqual(out["status"], "NOT PROVEN")

    def test_a_positive_return_with_a_non_positive_difference_bound_is_not_proven(self):
        out = self.case(0.003, 0.0, sd_d=0.02)
        self.assertGreater(out["lower_R"], 0)
        self.assertLessEqual(out["lower_D"], 0)
        self.assertEqual(out["status"], "NOT PROVEN")

    def test_fail_when_the_upper_bound_of_the_difference_is_below_zero_even_if_the_return_is_positive(self):
        out = self.case(0.003, -0.002)
        self.assertLess(out["upper_D"], 0)
        self.assertGreater(out["lower_R"], 0)
        self.assertEqual(out["status"], "FAIL")

    def test_one_uncounted_day_is_inconclusive_before_any_other_verdict(self):
        out = self.case(0.003, -0.002, nan_days=[400])  # 729 of 730 counted: no verdict from the bootstrap
        self.assertEqual((out["status"], out["reason"], out["uncounted_days"]), ("INCONCLUSIVE", "coverage", 1))
        self.assertNotIn("lower_D", out)
        full = self.case(0.003, -0.002)
        self.assertEqual(full["status"], "FAIL")

    def test_bounds_are_the_5th_and_95th_percentiles_of_the_resampled_means(self):
        rng = np.random.default_rng(5)
        R = 0.001 + 0.01 * rng.standard_normal(200)
        Rb = R - 0.0005 - 0.005 * rng.standard_normal(200)
        res, e0, end = make_res(R, Rb=Rb, Rh=R * 0)
        out = E.evaluate_step3(res, e0, end, n_boot=400)
        mD, mR = ref_bootstrap(R - Rb, R, 400, 30, E.SEED)
        self.assertAlmostEqual(out["lower_D"], float(np.percentile(mD, 5)), places=12)
        self.assertAlmostEqual(out["upper_D"], float(np.percentile(mD, 95)), places=12)
        self.assertAlmostEqual(out["lower_R"], float(np.percentile(mR, 5)), places=12)
        self.assertAlmostEqual(out["upper_R"], float(np.percentile(mR, 95)), places=12)
        self.assertAlmostEqual(out["mean_D"], float(np.mean(R - Rb)), places=12)

    def test_report_numbers_are_present(self):
        out = self.case(0.003, 0.002)
        for k in ("rule", "comparator1_alwayslong_volscaled", "comparator2_buyhold", "avg_exposure_rule", "entries_rule", "counted_days", "calendar_days"):
            self.assertIn(k, out)
        self.assertAlmostEqual(out["avg_exposure_rule"], 0.7, places=12)
        self.assertEqual(out["entries_rule"], 7)


class PreregistrationConsistency(unittest.TestCase):
    """The constants of the evaluator must be the numbers written in the preregistration text."""

    def test_constants_match_the_preregistration(self):
        txt = (REPO / "specs" / "trend-setup" / "PREREG_TREND_STEPS_v1_REG2.md").read_text(encoding="utf-8")
        self.assertIn(f"default_rng({E.SEED})", txt)
        self.assertIn("size=(10000, m)", txt)
        self.assertIn("block length 30 calendar days", txt)
        self.assertIn("**100%**", txt)
        self.assertIn(f"numpy {E.REQUIRED_NUMPY}", txt)
        self.assertEqual((E.COVERAGE_MIN, E.RATIO_MAX, E.BLOCK, E.N_BOOT, E.LOWER_PCT, E.UPPER_PCT), (1.0, 0.6, 30, 10000, 5.0, 95.0))
        self.assertIn("**PASS if < 0.6", txt)
        self.assertIn("5th percentile", txt)


class WorkflowConsistency(unittest.TestCase):
    WF = REPO / ".github" / "workflows"

    def test_every_trend_v1_workflow_pins_the_enforced_numpy(self):
        import re
        for name in ("verify-trend-setup-v1.yml", "run-trend-setup-v1.yml", "run-trend-eval-reg2.yml"):
            txt = (self.WF / name).read_text(encoding="utf-8")
            pins = re.findall(r"numpy==([0-9][0-9A-Za-z.]*)", txt)
            self.assertTrue(pins, name)
            self.assertEqual(set(pins), {E.REQUIRED_NUMPY}, name)

    def test_the_official_workflow_uses_the_committed_inputs_and_no_free_parameter(self):
        txt = (self.WF / "run-trend-eval-reg2.yml").read_text(encoding="utf-8")
        for needle in ("specs/trend-setup/E0_REG2.txt", "specs/trend-setup/D_MIN_REG2.txt", "--d-min-file specs/trend-setup/D_MIN_REG2.txt", "--e0-file specs/trend-setup/E0_REG2.txt", "workflow_dispatch",
                       "sha256sum -c CODE_SHA256_V1.txt", "sha256sum -c CODE_SHA256_EVAL_REG2.txt", "test_evaluate_trend_steps_reg2.py", "test_trendsetup_v1.py"):
            self.assertIn(needle, txt)
        self.assertNotIn("--label", txt, "an official run carries no rehearsal label")
        self.assertNotIn("--d-min ", txt)
        self.assertEqual(E.OFFICIAL_E0.relative_to(REPO).as_posix(), "specs/trend-setup/E0_REG2.txt")
        self.assertEqual(E.OFFICIAL_D_MIN.relative_to(REPO).as_posix(), "specs/trend-setup/D_MIN_REG2.txt")

    def test_the_official_workflow_refuses_to_run_from_any_branch_but_main(self):
        txt = (self.WF / "run-trend-eval-reg2.yml").read_text(encoding="utf-8")
        self.assertIn('"$GITHUB_REF" != "refs/heads/main"', txt)
        self.assertLess(txt.index('"$GITHUB_REF" != "refs/heads/main"'), txt.index("Official evaluation"), "the branch check comes before the evaluation")
        self.assertTrue(E.OFFICIAL_WORKFLOW_REF.endswith("run-trend-eval-reg2.yml@refs/heads/main"))

    def test_the_official_workflow_refuses_to_run_in_any_repository_but_this_one_before_anything_else(self):
        txt = (self.WF / "run-trend-eval-reg2.yml").read_text(encoding="utf-8")
        repo_check = f'"$GITHUB_REPOSITORY" != "{E.OFFICIAL_REPOSITORY}"'
        wf_check = f'"$GITHUB_WORKFLOW_REF" != "{E.OFFICIAL_WORKFLOW_REF}"'
        for needle in (repo_check, wf_check):
            self.assertIn(needle, txt)
            self.assertLess(txt.index(needle), txt.index("actions/checkout"), "the identity checks run before the checkout and before anything is evaluated")
        self.assertEqual(E.OFFICIAL_REPOSITORY, "aminshahsaheb/btc-signal-lab")
        self.assertEqual(E.OFFICIAL_WORKFLOW_REF, "aminshahsaheb/btc-signal-lab/.github/workflows/run-trend-eval-reg2.yml@refs/heads/main")
        self.assertFalse(hasattr(E, "OFFICIAL_WORKFLOW_SUFFIX"), "no suffix comparison is left: a fork's workflow has the same path")

    def test_the_snapshot_workflow_gives_the_table_the_same_e0_and_the_rehearsal_is_labelled(self):
        txt = (self.WF / "run-trend-setup-v1.yml").read_text(encoding="utf-8")
        self.assertIn('E0_ARG="--e0 $(grep', txt)
        self.assertIn("trendsetup_v1.py table", txt)
        self.assertIn("--d-min-file research/trend-setup/REHEARSAL_D_MIN.txt", txt)
        self.assertEqual(txt.count("--label"), 2)
        self.assertNotIn("--d-min 0", txt)

    def test_the_rehearsal_files_parse(self):
        E.parse_e0_file((E.HERE / "REHEARSAL_E0.txt").read_text())
        self.assertEqual(E.parse_d_min_file((E.HERE / "REHEARSAL_D_MIN.txt").read_text()), 0.30)


class Render(unittest.TestCase):
    def test_label_banner_and_core_lines_are_rendered(self):
        R = np.array([0.0, -0.10, 0.02])
        res, e0, end = make_res(R, Rb=R * 0, Rh=np.array([0.0, -0.5, 0.01]))
        out = E.evaluate_step2(res, e0, end, 0.3, False)
        notes = [dict(symbol="C0", status="OK", bars=3, missing_days=0, early_close_dropped=0, last="2024-01-01", sha256="ab")]
        txt = E.render(out, e0, end, notes, "e" * 64, "v" * 64, label="REHEARSAL on a past window: plumbing check, not a result")
        self.assertTrue(txt.startswith("**REHEARSAL on a past window: plumbing check, not a result**"))
        self.assertIn("**status: PASS**", txt)
        self.assertIn("ratio 0.200", txt)
        self.assertIn("official run: False", txt)
        out3 = E.evaluate_step3(*make_res(np.full(60, 0.001), Rb=np.zeros(60), Rh=np.zeros(60)), n_boot=200)
        full = "0123456789abcdef" * 4
        # the official format exists only in the internal formatter that main() calls
        self.assertNotIn("REHEARSAL", E._render_report(out, e0, end, notes, "e" * 64, "v" * 64, "", True))
        txt3 = E._render_report(out3, e0, end, notes, "e" * 64, "v" * 64, "", True)
        txtf = E._render_report(out3, e0, end, [dict(notes[0], sha256=full)], "e" * 64, "v" * 64, "", True)
        self.assertIn("seed 20261201", txt3)
        self.assertIn("sha256 (v1 data hash, full)", txt3)
        self.assertIn(f"| {full} |", txtf, "the evaluator report prints the full 64-hex v1 data digest (fifth review, small improvement)")
        self.assertIn("official run: True", txt3)
        self.assertIn("uncounted days 0: thin", txt3)
        self.assertIn("not independent observations", txt3)


class RenderStatusCannotBeForged(unittest.TestCase):
    """Sixth and seventh review P2: the public formatter must never be able to print `official run: True`, not even inside the official environment; only main() reaches the internal formatter."""

    def setUp(self):
        R = np.array([0.0, -0.10, 0.02])
        res, self.e0, self.end = make_res(R, Rb=R * 0, Rh=np.array([0.0, -0.5, 0.01]))
        self.out = E.evaluate_step2(res, self.e0, self.end, 0.3, False)
        self.notes = [dict(symbol="C0", status="OK", bars=3, missing_days=0, early_close_dropped=0, last="2024-01-01", sha256="ab")]

    def call(self, **kw):
        return E.render(self.out, self.e0, self.end, self.notes, "e" * 64, "v" * 64, **kw)

    def internal(self, label, official):
        return E._render_report(self.out, self.e0, self.end, self.notes, "e" * 64, "v" * 64, label, official)

    def test_the_public_formatter_has_no_official_argument(self):
        import inspect
        self.assertEqual(list(inspect.signature(E.render).parameters), ["out", "e0_ms", "end_ms", "notes", "sha", "v1_sha", "label"])
        for env in ({}, OK_ENV):
            with mock.patch.dict(os.environ, env, clear=True):
                with self.assertRaises(TypeError):
                    self.call(label="REHEARSAL", official=True)
                with self.assertRaises(TypeError):
                    self.call(official=True)

    def test_the_public_formatter_never_says_true_not_even_inside_the_official_environment(self):
        wf = "/.github/workflows/run-trend-eval-reg2.yml@refs/heads/main"
        for env in ({}, OK_ENV, dict(OK_ENV, GITHUB_REPOSITORY=FORK, GITHUB_WORKFLOW_REF=FORK + wf), dict(OK_ENV, GITHUB_REF="refs/heads/research/trend-setup-2026-11-20")):
            with mock.patch.dict(os.environ, env, clear=True):
                txt = self.call(label="REHEARSAL")
                self.assertIn("official run: False", txt, str(env))
                self.assertNotIn("official run: True", txt, str(env))
                self.assertTrue(txt.startswith("**REHEARSAL**"))
                for bad in ("", "   ", None):  # an unlabeled report is refused by the public formatter in every environment, the official one included
                    with self.assertRaises(ValueError, msg=str(env)):
                        self.call(label=bad)
                with self.assertRaises(ValueError):
                    self.call()

    def test_the_internal_formatter_enforces_official_xor_label(self):
        self.assertIn("official run: True", self.internal("", True))
        self.assertIn("official run: False", self.internal("REHEARSAL", False))
        self.assertNotIn("REHEARSAL", self.internal("  ", True))
        for label, official in (("REHEARSAL", True), ("", False), ("   ", False), (None, False)):
            with self.assertRaises(ValueError, msg=f"{label!r} {official}"):
                self.internal(label, official)

    def test_nothing_but_main_calls_the_internal_formatter(self):
        src = (E.HERE / "evaluate_trend_steps_reg2.py").read_text(encoding="utf-8")
        self.assertEqual(src.count("_render_report("), 3, "its definition, the one call in render() (official=False) and the one call in main()")
        self.assertEqual(src.count("official=False)"), 1)
        self.assertEqual(src.count("label=label, official=official)"), 1)


class RenderInconclusive(unittest.TestCase):
    def test_an_inconclusive_report_lists_the_uncounted_days_by_cause_without_failing(self):
        R = np.array([0.0, 0.1, np.nan, 0.0, np.nan, 0.0])
        res, e0, end = make_res(R, Rb=np.where(np.isfinite(R), 0.0, np.nan), Rh=R * 0, thin=(4,))
        notes = [dict(symbol="C0", status="OK", bars=3, missing_days=0, early_close_dropped=0, last="2024-01-01", sha256="ab")]
        for out in (E.evaluate_step2(res, e0, end, 0.3, False), E.evaluate_step3(res, e0, end, n_boot=50)):
            self.assertEqual((out["status"], out["reason"], out["uncounted_days"], out["thin_days"], out["unpriced_days_rule"]), ("INCONCLUSIVE", "coverage", 2, 1, 1))
            txt = E.render(out, e0, end, notes, "e" * 64, "v" * 64, label="REHEARSAL")
            self.assertIn("**status: INCONCLUSIVE** (coverage)", txt)
            self.assertIn("uncounted days 2: thin (fewer than 3 active coins) 1, unpriced for the rule 1", txt)
            self.assertNotIn("| rule (policy A) |", txt)


class FrozenFiles(unittest.TestCase):
    NAMES = ("trendsetup.py", "trendsetup_v1.py", "evaluate_trend_steps_reg2.py", "CODE_SHA256_V1.txt", "CODE_SHA256_EVAL_REG2.txt")

    def copy(self, td):
        for n in self.NAMES:
            (Path(td) / n).write_bytes((E.HERE / n).read_bytes())
        return Path(td)

    def test_the_committed_files_verify_and_return_their_hashes(self):
        got = E.verify_frozen_files()
        self.assertEqual(set(got), {"trendsetup.py", "trendsetup_v1.py", "evaluate_trend_steps_reg2.py"})
        self.assertEqual(got["trendsetup.py"], V.V0_SHA256)

    def test_a_changed_file_or_a_missing_hash_line_is_refused(self):
        for name in ("trendsetup_v1.py", "evaluate_trend_steps_reg2.py", "trendsetup.py"):
            with tempfile.TemporaryDirectory() as td:
                d = self.copy(td)
                (d / name).write_bytes((d / name).read_bytes() + b"\n# changed\n")
                with self.assertRaises(E.FrozenFileError, msg=name):
                    E.verify_frozen_files(d)
        with tempfile.TemporaryDirectory() as td:
            d = self.copy(td)
            lines = [ln for ln in (d / "CODE_SHA256_EVAL_REG2.txt").read_text().splitlines() if "evaluate_trend_steps_reg2.py" not in ln]
            (d / "CODE_SHA256_EVAL_REG2.txt").write_text("\n".join(lines) + "\n")
            with self.assertRaises(E.FrozenFileError):
                E.verify_frozen_files(d)

    def test_v0_that_matches_the_hash_file_but_not_the_pin_is_refused(self):
        with tempfile.TemporaryDirectory() as td:
            d = self.copy(td)
            new = (d / "trendsetup.py").read_bytes() + b"\n# changed\n"
            (d / "trendsetup.py").write_bytes(new)
            import hashlib
            h = hashlib.sha256(new).hexdigest()
            lines = [(f"{h}  trendsetup.py" if ln.endswith("trendsetup.py") else ln) for ln in (d / "CODE_SHA256_V1.txt").read_text().splitlines()]
            (d / "CODE_SHA256_V1.txt").write_text("\n".join(lines) + "\n")
            with self.assertRaises(E.FrozenFileError):
                E.verify_frozen_files(d)


class InputFiles(unittest.TestCase):
    def test_d_min_file_is_one_line_with_a_fraction(self):
        self.assertEqual(E.parse_d_min_file("D_MIN=0.30\n"), 0.30)
        self.assertEqual(E.parse_d_min_file("\nD_MIN=0.3\n\n"), 0.3)
        for bad in ("D_MIN=30\n", "D_MIN=1.0\n", "D_MIN=0.0\n", "D_MIN=0.30\nD_MIN=0.40\n", "", "D_MIN = 0.30\n", "D_MIN=0.30 # note\n", "d_min=0.3\n", "D_MIN=.3\n", "D_MIN=0.30001\n", "D_MIN=-0.3\n"):
            with self.assertRaises(E.E0FileError, msg=repr(bad)):
                E.parse_d_min_file(bad)

    def test_numpy_version_is_enforced(self):
        E.require_numpy(E.REQUIRED_NUMPY)
        for v in ("2.5.2", "2.5.4", "1.26.4", "2.5.3rc1"):
            with self.assertRaises(SystemExit, msg=v):
                E.require_numpy(v)
        self.assertEqual(np.__version__, E.REQUIRED_NUMPY, "the tests themselves must run on the preregistered numpy")


OK_ENV = dict(GITHUB_ACTIONS="true", GITHUB_REPOSITORY="aminshahsaheb/btc-signal-lab", GITHUB_REF="refs/heads/main",
              GITHUB_WORKFLOW_REF="aminshahsaheb/btc-signal-lab/.github/workflows/run-trend-eval-reg2.yml@refs/heads/main")
FORK = "someoneelse/btc-signal-lab"


class OfficialContext(unittest.TestCase):
    def test_only_the_official_workflow_on_main_is_official(self):
        self.assertTrue(E.is_official_context(OK_ENV))
        wf = "/.github/workflows/run-trend-eval-reg2.yml"
        bad = [{}, {k: v for k, v in OK_ENV.items() if k != "GITHUB_ACTIONS"}, dict(OK_ENV, GITHUB_ACTIONS="false"), dict(OK_ENV, GITHUB_REF="refs/heads/research/trend-setup-2026-11-20"),
               dict(OK_ENV, GITHUB_REF="refs/tags/v1"), dict(OK_ENV, GITHUB_REF="refs/heads/main2"), {k: v for k, v in OK_ENV.items() if k != "GITHUB_WORKFLOW_REF"},
               dict(OK_ENV, GITHUB_WORKFLOW_REF=OK_ENV["GITHUB_REPOSITORY"] + "/.github/workflows/verify-trend-setup-v1.yml@refs/heads/main"),
               dict(OK_ENV, GITHUB_WORKFLOW_REF=OK_ENV["GITHUB_REPOSITORY"] + wf + "@refs/heads/other"),
               dict(OK_ENV, GITHUB_WORKFLOW_REF=OK_ENV["GITHUB_REPOSITORY"] + wf + "@refs/pull/45/merge")]
        for env in bad:
            self.assertFalse(E.is_official_context(env), str(env))

    def test_a_run_in_another_repository_is_never_official(self):
        """Fifth review, P1: a fork can run a workflow with the same file name on its own main, so the branch and the workflow suffix are not enough."""
        wf = "/.github/workflows/run-trend-eval-reg2.yml@refs/heads/main"
        for env in (dict(OK_ENV, GITHUB_REPOSITORY=FORK),                                                          # wrong repository, everything else right
                    dict(OK_ENV, GITHUB_WORKFLOW_REF=FORK + wf),                                                   # wrong owner in the workflow reference, repository variable right
                    dict(OK_ENV, GITHUB_REPOSITORY=FORK, GITHUB_WORKFLOW_REF=FORK + wf),                           # a complete fork run on the fork's own main
                    {k: v for k, v in OK_ENV.items() if k != "GITHUB_REPOSITORY"},                                 # no repository variable at all
                    dict(OK_ENV, GITHUB_REPOSITORY="aminshahsaheb/other-repo"), dict(OK_ENV, GITHUB_REPOSITORY="aminshahsaheb/btc-signal-lab-fork"),
                    dict(OK_ENV, GITHUB_REPOSITORY="Aminshahsaheb/btc-signal-lab"), dict(OK_ENV, GITHUB_REPOSITORY="aminshahsaheb/btc-signal-lab "),
                    dict(OK_ENV, GITHUB_WORKFLOW_REF="evil/" + OK_ENV["GITHUB_WORKFLOW_REF"]),                   # the old suffix check would have accepted this
                    dict(OK_ENV, GITHUB_WORKFLOW_REF=OK_ENV["GITHUB_WORKFLOW_REF"] + "x"),
                    dict(OK_ENV, GITHUB_WORKFLOW_REF="Aminshahsaheb/btc-signal-lab" + wf)):
            self.assertFalse(E.is_official_context(env), str(env))

    def test_a_local_environment_is_not_official(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            self.assertFalse(E.is_official_context())


class RegisteredDMin(unittest.TestCase):
    def test_the_registered_number_is_read_from_exactly_one_line(self):
        self.assertEqual(E.registered_d_min("x\nD_MIN_REGISTERED=0.30\ny\n"), 0.30)
        self.assertIsNone(E.registered_d_min("D_MIN_REGISTERED=OPEN\n"))
        for bad in ("", "D_MIN_REGISTERED=0.30\nD_MIN_REGISTERED=0.30\n", "D_MIN_REGISTERED=0.30 # note\n", "  D_MIN_REGISTERED=0.30\n"):
            with self.assertRaises(E.E0FileError, msg=repr(bad)):
                E.registered_d_min(bad)
        for none in ("D_MIN_REGISTERED=1.0\n", "D_MIN_REGISTERED=0.0\n", "D_MIN_REGISTERED=30\n", "D_MIN_REGISTERED=0.30001\n"):
            self.assertIsNone(E.registered_d_min(none), none)

    def test_the_committed_preregistration_has_one_line_and_matches_a_committed_d_min_file(self):
        txt = E.PREREG.read_text(encoding="utf-8")
        reg = E.registered_d_min(txt)  # raises unless exactly one line
        if E.OFFICIAL_D_MIN.exists():
            self.assertEqual(E.parse_d_min_file(E.OFFICIAL_D_MIN.read_text()), reg, "D_MIN_REG2.txt and the preregistration must state the same number")
        else:
            self.assertIsNone(reg, "no D_MIN_REG2.txt yet: the preregistration must still say OPEN")


class FullUniverse(unittest.TestCase):
    def test_the_fixed_universe_is_26_coins(self):
        self.assertEqual(len(T.UNIVERSE), 26)
        self.assertEqual(len(set(T.UNIVERSE)), 26)

    def test_a_complete_universe_passes_and_any_missing_coin_stops_the_evaluation(self):
        datas = {s: {} for s in T.UNIVERSE}
        notes = [dict(symbol=s, status="OK") for s in T.UNIVERSE]
        E.require_full_universe(datas, notes)
        for drop in (T.UNIVERSE[0], T.UNIVERSE[13], T.UNIVERSE[-1]):
            part = {s: v for s, v in datas.items() if s != drop}
            n2 = [dict(symbol=s, status="EXCLUDED", reason="missing_days=9") if s == drop else dict(symbol=s, status="OK") for s in T.UNIVERSE]
            with self.assertRaises(E.UniverseError) as cm:
                E.require_full_universe(part, n2)
            self.assertIn(drop, str(cm.exception))
            self.assertIn("missing_days=9", str(cm.exception))
        with self.assertRaises(E.UniverseError):
            E.require_full_universe({s: {} for s in T.UNIVERSE[:8]}, [])

    def test_main_stops_before_any_return_is_computed_when_a_coin_was_excluded(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td) / "D.txt"
            d.write_text("D_MIN=0.30\n")
            part = {s: {} for s in T.UNIVERSE[:25]}
            notes = [dict(symbol=s, status="OK") for s in T.UNIVERSE[:25]] + [dict(symbol=T.UNIVERSE[25], status="EXCLUDED", reason="boom")]
            with mock.patch.object(V, "load_universe_v1", return_value=(part, notes)), mock.patch.object(V, "paper_track", side_effect=AssertionError("must not run")):
                for argv in (["x", "step3", "--e0-file", str(E.HERE / "REHEARSAL_E0.txt"), "--label", "rehearsal"],
                             ["x", "step2", "--e0-file", str(E.HERE / "REHEARSAL_E0.txt"), "--window", "12", "--d-min-file", str(d), "--label", "rehearsal"]):
                    with self.assertRaises(SystemExit) as cm:
                        E.main(argv)
                    self.assertIn("fixed universe is incomplete", str(cm.exception))
                    self.assertIn(T.UNIVERSE[25], str(cm.exception))


class Cli(unittest.TestCase):
    E0_FUTURE = "E0=2099-01-01T00:00:00Z\nSTEP2_END_12M=2100-01-01T00:00:00Z\nSTEP2_END_24M=2101-01-01T00:00:00Z\nSTEP3_END=2102-01-01T00:00:00Z\n"

    def files(self, td):
        p, d = Path(td) / "E0_REG2.txt", Path(td) / "D_MIN_REG2.txt"
        p.write_text(self.E0_FUTURE, encoding="utf-8")
        d.write_text("D_MIN=0.30\n", encoding="utf-8")
        return p, d

    def test_an_incomplete_window_is_refused_without_network(self):
        with tempfile.TemporaryDirectory() as td:
            p, d = self.files(td)
            for argv in (["x", "step3", "--e0-file", str(p), "--label", "rehearsal"], ["x", "step2", "--e0-file", str(p), "--window", "12", "--d-min-file", str(d), "--label", "rehearsal"]):
                with self.assertRaises(SystemExit) as cm:
                    E.main(argv)
                self.assertIn("not complete", str(cm.exception))

    def test_a_run_on_another_file_without_a_label_is_refused_before_any_data_is_read(self):
        with tempfile.TemporaryDirectory() as td:
            p, d = self.files(td)
            for argv in (["x", "step3", "--e0-file", str(p)], ["x", "step2", "--e0-file", str(p), "--window", "12", "--d-min-file", str(d)], ["x", "step3", "--e0-file", str(p), "--label", "  "]):
                with self.assertRaises(SystemExit) as cm:
                    E.main(argv)
                self.assertIn("--label", str(cm.exception))
            # the official E0 file with a rehearsal D_min file is not an official step 2 run either
            with self.assertRaises(SystemExit) as cm:
                E.main(["x", "step2", "--e0-file", str(E.OFFICIAL_E0), "--window", "12", "--d-min-file", str(d)])
            self.assertIn("--label", str(cm.exception))

    def official_files(self, td):
        p, d = self.files(td)
        prereg = Path(td) / "PREREG.md"
        prereg.write_text("x\nD_MIN_REGISTERED=0.30\ny\n")
        return p, d, prereg

    def test_the_official_paths_outside_the_official_context_are_a_rehearsal_and_need_a_label(self):
        with tempfile.TemporaryDirectory() as td:
            p, d, prereg = self.official_files(td)
            with mock.patch.object(E, "OFFICIAL_E0", p.resolve()), mock.patch.object(E, "OFFICIAL_D_MIN", d.resolve()):
                for env in ({}, dict(OK_ENV, GITHUB_REF="refs/heads/research/trend-setup-2026-11-20"), dict(OK_ENV, GITHUB_WORKFLOW_REF="a/b/.github/workflows/other.yml@refs/heads/main"),
                            dict(OK_ENV, GITHUB_REPOSITORY=FORK, GITHUB_WORKFLOW_REF=FORK + "/.github/workflows/run-trend-eval-reg2.yml@refs/heads/main")):  # the last one is a complete run in a fork's main
                    with mock.patch.dict(os.environ, env, clear=True):
                        for argv in (["x", "step3", "--e0-file", str(p)], ["x", "step2", "--e0-file", str(p), "--window", "12", "--d-min-file", str(d)]):
                            with self.assertRaises(SystemExit) as cm:
                                E.main(argv)
                            self.assertIn("--label", str(cm.exception), str(env))
                    with mock.patch.dict(os.environ, env, clear=True):  # with a label it is accepted as a rehearsal (and stops later because the window is in the future)
                        with self.assertRaises(SystemExit) as cm:
                            E.main(["x", "step3", "--e0-file", str(p), "--label", "rehearsal"])
                        self.assertIn("not complete", str(cm.exception))

    def test_main_writes_the_same_official_status_to_the_report_and_the_json(self):
        """End to end with a fake loader: the status comes only from the validated path, and the markdown and the json agree."""
        out3 = E.evaluate_step3(*make_res(np.full(60, 0.001), Rb=np.zeros(60), Rh=np.zeros(60)), n_boot=200)
        datas = {s: {} for s in T.UNIVERSE}
        notes = [dict(symbol=s, status="OK", bars=1, missing_days=0, early_close_dropped=0, last="2024-01-01", sha256="ab" * 32) for s in T.UNIVERSE]
        past = (E.HERE / "REHEARSAL_E0.txt").read_text(encoding="utf-8")
        fork_env = dict(OK_ENV, GITHUB_REPOSITORY=FORK, GITHUB_WORKFLOW_REF=FORK + "/.github/workflows/run-trend-eval-reg2.yml@refs/heads/main")
        with tempfile.TemporaryDirectory() as td:
            p, d, prereg = self.official_files(td)
            p.write_text(past, encoding="utf-8")
            other = Path(td) / "other_E0.txt"
            other.write_text(past, encoding="utf-8")
            cases = ((OK_ENV, p, [], True), (OK_ENV, other, ["--label", "REHEARSAL"], False), (fork_env, p, ["--label", "REHEARSAL"], False), ({}, p, ["--label", "REHEARSAL"], False), ({}, other, ["--label", "REHEARSAL"], False))
            with mock.patch.object(E, "OFFICIAL_E0", p.resolve()), mock.patch.object(E, "OFFICIAL_D_MIN", d.resolve()), mock.patch.object(E, "PREREG", prereg), \
                    mock.patch.object(V, "load_universe_v1", return_value=(datas, notes)), mock.patch.object(V, "paper_track", return_value={}), \
                    mock.patch.object(E, "evaluate_step3", side_effect=lambda *a, **k: dict(out3)):
                for i, (env, e0file, extra, want) in enumerate(cases):
                    outdir = Path(td) / f"out{i}"
                    with mock.patch.dict(os.environ, env, clear=True), contextlib.redirect_stdout(io.StringIO()):
                        E.main(["x", "step3", "--e0-file", str(e0file), "--out", str(outdir)] + extra)
                    md = (outdir / "eval_step3.md").read_text(encoding="utf-8")
                    js = json.loads((outdir / "eval_step3.json").read_text(encoding="utf-8"))
                    self.assertEqual(js["official"], want, str(i))
                    self.assertIn(f"official run: {want}", md, str(i))
                    self.assertNotIn(f"official run: {not want}", md, str(i))
                    self.assertEqual(md.startswith("**REHEARSAL**"), not want, str(i))

    def test_an_official_run_needs_no_label_and_refuses_one(self):
        with tempfile.TemporaryDirectory() as td:
            p, d, prereg = self.official_files(td)
            with mock.patch.object(E, "OFFICIAL_E0", p.resolve()), mock.patch.object(E, "OFFICIAL_D_MIN", d.resolve()), mock.patch.object(E, "PREREG", prereg), \
                    mock.patch.dict(os.environ, OK_ENV, clear=True):
                with self.assertRaises(SystemExit) as cm:
                    E.main(["x", "step3", "--e0-file", str(p)])
                self.assertIn("not complete", str(cm.exception))
                with self.assertRaises(SystemExit) as cm:
                    E.main(["x", "step3", "--e0-file", str(p), "--label", "REHEARSAL"])
                self.assertIn("official run carries no --label", str(cm.exception))
                with self.assertRaises(SystemExit) as cm:
                    E.main(["x", "step2", "--e0-file", str(p), "--window", "12", "--d-min-file", str(d)])
                self.assertIn("not complete", str(cm.exception))

    def test_the_official_context_with_a_rehearsal_d_min_file_is_still_a_rehearsal(self):
        with tempfile.TemporaryDirectory() as td:
            p, d, prereg = self.official_files(td)
            other = Path(td) / "other_D.txt"
            other.write_text("D_MIN=0.30\n")
            with mock.patch.object(E, "OFFICIAL_E0", p.resolve()), mock.patch.object(E, "OFFICIAL_D_MIN", d.resolve()), mock.patch.object(E, "PREREG", prereg), \
                    mock.patch.dict(os.environ, OK_ENV, clear=True):
                with self.assertRaises(SystemExit) as cm:
                    E.main(["x", "step2", "--e0-file", str(p), "--window", "12", "--d-min-file", str(other)])
                self.assertIn("--label", str(cm.exception))

    def test_an_official_step2_needs_d_min_file_to_equal_the_registered_number(self):
        with tempfile.TemporaryDirectory() as td:
            p, d, prereg = self.official_files(td)
            argv = ["x", "step2", "--e0-file", str(p), "--window", "12", "--d-min-file", str(d)]
            for text, expect in (("D_MIN_REGISTERED=0.40\n", "does not equal"), ("D_MIN_REGISTERED=OPEN\n", "OPEN"), ("nothing\n", "preregistration check failed"), ("D_MIN_REGISTERED=0.30\nD_MIN_REGISTERED=0.30\n", "preregistration check failed")):
                prereg.write_text(text)
                with mock.patch.object(E, "OFFICIAL_E0", p.resolve()), mock.patch.object(E, "OFFICIAL_D_MIN", d.resolve()), mock.patch.object(E, "PREREG", prereg), mock.patch.dict(os.environ, OK_ENV, clear=True):
                    with self.assertRaises(SystemExit) as cm:
                        E.main(argv)
                    self.assertIn(expect, str(cm.exception), text)

    def test_unknown_repeated_and_missing_options_are_refused(self):
        """Each case carries --label (except where the label is the point), so the only thing that can refuse it is the option check itself, and the reason is asserted."""
        with tempfile.TemporaryDirectory() as td:
            p, d = self.files(td)
            lab = ["--label", "r"]
            bad = ((["x", "step3", "--e0-file", str(p), "--window", "12"] + lab, "each once"),
                   (["x", "step3", "--e0-file", str(p), "--e0-file", str(p)] + lab, "each once"),
                   (["x", "step3"] + lab, "--e0-file is required"),
                   (["x", "step9", "--e0-file", str(p)] + lab, "usage"),
                   (["x", "step3", "--e0-file", str(p), "--label"], "every option needs a value"),
                   (["x", "step2", "--e0-file", str(p), "--d-min", "0.3", "--window", "12"] + lab, "each once"),
                   (["x", "step2", "--e0-file", str(p), "--window", "12", "--window", "24", "--d-min-file", str(d)] + lab, "each once"),
                   (["x"], "usage"))
            for argv, why in bad:
                with self.assertRaises(SystemExit, msg=str(argv)) as cm:
                    E.main(argv)
                self.assertIn(why, str(cm.exception), str(argv))

    def test_step2_needs_window_and_a_d_min_file_and_a_bad_file_is_refused(self):
        with tempfile.TemporaryDirectory() as td:
            p, d = self.files(td)
            for argv in (["x", "step2", "--e0-file", str(p), "--label", "r"], ["x", "step2", "--e0-file", str(p), "--d-min-file", str(d), "--label", "r"], ["x", "step2", "--e0-file", str(p), "--window", "12", "--label", "r"]):
                with self.assertRaises(SystemExit):
                    E.main(argv)
            bad = Path(td) / "bad.txt"
            bad.write_text("E0=2026-12-03\n", encoding="utf-8")
            with self.assertRaises(SystemExit) as cm:
                E.main(["x", "step3", "--e0-file", str(bad), "--label", "r"])
            self.assertIn("input file check failed", str(cm.exception))
            bad_d = Path(td) / "bad_d.txt"
            bad_d.write_text("D_MIN=30\n", encoding="utf-8")
            with self.assertRaises(SystemExit) as cm:
                E.main(["x", "step2", "--e0-file", str(p), "--window", "12", "--d-min-file", str(bad_d), "--label", "r"])
            self.assertIn("input file check failed", str(cm.exception))

    def test_a_wrong_numpy_or_a_changed_frozen_file_stops_before_anything_else(self):
        with tempfile.TemporaryDirectory() as td:
            p, d = self.files(td)
            argv = ["x", "step3", "--e0-file", str(p), "--label", "r"]
            with mock.patch.object(E, "REQUIRED_NUMPY", "0.0.0"):
                with self.assertRaises(SystemExit) as cm:
                    E.main(argv)
                self.assertIn("numpy", str(cm.exception))
            with mock.patch.object(E, "verify_frozen_files", side_effect=E.FrozenFileError("x")):
                with self.assertRaises(SystemExit) as cm:
                    E.main(argv)
                self.assertIn("frozen file check failed", str(cm.exception))
            with mock.patch.object(V, "check_v0_pin", side_effect=V.PinError("x")):
                with self.assertRaises(V.PinError):
                    E.main(argv)


if __name__ == "__main__":
    unittest.main(verbosity=1)
