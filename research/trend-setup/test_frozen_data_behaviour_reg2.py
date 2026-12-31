"""Characterisation tests of FROZEN behaviour that the frozen tests do not cover (version reg2-frozen-behaviour-tests-1): the data-integrity cases DI-1 to DI-10 of the loader and the comparator-2
cases CMP-1 to CMP-8 of paper_track (docs/reviews/TREND_V1_REG2_FINAL_PLAN.md, sections 13.2A and 13.2B). Each test passes on the frozen code as it is; none expects a change. Synthetic data, no network,
no market data. Same author as the plan: NOT independent evidence.

Run: python -I -B research/trend-setup/test_frozen_data_behaviour_reg2.py"""
import io
import json
import sys
import tempfile
import unittest
import urllib.request
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import evaluate_trend_steps_reg2 as E  # noqa: E402  (identity copy of the frozen evaluator: require_full_universe, window, main)
import trendsetup as T  # noqa: E402
import trendsetup_v1 as V  # noqa: E402

VERSION = "reg2-frozen-behaviour-tests-1"
DAY = T.DAY_MS
BASE = 1_700_000_000_000 // DAY * DAY  # synthetic start, 00:00 UTC
C = T.C_SIDE
COINS = tuple(f"S{i}USDT" for i in range(9))


def series(n, ret, symbol="X"):
    """Daily bars from a return vector (open = previous close)."""
    c = 100.0 * np.cumprod(1.0 + ret[:n])
    o = np.r_[c[0], c[:-1]]
    return dict(symbol=symbol, t=BASE + DAY * np.arange(n, dtype=np.int64), o=o, h=np.maximum(o, c) * 1.001, l=np.minimum(o, c) * 0.999, c=c)


def uptrend(n, seed, drift=0.01, noise=0.001):
    return drift + noise * np.random.default_rng(seed).standard_normal(n)


def rows_of(d):
    return [[int(d["t"][i]), str(d["o"][i]), str(d["h"][i]), str(d["l"][i]), str(d["c"][i]), "1", int(d["t"][i]) + DAY - 1] for i in range(len(d["t"]))]


def fake_http(rows_by_symbol):
    def get(url):
        symbol = url.split("symbol=")[1].split("&")[0]
        first, last = int(url.split("startTime=")[1].split("&")[0]), int(url.split("endTime=")[1].split("&")[0])
        rows = rows_by_symbol[symbol]
        return json.dumps([r for r in rows if not r or not isinstance(r[0], int) or first <= r[0] <= last][:1000])

    return get


def universe(n=40):
    return {s: rows_of(series(n, uptrend(n, 100 + i))) for i, s in enumerate(COINS)}


def load(rows_by_symbol, n=40):
    return V.load_universe_v1(BASE + n * DAY, http_get=fake_http(rows_by_symbol), sleep=lambda s: None, symbols=tuple(rows_by_symbol))


