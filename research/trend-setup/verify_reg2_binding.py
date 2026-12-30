"""Binding check for TREND-V1-REG2 (docs/reviews/TREND_V1_REG2_FINAL_PLAN.md, section 10.4). It runs as a workflow step before any official evaluation and proves that E0_REG2.txt and the
registered files belong to the registration event that GitHub recorded (the merge of the registering pull request).

Run (only inside the official workflow): python -I -B research/trend-setup/verify_reg2_binding.py

Standard library only. The only network access is GET requests to api.github.com with GITHUB_TOKEN (contents: read, pull-requests: read); redirects are refused. It reads git objects and working-tree
files and writes nothing except the log and the step summary. Every failure, including any API or git error, prints a reason and exits 1 (fail closed).

It cannot show who merged, or that a reviewer or the owner approved: those are records, not properties of the code."""
import calendar
import datetime as dt
import hashlib
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

VERSION = "verify-reg2-binding-1"

REPO_ROOT = Path(__file__).resolve().parents[2]
OFFICIAL_REPOSITORY = "aminshahsaheb/btc-signal-lab"
OFFICIAL_REF = "refs/heads/main"
OFFICIAL_EVENT = "workflow_dispatch"
OFFICIAL_WORKFLOW_REF = OFFICIAL_REPOSITORY + "/.github/workflows/run-trend-eval-reg2.yml@refs/heads/main"  # compared in full
API_HOST_PREFIX = "https://api.github.com/"
BINDING_PATH = "specs/trend-setup/REG2_BINDING.txt"
E0_PATH = "specs/trend-setup/E0_REG2.txt"
PREREG_PATH = "specs/trend-setup/PREREG_TREND_STEPS_v1_REG2.md"
EVALUATOR_PATH = "research/trend-setup/evaluate_trend_steps_reg2.py"
SELF_PATH = "research/trend-setup/verify_reg2_binding.py"
WORKFLOW_PATH = ".github/workflows/run-trend-eval-reg2.yml"
ATTEMPT_1_E0 = "2026-12-04T11:03:16Z"  # the closed first registration attempt; a REG2 E0 is later than this

# Section 7.2: files that must be byte-identical at official-run time to their state at the merge commit of the registering pull request.
REGISTERED_SET = (
    "research/trend-setup/evaluate_trend_steps_reg2.py",       # F1
    "research/trend-setup/CODE_SHA256_EVAL_REG2.txt",          # F2
    "research/trend-setup/test_evaluate_trend_steps_reg2.py",  # F3
    "research/trend-setup/test_reg2_registration.py",          # F4
    "research/trend-setup/verify_reg2_binding.py",             # F5
    "research/trend-setup/test_verify_reg2_binding.py",        # F6
    ".github/workflows/run-trend-eval-reg2.yml",               # F7
    ".github/workflows/run-trend-eval.yml",                    # F9
    "research/trend-setup/run_official_reg2.py",               # F21
    "research/trend-setup/test_run_official_reg2.py",          # F22
    "research/trend-setup/test_frozen_data_behaviour_reg2.py",  # F23
    "specs/trend-setup/PREREG_TREND_STEPS_v1_REG2.md",         # F13
    "specs/trend-setup/D_MIN_REG2.txt",                        # F14
    "research/trend-setup/CODE_SHA256_V1.txt",
    "research/trend-setup/trendsetup_v1.py",
    "research/trend-setup/trendsetup.py",
)

BINDING_KEYS = ("REPO", "PR_NUMBER", "BASE_REF", "MERGE_COMMIT_SHA", "MERGED_AT", "APPROVED_HEAD_SHA", "PREREG_SHA256")
E0_KEYS = ("E0", "STEP2_END_12M", "STEP2_END_24M", "STEP3_END")
HEX40 = re.compile(r"[0-9a-f]{40}")
HEX64 = re.compile(r"[0-9a-f]{64}")
STAMP = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z")


class Refused(Exception):
    """The reason why the official run must not start."""


# ----------------------------------------------------------------------------- transport (GET only, api.github.com only, no redirect)
class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None  # urllib then raises HTTPError for the 3xx answer


_OPENER = urllib.request.build_opener(_NoRedirect())


def default_transport(url: str, headers: dict):
    """One GET request. Returns (status, body bytes)."""
    if not url.startswith(API_HOST_PREFIX):
        raise Refused("only api.github.com may be requested")
    req = urllib.request.Request(url, headers=headers, method="GET")
    with _OPENER.open(req, timeout=30) as resp:
        return resp.status, resp.read()


