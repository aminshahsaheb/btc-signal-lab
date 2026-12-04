#!/usr/bin/env python3
"""D_min analysis for the Trend Setup v1 Step 2 test. RESEARCH ONLY, DESCRIPTIVE. Not part of the frozen preregistered code and it changes nothing in it.

Question: which value of D_min (the smallest benchmark drawdown for which the Step 2 ratio test means anything) would be the best choice, and is 0.30 a sound one?
The preregistration locked D_min = 0.30 at E0 (2026-12-04T11:03:16Z, the merge of PR #45). This script only informs the owner whether a re-registration with another value would be worth it.

THE FILTERS BELOW WERE WRITTEN BEFORE THE FIRST RUN. The rule's own historical results are NOT an input to the choice (the rule was designed on this history, so choosing D_min so that the rule passes would be tuning;
the script prints only the rule's average exposure, which is needed to build a no-skill comparison, and never its returns or drawdown).

  F1  decidable in 24 months: share of historical start days whose 24-month window has MDD_hold >= D must be >= 90% (so a final INCONCLUSIVE is at most 10%), in BOTH start sets below.
  F2  decidable in 12 months: share of start days whose 12-month window has MDD_hold >= D must be >= 70% (the extension to 24 months is the exception), in BOTH start sets.
  F3  plateau: the 24-month decidable share must not change by more than 5 percentage points between D - 0.05 and D + 0.05 (the verdict must not hang on the exact number), in BOTH start sets.
  F4  dilution: report, for an exposure-matched NO-SKILL random-timing strategy, the share that passes MDD_null / MDD_hold < 0.6 among windows with MDD_hold >= D. A higher D must not make a no-skill pass easier;
      this is reported and checked, it does not select by itself.
  Choice: among the grid values that pass F1, F2 and F3, take the LARGEST (the strongest stress that the market still usually delivers). If none passes, say so.

Start sets: U8 = every start day on which at least 8 coins are active (about mid-2018 onward; coins enter the benchmark when they are ready, as in paper_track);
            U26 = every start day on which all 26 coins are active (the official benchmark has all 26 at E0; the history of that set is short).
The benchmark is comparator 2 exactly as paper_track builds it (equal weight of the coins active at the first eligible decision, no rebalancing, entry cost 0.08% once, marked at daily opens, a missing open is
carried at its last value); three windows are checked against paper_track itself before anything is reported.
Limits: overlapping windows (about 8 independent 12-month windows and about 4 independent 24-month windows in U8, fewer in U26), survivorship (the 26 coins are the ones still listed, which makes historical
drawdowns of this basket smaller than a basket chosen in the past would have had, so the decidable shares here are conservative), and nothing here is evidence about the rule. UNPROVEN.
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trendsetup as T  # noqa: E402
import trendsetup_v1 as V  # noqa: E402

DAY = T.DAY_MS
C = T.C_SIDE
D_GRID = [0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45, 0.50, 0.60, 0.70]
LENS = {"12m": 365, "24m": 730}
RATIO_MAX = 0.6
SEED = 20261204
MEAN_SPELL = 30.0  # mean length of an in-position spell of the no-skill strategy, in days
P_GRID = [0.2, 0.6, 0.8]


def ffill_cols(O):
    return np.column_stack([V._ffill(O[:, a]) for a in range(O.shape[1])])


def hold_curve(Of, act, s, L):
    """Equity of comparator 2 at the end of days s..s+L-1 (length L), or None if fewer than MIN_ACTIVE coins are active at the first decision."""
    hs = act[s - 1]
    k = int(hs.sum())
    if k < T.MIN_ACTIVE:
        return None, k
    base = Of[s, hs]
    v = (Of[s:s + L + 1][:, hs] / base).sum(axis=1) / k
    eq = (1.0 - C) * v[1:] / v[0]
    return eq, k


def mdd_of_equity(eq):
    peak = np.maximum.accumulate(np.r_[1.0, eq])[1:]
    return float(((peak - eq) / peak).max())


def mdd_batch_returns(r):
    """r shape (n, L): daily returns of n simulated paths. Returns the max drawdown of each path (positive fraction)."""
    eq = np.cumprod(1.0 + r, axis=1)
    peak = np.maximum.accumulate(np.concatenate([np.ones((r.shape[0], 1)), eq], axis=1), axis=1)[:, 1:]
    return ((peak - eq) / peak).max(axis=1)


def self_check(datas, G, Of, act, starts):
    """Three windows: the MDD computed here must equal the MDD computed from paper_track's Rh with T._equity_stats."""
    t = G["t"]
    out = []
    for s in starts:
        L = 365
        eq, k = hold_curve(Of, act, s, L)
        mine = mdd_of_equity(eq)
        res = V.paper_track(datas, int(t[s]) - 1, end_ms=int(t[s + L]))
        rh = res["Rh"][s:s + L]
        theirs = T._equity_stats(rh)["maxdd"]
        ok = abs(mine - theirs) < 1e-12
        out.append(dict(start=time.strftime("%Y-%m-%d", time.gmtime(int(t[s]) / 1000)), k=k, mdd_here=mine, mdd_paper_track=theirs, equal=ok))
        if not ok:
            raise SystemExit(f"SELF-CHECK FAILED at {out[-1]}")
    return out


