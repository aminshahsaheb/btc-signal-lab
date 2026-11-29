"""Trend Setup v1: the same rule primitives as v0, with the execution policy and the missing-data policy made explicit.

Why v1 exists: the independent review of 2026-11-29 (specs/trend-setup/SETUP_TREND_v1.md section 1) found two places where the frozen v0 paper track and the written
rule or the manual routine disagree. v0 is NOT edited: its code, hashes, T0 and paper record stay as they are. v1 changes ONLY:
  1. Execution policy A: the target weight of a coin is set when its signal changes and is held until the next signal change (v0 re-scaled it every day by the
     changing volatility, while the manual routine says "trade only when the signal changed").
  2. Missing-data policy: the set of active coins for a day is fixed at the decision time (the close of the previous bar). A coin that is active at that time and has
     no price for the return interval earns zero for that interval but stays in the denominator (v0 dropped it from the denominator, using a future price to decide).
  3. Benchmarks get exact names and a raw equal-weight buy-and-hold series is added.
The Donchian states, vol30, the 0.50 cap, the 260-bar warm-up, the universe and the 0.08% per side cost are imported unchanged from trendsetup.py, whose SHA-256 is
pinned below (a mismatch stops the program).

UNPROVEN. Tests are synthetic and written by the author of this code; there is no independent review of v1 yet.
Run: python -I -B research/trend-setup/trendsetup_v1.py table [--equity N] [--out DIR] [--asof-ms MS]
     python -I -B research/trend-setup/trendsetup_v1.py paper --e0 YYYY-MM-DD [--out DIR]
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import math
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trendsetup as T  # noqa: E402  (v0 primitives; hash-pinned below)

VERSION = "trendsetup-v1"
V0_SHA256 = "e5e17e3de5d8ed36b33712726cfe81256a0ee7ec8ad66cf87f2885fd3fc2bc6f"
DAY_MS = T.DAY_MS
EPS = 1e-12


class PinError(RuntimeError):
    pass


def check_v0_pin(path=None):
    p = Path(path) if path else Path(T.__file__)
    got = hashlib.sha256(p.read_bytes()).hexdigest()
    if got != V0_SHA256:
        raise PinError(f"trendsetup.py hash {got} != pinned {V0_SHA256}; v1 refuses to run on a modified v0")
    return got


# ----------------------------------------------------------------------------- execution policy A
def held_weight(sig, scale, ready):
    """Target weight inside the coin's own slice under policy A. The weight is (re)set to signal x scale on the first ready bar and on every bar where the signal differs
    from the previous bar's signal; on all other ready bars the previous target is kept. Not ready: 0. (If scale is 0 at a change, the target is 0 until the next change.)"""
    n = len(sig)
    w = np.zeros(n)
    cur = 0.0
    for i in range(n):
        if not ready[i]:
            cur = 0.0
            continue
        changed = (i == 0) or (not ready[i - 1]) or abs(float(sig[i]) - float(sig[i - 1])) > EPS
        if changed:
            cur = float(sig[i]) * float(scale[i])
        w[i] = cur
    return w


def coin_calc_v1(d):
    """v0's per-bar arrays plus the policy-A target weight 'wh' and the flag 'changed' (a TRADE day)."""
    cc = T.coin_calc(d)
    sig, scale, ready = cc["sig"], cc["scale"], cc["ready"]
    wh = held_weight(sig, scale, ready)
    n = len(sig)
    changed = np.zeros(n, dtype=bool)
    for i in range(n):
        if ready[i]:
            changed[i] = (i == 0) or (not ready[i - 1]) or abs(float(sig[i]) - float(sig[i - 1])) > EPS
    cc = dict(cc)
    cc["wh"] = wh
    cc["changed"] = changed
    return cc