# ----------------------------------------------------------------------------- helpers
def parse_stamp(text: str, what: str) -> dt.datetime:
    """Exact UTC 'YYYY-MM-DDTHH:MM:SSZ' only."""
    if not isinstance(text, str) or not STAMP.fullmatch(text):
        raise Refused(f"{what} is not an exact UTC timestamp YYYY-MM-DDTHH:MM:SSZ: {text!r}")
    try:
        return dt.datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
    except ValueError:
        raise Refused(f"{what} is not a real date and time: {text!r}") from None


def window_end(d0: dt.date, months: int) -> dt.datetime:
    """00:00:00Z of d0 plus 12, 24 or 36 calendar months; 29 February in a year without one becomes 1 March. Written here independently of the evaluator."""
    if months not in (12, 24, 36):
        raise Refused(f"unsupported window length: {months}")
    year = d0.year + months // 12
    if d0.month == 2 and d0.day == 29 and not calendar.isleap(year):
        return dt.datetime(year, 3, 1, tzinfo=dt.timezone.utc)
    return dt.datetime(year, d0.month, d0.day, tzinfo=dt.timezone.utc)


def read_bytes(root: Path, rel: str) -> bytes:
    path = root / rel
    if path.is_symlink() or not path.is_file():
        raise Refused(f"missing file: {rel}")
    return path.read_bytes()


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def git(root: Path, *args: str):
    """Returns (exit status, stdout bytes). Replace objects are ignored."""
    try:
        done = subprocess.run(["git", "--no-replace-objects", "-C", str(root), *args], capture_output=True, timeout=120, env=dict(os.environ, GIT_OPTIONAL_LOCKS="0"))
    except (OSError, subprocess.SubprocessError) as err:
        raise Refused(f"git could not be run: {type(err).__name__}") from None
    return done.returncode, done.stdout


def git_checked(root: Path, what: str, *args: str) -> bytes:
    status, out = git(root, *args)
    if status != 0:
        raise Refused(what)
    return out


# ----------------------------------------------------------------------------- the checks, in the order of the table in section 10.4
def check_context(env) -> None:  # check 1
    want = (("GITHUB_EVENT_NAME", OFFICIAL_EVENT), ("GITHUB_REPOSITORY", OFFICIAL_REPOSITORY), ("GITHUB_REF", OFFICIAL_REF), ("GITHUB_WORKFLOW_REF", OFFICIAL_WORKFLOW_REF))
    for name, value in want:
        if env.get(name) != value:
            raise Refused(f"not the official REG2 context: {name} is {env.get(name)!r}, expected {value!r}")


def parse_binding(text: str) -> dict:  # check 2
    if "\r" in text:
        raise Refused("REG2_BINDING.txt must use plain line feeds")
    lines = text[:-1].split("\n") if text.endswith("\n") else text.split("\n")
    got = {}
    for line in lines:
        key, sep, value = line.partition("=")
        if not sep or key not in BINDING_KEYS:
            raise Refused(f"REG2_BINDING.txt: unexpected line {line!r}")
        if key in got:
            raise Refused(f"REG2_BINDING.txt: repeated key {key}")
        got[key] = value
    missing = [k for k in BINDING_KEYS if k not in got]
    if missing:
        raise Refused(f"REG2_BINDING.txt: missing keys {', '.join(missing)}")
    if got["REPO"] != OFFICIAL_REPOSITORY:
        raise Refused(f"REG2_BINDING.txt: REPO must be {OFFICIAL_REPOSITORY}")
    if not re.fullmatch(r"[1-9][0-9]*", got["PR_NUMBER"]):
        raise Refused("REG2_BINDING.txt: PR_NUMBER must be a positive integer")
    if got["BASE_REF"] != "main":
        raise Refused("REG2_BINDING.txt: BASE_REF must be main")
    for key in ("MERGE_COMMIT_SHA", "APPROVED_HEAD_SHA"):
        if not HEX40.fullmatch(got[key]):
            raise Refused(f"REG2_BINDING.txt: {key} must be 40 lowercase hex characters")
    parse_stamp(got["MERGED_AT"], "REG2_BINDING.txt: MERGED_AT")
    if not HEX64.fullmatch(got["PREREG_SHA256"]):
        raise Refused("REG2_BINDING.txt: PREREG_SHA256 must be 64 lowercase hex characters")
    return got


