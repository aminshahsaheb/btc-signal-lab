"""Trend Setup v1: the same rule primitives as v0, with the execution policy and the missing-data policy made explicit.

Why v1 exists: the independent review of 2026-11-29 (specs/trend-setup/SETUP_TREND_v1.md section 1) found two places where the frozen v0 paper track and the written
rule or the manual routine disagree. v0 is NOT edited: its code, hashes, T0 and paper record stay as they are. v1 changes ONLY:
  1. Execution policy A: the target weight of a coin is set when its signal changes and is held until the next signal change (v0 re-scaled it every day by the
     changing volatility, while the manual routine says "trade only when the signal changed").
  2. Missing-data policy: the set of active coins for a day is fixed at the decision time (the close of the previous bar). A coin that is stale (no decision bar) is cash and stays in the
     denominator (v0 dropped it from the denominator, using a future price to decide). An ACTIVE coin whose position has no valid open price for the interval is UNPRICED: the day is not
     counted (fourth draft; the earlier drafts silently gave it a zero return).
  3. Benchmarks get exact names and a raw equal-weight buy-and-hold series is added.
  4. (second review, 2026-11-30) A calendar gap is an explicit state transition: a coin that comes back after a missing day starts flat and receives a fresh target
     weight (a TRADE row; entry cost charged; the exit cost is charged on the first stale day). The denominator is the number of MEMBER coins (coins that have been ready at least once up to the decision bar); a stale member
     is cash and earns zero, it does not shrink the denominator.
  5. (second review, 2026-11-30) E0 is an exact UTC timestamp. A day counts only if the decision that created its weight (the close of the previous bar) is strictly after E0;
     the paper account starts flat and every coin's target is set afresh at the first eligible decision (the held weight of an earlier, pre-E0 decision is never carried in).
  6. (third draft, 2026-12-01) Exchange close time: a daily bar whose close time is not open + one day - 1 ms (an early-closed bar, e.g. Binance maintenance) is dropped and
     counted instead of being used as a day's close; the coin has no signal for that bar and is stale on the next decision (item 4). The paper track also returns the daily exposure and the number of entries (for the report).
  7. (fourth draft, 2026-12-01, after the third review) (a) The daily table takes the same E0 as the paper track. (b) An early-closed bar keeps its OPEN price for profit and loss (the open is a valid
     price; only its high, low and close are incomplete): the indicators skip the bar, the open-to-open accounting uses its open. (c) A day is counted only if every position with a positive weight has valid
     open prices and at least MIN_ACTIVE coins are active; every other day is THIN or UNPRICED, is never given a zero return, is reported, and a Step 2 or Step 3 window that contains one is INCONCLUSIVE.
     (d) Entries and the initial flat-account start are tracked from the first eligible decision, counted or not (an uncounted day has no return and no cost figure).
  8. (fifth draft, 2026-12-02, after the fourth review) The data hash shown in the data tables is a v1 hash that also covers the early-closed bars and their retained opens (v0's data_hash ignores them although they
     now affect returns); v0's function is unchanged. The loader keeps the full 64-hex digest in its notes; the daily table shows its first 16 characters and the evaluator report the full digest (fifth review).
     The evaluator, not this file, enforces the full 26-coin universe and the official-run context (repository, workflow and branch).
The Donchian states, vol30, the 0.50 cap, the 260-bar warm-up, the universe and the 0.08% per side cost are imported unchanged from trendsetup.py, whose SHA-256 is
pinned below (a mismatch stops the program).

UNPROVEN. Tests are synthetic and written by the author of this code; there is no independent review of v1 yet.
Run: python -I -B research/trend-setup/trendsetup_v1.py table [--equity N] [--out DIR] [--asof-ms MS] [--e0 YYYY-MM-DDTHH:MM:SSZ]
     python -I -B research/trend-setup/trendsetup_v1.py paper --e0 YYYY-MM-DDTHH:MM:SSZ [--end YYYY-MM-DDTHH:MM:SSZ] [--out DIR]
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


# ----------------------------------------------------------------------------- loader with the exchange close-time check
def split_early_close(symbol, rows):
    """Split raw kline rows into (kept, dropped_open_times). A daily bar is kept only if its exchange close time (row[6]) equals open + one day - 1 ms; any other close time
    (the bar was cut short, e.g. by maintenance) means its high, low and close do not cover the whole day, so it is dropped and counted (it becomes a missing day)."""
    keep, dropped = [], []
    for r in rows:
        try:
            o, c = int(r[0]), int(r[6])
        except (TypeError, ValueError, IndexError) as e:
            raise T.DataError(f"{symbol}: malformed row ({e})")
        if c == o + DAY_MS - 1:
            keep.append(r)
        else:
            dropped.append(o)
    return keep, dropped


def early_close_opens(rows, dropped, kept_times):
    """Open prices of the early-closed bars: {open time (ms): open price}. The open is the first trade of the day and is a valid price for open-to-open accounting even when the bar was cut short
    (only its high, low and close are incomplete). An open that is not a finite positive number, a time that is not a UTC day boundary, or a time that is also a kept bar is not used (the return that
    needs it is then UNPRICED, never zero)."""
    want = set(dropped)
    out = {}
    for r in rows:
        o = int(r[0])
        if o not in want or o in kept_times or o % DAY_MS != 0:
            continue
        try:
            px = float(r[1])
        except (TypeError, ValueError):
            continue
        if math.isfinite(px) and px > 0:
            out[o] = px
    return out


def data_hash_v1(d):
    """Hash of everything that can change a v1 return: v0's data_hash of the validated bars (t, o, h, l, c) plus the early-closed bars (their dropped open times) and the opens retained for accounting.
    v0's data_hash ignores both although the retained opens now enter the returns; v0's function and records are unchanged."""
    hh = hashlib.sha256()
    hh.update(T.data_hash(d).encode())
    hh.update(b"|early_close_dropped|")
    for o in sorted(int(x) for x in d.get("early_close_dropped", [])):
        hh.update(f"{o};".encode())
    hh.update(b"|open_only|")
    for o, px in sorted((int(k), float(v)) for k, v in d.get("open_only", {}).items()):
        hh.update(f"{o}:{px!r};".encode())
    return hh.hexdigest()


def fetch_klines_v1(symbol, http_get=T.default_http_get, start_ms=T.START_MS, end_ms=T.T0_MS, hosts=T.HOSTS, retries=3, sleep=time.sleep):
    """v0's paging and validation, with the close-time check applied to the raw rows first. The result carries 'early_close_dropped' (list of open times) and 'open_only' ({open time: open price} of those bars, used only for open-to-open accounting)."""
    rows, cur = [], start_ms
    while cur < end_ms:
        page = T._page(symbol, cur, end_ms, http_get, hosts, retries, sleep)
        if not page:
            break
        rows += [r for r in page if start_ms <= int(r[0]) < end_ms]
        last_open = int(page[-1][0])
        if len(page) < 1000 or last_open < cur:
            break
        cur = last_open + DAY_MS
        sleep(0.15)
    keep, dropped = split_early_close(symbol, rows)
    d = T.validate_rows(symbol, keep)
    d["early_close_dropped"] = dropped
    d["open_only"] = early_close_opens(rows, dropped, {int(x) for x in d["t"]})
    return d