def share(x, d):
    x = np.asarray(x)
    return float((x >= d).mean()) if len(x) else float("nan")


def pct(x, q):
    return float(np.percentile(x, q)) if len(x) else float("nan")


def main():
    t0 = time.time()
    asof_ms = int(time.time() * 1000) // DAY * DAY
    datas, notes = V.load_universe_v1(asof_ms)
    ok_coins = sorted(datas)
    G = V.grid(datas, None)
    O, B, ready, member, t = G["O"], G["B"], G["ready"], G["member"], G["t"]
    Tn = len(t)
    act = ready == 1.0
    Of = ffill_cols(O)
    iso = lambda ms: time.strftime("%Y-%m-%d", time.gmtime(int(ms) / 1000))
    rep = dict(asof=iso(asof_ms), coins_loaded=len(ok_coins), grid_first=iso(t[0]), grid_last=iso(t[-1]), d_grid=D_GRID)

    nact = act.sum(axis=1)
    # start sets
    starts_all = [s for s in range(2, Tn - 1) if nact[s - 1] >= 8]
    starts26 = [s for s in starts_all if nact[s - 1] == 26]
    rep["u8_first_start"] = iso(t[starts_all[0]]) if starts_all else None
    rep["u26_first_start"] = iso(t[starts26[0]]) if starts26 else None

    # self-check against paper_track (three windows spread over U8)
    pick = [starts_all[0] + 5, starts_all[len(starts_all) // 2], starts26[len(starts26) // 2] if starts26 else starts_all[-400]]
    rep["self_check"] = self_check(datas, G, Of, act, pick)

    # MDD_hold per start day, both horizons
    mdd = {}
    for name, L in LENS.items():
        for sname, S in (("U8", starts_all), ("U26", starts26)):
            vals, idx = [], []
            for s in S:
                if s + L > Tn - 1:
                    break
                eq, k = hold_curve(Of, act, s, L)
                if eq is None:
                    continue
                vals.append(mdd_of_equity(eq))
                idx.append(s)
            mdd[(name, sname)] = (np.array(idx), np.array(vals))

    tab = {}
    for (name, sname), (idx, vals) in mdd.items():
        tab[f"{name}_{sname}"] = dict(n=int(len(vals)), first=iso(t[idx[0]]) if len(idx) else None, last=iso(t[idx[-1]]) if len(idx) else None,
                                       pctl={str(q): pct(vals, q) for q in (0, 5, 25, 50, 75, 95, 100)}, share_ge={f"{d:.2f}": share(vals, d) for d in D_GRID})
    rep["mdd_hold"] = tab

    # quarterly-start table (U8) for the owner: "if E0 had been this day"
    q_rows = []
    idx12, v12 = mdd[("12m", "U8")]
    idx24, v24 = mdd[("24m", "U8")]
    m24 = dict(zip(idx24.tolist(), v24.tolist()))
    for s, v in zip(idx12.tolist(), v12.tolist()):
        d = time.gmtime(int(t[s]) / 1000)
        if d.tm_mday == 1 and d.tm_mon in (1, 4, 7, 10):
            q_rows.append(dict(start=iso(t[s]), k=int(nact[s - 1]), mdd12=v, mdd24=m24.get(s)))
    rep["quarterly_starts_U8"] = q_rows

    # filters F1..F3
    flt = {}
    for d in D_GRID:
        row = {}
        for sname in ("U8", "U26"):
            s24 = share(mdd[("24m", sname)][1], d)
            s12 = share(mdd[("12m", sname)][1], d)
            lo = share(mdd[("24m", sname)][1], round(d - 0.05, 2))
            hi = share(mdd[("24m", sname)][1], round(d + 0.05, 2))
            row[sname] = dict(share24=s24, share12=s12, plateau_change_pp=100 * (lo - hi), F1=bool(s24 >= 0.90), F2=bool(s12 >= 0.70), F3=bool(abs(lo - hi) <= 0.05))
        row["F123"] = all(row[s][f] for s in ("U8", "U26") for f in ("F1", "F2", "F3"))
        flt[f"{d:.2f}"] = row
    rep["filters"] = flt
    passing = [float(k) for k, v in flt.items() if v["F123"]]
    rep["chosen_by_pre_declared_rule"] = max(passing) if passing else None

    # exposure of the rule and of the always-long scaled comparator, over all days with all 26 coins active (exposure only: no returns, no drawdown of the rule are printed)
    e_rule = e_b = float("nan")
    if starts26:
        res = V.paper_track(datas, int(t[starts26[0]]) - 1)
        c = np.isfinite(res["R"]) & np.isfinite(res["Rb"])
        e_rule = float(np.nanmean(np.where(c, res["E"], np.nan)))
        e_b = float(np.nanmean(np.where(c, res["Eb"], np.nan)))
    p_match = e_rule / e_b if e_b and np.isfinite(e_b) else float("nan")
    rep["exposure"] = dict(rule_avg=e_rule, always_long_scaled_avg=e_b, p_matched=p_match)

    # F4: no-skill random-timing null (U26 windows, 12 months, one window every 7 start days)
    rng = np.random.default_rng(SEED)
    nsim = 40
    L = 365
    Bf = np.nan_to_num(B)
    with np.errstate(divide="ignore", invalid="ignore"):
        RO = O[1:] / O[:-1] - 1.0
    RO = np.vstack([RO, np.full((1, O.shape[1]), np.nan)])
    RO = np.nan_to_num(RO)  # days without both opens earn nothing in this null (only weights on active coins are positive, so this only touches stale or delisted days)
    pgrid = sorted(set([round(p, 3) for p in P_GRID] + ([round(p_match, 3)] if np.isfinite(p_match) else [])))
    sel = starts26[::7]
    sel = [s for s in sel if s + L <= Tn - 1]
    null = {str(p): dict(mdd_hold=[], ratio=[], exposure=[]) for p in pgrid}
    q_out = 1.0 / MEAN_SPELL
    for s in sel:
        eq_h, k = hold_curve(Of, act, s, L)
        mh = mdd_of_equity(eq_h)
        j = np.arange(s, s + L)
        w_base = np.where(act[j - 1], Bf[j - 1], 0.0)  # (L, K) weight if in position, decided at the close of the previous bar
        nm = np.maximum((member[j - 1] == 1.0).sum(axis=1), 1)[None, :]
        for p in pgrid:
            q_in = min(1.0, q_out * p / (1.0 - p)) if p < 1 else 1.0
            u = rng.random((nsim, L, O.shape[1]))
            st = np.zeros((nsim, L, O.shape[1]))
            cur = (rng.random((nsim, O.shape[1])) < p).astype(float)
            prev_w = np.zeros((nsim, O.shape[1]))  # the account starts flat at the first eligible decision, as in paper_track
            for i in range(L):
                flip = np.where(cur == 1.0, u[:, i, :] < q_out, u[:, i, :] < q_in)
                cur = np.where(flip, 1.0 - cur, cur)
                st[:, i, :] = cur
            W = st * w_base[None, :, :]
            Wprev = np.concatenate([prev_w[:, None, :], W[:, :-1, :]], axis=1)
            r = ((W * RO[j][None, :, :]).sum(axis=2) - C * np.abs(W - Wprev).sum(axis=2)) / nm
            mn = mdd_batch_returns(r)
            null[str(p)]["mdd_hold"] += [mh] * nsim
            null[str(p)]["ratio"] += (mn / mh).tolist()
            null[str(p)]["exposure"] += (W.sum(axis=2) / nm).mean(axis=1).tolist()
    f4 = {}
    for p, v in null.items():
        mh = np.array(v["mdd_hold"])
        ra = np.array(v["ratio"])
        row = {}
        for d in D_GRID:
            m = mh >= d
            row[f"{d:.2f}"] = dict(n=int(m.sum()), pass_rate=float((ra[m] < RATIO_MAX).mean()) if m.any() else None)
        f4[p] = dict(avg_exposure=float(np.mean(v["exposure"])), by_d=row)
    rep["F4_null"] = dict(windows=len(sel), sims_per_window=nsim, mean_spell_days=MEAN_SPELL, by_p=f4)
    # analytic constant-mix reference: a constant fraction p of the benchmark's log growth has drawdown 1-(1-D)^p
    rep["constant_mix_p_star"] = {f"{d:.2f}": float(np.log(1 - RATIO_MAX * d) / np.log(1 - d)) for d in D_GRID}
    rep["runtime_s"] = round(time.time() - t0, 1)
    return rep


def render(rep):
    L = ["# D_min analysis (research only, descriptive, UNPROVEN)", "", f"as of {rep['asof']}; {rep['coins_loaded']} coins loaded; grid {rep['grid_first']} to {rep['grid_last']}; U8 starts from {rep['u8_first_start']}, U26 starts from {rep['u26_first_start']}", "",
         "## Self-check against paper_track (comparator 2)", ""]
    for x in rep["self_check"]:
        L.append(f"- start {x['start']}, {x['k']} coins: MDD here {x['mdd_here']:.6f}, paper_track {x['mdd_paper_track']:.6f}, equal={x['equal']}")
    L += ["", "## Benchmark MDD_hold over historical windows", "", "| set | n starts | first | last | min | p5 | p25 | median | p75 | p95 | max |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for k, v in rep["mdd_hold"].items():
        p = v["pctl"]
        L.append(f"| {k} | {v['n']} | {v['first']} | {v['last']} | {p['0']:.2f} | {p['5']:.2f} | {p['25']:.2f} | {p['50']:.2f} | {p['75']:.2f} | {p['95']:.2f} | {p['100']:.2f} |")
    L += ["", "## Share of windows with MDD_hold >= D", "", "| D | " + " | ".join(rep["mdd_hold"].keys()) + " |", "|---|" + "---|" * len(rep["mdd_hold"])]
    for d in rep["d_grid"]:
        L.append(f"| {d:.2f} | " + " | ".join(f"{100 * v['share_ge'][f'{d:.2f}']:.0f}%" for v in rep["mdd_hold"].values()) + " |")
    L += ["", "## Quarterly starts (U8): MDD_hold if E0 had been this day", "", "| start | coins | 12m | 24m |", "|---|---|---|---|"]
    for r in rep["quarterly_starts_U8"]:
        L.append(f"| {r['start']} | {r['k']} | {r['mdd12']:.2f} | {'' if r['mdd24'] is None else format(r['mdd24'], '.2f')} |")
    L += ["", "## Filters F1 (>=90% decidable by 24m), F2 (>=70% by 12m), F3 (plateau <=5pp per +-0.05)", "", "| D | U8 24m | U8 12m | U8 plateau pp | U26 24m | U26 12m | U26 plateau pp | F1,F2,F3 all |", "|---|---|---|---|---|---|---|---|"]
    for d, v in rep["filters"].items():
        a, b = v["U8"], v["U26"]
        L.append(f"| {d} | {100 * a['share24']:.0f}% | {100 * a['share12']:.0f}% | {a['plateau_change_pp']:.0f} | {100 * b['share24']:.0f}% | {100 * b['share12']:.0f}% | {b['plateau_change_pp']:.0f} | {'PASS' if v['F123'] else 'no'} |")
    L += ["", f"Value chosen by the pre-declared rule (largest D passing F1, F2, F3): **{rep['chosen_by_pre_declared_rule']}**", "",
          f"## Exposure (rule's returns and drawdown are deliberately not printed)", "", f"- rule average exposure {rep['exposure']['rule_avg']:.3f}, always-long scaled comparator {rep['exposure']['always_long_scaled_avg']:.3f}, matched no-skill in-position probability p = {rep['exposure']['p_matched']:.3f}", "",
          "## F4: no-skill random-timing strategy, pass rate of MDD_null / MDD_hold < 0.6 among U26 12-month windows with MDD_hold >= D", "",
          f"{rep['F4_null']['windows']} windows x {rep['F4_null']['sims_per_window']} simulations, mean in-position spell {rep['F4_null']['mean_spell_days']:.0f} days", "",
          "| p (avg exposure) | " + " | ".join(f"D={d:.2f}" for d in rep["d_grid"]) + " |", "|---|" + "---|" * len(rep["d_grid"])]
    for p, v in rep["F4_null"]["by_p"].items():
        L.append(f"| {p} ({v['avg_exposure']:.2f}) | " + " | ".join("n/a" if v["by_d"][f"{d:.2f}"]["pass_rate"] is None else f"{100 * v['by_d'][f'{d:.2f}']['pass_rate']:.0f}% (n={v['by_d'][f'{d:.2f}']['n']})" for d in rep["d_grid"]) + " |")
    L += ["", "Constant-mix reference: the largest constant fraction p of the benchmark that still passes the ratio test, by D (a constant mix of p benchmark and 1-p cash, rebalanced continuously: drawdown 1-(1-D)^p):", "",
          "| D | " + " | ".join(f"{d:.2f}" for d in rep["d_grid"]) + " |", "|---|" + "---|" * len(rep["d_grid"]),
          "| p* | " + " | ".join(f"{rep['constant_mix_p_star'][f'{d:.2f}']:.2f}" for d in rep["d_grid"]) + " |", "", f"runtime {rep['runtime_s']} s", ""]
    return "\n".join(L)


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "dmin_out")
    out.mkdir(parents=True, exist_ok=True)
    rep = main()
    txt = render(rep)
    (out / "dmin_analysis.md").write_text(txt, encoding="utf-8")
    (out / "dmin_analysis.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print(txt)