def check_registration_pr(prereg: bytes, pr_number: str) -> None:  # check 3
    try:
        text = prereg.decode("utf-8")
    except UnicodeDecodeError:
        raise Refused("the preregistration is not UTF-8") from None
    found = [ln for ln in text.split("\n") if ln.startswith("REG2_REGISTRATION_PR=")]
    if len(found) != 1:
        raise Refused(f"the preregistration must contain exactly one REG2_REGISTRATION_PR= line, found {len(found)}")
    if found[0].rstrip() != "REG2_REGISTRATION_PR=" + pr_number:
        raise Refused(f"PR_NUMBER={pr_number} does not equal the line {found[0]!r} of the preregistration")


def check_pull_request(binding: dict, token: str, transport) -> None:  # check 4
    if not token:
        raise Refused("GITHUB_TOKEN is not set")
    url = f"{API_HOST_PREFIX}repos/{binding['REPO']}/pulls/{binding['PR_NUMBER']}"
    headers = {"Accept": "application/vnd.github+json", "Authorization": "Bearer " + token, "User-Agent": VERSION, "X-GitHub-Api-Version": "2022-11-28"}
    try:
        status, body = transport(url, headers)
    except Refused:
        raise
    except urllib.error.HTTPError as err:
        raise Refused(f"the GitHub API answered {err.code}") from None
    except Exception as err:  # timeouts, connection errors and anything else: refuse
        raise Refused(f"the GitHub API request failed: {type(err).__name__}") from None
    if status != 200:
        raise Refused(f"the GitHub API answered {status}")
    try:
        data = json.loads(body.decode("utf-8"))
        merged = data["merged"]
        got = (("base.ref", data["base"]["ref"], binding["BASE_REF"]), ("base.repo.full_name", data["base"]["repo"]["full_name"], binding["REPO"]),
               ("merge_commit_sha", data["merge_commit_sha"], binding["MERGE_COMMIT_SHA"]), ("merged_at", data["merged_at"], binding["MERGED_AT"]),
               ("head.sha", data["head"]["sha"], binding["APPROVED_HEAD_SHA"]))
    except (UnicodeDecodeError, ValueError, KeyError, TypeError, AttributeError):
        raise Refused("the GitHub API answer is not the expected pull request record") from None
    if merged is not True:
        raise Refused(f"pull request {binding['PR_NUMBER']} is not merged")
    for name, value, want in got:
        if not isinstance(value, str) or value != want:
            raise Refused(f"the pull request record says {name}={value!r}, REG2_BINDING.txt says {want!r}")


def check_merge_commit(root: Path, merge: str, approved_head: str) -> str:  # check 5
    git_checked(root, f"the merge commit {merge} is not in this repository", "cat-file", "-e", merge + "^{commit}")
    running = git_checked(root, "the checked-out commit cannot be read", "rev-parse", "--verify", "HEAD^{commit}").decode().strip()
    status, _ = git(root, "merge-base", "--is-ancestor", merge, running)
    if status != 0:
        raise Refused(f"the merge commit {merge} is not an ancestor of the running commit {running}")
    parents = git_checked(root, "the parents of the merge commit cannot be read", "rev-list", "--parents", "-n", "1", merge).decode().split()[1:]
    if len(parents) != 2:
        raise Refused(f"the registering pull request was not merged with a merge commit: {len(parents)} parent(s)")
    if parents[1] != approved_head:
        raise Refused(f"the second parent of the merge commit is {parents[1]}, the approved head is {approved_head}")
    return running


def check_prereg(root: Path, binding: dict) -> None:  # check 6
    merge = binding["MERGE_COMMIT_SHA"]
    registered = git_checked(root, "the preregistration is not in the merge commit", "cat-file", "blob", f"{merge}:{PREREG_PATH}")
    if sha256_hex(registered) != binding["PREREG_SHA256"]:
        raise Refused("the preregistration stored in the merge commit does not have the hash PREREG_SHA256")
    if read_bytes(root, PREREG_PATH) != registered:
        raise Refused("the preregistration in the working tree differs from the registered one")