class DI(unittest.TestCase):
    BAD = "S4USDT"

    def assert_excluded(self, rows_by_symbol, reason, n=40):
        datas, notes = load(rows_by_symbol, n)
        self.assertNotIn(self.BAD, datas)
        self.assertEqual(len(datas), len(COINS) - 1, "only the bad coin is excluded")
        note = next(x for x in notes if x["symbol"] == self.BAD)
        self.assertEqual(note["status"], "EXCLUDED")
        self.assertIn(reason, note["reason"])
        with self.assertRaises(E.UniverseError) as raised:  # and the evaluation stops before any return is computed
            E.require_full_universe(datas, notes, symbols=COINS)
        self.assertIn(reason, str(raised.exception))

    def changed(self, edit, n=40):
        by = universe(n)
        edit(by[self.BAD])
        return by

    def test_duplicate_candle_is_a_data_error_and_the_coin_is_excluded(self):
        self.assert_excluded(self.changed(lambda rows: rows.insert(11, list(rows[10]))), "duplicate, unordered or non-daily timestamps")

    def test_unordered_candles_are_a_data_error_and_the_coin_is_excluded(self):
        def swap(rows):
            rows[10], rows[11] = rows[11], rows[10]

        self.assert_excluded(self.changed(swap), "duplicate, unordered or non-daily timestamps")

    def test_off_boundary_kept_bar_is_a_data_error(self):
        def shift_last(rows):  # open and close shifted together, so the close-time rule keeps the bar
            rows[-1][0] += 3_600_000
            rows[-1][6] += 3_600_000

        self.assert_excluded(self.changed(shift_last), "duplicate, unordered or non-daily timestamps")

    def test_off_boundary_open_with_an_ordinary_close_leaves_a_missing_day(self):
        def shift_open(rows):
            rows[20][0] += 3_600_000

        datas, notes = load(self.changed(shift_open))
        d = datas[self.BAD]
        self.assertEqual((d["missing_days"], d["open_only"], len(d["t"])), (1, {}, 39))
        self.assertNotIn(BASE + 20 * DAY, [int(x) for x in d["t"]])
        E.require_full_universe(datas, notes, symbols=COINS)

    def test_non_numeric_open_of_a_kept_bar_is_a_data_error(self):
        for value in ("abc", None, ""):
            with self.subTest(value=value):
                self.assert_excluded(self.changed(lambda rows: rows[10].__setitem__(1, value)), "malformed row")

    def test_zero_or_negative_price_of_a_kept_bar_is_a_data_error(self):
        for field, name in ((1, "open"), (2, "high"), (3, "low"), (4, "close")):
            for value in (0, -1, "0", "-2.5"):
                with self.subTest(field=name, value=value):
                    self.assert_excluded(self.changed(lambda rows: rows[10].__setitem__(field, value)), "non-positive or non-finite price")

    def test_nan_or_infinite_price_of_a_kept_bar_is_a_data_error(self):
        for field, name in ((1, "open"), (2, "high"), (3, "low"), (4, "close")):
            for value in (float("nan"), float("inf"), float("-inf"), "nan", "inf", "-inf"):
                with self.subTest(field=name, value=value):
                    self.assert_excluded(self.changed(lambda rows: rows[10].__setitem__(field, value)), "non-positive or non-finite price")

    # DI-7 (malformed close time) is covered by the frozen test CloseTime.test_malformed_close_time_is_a_data_error in test_trendsetup_v1.py.

    def test_a_retained_open_that_is_infinite_or_not_a_number_stays_unpriced(self):
        t = BASE + 5 * DAY
        for value in (float("inf"), float("-inf"), "inf", "abc", None, ""):
            with self.subTest(value=value):
                rows = [[t, value, "1", "1", "1", "1", t + 10]]
                _, dropped = V.split_early_close("X", rows)
                self.assertEqual(dropped, [t])
                self.assertEqual(V.early_close_opens(rows, dropped, set()), {})

    def test_a_non_numeric_open_time_aborts_without_a_verdict_and_is_not_caught(self):
        cases = (("abc", ValueError), (None, TypeError))
        for value, error in cases:
            with self.subTest(value=value):
                with self.assertRaises(error):
                    load(self.changed(lambda rows: rows[10].__setitem__(0, value)))
        with self.subTest(value="a row without any field"):
            with self.assertRaises(IndexError):
                load(self.changed(lambda rows: rows.__setitem__(10, [])))
        rows_by_symbol = {s: rows_of(series(40, uptrend(40, i), s)) for i, s in enumerate(T.UNIVERSE)}
        rows_by_symbol["XRPUSDT"][10][0] = "abc"
        serve = fake_http(rows_by_symbol)
        with tempfile.TemporaryDirectory() as td:
            e0 = Path(td) / "synthetic_e0.txt"
            e0.write_text("E0=2019-06-01T09:30:00Z\nSTEP2_END_12M=2020-06-01T00:00:00Z\nSTEP2_END_24M=2021-06-01T00:00:00Z\nSTEP3_END=2022-06-01T00:00:00Z\n")
            out = Path(td) / "out"
            with mock.patch.object(urllib.request, "urlopen", lambda req, timeout=None: io.BytesIO(serve(req.full_url).encode())):
                with self.assertRaises(ValueError), redirect_stdout(io.StringIO()):
                    E.main(["x", "step3", "--e0-file", str(e0), "--out", str(out), "--label", "synthetic"])
            self.assertFalse(out.exists(), "no output file")

    def test_more_than_five_missing_days_exclude_the_coin_and_exactly_five_do_not(self):
        def drop(count):
            def edit(rows):
                del rows[10:10 + count]

            return edit

        datas, _ = load(self.changed(drop(T.MAX_MISSING_DAYS)))
        self.assertEqual((datas[self.BAD]["missing_days"], len(datas)), (5, len(COINS)))
        self.assert_excluded(self.changed(drop(T.MAX_MISSING_DAYS + 1)), "missing_days=6")


# ----------------------------------------------------------------------------- comparator 2
N = 300
E0 = BASE + 280 * DAY  # first eligible day: grid index 281


def skip(d, indices):
    keep = np.ones(len(d["t"]), bool)
    keep[list(indices)] = False
    return dict(d, t=d["t"][keep], o=d["o"][keep], h=d["h"][keep], l=d["l"][keep], c=d["c"][keep])