def load_universe_v1(end_ms, http_get=T.default_http_get, sleep=time.sleep, symbols=T.UNIVERSE):
    """Same contract as v0's load_universe (a failing coin is excluded and listed; fewer than MIN_COINS is an infrastructure failure) but through fetch_klines_v1."""
    got, notes = {}, []
    for s in symbols:
        try:
            d = fetch_klines_v1(s, http_get=http_get, sleep=sleep, end_ms=end_ms)
        except T.DataError as e:
            notes.append(dict(symbol=s, status="EXCLUDED", reason=str(e)))
            continue
        if d["missing_days"] > T.MAX_MISSING_DAYS:
            notes.append(dict(symbol=s, status="EXCLUDED", reason=f"missing_days={d['missing_days']}"))
            continue
        got[s] = d
        notes.append(dict(symbol=s, status="OK", bars=len(d["c"]), missing_days=d["missing_days"], early_close_dropped=len(d["early_close_dropped"]),
                          last=time.strftime("%Y-%m-%d", time.gmtime(int(d["t"][-1]) / 1000)), sha256=data_hash_v1(d)))
    if len(got) < T.MIN_COINS:
        raise T.DataError(f"only {len(got)} coins usable (< {T.MIN_COINS}); infrastructure failure, not a result")
    return got, notes


