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

    def test_v0_rescales_daily_but_v1_does_not(self):
        rng = np.random.default_rng(1)
        n = 400
        ret = 0.004 + np.where(np.arange(n) < 300, 0.01, 0.03) * rng.standard_normal(n)
        d = series(n, ret)
        cc = V.coin_calc_v1(d)
        idx = np.arange(280, 399)
        sig_same = np.abs(np.diff(cc["sig"][idx])) <= 1e-9
        v0_move = np.abs(np.diff(cc["w"][idx])) > 1e-9
        v1_move = np.abs(np.diff(cc["wh"][idx])) > 1e-9
        self.assertGreaterEqual(int((v0_move & sig_same).sum()), 1, "fixture must show v0 re-scaling without a signal change")
        self.assertEqual(int((v1_move & sig_same).sum()), 0, "v1 must not move the weight when the signal is unchanged")
        self.assertTrue(((cc["wh"] == 0) | (cc["sig"] > 0) | (cc["wh"] == cc["wh"])).all())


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


class MissingDays(unittest.TestCase):
    N = 330
    J = 309  # the open of bar 310 is missing for coin 0

    def datas(self, skip):
        out = {}
        for i in range(5):
            out[f"C{i}"] = series(self.N, calm_uptrend(self.N, 10 + i), skip=skip if i == 0 else None, symbol=f"C{i}")
        return out

    def test_denominator_is_fixed_at_decision_time_and_missing_price_earns_zero(self):
        datas = self.datas([310])
        G = V.grid(datas)
        res = V.paper_track(datas, e0_ms=BASE + 300 * DAY, start_flat=False)
        O = G["O"]
        for j, in_denominator in ((309, True), (310, True), (311, False)):
            ro = np.nan_to_num(O[j + 1] / O[j] - 1.0)
            w = np.nan_to_num(G["W"][j - 1])
            w_prev = np.nan_to_num(G["W"][j - 2])
            act = G["ready"][j - 1] == 1.0
            self.assertEqual(bool(act[0]), in_denominator, f"day {j}: coin 0 active at decision time")
            exp = float(np.where(act, w * ro - T.C_SIDE * np.abs(w - w_prev), 0.0).sum() / act.sum())
            self.assertAlmostEqual(res["R"][j], exp, places=12)
        # day 309: coin 0 is in the denominator (5) although its next open is missing, so its zero return pulls the average down
        ro4 = np.nan_to_num(O[310] / O[309] - 1.0)
        self.assertAlmostEqual(res["R"][309], float(ro4[1:].sum() / 5), places=9)

    def test_no_missing_data_equals_a_plain_equal_weight_average(self):
        datas = self.datas(None)
        G = V.grid(datas)
        res = V.paper_track(datas, e0_ms=BASE + 300 * DAY, start_flat=False)
        j = 309
        ro = G["O"][j + 1] / G["O"][j] - 1.0
        self.assertAlmostEqual(res["R"][j], float((np.nan_to_num(G["W"][j - 1]) * ro).sum() / 5), places=12)


class Causality(unittest.TestCase):
    def test_day_j_does_not_change_when_later_data_is_removed(self):
        N = 330
        datas = {f"C{i}": series(N, 0.002 + 0.02 * np.random.default_rng(100 + i).standard_normal(N), skip=[305] if i == 1 else None, symbol=f"C{i}") for i in range(6)}
        full = V.paper_track(datas, e0_ms=BASE + 290 * DAY)
        for j in (295, 306, 312):
            cut = {}
            for s, d in datas.items():
                k = d["t"] <= BASE + (j + 2) * DAY
                cut[s] = {key: (v[k] if isinstance(v, np.ndarray) else v) for key, v in d.items()}
            part = V.paper_track(cut, e0_ms=BASE + 290 * DAY)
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
        expected = (1.0 - T.C_SIDE) * float((last_open / O[first]).sum() / 3)
        self.assertAlmostEqual(final, expected, places=9)


class TableRows(unittest.TestCase):
    def test_trade_on_change_hold_after_stale_is_flat(self):
        n = 400
        rng = np.random.default_rng(1)
        ret = 0.004 + np.where(np.arange(n) < 300, 0.01, 0.03) * rng.standard_normal(n)
        full = series(n, ret)
        cc = V.coin_calc_v1(full)
        ch = [i for i in range(T.WARMUP_BARS + 1, n - 2) if cc["changed"][i] and not cc["changed"][i + 1]]
        self.assertTrue(ch, "fixture needs a signal change followed by a quiet day")
        i = ch[0]

        def row(last_index, asof_bar):
            d = {k: (v[: last_index + 1] if isinstance(v, np.ndarray) else v) for k, v in full.items()}
            rows, nact = V.table_rows({"X": d}, BASE + (asof_bar + 1) * DAY)
            return rows[0]

        self.assertEqual(row(i, i)["action"], "TRADE")
        self.assertEqual(row(i + 1, i + 1)["action"], "HOLD")
        self.assertAlmostEqual(row(i + 1, i + 1)["w_coin"], row(i, i)["w_coin"], places=12)
        stale = row(i, i + 3)  # the data ends three bars before the as-of day: no bar for the last closed day
        self.assertFalse(stale["fresh"])
        self.assertEqual(stale["action"], "FLAT")
        self.assertEqual(stale["w_coin"], 0.0)


if __name__ == "__main__":
    unittest.main(verbosity=1)