def carried_opens(d, days):
    """Independent forward fill of a coin's observed opens (kept bars and retained opens of dropped bars) over the grid days."""
    observed = {int(t): float(o) for t, o in zip(d["t"], d["o"])}
    observed.update({int(t): float(o) for t, o in d.get("open_only", {}).items()})
    out, last = [], float("nan")
    for day in days:
        last = observed.get(int(day), last)
        out.append(last)
    return out


def expected_rh(datas, res, hold, end=None):
    """Raw equal-weight buy-and-hold written out independently: no rebalancing, entry cost on the first day only."""
    days, first = res["t"], res["first"]
    filled = [carried_opens(datas[s], days) for s in hold]
    value = lambda j: sum(f[j] / f[first] for f in filled) / len(filled)
    out = np.full(len(days), np.nan)
    for j in range(first, len(days) - 1):
        if end is not None and days[j] >= end:
            break
        r = value(j + 1) / value(j) - 1.0
        out[j] = (1.0 + r) * (1.0 - C) - 1.0 if j == first else r
    return out


def total(x):
    return float(np.prod(1.0 + x[np.isfinite(x)]))


class CMP(unittest.TestCase):
    def assert_same(self, got, want):
        np.testing.assert_array_equal(np.isfinite(got), np.isfinite(want))
        np.testing.assert_allclose(got[np.isfinite(want)], want[np.isfinite(want)], rtol=0, atol=1e-12)

    def three(self, gap=(285, 286, 287)):
        full = {"A": series(N, np.zeros(N), "A"), "B": series(N, uptrend(N, 1), "B"), "C": series(N, np.zeros(N), "C")}  # only B moves
        return full, dict(full, B=skip(full["B"], gap))

    def test_cmp1_an_internal_gap_is_carried_at_the_last_observed_open(self):
        full, datas = self.three()
        res = V.paper_track(datas, E0)
        self.assert_same(res["Rh"], expected_rh(datas, res, ("A", "B", "C")))
        filled = carried_opens(datas["B"], res["t"])
        self.assertEqual([filled[j] for j in (285, 286, 287)], [float(full["B"]["o"][284])] * 3)
        for j in (284, 285, 286):  # both ends of the interval carried: B adds nothing, and A and C are flat
            self.assertEqual(float(res["Rh"][j]), 0.0)

    def test_cmp2_the_whole_change_falls_into_the_day_of_the_resumed_open(self):
        full, datas = self.three()
        gapped, whole = V.paper_track(datas, E0), V.paper_track(full, E0)
        o = full["B"]["o"]
        value = lambda j, b: (2.0 + b / o[281]) / 3.0  # A and C stay at 1
        self.assertAlmostEqual(float(gapped["Rh"][287]), value(288, o[288]) / value(287, o[284]) - 1.0, delta=1e-12)
        self.assertGreater(float(gapped["Rh"][287]), float(whole["Rh"][287]))
        self.assertAlmostEqual(float(np.prod(1.0 + gapped["Rh"][284:288])), float(np.prod(1.0 + whole["Rh"][284:288])), delta=1e-12)

    def test_cmp3_a_coin_whose_data_ends_is_carried_without_return_or_exit_cost(self):
        datas = {"A": series(N, uptrend(N, 2), "A"), "B": series(290, uptrend(N, 3), "B"), "C": series(N, np.zeros(N), "C")}
        for end in (None, BASE + 295 * DAY):
            with self.subTest(end=end):
                res = V.paper_track(datas, E0, end_ms=end)
                want = expected_rh(datas, res, ("A", "B", "C"), end)
                self.assert_same(res["Rh"], want)
                last = 295 if end else N - 1
                self.assertEqual(int(np.isfinite(res["Rh"]).sum()), last - res["first"])
                o = {s: carried_opens(datas[s], res["t"]) for s in datas}
                expected = (1.0 - C) * sum(o[s][last] / o[s][res["first"]] for s in "ABC") / 3
                self.assertAlmostEqual(total(res["Rh"]), expected, delta=1e-12)
                self.assertEqual(o["B"][last], float(datas["B"]["o"][289]), "B stays at its last observed open")

    def test_cmp4_a_missing_open_on_the_first_eligible_day_uses_the_carried_earlier_open(self):
        full = {"A": series(N, uptrend(N, 4), "A"), "B": series(N, uptrend(N, 5), "B"), "C": series(N, uptrend(N, 6), "C")}
        datas = dict(full, B=skip(full["B"], (281,)))
        res = V.paper_track(datas, E0)
        self.assertEqual(res["first"], 281)
        self.assertEqual(carried_opens(datas["B"], res["t"])[281], float(full["B"]["o"][280]))
        self.assert_same(res["Rh"], expected_rh(datas, res, ("A", "B", "C")))
        o = full
        first_day = (o["A"]["o"][282] / o["A"]["o"][281] + o["B"]["o"][282] / o["B"]["o"][280] + o["C"]["o"][282] / o["C"]["o"][281]) / 3
        self.assertAlmostEqual(float(res["Rh"][281]), first_day * (1.0 - C) - 1.0, delta=1e-12)

    def test_cmp5_comparator_2_never_makes_a_day_uncounted_while_the_other_two_series_stay_strict(self):
        full = {s: series(N, uptrend(N, 7 + i), s) for i, s in enumerate("ABCD")}
        datas = dict(full, B=skip(full["B"], (285, 286, 287)))
        end = BASE + 297 * DAY
        res = V.paper_track(datas, E0, end_ms=end)
        self.assert_same(res["Rh"], expected_rh(datas, res, tuple("ABCD"), end))
        days = np.arange(res["first"], 297)
        self.assertTrue(np.isfinite(res["Rh"][days]).all())
        for series_name, flag in (("R", "unpriced"), ("Rb", "unpriced_comp1")):
            self.assertEqual(list(np.flatnonzero(res[flag])), [284, 285], "held, with a missing open at j+1 (284) and at j (285)")
            self.assertTrue(np.isnan(res[series_name][[284, 285]]).all())
            self.assertTrue(np.isfinite(res[series_name][[283, 286]]).all())
        w = E.window(res, E0, end)
        self.assertEqual((w["comparator2_missing_days"], w["unpriced_days"], w["unpriced_days_comp1"]), (0, 2, 2))

    def test_cmp6_an_empty_hold_set_leaves_comparator_2_undefined_on_every_day(self):
        datas = {s: series(N, uptrend(N, 11 + i), s) for i, s in enumerate("ABC")}
        e0, end = BASE + 100 * DAY, BASE + 150 * DAY  # long before any coin is ready
        res = V.paper_track(datas, e0, end_ms=end)
        self.assertTrue(np.isnan(res["Rh"]).all())
        w = E.window(res, e0, end)
        self.assertEqual((w["L"], w["comparator2_missing_days"]), (49, 49))

    def test_cmp7_the_only_cost_is_the_entry_cost(self):
        full = {"A": series(N, uptrend(N, 14, 0.004, 0.02), "A"), "B": series(N, uptrend(N, 15, 0.012, 0.02), "B"), "C": series(292, uptrend(N, 16, -0.003, 0.03), "C")}
        datas = dict(full, B=skip(full["B"], (285, 286, 287)))  # internal gap, resumed open, terminal carry
        res = V.paper_track(datas, E0)
        first = res["first"]
        self.assert_same(res["Rh"], expected_rh(datas, res, ("A", "B", "C")))
        o = {s: carried_opens(datas[s], res["t"]) for s in datas}
        ratios = [o[s][N - 1] / o[s][first] for s in "ABC"]
        self.assertAlmostEqual(total(res["Rh"]), (1.0 - C) * sum(ratios) / 3, delta=1e-12)
        daily = np.array([[o[s][j + 1] / o[s][j] - 1.0 for s in "ABC"] for j in range(first, N - 1)])
        rebalanced = float(np.prod(1.0 + daily.mean(axis=1))) * (1.0 - C)
        self.assertGreater(abs(rebalanced - total(res["Rh"])), 1e-6, "the fixture distinguishes holding from rebalancing")

    def test_cmp8_the_retained_open_of_a_dropped_bar_is_an_observed_open(self):
        full = {s: series(N, uptrend(N, 17 + i, 0.006, 0.02), s) for i, s in enumerate("ABC")}
        rows = {s: rows_of(d) for s, d in full.items()}
        rows["B"][286][6] = rows["B"][286][0] + 10  # closed early: dropped by the close-time rule, its open retained
        datas = {s: V.fetch_klines_v1(s, http_get=fake_http(rows), sleep=lambda x: None, start_ms=BASE, end_ms=BASE + N * DAY) for s in "ABC"}
        self.assertEqual(list(datas["B"]["open_only"]), [BASE + 286 * DAY])
        res = V.paper_track(datas, E0)
        self.assert_same(res["Rh"], expected_rh(datas, res, ("A", "B", "C")))
        carried = dict(datas, B=dict(datas["B"], open_only={}))
        other = V.paper_track(carried, E0)
        self.assert_same(other["Rh"], expected_rh(carried, other, ("A", "B", "C")))
        self.assertNotAlmostEqual(float(res["Rh"][285]), float(other["Rh"][285]), places=6)


if __name__ == "__main__":
    unittest.main(verbosity=1)