def check_e0(root: Path, merged_at: str) -> None:  # check 7
    try:
        text = read_bytes(root, E0_PATH).decode("utf-8")
    except UnicodeDecodeError:
        raise Refused("E0_REG2.txt is not UTF-8") from None
    lines = [ln for ln in text.split("\n") if ln.strip()]
    if len(lines) != len(E0_KEYS):
        raise Refused(f"E0_REG2.txt must have exactly {len(E0_KEYS)} non-empty lines, found {len(lines)}")
    got = {}
    for line in lines:
        key, sep, value = line.partition("=")
        if not sep or key not in E0_KEYS or key in got:
            raise Refused(f"E0_REG2.txt: unexpected or repeated line {line!r}")
        got[key] = (value, parse_stamp(value, "E0_REG2.txt: " + key))
    text_e0, e0 = got["E0"]
    if text_e0 != merged_at:
        raise Refused(f"E0 is {text_e0}, the registering pull request was merged at {merged_at}")
    if e0 <= parse_stamp(ATTEMPT_1_E0, "ATTEMPT_1_E0"):
        raise Refused(f"E0 {text_e0} is not later than the E0 of the closed first attempt, {ATTEMPT_1_E0}")
    d0 = e0.date()
    for key, months in (("STEP2_END_12M", 12), ("STEP2_END_24M", 24), ("STEP3_END", 36)):
        want = window_end(d0, months)
        if got[key][1] != want:
            raise Refused(f"E0_REG2.txt: {key} is {got[key][0]}, expected {want.strftime('%Y-%m-%dT%H:%M:%SZ')}")


def check_registered_set(root: Path, merge: str, running: str) -> None:  # check 8
    for rel in REGISTERED_SET:
        git_checked(root, f"registered file is not in the merge commit: {rel}", "cat-file", "-e", f"{merge}:{rel}")
        status, _ = git(root, "diff", "--quiet", "--no-ext-diff", "--no-textconv", merge, running, "--", rel)
        if status != 0:
            raise Refused(f"registered file changed after the registration (or git diff failed): {rel}")
    for rel in (E0_PATH, BINDING_PATH):
        if git_checked(root, "the tree of the merge commit cannot be read", "ls-tree", "--name-only", merge, "--", rel).strip():
            raise Refused(f"{rel} already exists in the merge commit; it must be created after the registration")


def report(root: Path, binding: dict) -> list:  # check 9
    return ["REG2 binding check PASSED (" + VERSION + ")",
            f"registration pull request: #{binding['PR_NUMBER']} https://github.com/{binding['REPO']}/pull/{binding['PR_NUMBER']}",
            f"merge commit: {binding['MERGE_COMMIT_SHA']}",
            f"merged_at (E0): {binding['MERGED_AT']}",
            f"approved head: {binding['APPROVED_HEAD_SHA']}",
            f"preregistration sha256: {binding['PREREG_SHA256']}",
            f"evaluator sha256: {sha256_hex(read_bytes(root, EVALUATOR_PATH))}",
            f"binding script sha256: {sha256_hex(read_bytes(root, SELF_PATH))}",
            f"official workflow sha256: {sha256_hex(read_bytes(root, WORKFLOW_PATH))}"]


def run_checks(env, root: Path, transport) -> list:
    check_context(env)
    try:
        binding_text = read_bytes(root, BINDING_PATH).decode("utf-8")
    except UnicodeDecodeError:
        raise Refused("REG2_BINDING.txt is not UTF-8") from None
    binding = parse_binding(binding_text)
    check_registration_pr(read_bytes(root, PREREG_PATH), binding["PR_NUMBER"])
    check_pull_request(binding, env.get("GITHUB_TOKEN", ""), transport)
    running = check_merge_commit(root, binding["MERGE_COMMIT_SHA"], binding["APPROVED_HEAD_SHA"])
    check_prereg(root, binding)
    check_e0(root, binding["MERGED_AT"])
    check_registered_set(root, binding["MERGE_COMMIT_SHA"], running)
    return report(root, binding)


def main(env=None, root=None, transport=None) -> int:
    env = os.environ if env is None else env
    root = REPO_ROOT if root is None else Path(root)
    transport = default_transport if transport is None else transport
    try:
        lines, status = run_checks(env, root, transport), 0
    except Refused as why:
        lines, status = ["REG2 binding check REFUSED: " + str(why)], 1
    except Exception as err:  # an unforeseen error is a refusal, never a pass
        lines, status = ["REG2 binding check REFUSED: unexpected " + type(err).__name__], 1
    for line in lines:
        print(line, flush=True)
    summary = env.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as handle:
            handle.write("\n".join("    " + line for line in lines) + "\n")
    return status


if __name__ == "__main__":
    sys.exit(main())
