"""Evaluation of the preregistered Steps 2 and 3 for Trend Setup v1 (specs/trend-setup/PREREG_TREND_STEPS_v1_REG2.md, sections 2 to 4).

This file fixes the analysis BEFORE E0 so that it cannot be chosen after the data. It contains no tunable choice: the coverage rule (every calendar day of the window must be counted, 100%), the
ratio threshold, the bootstrap (calendar-indexed circular blocks of 30 days, 10,000 resamples, numpy.random.default_rng(20261201), percentiles 5 and 95, numpy 2.5.3 enforced at run time) and
the verdict order are constants copied from the preregistration. D_min is read from a committed file (--d-min-file, one line D_MIN=0.30), never typed on a command line. The rule itself is not
in this file: it comes from trendsetup_v1.paper_track.

OFFICIAL RUN. Every evaluation first checks, and stops on any mismatch: the numpy version; the v0 primitive pin; the sha256 of trendsetup_v1.py and of this file against CODE_SHA256_V1.txt and
CODE_SHA256_EVAL_REG2.txt; the E0 file (exactly four lines, ends equal to the preregistered month rule); and, after loading, that ALL 26 coins of the fixed universe loaded (a run with fewer is an
infrastructure failure, never an evaluation). A run is OFFICIAL only if (1) it reads specs/trend-setup/E0_REG2.txt (and, for step 2, specs/trend-setup/D_MIN_REG2.txt) and (2) it runs inside the GitHub workflow
run-trend-eval-reg2.yml of the repository aminshahsaheb/btc-signal-lab on refs/heads/main (GITHUB_ACTIONS, GITHUB_REPOSITORY, GITHUB_REF and the full GITHUB_WORKFLOW_REF say so; a fork's main does not
pass); this is a guard against accident and against a normal run in a fork, not against someone who forges the environment, which the reviewer checks in the workflow log. An official run refuses --label; any other run is a rehearsal and is refused unless it carries --label (the report starts with it). The public report formatter render() can never produce an official report: it needs a label and always prints `official run: False`; only main(), after every check above, uses the internal formatter that can print `official run: True`. An official step 2 also requires
D_MIN_REG2.txt to equal the number registered in the preregistration (the line D_MIN_REGISTERED=). The evaluator cannot prove that E0_REG2.txt equals the pull-request merge time: the reviewer checks that.

UNPROVEN. Tests are synthetic and by the author of this code; no independent review yet.
Run: python -I -B research/trend-setup/evaluate_trend_steps_reg2.py step2 --e0-file specs/trend-setup/E0_REG2.txt --window 12|24 --d-min-file specs/trend-setup/D_MIN_REG2.txt [--out DIR] [--label TEXT]
     python -I -B research/trend-setup/evaluate_trend_steps_reg2.py step3 --e0-file specs/trend-setup/E0_REG2.txt [--out DIR] [--label TEXT]
A window is evaluated only when it is complete (the grid reaches the exclusive end) and the day after the end has closed; otherwise the status is WINDOW_NOT_COMPLETE.
A calendar day is COUNTED only if the rule, comparator 1 and comparator 2 all have a finite return that day. A day that is thin (fewer than MIN_ACTIVE active coins) or unpriced (a held position
without a valid open price) is never zero and never dropped: any uncounted day makes the window INCONCLUSIVE.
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

VERSION = "evaluate-trend-steps-v1-reg2"
COVERAGE_MIN = 1.0  # every calendar day of the window must be counted (fourth draft; the earlier drafts allowed 95%)
REQUIRED_NUMPY = "2.5.3"
RATIO_MAX = 0.6
N_BOOT = 10_000
BLOCK = 30
SEED = 20261201
LOWER_PCT, UPPER_PCT = 5.0, 95.0
DAY_MS = T.DAY_MS


class E0FileError(ValueError):
    pass


class FrozenFileError(RuntimeError):
    pass


HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
OFFICIAL_E0 = REPO / "specs" / "trend-setup" / "E0_REG2.txt"
OFFICIAL_D_MIN = REPO / "specs" / "trend-setup" / "D_MIN_REG2.txt"
PREREG = REPO / "specs" / "trend-setup" / "PREREG_TREND_STEPS_v1_REG2.md"
OFFICIAL_REPOSITORY = "aminshahsaheb/btc-signal-lab"
OFFICIAL_WORKFLOW_REF = OFFICIAL_REPOSITORY + "/.github/workflows/run-trend-eval-reg2.yml@refs/heads/main"  # compared in full, never as a suffix: a fork's workflow has the same path


class UniverseError(RuntimeError):
    pass


def is_official_context(env=None) -> bool:
    """True only inside GitHub Actions, in the repository aminshahsaheb/btc-signal-lab, on refs/heads/main, in the workflow run-trend-eval-reg2.yml of that repository. A local run, a run from another branch,
    workflow or repository (a fork's main included) is never official. The repository and the full workflow reference are compared for equality; a suffix check would accept a fork."""
    import os
    e = os.environ if env is None else env
    return (e.get("GITHUB_ACTIONS") == "true" and e.get("GITHUB_REPOSITORY") == OFFICIAL_REPOSITORY and e.get("GITHUB_REF") == "refs/heads/main"
            and e.get("GITHUB_WORKFLOW_REF") == OFFICIAL_WORKFLOW_REF)


def registered_d_min(text: str):
    """The number written in the preregistration on a line D_MIN_REGISTERED=0.30 (exactly one such line); None while the owner has not written it (the line then reads D_MIN_REGISTERED=OPEN)."""
    import re
    got = re.findall(r"^D_MIN_REGISTERED=(\S+)\s*$", text, flags=re.M)
    if len(got) != 1:
        raise E0FileError(f"the preregistration must contain exactly one D_MIN_REGISTERED= line, found {len(got)}")
    return float(got[0]) if re.fullmatch(r"0\.\d{1,4}", got[0]) and 0.0 < float(got[0]) < 1.0 else None


def require_full_universe(datas: dict, notes: list, symbols=None) -> None:
    """Every symbol of the fixed universe must have loaded. The loader may exclude a coin (fetch error, too many missing days) and carry on with at least 8 coins, which is right for a daily preview and
    wrong for an evaluation: the preregistered portfolio has 26 coins and the denominator would change."""
    want = tuple(T.UNIVERSE if symbols is None else symbols)
    missing = [s for s in want if s not in datas]
    if missing:
        why = {x["symbol"]: x.get("reason", x.get("status", "")) for x in notes if x.get("symbol") in missing}
        raise UniverseError("the fixed universe is incomplete, so this is an infrastructure failure and not an evaluation: " + "; ".join(f"{m}: {why.get(m, 'absent')}" for m in missing))


def require_numpy(version: str | None = None) -> None:
    """The bootstrap stream of numpy.random.default_rng is guaranteed only for one numpy version; any other version stops the evaluation."""
    v = np.__version__ if version is None else version
    if v != REQUIRED_NUMPY:
        raise SystemExit(f"numpy {REQUIRED_NUMPY} is required (found {v}): the preregistered bootstrap is defined for that version only")


def read_hash_file(path: Path) -> dict:
    out = {}
    for ln in path.read_text(encoding="utf-8").splitlines():
        if ln.strip():
            h, name = ln.split(None, 1)
            out[name.strip()] = h.strip()
    return out


def verify_frozen_files(here: Path = HERE) -> dict:
    """sha256 of trendsetup_v1.py and of this file must equal the committed hash files; the v0 primitives must equal the pin. Returns {file: sha256}; raises FrozenFileError on any mismatch or any missing line."""
    got = {}
    pairs = (("CODE_SHA256_V1.txt", "trendsetup.py"), ("CODE_SHA256_V1.txt", "trendsetup_v1.py"), ("CODE_SHA256_EVAL_REG2.txt", "evaluate_trend_steps_reg2.py"))
    for hf, name in pairs:
        want = read_hash_file(here / hf).get(name)
        have = hashlib.sha256((here / name).read_bytes()).hexdigest()
        if want is None:
            raise FrozenFileError(f"{hf} has no line for {name}")
        if have != want:
            raise FrozenFileError(f"{name} does not match {hf}: file {have}, committed {want}")
        got[name] = have
    if got["trendsetup.py"] != V.V0_SHA256:
        raise FrozenFileError("trendsetup.py does not match the pin inside trendsetup_v1.py")
    return got


def parse_d_min_file(text: str) -> float:
    """Exactly one non-empty line D_MIN=<decimal fraction with 1 to 4 digits>, strictly between 0 and 1."""
    import re
    lines = [ln for ln in text.splitlines() if ln.strip()]
    if len(lines) != 1:
        raise E0FileError(f"D_MIN file must have exactly one non-empty line, found {len(lines)}")
    m = re.fullmatch(r"D_MIN=(0\.\d{1,4})", lines[0].strip())
    if not m or not (0.0 < float(m.group(1)) < 1.0):
        raise E0FileError(f"bad D_MIN line {lines[0]!r} (expected D_MIN=0.30 style, a fraction strictly between 0 and 1)")
    return float(m.group(1))


# ----------------------------------------------------------------------------- E0_REG2.txt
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
        raise E0FileError(f"E0_REG2.txt must have exactly 4 non-empty lines, found {len(lines)}")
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
    """Calendar-indexed view of a paper_track result: days j with E0 < t[j] < END and an open at j+1 (positions 2 .. Tn-2 of the grid). 'complete' = the grid reaches the exclusive end.
    A day is counted only if R, Rb and Rh are all finite; D = R - Rb on counted days only. Every day without a finite R (or Rb) must be explained by a thin or unpriced flag of paper_track, and a day with
    a finite R must not be flagged thin or unpriced (a finite Rb must not be flagged thin or unpriced_comp1): either contradiction is refused."""
    t = np.asarray(res["t"])
    n = len(t)
    idx = np.arange(n)
    cal = (idx >= 2) & (idx <= n - 2) & (t > e0_ms) & (t < end_ms)
    L = int(cal.sum())
    if L != int(res["calendar_days"]):
        raise ValueError(f"calendar days disagree: window {L}, paper_track {res['calendar_days']} (paper_track must be run with the same e0 and end)")
    R, Rb, Rh = (np.asarray(res[k])[cal] for k in ("R", "Rb", "Rh"))
    E, Eb = np.asarray(res["E"])[cal], np.asarray(res["Eb"])[cal]
    thin, unp, unp_b = (np.asarray(res[k], dtype=bool)[cal] for k in ("thin", "unpriced", "unpriced_comp1"))
    fR, fRb, fRh = np.isfinite(R), np.isfinite(Rb), np.isfinite(Rh)
    if int((~fR & ~(thin | unp)).sum()) or int((~fRb & ~(thin | unp_b)).sum()):
        raise ValueError("a calendar day has no return and no thin or unpriced flag: the paper track lost a day")
    if int((fR & (thin | unp)).sum()) or int((fRb & (thin | unp_b)).sum()):
        raise ValueError("a calendar day has a finite return and also a thin or unpriced flag: the paper track contradicts itself")
    counted = fR & fRb & fRh
    D = np.where(counted, R - Rb, np.nan)
    if not np.array_equal(np.isfinite(D), counted):
        raise ValueError("D, R and Rb do not share one counted mask")
    return dict(L=L, complete=bool(n > 0 and t[-1] >= end_ms), counted=counted, n_counted=int(counted.sum()), R=R, Rb=Rb, Rh=Rh, E=E, Eb=Eb, D=D, entries=int(res["entries"]),
                thin_days=int(thin.sum()), unpriced_days=int(unp.sum()), unpriced_days_comp1=int(unp_b.sum()), comparator2_missing_days=int((~fRh).sum()))


def _series_stats(x: np.ndarray) -> dict:
    s = T._equity_stats(x[np.isfinite(x)])  # cumulative product of 1 + r over the counted days from 1.0; MDD = max (peak - equity) / peak, a positive fraction
    return dict(days=s["days"], cum=s["cum"], maxdd=s["maxdd"])


def _common(w: dict, step: int) -> dict:
    cov = w["n_counted"] / w["L"] if w["L"] else float("nan")
    return dict(step=step, calendar_days=w["L"], counted_days=w["n_counted"], coverage=cov, window_complete=w["complete"], coverage_min=COVERAGE_MIN,
                uncounted_days=w["L"] - w["n_counted"], thin_days=w["thin_days"], unpriced_days_rule=w["unpriced_days"], unpriced_days_comp1=w["unpriced_days_comp1"],
                comparator2_missing_days=w["comparator2_missing_days"])


def _full_coverage(w: dict) -> bool:
    return w["L"] > 0 and w["n_counted"] == w["L"]


def _report_numbers(w: dict) -> dict:
    c = w["counted"]
    return dict(rule=_series_stats(np.where(c, w["R"], np.nan)), comparator1_alwayslong_volscaled=_series_stats(np.where(c, w["Rb"], np.nan)),
                comparator2_buyhold=_series_stats(np.where(c, w["Rh"], np.nan)),
                avg_exposure_rule=float(np.nanmean(np.where(c, w["E"], np.nan))) if w["n_counted"] else float("nan"),
                avg_exposure_comparator1=float(np.nanmean(np.where(c, w["Eb"], np.nan))) if w["n_counted"] else float("nan"),
                entries_rule=w["entries"])


# ----------------------------------------------------------------------------- Step 2 (risk claim)
def evaluate_step2(res: dict, e0_ms: int, end_ms: int, d_min: float, final: bool) -> dict:
    """PASS if MDD_rule / MDD_hold < RATIO_MAX when MDD_hold >= d_min; NOT PROVEN otherwise. Any uncounted day (coverage below 100%), or MDD_hold < d_min at the final (24-month) evaluation, is INCONCLUSIVE.
    MDD_hold < d_min at the first (12-month) evaluation is INCONCLUSIVE with extend = True (the window continues once, to 24 months). A coverage failure never extends the window."""
    if not (0.0 < d_min < 1.0):
        raise ValueError("D_min must be a fraction strictly between 0 and 1")
    w = window(res, e0_ms, end_ms)
    out = _common(w, 2)
    out.update(d_min=d_min, ratio_max=RATIO_MAX, final=bool(final), extend=False)
    if not w["complete"]:
        out.update(status="WINDOW_NOT_COMPLETE", reason="the data does not reach the exclusive end of the window")
        return out
    if not _full_coverage(w):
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
    The statistic is the mean over the counted days among the resampled positions (uncounted positions are skipped, not zero; an evaluation requires 100% coverage, so no position is uncounted there
    and the skip rule only keeps the function total). Returns the two arrays of resampled means."""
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
    """Verdict order: any uncounted day (coverage below 100%) is INCONCLUSIVE; else FAIL if the upper bound of mean(D) is < 0; else PASS only if the lower bounds of mean(D) and of mean(R) are both > 0; else NOT PROVEN."""
    w = window(res, e0_ms, end_ms)
    out = _common(w, 3)
    out.update(bootstrap=dict(block_days=block, resamples=n_boot, seed=seed, percentiles=[LOWER_PCT, UPPER_PCT], numpy=np.__version__))
    if not w["complete"]:
        out.update(status="WINDOW_NOT_COMPLETE", reason="the data does not reach the exclusive end of the window")
        return out
    if not _full_coverage(w):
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
    """Public formatter: it can never produce an official report, whatever the environment says (sixth and seventh review P2). It needs a rehearsal label and always prints `official run: False`.
    The official status exists only in _render_report, which main() alone calls after every official check (files, hashes, universe, context). Python has no private functions: this separates the validated
    path from the public formatter by structure and by test, not against someone who edits the code."""
    return _render_report(out, e0_ms, end_ms, notes, sha, v1_sha, label, official=False)


def _render_report(out: dict, e0_ms: int, end_ms: int, notes: list, sha: str, v1_sha: str, label: str, official: bool) -> str:
    """Internal; only main() calls it with official=True. A report is either official (no label) or a rehearsal (a non-blank label), never both and never neither."""
    label = (label or "").strip()
    if bool(official) == bool(label):
        raise ValueError("a report is either official (no label) or a rehearsal (a non-blank label), never both and never neither")
    f = lambda x, p=3: "n/a" if x is None or (isinstance(x, float) and not math.isfinite(x)) else f"{x:+.{p}f}"
    L = ([f"**{label}**", ""] if label else []) + [f"# Trend Setup v1: preregistered Step {out['step']} evaluation ({VERSION})", "",
         "**UNPROVEN. Paper record under fixed cost assumptions (0.08% per side); no measured KCEX fills. The verdict below is the preregistered one and nothing more.**", "",
         f"evaluator sha256: `{sha}`; trendsetup_v1 sha256: `{v1_sha}`; v0 primitives pinned: `{V.V0_SHA256}`; numpy {np.__version__} (required {REQUIRED_NUMPY}); official run: {official}", "",
         f"- window: E0 = {_iso(e0_ms)}, end (exclusive) = {_iso(end_ms)}",
         f"- counted days {out['counted_days']} of {out['calendar_days']} calendar days (coverage {out['coverage'] * 100:.1f}%; every calendar day must be counted)",
         f"- uncounted days {out['uncounted_days']}: thin (fewer than {T.MIN_ACTIVE} active coins) {out['thin_days']}, unpriced for the rule {out['unpriced_days_rule']}, unpriced for comparator 1 {out['unpriced_days_comp1']}, "
         f"comparator 2 without a return {out['comparator2_missing_days']} (a day can be in several groups)",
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
              f"average exposure: rule {out['avg_exposure_rule']:.3f}, comparator 1 {out['avg_exposure_comparator1']:.3f}; entries (a coin going from flat to long, every eligible day of the window) {out['entries_rule']}. "
              "Entries are a count of events, not independent observations: they are reported for context and enter no test."]
    L += ["", "## Data", "| symbol | status | bars | missing | early-close dropped | last | sha256 (v1 data hash, full) |", "|---|---|---|---|---|---|---|"]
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


ALLOWED_OPTS = {"step2": {"--e0-file", "--window", "--d-min-file", "--out", "--label"}, "step3": {"--e0-file", "--out", "--label"}}


def main(argv):
    require_numpy()
    V.check_v0_pin()
    cmd = argv[1] if len(argv) > 1 else ""
    if cmd not in ALLOWED_OPTS:
        raise SystemExit("usage: evaluate_trend_steps_reg2.py step2|step3 --e0-file FILE [--window 12|24 --d-min-file FILE] [--out DIR] [--label TEXT]")
    if len(argv) % 2:
        raise SystemExit("every option needs a value")
    keys = argv[2::2]
    if len(set(keys)) != len(keys) or not set(keys) <= ALLOWED_OPTS[cmd]:
        raise SystemExit(f"{cmd} accepts only {sorted(ALLOWED_OPTS[cmd])}, each once")
    opts = dict(zip(keys, argv[3::2]))
    if "--e0-file" not in opts:
        raise SystemExit("--e0-file is required")
    try:
        frozen = verify_frozen_files()
    except FrozenFileError as e:
        raise SystemExit(f"frozen file check failed: {e}")
    e0_path = Path(opts["--e0-file"]).resolve()
    d_path = Path(opts["--d-min-file"]).resolve() if "--d-min-file" in opts else None
    official_paths = e0_path == OFFICIAL_E0 and (cmd == "step3" or d_path == OFFICIAL_D_MIN)
    official = official_paths and is_official_context()
    label = opts.get("--label", "")
    if official and label.strip():
        raise SystemExit("an official run carries no --label (a rehearsal label must never sit on an official result)")
    if not official and not label.strip():
        raise SystemExit("a run is official only inside the workflow run-trend-eval-reg2.yml on refs/heads/main with specs/trend-setup/E0_REG2.txt (and D_MIN_REG2.txt); every other run is a rehearsal and must carry --label TEXT")
    try:
        e0f = parse_e0_file(e0_path.read_text(encoding="utf-8"))
        d_min = parse_d_min_file(d_path.read_text(encoding="utf-8")) if cmd == "step2" and d_path is not None else None
    except (E0FileError, OSError) as e:
        raise SystemExit(f"input file check failed: {e}")
    e0 = e0f["E0"]
    if cmd == "step2":
        if opts.get("--window") not in ("12", "24") or d_min is None:
            raise SystemExit("step2 needs --window 12|24 and --d-min-file FILE (one line D_MIN=0.30 as written in the preregistration)")
        if official:
            try:
                reg = registered_d_min(PREREG.read_text(encoding="utf-8"))
            except (E0FileError, OSError) as e:
                raise SystemExit(f"preregistration check failed: {e}")
            if reg is None or reg != d_min:
                raise SystemExit(f"D_MIN_REG2.txt ({d_min}) does not equal the D_min registered in the preregistration ({'OPEN' if reg is None else reg})")
        end = e0f["STEP2_END_12M"] if opts["--window"] == "12" else e0f["STEP2_END_24M"]
    else:
        end = e0f["STEP3_END"]
    now_ms = int(time.time() * 1000)
    if now_ms < end + DAY_MS:
        raise SystemExit(f"window not complete: the day after the end ({_iso(end)}) has not closed yet")
    datas, notes = V.load_universe_v1(end + DAY_MS)
    try:
        require_full_universe(datas, notes)
    except UniverseError as e:
        raise SystemExit(str(e))
    res = V.paper_track(datas, e0, end_ms=end)
    if cmd == "step2":
        out = evaluate_step2(res, e0, end, d_min, final=(opts["--window"] == "24"))
    else:
        out = evaluate_step3(res, e0, end)
    out["official"], out["frozen_sha256"] = official, frozen
    outdir = Path(opts.get("--out", "evaluate_trend_out"))
    outdir.mkdir(parents=True, exist_ok=True)
    txt = _render_report(out, e0, end, notes, frozen["evaluate_trend_steps_reg2.py"], frozen["trendsetup_v1.py"], label=label, official=official)
    (outdir / f"eval_{cmd}.md").write_text(txt, encoding="utf-8")
    (outdir / f"eval_{cmd}.json").write_text(json.dumps(_jsonable(out), indent=1), encoding="utf-8")
    print(txt)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