# ----------------------------------------------------------------------------- execution policy A
def held_weight(sig, scale, ready, reset=None):
    """Target weight inside the coin's own slice under policy A. The weight is (re)set to signal x scale on the first ready bar, on every bar where the signal differs
    from the previous bar's signal and on every bar flagged in 'reset' (a bar after a calendar gap, or the first decision after E0); on all other ready bars the previous
    target is kept. Not ready: 0. (If scale is 0 at a change, the target is 0 until the next change.)"""
    n = len(sig)
    w = np.zeros(n)
    cur = 0.0
    for i in range(n):
        if not ready[i]:
            cur = 0.0
            continue
        changed = (i == 0) or (not ready[i - 1]) or abs(float(sig[i]) - float(sig[i - 1])) > EPS or (reset is not None and bool(reset[i]))
        if changed:
            cur = float(sig[i]) * float(scale[i])
        w[i] = cur
    return w


def reset_flags(t, e0_ms=None):
    """Bars at which the execution state restarts: the first bar after a calendar gap (the previous observed bar is not exactly one day earlier) and, if e0_ms is
    given, the first bar whose decision time (its close, open + one day) is strictly after e0_ms."""
    t = np.asarray(t)
    reset = np.zeros(len(t), dtype=bool)
    if len(t) > 1:
        reset[1:] = np.diff(t) != DAY_MS
    if e0_ms is not None:
        k = np.nonzero(t + DAY_MS > e0_ms)[0]
        if len(k):
            reset[k[0]] = True
    return reset


def coin_calc_v1(d, e0_ms=None):
    """v0's per-bar arrays plus the policy-A target weight 'wh' and the flag 'changed' (a TRADE day: signal change, first ready bar, return after a gap, first decision after E0)."""
    cc = T.coin_calc(d)
    sig, scale, ready = cc["sig"], cc["scale"], cc["ready"]
    reset = reset_flags(d["t"], e0_ms)
    wh = held_weight(sig, scale, ready, reset)
    n = len(sig)
    changed = np.zeros(n, dtype=bool)
    for i in range(n):
        if ready[i]:
            changed[i] = (i == 0) or (not ready[i - 1]) or abs(float(sig[i]) - float(sig[i - 1])) > EPS or bool(reset[i])
    cc = dict(cc)
    cc["wh"] = wh
    cc["changed"] = changed
    cc["reset"] = reset
    return cc


