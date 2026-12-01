"""Evaluation of the preregistered Steps 2 and 3 for Trend Setup v1 (specs/trend-setup/PREREG_TREND_STEPS_v1.md, sections 2 to 4).

This file fixes the analysis BEFORE E0 so that it cannot be chosen after the data. It contains no tunable choice: the coverage threshold, the ratio threshold, the bootstrap
(calendar-indexed circular blocks of 30 days, 10,000 resamples, numpy.random.default_rng(20261201), percentiles 5 and 95) and the verdict order are constants copied from the
preregistration. D_min is an input (--d-min) and must equal the number written in the preregistration. The rule itself is not in this file: it comes from trendsetup_v1.paper_track.

UNPROVEN. Tests are synthetic and by the author of this code; no independent review yet.
Run: python -I -B research/trend-setup/evaluate_trend_steps.py step2 --e0-file specs/trend-setup/E0.txt --window 12|24 --d-min 0.30 [--out DIR] [--label TEXT]
     python -I -B research/trend-setup/evaluate_trend_steps.py step3 --e0-file specs/trend-setup/E0.txt [--out DIR] [--label TEXT]
--label puts a banner at the top of the report (used to mark a rehearsal on a PAST window, which is a plumbing check and never a result).
A window is evaluated only when it is complete (the grid reaches the exclusive end) and the day after the end has closed; otherwise the status is WINDOW_NOT_COMPLETE.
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
import trendsetup as T  # noqa: E402
import trendsetup_v1 as V  # noqa: E402

VERSION = "evaluate-trend-steps-v1"
COVERAGE_MIN = 0.95
RATIO_MAX = 0.6
N_BOOT = 10_000
BLOCK = 30
SEED = 20261201
LOWER_PCT, UPPER_PCT = 5.0, 95.0
DAY_MS = T.DAY_MS


class E0FileError(ValueError):
    pass


# ----------------------------------------------------------------------------- E0.txt
def add_months(d: dt.date, k: int) -> dt.date:
    """Calendar-month addition; 29 February in a year that has no 29 February becomes 1 March (the only day that does not exist)."""
    m0 = d.month - 1 + k
    y, m = d.year + m0 // 12, m0 % 12 + 1
    try:
        return dt.date(y, m, d.day)
    except ValueError:
        return dt.date(y, 3, 1)  # only 29 February can fail here, and the target month is then February


def midnight_ms(d: dt.date) -> int:
    return int(dt.datetime(d.year, d.month, d.day, tzinfo=dt.timezone.utc).timestamp() * 1000)


def expected_ends(e0_ms: int) -> dict:
    d0 = dt.datetime.fromtimestamp(e0_ms / 1000, dt.timezone.utc).date()
    return dict(STEP2_END_12M=midnight_ms(add_months(d0, 12)), STEP2_END_24M=midnight_ms(add_months(d0, 24)), STEP3_END=midnight_ms(add_months(d0, 36)))


def parse_e0_file(text: str) -> dict:
    """Exactly four lines E0=, STEP2_END_12M=, STEP2_END_24M=, STEP3_END=, each an exact UTC timestamp; the three ends must equal the rule of the preregistration (section 2)."""
    keys = ("E0", "STEP2_END_12M", "STEP2_END_24M", "STEP3_END")
    got = {}
    lines = [ln for ln in text.splitlines() if ln.strip()]
    if len(lines) != 4:
        raise E0FileError(f"E0.txt must have exactly 4 non-empty lines, found {len(lines)}")
    for ln in lines:
        if "=" not in ln:
            raise E0FileError(f"bad line {ln!r}")
        k, v = ln.split("=", 1)
        k = k.strip()
        if k not in keys or k in got:
            raise E0FileError(f"unexpected or repeated key {k!r}")
        got[k] = _parse_ts(v)
    if set(got) != set(keys):
        raise E0FileError("missing keys")
    exp = expected_ends(got["E0"])
    for k, v in exp.items():
        if got[k] != v:
            raise E0FileError(f"{k} is not 00:00:00Z of the E0 date plus the preregistered number of months (expected {_iso(v)}, found {_iso(got[k])})")
    return got


def _parse_ts(s: str) -> int:
    try:
        d = dt.datetime.strptime(s.strip(), "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
    except ValueError:
        raise E0FileError(f"timestamp must be exact UTC 'YYYY-MM-DDTHH:MM:SSZ', got {s!r}")
    return int(d.timestamp() * 1000)


def _iso(ms: int) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(ms / 1000))


# ----------------------------------------------------------------------------- window
def window(res: dict, e0_ms: int, end_ms: int) -> dict:
    """Calendar-indexed view of a paper_track result: days j with E0 < t[j] < END and an open at j+1 (positions 2 .. Tn-2 of the grid). 'complete' = the grid reaches the exclusive end."""
    t = np.asarray(res["t"])
    n = len(t)
    idx = np.arange(n)
    cal = (idx >= 2) & (idx <= n - 2) & (t > e0_ms) & (t < end_ms)
    L = int(cal.sum())
    if L != int(res["calendar_days"]):
        raise ValueError(f"calendar days disagree: window {L}, paper_track {res['calendar_days']} (paper_track must be run with the same e0 and end)")
    R, Rb, Rh = (np.asarray(res[k])[cal] for k in ("R", "Rb", "Rh"))
    E, Eb = np.asarray(res["E"])[cal], np.asarray(res["Eb"])[cal]
    counted = np.isfinite(R)
    return dict(L=L, complete=bool(n > 0 and t[-1] >= end_ms), counted=counted, n_counted=int(counted.sum()), R=R, Rb=Rb, Rh=Rh, E=E, Eb=Eb,
                D=np.where(counted & np.isfinite(Rb), R - Rb, np.nan), entries=int(res["entries"]))


def _series_stats(x: np.ndarray) -> dict:
    s = T._equity_stats(x[np.isfinite(x)])  # cumulative product of 1 + r over the counted days from 1.0; MDD = max (peak - equity) / peak, a positive fraction
    return dict(days=s["days"], cum=s["cum"], maxdd=s["maxdd"])


def _common(w: dict, step: int) -> dict:
    cov = w["n_counted"] / w["L"] if w["L"] else float("nan")
    return dict(step=step, calendar_days=w["L"], counted_days=w["n_counted"], coverage=cov, window_complete=w["complete"], coverage_min=COVERAGE_MIN)


def _report_numbers(w: dict) -> dict:
    c = w["counted"]
    return dict(rule=_series_stats(np.where(c, w["R"], np.nan)), comparator1_alwayslong_volscaled=_series_stats(np.where(c, w["Rb"], np.nan)),
                comparator2_buyhold=_series_stats(np.where(c, w["Rh"], np.nan)),
                avg_exposure_rule=float(np.nanmean(np.where(c, w["E"], np.nan))) if w["n_counted"] else float("nan"),
                avg_exposure_comparator1=float(np.nanmean(np.where(c, w["Eb"], np.nan))) if w["n_counted"] else float("nan"),
                entries_rule=w["entries"])


# ----------------------------------------------------------------------------- Step 2 (risk claim)
def evaluate_step2(res: dict, e0_ms: int, end_ms: int, d_min: float, final: bool) -> dict:
    """PASS if MDD_rule / MDD_hold < RATIO_MAX when MDD_hold >= d_min; NOT PROVEN otherwise. Coverage below COVERAGE_MIN, or MDD_hold < d_min at the final (24-month) evaluation, is INCONCLUSIVE.
    MDD_hold < d_min at the first (12-month) evaluation is INCONCLUSIVE with extend = True (the window continues once, to 24 months). A coverage failure never extends the window."""
    if not (0.0 < d_min < 1.0):
        raise ValueError("D_min must be a fraction strictly between 0 and 1")
    w = window(res, e0_ms, end_ms)
    out = _common(w, 2)
    out.update(d_min=d_min, ratio_max=RATIO_MAX, final=bool(final), extend=False)
    if not w["complete"]:
        out.update(status="WINDOW_NOT_COMPLETE", reason="the data does not reach the exclusive end of the window")
        return out
    if w["L"] == 0 or out["coverage"] < COVERAGE_MIN:
        out.update(status="INCONCLUSIVE", reason="coverage")
        return out
    nums = _report_numbers(w)
    out.update(nums)
    mdd_rule, mdd_hold = nums["rule"]["maxdd"], nums["comparator2_buyhold"]["maxdd"]
    out.update(mdd_rule=mdd_rule, mdd_hold=mdd_hold)
    if not (mdd_hold >= d_min):
        out.update(status="INCONCLUSIVE", reason="d_min", extend=not final)
        return out
    ratio = mdd_rule / mdd_hold
    out.update(ratio=ratio, status="PASS" if ratio < RATIO_MAX else "NOT PROVEN", reason="ratio")
    return out


# ----------------------------------------------------------------------------- Step 3 (return claim)
def bootstrap_means(D: np.ndarray, R: np.ndarray, n_boot: int = N_BOOT, block: int = BLOCK, seed: int = SEED, chunk: int = 250):
    """Calendar-indexed circular block bootstrap, paired. D and R have one entry per calendar day of the window (NaN = uncounted day, which keeps its position).
    m = ceil(L / block); starts = default_rng(seed).integers(0, L, size=(n_boot, m)); resample r = positions (starts[r, b] + i) mod L for i < block, blocks concatenated and cut to L.
    The statistic is the mean over the counted days among the resampled positions (uncounted positions are skipped, not zero). Returns the two arrays of resampled means."""
    D, R = np.asarray(D, float), np.asarray(R, float)
    L = len(D)
    if L == 0 or len(R) != L:
        raise ValueError("D and R must be non-empty and of equal length")
    m = -(-L // block)
    rng = np.random.default_rng(seed)
    starts = rng.integers(0, L, size=(n_boot, m))
    okD, okR = np.isfinite(D), np.isfinite(R)
    Dv, Rv = np.where(okD, D, 0.0), np.where(okR, R, 0.0)
    off = np.arange(block)
    mD, mR = np.empty(n_boot), np.empty(n_boot)
    for a in range(0, n_boot, chunk):
        pos = ((starts[a:a + chunk, :, None] + off[None, None, :]) % L).reshape(-1, m * block)[:, :L]
        for v, ok, out in ((Dv, okD, mD), (Rv, okR, mR)):
            cnt = ok[pos].sum(axis=1)
            with np.errstate(invalid="ignore", divide="ignore"):
                out[a:a + chunk] = np.where(cnt > 0, (v[pos] * ok[pos]).sum(axis=1) / cnt, np.nan)
    return mD, mR


def evaluate_step3(res: dict, e0_ms: int, end_ms: int, n_boot: int = N_BOOT, block: int = BLOCK, seed: int = SEED) -> dict:
    """Verdict order: coverage below COVERAGE_MIN is INCONCLUSIVE; else FAIL if the upper bound of mean(D) is < 0; else PASS only if the lower bounds of mean(D) and of mean(R) are both > 0; else NOT PROVEN."""
    w = window(res, e0_ms, end_ms)
    out = _common(w, 3)
    out.update(bootstrap=dict(block_days=block, resamples=n_boot, seed=seed, percentiles=[LOWER_PCT, UPPER_PCT], numpy=np.__version__))
    if not w["complete"]:
        out.update(status="WINDOW_NOT_COMPLETE", reason="the data does not reach the exclusive end of the window")
        return out
    if w["L"] == 0 or out["coverage"] < COVERAGE_MIN:
        out.update(status="INCONCLUSIVE", reason="coverage")
        return out
    out.update(_report_numbers(w))
    mD, mR = bootstrap_means(w["D"], w["R"], n_boot, block, seed)
    if np.isnan(mD).any() or np.isnan(mR).any():
        raise ValueError("a resample contained no counted day")
    lowD, upD = (float(np.percentile(mD, p)) for p in (LOWER_PCT, UPPER_PCT))
    lowR, upR = (float(np.percentile(mR, p)) for p in (LOWER_PCT, UPPER_PCT))
    meanD, meanR = float(np.nanmean(w["D"])), float(np.nanmean(w["R"]))
    out.update(mean_D=meanD, lower_D=lowD, upper_D=upD, mean_R=meanR, lower_R=lowR, upper_R=upR)
    if upD < 0:
        out.update(status="FAIL", reason="upper bound of mean(D) below 0")
    elif lowD > 0 and lowR > 0:
        out.update(status="PASS", reason="both lower bounds above 0")
    else:
        out.update(status="NOT PROVEN", reason="at least one lower bound is not above 0")
    return out


# ----------------------------------------------------------------------------- report and CLI
def code_sha256() -> str:
    return hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


def render(out: dict, e0_ms: int, end_ms: int, notes: list, sha: str, v1_sha: str, label: str = "") -> str:
    f = lambda x, p=3: "n/a" if x is None or (isinstance(x, float) and not math.isfinite(x)) else f"{x:+.{p}f}"
    L = ([f"**{label}**", ""] if label else []) + [f"# Trend Setup v1: preregistered Step {out['step']} evaluation ({VERSION})", "",
         "**UNPROVEN. Paper record under fixed cost assumptions (0.08% per side); no measured KCEX fills. The verdict below is the preregistered one and nothing more.**", "",
         f"evaluator sha256: `{sha}`; trendsetup_v1 sha256: `{v1_sha}`; v0 primitives pinned: `{V.V0_SHA256}`", "",
         f"- window: E0 = {_iso(e0_ms)}, end (exclusive) = {_iso(end_ms)}",
         f"- counted days {out['counted_days']} of {out['calendar_days']} calendar days (coverage {out['coverage'] * 100:.1f}%, minimum {COVERAGE_MIN * 100:.0f}%)",
         f"- **status: {out['status']}**" + (f" ({out['reason']})" if out.get("reason") else "")]
    if out["step"] == 2:
        L.append(f"- D_min = {out['d_min']:.4f}; final evaluation: {out['final']}; window continues to 24 months: {out['extend']}")
        if "ratio" in out:
            L.append(f"- MDD rule {out['mdd_rule']:.4f}, MDD buy-and-hold {out['mdd_hold']:.4f}, ratio {out['ratio']:.3f} (PASS needs < {RATIO_MAX})")
    else:
        b = out["bootstrap"]
        L.append(f"- bootstrap: {b['resamples']} resamples, {b['block_days']}-day circular blocks, seed {b['seed']}, numpy {b['numpy']}")
        if "mean_D" in out:
            L.append(f"- mean(D) {f(out['mean_D'], 5)}; one-sided 95% bounds: lower {f(out['lower_D'], 5)}, upper {f(out['upper_D'], 5)}")
            L.append(f"- mean(R rule) {f(out['mean_R'], 5)}; lower {f(out['lower_R'], 5)}, upper {f(out['upper_R'], 5)}")
    if "rule" in out:
        r, a, h = out["rule"], out["comparator1_alwayslong_volscaled"], out["comparator2_buyhold"]
        L += ["", "| series | cumulative return | max drawdown (positive fraction) |", "|---|---|---|",
              f"| rule (policy A) | {f(r['cum'])} | {r['maxdd']:.4f} |", f"| comparator 1 (always-long, vol-scaled) | {f(a['cum'])} | {a['maxdd']:.4f} |",
              f"| comparator 2 (raw equal-weight buy-and-hold) | {f(h['cum'])} | {h['maxdd']:.4f} |", "",
              f"average exposure: rule {out['avg_exposure_rule']:.3f}, comparator 1 {out['avg_exposure_comparator1']:.3f}; entries (a coin going from flat to long) in the window: {out['entries_rule']}"]
    L += ["", "## Data", "| symbol | status | bars | missing | early-close dropped | last | sha256(data, first 16) |", "|---|---|---|---|---|---|---|"]
    for x in notes:
        L.append(f"| {x['symbol']} | {x['status']} | {x.get('bars', '')} | {x.get('missing_days', '')} | {x.get('early_close_dropped', '')} | {x.get('last', x.get('reason', ''))} | {x.get('sha256', '')} |")
    return "\n".join(L) + "\n"


def _jsonable(o):
    if isinstance(o, dict):
        return {k: _jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_jsonable(v) for v in o]
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    return o


def main(argv):
    V.check_v0_pin()
    cmd = argv[1] if len(argv) > 1 else ""
    opts = dict(zip(argv[2::2], argv[3::2]))
    if cmd not in ("step2", "step3") or "--e0-file" not in opts:
        raise SystemExit("usage: evaluate_trend_steps.py step2|step3 --e0-file FILE [--window 12|24] [--d-min X] [--out DIR] [--label TEXT]")
    e0f = parse_e0_file(Path(opts["--e0-file"]).read_text(encoding="utf-8"))
    e0 = e0f["E0"]
    if cmd == "step2":
        if opts.get("--window") not in ("12", "24") or "--d-min" not in opts:
            raise SystemExit("step2 needs --window 12|24 and --d-min X (the number written in the preregistration)")
        end = e0f["STEP2_END_12M"] if opts["--window"] == "12" else e0f["STEP2_END_24M"]
    else:
        end = e0f["STEP3_END"]
    now_ms = int(time.time() * 1000)
    if now_ms < end + DAY_MS:
        raise SystemExit(f"window not complete: the day after the end ({_iso(end)}) has not closed yet")
    datas, notes = V.load_universe_v1(end + DAY_MS)
    res = V.paper_track(datas, e0, end_ms=end)
    if cmd == "step2":
        out = evaluate_step2(res, e0, end, float(opts["--d-min"]), final=(opts["--window"] == "24"))
    else:
        out = evaluate_step3(res, e0, end)
    outdir = Path(opts.get("--out", "evaluate_trend_out"))
    outdir.mkdir(parents=True, exist_ok=True)
    txt = render(out, e0, end, notes, code_sha256(), V.code_sha256(), label=opts.get("--label", ""))
    (outdir / f"eval_{cmd}.md").write_text(txt, encoding="utf-8")
    (outdir / f"eval_{cmd}.json").write_text(json.dumps(_jsonable(out), indent=1), encoding="utf-8")
    print(txt)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