# ----------------------------------------------------------------------------- calendar grid and paper track (missing-data policy)
def grid(datas):
    names = sorted(datas)
    t_min = min(int(datas[s]["t"][0]) for s in names)
    t_max = max(int(datas[s]["t"][-1]) for s in names)
    Tn = int((t_max - t_min) // DAY_MS) + 1
    O, W, B, R = (np.full((Tn, len(names)), np.nan) for _ in range(4))
    for a, s in enumerate(names):
        d = datas[s]
        cc = coin_calc_v1(d)
        idx = ((d["t"] - t_min) // DAY_MS).astype(int)
        O[idx, a] = d["o"]
        W[idx, a] = cc["wh"]
        B[idx, a] = np.where(cc["ready"], cc["scale"], 0.0)
        R[idx, a] = np.where(cc["ready"], 1.0, 0.0)
    return dict(names=names, t=t_min + DAY_MS * np.arange(Tn, dtype=np.int64), O=O, W=W, B=B, ready=R)


def _ffill(col):
    out = col.copy()
    last = np.nan
    for i in range(len(out)):
        if np.isfinite(out[i]):
            last = out[i]
        else:
            out[i] = last
    return out


def paper_track(datas, e0_ms, c_side=T.C_SIDE, start_flat=True):
    """Daily equal-weight portfolio returns, open j to open j+1, weights decided at the close of j-1; only days with open time >= e0_ms count.
    R = the rule under policy A. Rb = always-long, volatility-scaled comparator (weight = scale every day, same coins and costs).
    Rh = raw equal-weight buy-and-hold of the coins active at the first counted decision, no rebalancing, entry cost paid once.
    Active set of day j = coins whose previous bar was ready (known at the decision time); a missing price gives a zero return, not a smaller denominator."""
    G = grid(datas)
    O, W, B, ready, t = G["O"], G["W"], G["B"], G["ready"], G["t"]
    Tn = len(t)
    Wf, Bf = np.nan_to_num(W), np.nan_to_num(B)
    R, Rb, Rh = (np.full(Tn, np.nan) for _ in range(3))
    first = None
    for j in range(2, Tn - 1):
        if t[j] < e0_ms:
            continue
        act = ready[j - 1] == 1.0  # NaN (no bar at j-1) compares False: stale coins are flat and not in the denominator
        n = int(act.sum())
        if n < T.MIN_ACTIVE:
            continue
        if first is None:
            first = j
        ro = np.nan_to_num(O[j + 1] / O[j] - 1.0)  # missing open on either side: zero return for the interval
        w1, w2 = Wf[j - 1], (np.zeros_like(Wf[j - 2]) if (start_flat and j == first) else Wf[j - 2])
        b1, b2 = Bf[j - 1], (np.zeros_like(Bf[j - 2]) if (start_flat and j == first) else Bf[j - 2])
        R[j] = float(np.where(act, w1 * ro - c_side * np.abs(w1 - w2), 0.0).sum() / n)
        Rb[j] = float(np.where(act, b1 * ro - c_side * np.abs(b1 - b2), 0.0).sum() / n)
    if first is not None:
        hold_set = ready[first - 1] == 1.0
        k = int(hold_set.sum())
        Of = np.column_stack([_ffill(O[:, a]) for a in range(O.shape[1])])
        for j in range(first, Tn - 1):
            base = Of[first]
            with np.errstate(divide="ignore", invalid="ignore"):
                v0 = np.where(hold_set, Of[j] / base, 0.0).sum() / k
                v1 = np.where(hold_set, Of[j + 1] / base, 0.0).sum() / k
            r = float(v1 / v0 - 1.0)
            if j == first and start_flat:
                r = (1.0 + r) * (1.0 - c_side) - 1.0
            Rh[j] = r
    return dict(t=t, R=R, Rb=Rb, Rh=Rh, first=first)


# ----------------------------------------------------------------------------- today's table
def table_rows(datas, asof_ms):
    """Rows for the last CLOSED bar. 'action' is TRADE when the signal changed (or the coin just became ready), else HOLD: keep the weight set at the last change."""
    last_t = asof_ms - DAY_MS
    rows = []
    for s in sorted(datas):
        d = datas[s]
        cc = coin_calc_v1(d)
        fresh = int(d["t"][-1]) == last_t
        i = len(d["c"]) - 1
        ok = bool(fresh and cc["ready"][i] and np.isfinite(cc["vol"][i]))
        rows.append(dict(symbol=s, fresh=fresh, ready=ok, close=float(d["c"][i]), states="".join(str(int(x)) for x in cc["S"][i]), sig=float(cc["sig"][i]),
                         prev_sig=float(cc["sig"][i - 1]) if i > 0 else float("nan"), vol=float(cc["vol"][i]), scale=float(cc["scale"][i]),
                         w_coin=float(cc["wh"][i]) if ok else 0.0, action=("TRADE" if cc["changed"][i] else "HOLD") if ok else "FLAT"))
    n = sum(r["ready"] for r in rows)
    for r in rows:
        r["w_eq"] = r["w_coin"] / n if n else 0.0
    return rows, n


def render_table(rows, n, asof_ms, equity, notes, code_sha):
    day = time.strftime("%Y-%m-%d", time.gmtime((asof_ms - DAY_MS) / 1000))
    tot = sum(r["w_eq"] for r in rows)
    L = [f"# Trend Setup v1: signal table for the daily bar closed {day} UTC ({VERSION})", "",
         "**UNPROVEN: attention and record-keeping only. Not a recommendation. Nothing here is validated; tests are synthetic and by the same author.**", "",
         f"v1 code sha256: `{code_sha}`  (v0 primitives pinned: `{V0_SHA256}`)",
         f"Active coins: {n} of {len(rows)}. Sum of target weights: {tot * 100:.1f}% of equity (rest in cash). Equity used for the notional column: {equity:,.0f}.", "",
         "| coin | close | states (N=10,20,30,55,100) | signal | prev signal | vol30 (ann.) | scale today | target weight in own slice | % of equity (all active coins) | notional | action |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        act = r["action"] if r["fresh"] else "FLAT (stale: no bar for the last closed day)"
        L.append(f"| {r['symbol']} | {r['close']:.6g} | {r['states']} | {r['sig']:.1f} | {r['prev_sig']:.1f} | {r['vol']:.2f} | {r['scale']:.2f} | {r['w_coin']:.2f} | "
                 f"{r['w_eq'] * 100:.1f}% | {r['w_eq'] * equity:,.0f} | {act} |")
    L += ["", "TRADE = the signal changed: set the position to the target weight shown. HOLD = keep the position you set at the last change; do NOT resize it for today's volatility (policy A).",
          "If you trade only M of these coins, give each coin a slice of equity/M and size it by the 'target weight in own slice' column; fewer coins means less diversification and larger swings than the tested portfolio.", "",
          "## Data", "| symbol | status | bars | missing | last | sha256(data, first 16) |", "|---|---|---|---|---|---|"]
    for x in notes:
        L.append(f"| {x['symbol']} | {x['status']} | {x.get('bars', '')} | {x.get('missing_days', '')} | {x.get('last', x.get('reason', ''))} | {x.get('sha256', '')} |")
    return "\n".join(L) + "\n"


def render_paper(res, e0_ms, code_sha, notes):
    s, a, h = T._equity_stats(res["R"]), T._equity_stats(res["Rb"]), T._equity_stats(res["Rh"])
    f = lambda x: "n/a" if not np.isfinite(x) else f"{x:+.3f}"
    e0 = time.strftime("%Y-%m-%d", time.gmtime(e0_ms / 1000))
    L = [f"# Trend Setup v1: paper track since E0 = {e0} 00:00 UTC ({VERSION})", "",
         "**UNPROVEN. Descriptive record under fixed cost assumptions (0.08% per side); it contains no measured KCEX fills. No performance statement is made before 90 counted days, and none counts as proof at any length.**", "",
         f"v1 code sha256: `{code_sha}`  (v0 primitives pinned: `{V0_SHA256}`)", "",
         f"- counted days: {s['days']} (fewer than 90: Sharpe not interpreted)",
         f"- rule (policy A): cumulative return {f(s['cum'])}, max drawdown {f(s['maxdd'])}, Sharpe {f(s['sharpe'])}",
         f"- comparator 1, always-long volatility-scaled (same coins, same scaling every day, same costs): cumulative {f(a['cum'])}, max drawdown {f(a['maxdd'])}, Sharpe {f(a['sharpe'])}",
         f"- comparator 2, raw equal-weight buy-and-hold (no rebalancing, no scaling, entry cost once): cumulative {f(h['cum'])}, max drawdown {f(h['maxdd'])}, Sharpe {f(h['sharpe'])}", "",
         "Do not call comparator 1 'buy-and-hold'. Recompute at any time from public data with this file; compare the data hashes below.", "",
         "## Data", "| symbol | status | bars | missing | last | sha256(data, first 16) |", "|---|---|---|---|---|---|"]
    for x in notes:
        L.append(f"| {x['symbol']} | {x['status']} | {x.get('bars', '')} | {x.get('missing_days', '')} | {x.get('last', x.get('reason', ''))} | {x.get('sha256', '')} |")
    return "\n".join(L) + "\n"


def code_sha256():
    return hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


def parse_e0(s):
    d = dt.datetime.strptime(s, "%Y-%m-%d").replace(tzinfo=dt.timezone.utc)
    return int(d.timestamp() * 1000)


def main(argv):
    check_v0_pin()
    cmd = argv[1] if len(argv) > 1 else "table"
    opts = dict(zip(argv[2::2], argv[3::2]))
    outdir = Path(opts.get("--out", "trendsetup_v1_out"))
    outdir.mkdir(parents=True, exist_ok=True)
    asof_ms = int(opts.get("--asof-ms", int(time.time() * 1000) // DAY_MS * DAY_MS))
    equity = float(opts.get("--equity", 10000))
    sha = code_sha256()
    if cmd == "table":
        datas, notes = T.load_universe(asof_ms)
        rows, n = table_rows(datas, asof_ms)
        txt = render_table(rows, n, asof_ms, equity, notes, sha)
        (outdir / "table_v1.json").write_text(json.dumps(dict(asof_ms=asof_ms, rows=rows, n_active=n, code_sha256=sha), indent=1), encoding="utf-8")
        (outdir / "table_v1.md").write_text(txt, encoding="utf-8")
    elif cmd == "paper":
        if "--e0" not in opts:
            raise SystemExit("paper needs --e0 YYYY-MM-DD (the publication date of the preregistration; it is an input, not part of the code hash)")
        e0 = parse_e0(opts["--e0"])
        datas, notes = T.load_universe(asof_ms)
        txt = render_paper(paper_track(datas, e0), e0, sha, notes)
        (outdir / "paper_v1.md").write_text(txt, encoding="utf-8")
    else:
        raise SystemExit("usage: trendsetup_v1.py table|paper [--equity N] [--out DIR] [--asof-ms MS] [--e0 YYYY-MM-DD]")
    print(txt)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