# ----------------------------------------------------------------------------- calendar grid and paper track (missing-data policy)
def grid(datas, e0_ms=None):
    names = sorted(datas)
    oo = {s: datas[s].get("open_only", {}) for s in names}  # opens of early-closed bars: prices for accounting only, never indicator inputs
    t_min = min([int(datas[s]["t"][0]) for s in names] + [int(k) for s in names for k in oo[s]])
    t_max = max([int(datas[s]["t"][-1]) for s in names] + [int(k) for s in names for k in oo[s]])
    Tn = int((t_max - t_min) // DAY_MS) + 1
    O, W, B, R = (np.full((Tn, len(names)), np.nan) for _ in range(4))
    for a, s in enumerate(names):
        d = datas[s]
        cc = coin_calc_v1(d, e0_ms)
        idx = ((d["t"] - t_min) // DAY_MS).astype(int)
        O[idx, a] = d["o"]
        for tm, px in oo[s].items():
            k = int((int(tm) - t_min) // DAY_MS)
            if np.isnan(O[k, a]):
                O[k, a] = px
        W[idx, a] = cc["wh"]
        B[idx, a] = np.where(cc["ready"], cc["scale"], 0.0)
        R[idx, a] = np.where(cc["ready"], 1.0, 0.0)
    member = np.maximum.accumulate(np.nan_to_num(R), axis=0)  # 1.0 from the first ready bar on (a stale or delisted coin stays a member: its slice is cash)
    return dict(names=names, t=t_min + DAY_MS * np.arange(Tn, dtype=np.int64), O=O, W=W, B=B, ready=R, member=member)


def _ffill(col):
    out = col.copy()
    last = np.nan
    for i in range(len(out)):
        if np.isfinite(out[i]):
            last = out[i]
        else:
            out[i] = last
    return out


def paper_track(datas, e0_ms, end_ms=None, c_side=T.C_SIDE, start_flat=True):
    """Daily portfolio returns, open j to open j+1, weights decided at the close of bar j-1 (decision time t[j]).
    A day belongs to the window only if E0 < t[j] (the decision is strictly after E0) and, when end_ms is given, t[j] < end_ms (the end is exclusive); these are the calendar days.
    R = the rule under policy A. Rb = always-long, volatility-scaled comparator (weight = scale every day, same coins and costs).
    Rh = raw equal-weight buy-and-hold of the coins active at the first eligible decision, no rebalancing, entry cost paid once.
    Active set of day j = coins whose previous bar was ready (known at the decision time). Denominator = number of MEMBER coins at the decision time (ready at least once up to bar j-1):
    a member without an active bar (stale) is cash, earns zero and stays in the denominator. A coin entering or leaving the active set is charged the cost of the weight change (entry on return,
    exit on the first stale day). Rh marks a coin whose open is missing at its last observed open (a delisting to a price near zero is not modelled).
    A calendar day is COUNTED (its return is finite) only if (a) at least MIN_ACTIVE coins are active and there is a member (otherwise the day is THIN) and (b) every coin with a positive held
    weight has valid opens at j and j+1 (otherwise the day is UNPRICED for that series). An uncounted day is never given a zero return and is never skipped from the positions: held weights are read from the grid on every calendar day and
    entries are counted on every eligible day. The day's own return and its trade cost are NOT computed (an uncounted day has no return, and a window that contains one is INCONCLUSIVE); the arrays 'thin', 'unpriced' (rule) and 'unpriced_comp1' (comparator 1) say which days were not counted and why.
    The account starts flat at the first ELIGIBLE decision ('first'), counted or not."""
    G = grid(datas, e0_ms)
    O, W, B, ready, member, t = G["O"], G["W"], G["B"], G["ready"], G["member"], G["t"]
    Tn = len(t)
    Wf, Bf = np.nan_to_num(W), np.nan_to_num(B)
    act_all = ready == 1.0  # NaN (no bar) compares False: a stale coin is flat

    def eff(M, j):  # weight actually held over day j: decided at the close of bar j-1, zero if the coin is not active then
        return np.where(act_all[j - 1], M[j - 1], 0.0)

    R, Rb, Rh = (np.full(Tn, np.nan) for _ in range(3))
    E, Eb = np.full(Tn, np.nan), np.full(Tn, np.nan)  # invested fraction of equity per counted day (sum of the held slice weights / members)
    thin, unp, unp_b = (np.zeros(Tn, dtype=bool) for _ in range(3))
    entries = 0  # rule only: a coin going from flat to a positive weight on any eligible day, counted or not (the first eligible day starts flat, so the initial positions count)
    first = None
    calendar = 0
    for j in range(2, Tn - 1):
        if t[j] <= e0_ms:
            continue
        if end_ms is not None and t[j] >= end_ms:
            break
        calendar += 1
        if first is None:
            first = j
        nm = int((member[j - 1] == 1.0).sum())
        is_thin = nm == 0 or int(act_all[j - 1].sum()) < T.MIN_ACTIVE
        thin[j] = is_thin
        with np.errstate(divide="ignore", invalid="ignore"):
            ro = O[j + 1] / O[j] - 1.0  # NaN where either open is missing
        for M, out, ex, flag in ((Wf, R, E, unp), (Bf, Rb, Eb, unp_b)):
            w1 = eff(M, j)
            w2 = np.zeros_like(w1) if (start_flat and j == first) else eff(M, j - 1)
            if M is Wf:
                entries += int(((w1 > EPS) & (w2 <= EPS)).sum())
            held = w1 > EPS
            flag[j] = bool((held & ~np.isfinite(ro)).any())
            if is_thin or flag[j]:
                continue
            out[j] = float((np.where(held, w1 * ro, 0.0) - c_side * np.abs(w1 - w2)).sum() / nm)
            ex[j] = float(w1.sum() / nm)
    if first is not None:
        hold_set = act_all[first - 1]
        k = int(hold_set.sum())
        Of = np.column_stack([_ffill(O[:, a]) for a in range(O.shape[1])])
        for j in range(first, Tn - 1):
            if k == 0 or (end_ms is not None and t[j] >= end_ms):
                break
            base = Of[first]
            with np.errstate(divide="ignore", invalid="ignore"):
                v0 = np.where(hold_set, Of[j] / base, 0.0).sum() / k
                v1 = np.where(hold_set, Of[j + 1] / base, 0.0).sum() / k
            r = float(v1 / v0 - 1.0)
            if j == first and start_flat:
                r = (1.0 + r) * (1.0 - c_side) - 1.0
            Rh[j] = r
    return dict(t=t, R=R, Rb=Rb, Rh=Rh, E=E, Eb=Eb, entries=entries, first=first, calendar_days=calendar, counted_days=int(np.isfinite(R).sum()),
                thin=thin, unpriced=unp, unpriced_comp1=unp_b, thin_days=int(thin.sum()), unpriced_days=int(unp.sum()), unpriced_days_comp1=int(unp_b.sum()))


# ----------------------------------------------------------------------------- today's table
def table_rows(datas, asof_ms, e0_ms=None):
    """Rows for the last CLOSED bar. 'action' is TRADE when the signal changed (or the coin just became ready, or it came back after a missing day), else HOLD: keep the weight set at the last change.
    With e0_ms the first bar whose decision time is strictly after E0 is a TRADE with a fresh target for every ready coin (the same rule as the paper track); without it the table is a preview.
    Returns (rows, n_active). Each row carries n_members: the fixed slice denominator (coins ready at least once); a stale member is FLAT and its slice is cash."""
    last_t = asof_ms - DAY_MS
    rows = []
    for s in sorted(datas):
        d = datas[s]
        cc = coin_calc_v1(d, e0_ms)
        fresh = int(d["t"][-1]) == last_t
        i = len(d["c"]) - 1
        ok = bool(fresh and cc["ready"][i] and np.isfinite(cc["vol"][i]))
        rows.append(dict(symbol=s, fresh=fresh, ready=ok, member=bool(cc["ready"].any()), close=float(d["c"][i]), states="".join(str(int(x)) for x in cc["S"][i]), sig=float(cc["sig"][i]),
                         prev_sig=float(cc["sig"][i - 1]) if i > 0 else float("nan"), vol=float(cc["vol"][i]), scale=float(cc["scale"][i]),
                         w_coin=float(cc["wh"][i]) if ok else 0.0, action=("TRADE" if cc["changed"][i] else "HOLD") if ok else "FLAT"))
    n = sum(r["ready"] for r in rows)
    nm = sum(r["member"] for r in rows)
    for r in rows:
        r["n_members"] = nm
        r["w_eq"] = r["w_coin"] / nm if nm else 0.0
    return rows, n


def render_table(rows, n, asof_ms, equity, notes, code_sha, e0_ms=None):
    day = time.strftime("%Y-%m-%d", time.gmtime((asof_ms - DAY_MS) / 1000))
    tot = sum(r["w_eq"] for r in rows)
    if e0_ms is None:
        mode = "**PREVIEW: no E0 was given, so this is NOT the registered execution table. A coin that kept its signal is shown as HOLD with the weight it had before any E0.**"
    elif asof_ms <= e0_ms:
        mode = f"**PREVIEW: E0 = {iso(e0_ms)} and the decision of this table (t = {iso(asof_ms)}) is not strictly after E0, so it is not part of the registered record.**"
    else:
        mode = (f"Registered execution table: E0 = {iso(e0_ms)}. The first decision strictly after E0 sets a fresh target for every ready coin (action TRADE), whatever its signal did before; "
                "from the next decision on, policy A applies.")
    L = [f"# Trend Setup v1: signal table for the daily bar closed {day} UTC ({VERSION})", "",
         "**UNPROVEN: attention and record-keeping only. Not a recommendation. Nothing here is validated; tests are synthetic and by the same author.**", "", mode, "",
         f"v1 code sha256: `{code_sha}`  (v0 primitives pinned: `{V0_SHA256}`)",
         f"Active coins: {n} of {len(rows)} (slice denominator M = {rows[0]['n_members'] if rows else 0}: a stale coin is cash, its slice is not redistributed). Sum of target weights: {tot * 100:.1f}% of equity (rest in cash). Equity used for the notional column: {equity:,.0f}.", "",
         "| coin | close | states (N=10,20,30,55,100) | signal | prev signal | vol30 (ann.) | scale today | target weight in own slice | % of equity (slice 1/M) | notional | action |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        act = r["action"] if r["fresh"] else "FLAT (stale: no bar for the last closed day)"
        L.append(f"| {r['symbol']} | {r['close']:.6g} | {r['states']} | {r['sig']:.1f} | {r['prev_sig']:.1f} | {r['vol']:.2f} | {r['scale']:.2f} | {r['w_coin']:.2f} | "
                 f"{r['w_eq'] * 100:.1f}% | {r['w_eq'] * equity:,.0f} | {act} |")
    L += ["", "TRADE = the signal changed, the coin just became ready, or it came back after a missing day (it starts flat): set the position to the target weight shown. HOLD = keep the position you set at the last change; do NOT resize it for today's volatility (policy A).",
          "If you trade only M of these coins, give each coin a slice of equity/M and size it by the 'target weight in own slice' column; fewer coins means less diversification and larger swings than the tested portfolio.", "",
          "## Data", "| symbol | status | bars | missing | early-close dropped | last | sha256(v1 data hash, first 16) |", "|---|---|---|---|---|---|---|"]
    for x in notes:
        L.append(f"| {x['symbol']} | {x['status']} | {x.get('bars', '')} | {x.get('missing_days', '')} | {x.get('early_close_dropped', '')} | {x.get('last', x.get('reason', ''))} | {str(x.get('sha256', ''))[:16]} |")
    return "\n".join(L) + "\n"


def iso(ms):
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(ms / 1000))


def render_paper(res, e0_ms, code_sha, notes, end_ms=None):
    s, a, h = T._equity_stats(res["R"]), T._equity_stats(res["Rb"]), T._equity_stats(res["Rh"])
    f = lambda x: "n/a" if not np.isfinite(x) else f"{x:+.3f}"
    cov = res["counted_days"] / res["calendar_days"] if res["calendar_days"] else float("nan")
    win = f"E0 = {iso(e0_ms)}" + (f", end (exclusive) = {iso(end_ms)}" if end_ms is not None else ", no end date given")
    L = [f"# Trend Setup v1: paper track ({win}) ({VERSION})", "",
         "**UNPROVEN. Descriptive record under fixed cost assumptions (0.08% per side); it contains no measured KCEX fills. No performance statement is made before 90 counted days, and none counts as proof at any length.**", "",
         f"v1 code sha256: `{code_sha}`  (v0 primitives pinned: `{V0_SHA256}`)", "",
         f"- counted days: {s['days']} of {res['calendar_days']} calendar days in the window (coverage {'n/a' if not np.isfinite(cov) else f'{cov * 100:.1f}%'}; fewer than 90 counted days: Sharpe not interpreted)",
         f"- uncounted days: thin (fewer than {T.MIN_ACTIVE} active coins) {res.get('thin_days', 0)}, unpriced rule {res.get('unpriced_days', 0)}, unpriced comparator 1 {res.get('unpriced_days_comp1', 0)}; "
         "a Step 2 or Step 3 window with any uncounted day is INCONCLUSIVE (preregistration section 2)",
         f"- entries (a coin going from flat to long, every eligible day): {res.get('entries', 'n/a')}",
         f"- rule (policy A): cumulative return {f(s['cum'])}, max drawdown {f(s['maxdd'])} (positive fraction of the peak), Sharpe {f(s['sharpe'])}",
         f"- comparator 1, always-long volatility-scaled (same coins, same scaling every day, same costs): cumulative {f(a['cum'])}, max drawdown {f(a['maxdd'])}, Sharpe {f(a['sharpe'])}",
         f"- comparator 2, raw equal-weight buy-and-hold (no rebalancing, no scaling, entry cost once): cumulative {f(h['cum'])}, max drawdown {f(h['maxdd'])}, Sharpe {f(h['sharpe'])}", "",
         "Do not call comparator 1 'buy-and-hold'. Recompute at any time from public data with this file; compare the data hashes below.", "",
         "## Data", "| symbol | status | bars | missing | early-close dropped | last | sha256(v1 data hash, first 16) |", "|---|---|---|---|---|---|---|"]
    for x in notes:
        L.append(f"| {x['symbol']} | {x['status']} | {x.get('bars', '')} | {x.get('missing_days', '')} | {x.get('early_close_dropped', '')} | {x.get('last', x.get('reason', ''))} | {str(x.get('sha256', ''))[:16]} |")
    return "\n".join(L) + "\n"


def code_sha256():
    return hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


def parse_ts(s):
    """Exact UTC timestamp 'YYYY-MM-DDTHH:MM:SSZ' -> ms. A date without a time is refused: E0 is the instant of the merge, not a day."""
    try:
        d = dt.datetime.strptime(s.strip(), "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
    except ValueError:
        raise SystemExit(f"timestamp must be exact UTC 'YYYY-MM-DDTHH:MM:SSZ', got {s!r}")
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
        e0 = parse_ts(opts["--e0"]) if "--e0" in opts else None
        datas, notes = load_universe_v1(asof_ms)
        rows, n = table_rows(datas, asof_ms, e0)
        txt = render_table(rows, n, asof_ms, equity, notes, sha, e0_ms=e0)
        (outdir / "table_v1.json").write_text(json.dumps(dict(asof_ms=asof_ms, e0_ms=e0, rows=rows, n_active=n, code_sha256=sha), indent=1), encoding="utf-8")
        (outdir / "table_v1.md").write_text(txt, encoding="utf-8")
    elif cmd == "paper":
        if "--e0" not in opts:
            raise SystemExit("paper needs --e0 YYYY-MM-DDTHH:MM:SSZ (the exact UTC instant the preregistration was merged; it is an input, not part of the code hash)")
        e0 = parse_ts(opts["--e0"])
        end = parse_ts(opts["--end"]) if "--end" in opts else None
        datas, notes = load_universe_v1(asof_ms)
        txt = render_paper(paper_track(datas, e0, end_ms=end), e0, sha, notes, end_ms=end)
        (outdir / "paper_v1.md").write_text(txt, encoding="utf-8")
    else:
        raise SystemExit("usage: trendsetup_v1.py table|paper [--equity N] [--out DIR] [--asof-ms MS] [--e0 TS] [--end TS]")
    print(txt)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
