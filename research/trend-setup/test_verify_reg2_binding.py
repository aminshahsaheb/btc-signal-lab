"""Synthetic tests for verify_reg2_binding.py: the B and E tests of section 13.5 of docs/reviews/TREND_V1_REG2_FINAL_PLAN.md. A fake GitHub transport and a temporary git repository; no network, no market
data. Same author as the code: NOT independent evidence. Every date below is synthetic and is not a REG2 value.

Run: python -I -B research/trend-setup/test_verify_reg2_binding.py"""
import calendar
import datetime as dt
import email.message
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
import urllib.error
import urllib.request
import urllib.response
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
import evaluate_trend_steps as FROZEN  # noqa: E402  the frozen evaluator: only its pure date functions are used
import evaluate_trend_steps_reg2 as E  # noqa: E402
import verify_reg2_binding as B  # noqa: E402

OFFICIAL = "aminshahsaheb/btc-signal-lab"
ENV = {"GITHUB_EVENT_NAME": "workflow_dispatch", "GITHUB_REPOSITORY": OFFICIAL, "GITHUB_REF": "refs/heads/main",
       "GITHUB_WORKFLOW_REF": OFFICIAL + "/.github/workflows/run-trend-eval-reg2.yml@refs/heads/main", "GITHUB_TOKEN": "synthetic-token"}
PR = 7
MERGED_AT = "2040-03-05T08:09:10Z"  # synthetic
ENDS = ("2041-03-05T00:00:00Z", "2042-03-05T00:00:00Z", "2043-03-05T00:00:00Z")
PREREG_TEXT = "synthetic preregistration\nREG2_REGISTRATION_PR=7\nD_MIN_REGISTERED=0.30\n"
PREREG_REL = "specs/trend-setup/PREREG_TREND_STEPS_v1_REG2.md"
E0_REL = "specs/trend-setup/E0_REG2.txt"
BINDING_REL = "specs/trend-setup/REG2_BINDING.txt"
BEFORE_PR = [  # registered files that exist before the registering pull request (synthetic content)
    "research/trend-setup/evaluate_trend_steps_reg2.py", "research/trend-setup/CODE_SHA256_EVAL_REG2.txt", "research/trend-setup/test_evaluate_trend_steps_reg2.py",
    "research/trend-setup/test_reg2_registration.py", "research/trend-setup/verify_reg2_binding.py", "research/trend-setup/test_verify_reg2_binding.py",
    ".github/workflows/run-trend-eval-reg2.yml", ".github/workflows/run-trend-eval.yml", "research/trend-setup/run_official_reg2.py", "research/trend-setup/test_run_official_reg2.py",
    "research/trend-setup/test_frozen_data_behaviour_reg2.py", "research/trend-setup/CODE_SHA256_V1.txt", "research/trend-setup/trendsetup_v1.py", "research/trend-setup/trendsetup.py"]


def e0_text(e0=MERGED_AT, ends=ENDS):
    return f"E0={e0}\nSTEP2_END_12M={ends[0]}\nSTEP2_END_24M={ends[1]}\nSTEP3_END={ends[2]}\n"


class Repo:
    """base commit on main -> branch with the preregistration -> merge (or squash) into main -> the commit that adds E0_REG2.txt and REG2_BINDING.txt."""

    def __init__(self, root: Path, *, style="merge", in_pr=None, merged_at=MERGED_AT):
        self.root = root
        self.git("init", "-q", "-b", "main")
        for rel in BEFORE_PR:
            self.write(rel, f"synthetic content of {rel}\n")
        self.base = self.commit("base")
        self.git("checkout", "-q", "-b", "reg2/pr-b")
        self.write(PREREG_REL, PREREG_TEXT)
        self.write("specs/trend-setup/D_MIN_REG2.txt", "0.30\n")
        for rel, text in (in_pr or {}).items():
            self.write(rel, text)
        self.head = self.commit("registration")
        self.git("checkout", "-q", "main")
        if style == "merge":
            self.git("merge", "-q", "--no-ff", "-m", "Merge pull request #7", "reg2/pr-b")
            self.merge = self.git("rev-parse", "HEAD")
        else:
            self.git("merge", "-q", "--squash", "reg2/pr-b")
            self.merge = self.commit("squashed registration")
        self.binding = dict(REPO=OFFICIAL, PR_NUMBER=str(PR), BASE_REF="main", MERGE_COMMIT_SHA=self.merge, MERGED_AT=merged_at, APPROVED_HEAD_SHA=self.head,
                            PREREG_SHA256=hashlib.sha256(PREREG_TEXT.encode()).hexdigest())
        self.write(E0_REL, e0_text(merged_at))
        self.write_binding()
        self.commit("record E0")

    def git(self, *args):
        env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.invalid", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.invalid",
                   GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
        return subprocess.run(["git", "-C", str(self.root), *args], check=True, capture_output=True, text=True, env=env).stdout.strip()

    def write(self, rel, text):
        p = self.root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def write_binding(self, **changes):
        self.binding.update(changes)
        self.write(BINDING_REL, "".join(f"{k}={v}\n" for k, v in self.binding.items()))

    def commit(self, message):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message)
        return self.git("rev-parse", "HEAD")


class FakeApi:
    """Answers GET pulls/{n} with a record built from the binding values; 'change' overrides a field."""

    def __init__(self, repo, **change):
        b = repo.binding
        self.record = {"number": PR, "merged": True, "base": {"ref": "main", "repo": {"full_name": OFFICIAL}}, "merge_commit_sha": b["MERGE_COMMIT_SHA"], "merged_at": b["MERGED_AT"],
                       "head": {"sha": b["APPROVED_HEAD_SHA"]}}
        self.record.update(change)
        self.calls = []

    def __call__(self, url, headers):
        self.calls.append((url, headers))
        return 200, json.dumps(self.record).encode()


class Case(unittest.TestCase):
    def setUp(self):
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.dir = Path(td.name)
        self.n = 0

    def repo(self, **kw):
        self.n += 1
        root = self.dir / f"r{self.n}"
        root.mkdir()
        return Repo(root, **kw)

    def run_check(self, repo, api=None, env=None):
        out = io.StringIO()
        with redirect_stdout(out):
            status = B.main(env=dict(ENV if env is None else env), root=repo.root, transport=FakeApi(repo) if api is None else api)
        return status, out.getvalue()

    def assert_refused(self, repo, reason, api=None, env=None):
        status, out = self.run_check(repo, api, env)
        self.assertEqual(status, 1, out)
        self.assertIn("REFUSED", out)
        self.assertRegex(out, reason)


class Binding(Case):
    def test_b01_an_event_other_than_workflow_dispatch_is_refused(self):
        repo = self.repo()
        for event in ("push", "pull_request", "schedule", ""):
            self.assert_refused(repo, "GITHUB_EVENT_NAME", env=dict(ENV, GITHUB_EVENT_NAME=event))

    def test_b02_a_wrong_repository_ref_or_workflow_reference_is_refused(self):
        repo = self.repo()
        for name, value in (("GITHUB_REPOSITORY", "fork/btc-signal-lab"), ("GITHUB_REF", "refs/heads/other"), ("GITHUB_WORKFLOW_REF", OFFICIAL + "/.github/workflows/run-trend-eval.yml@refs/heads/main"),
                            ("GITHUB_WORKFLOW_REF", "fork/btc-signal-lab/.github/workflows/run-trend-eval-reg2.yml@refs/heads/main")):
            self.assert_refused(repo, "not the official REG2 context: " + name, env=dict(ENV, **{name: value}))

    def test_b03_a_missing_binding_file_is_refused(self):
        repo = self.repo()
        (repo.root / BINDING_REL).unlink()
        self.assert_refused(repo, "missing file: " + BINDING_REL)

    def test_b04_a_malformed_binding_file_is_refused(self):
        repo = self.repo()
        good = (repo.root / BINDING_REL).read_text()
        bad = [good.replace("BASE_REF=main\n", ""), good + "EXTRA=1\n", good + "REPO=" + OFFICIAL + "\n", good.replace("REPO=" + OFFICIAL, "REPO=fork/btc-signal-lab"),
               good.replace(f"PR_NUMBER={PR}", "PR_NUMBER=07"), good.replace("BASE_REF=main", "BASE_REF=dev"), good.replace(repo.merge, repo.merge[:-1] + "Z"), good.replace(repo.merge, repo.merge.upper()),
               good.replace(repo.head, repo.head[:39]), good.replace(MERGED_AT, "2040-03-05T08:09:10+00:00"), good.replace(MERGED_AT, "2040-03-05"),
               good.replace(repo.binding["PREREG_SHA256"], "ab" * 31), good.replace("\n", "\r\n"), good + "\n", "# comment\n" + good]
        for text in bad:
            with self.subTest(text=text[:40]):
                (repo.root / BINDING_REL).write_text(text, newline="")
                self.assert_refused(repo, "REFUSED: REG2_BINDING.txt(:| must)")  # refused by the parser itself, not by a later check

    def test_b05_a_wrong_pull_request_number_is_refused(self):
        repo = self.repo()
        repo.write_binding(PR_NUMBER="8")
        repo.commit("wrong number")
        self.assert_refused(repo, "PR_NUMBER=8 does not equal")
        repo.write_binding(PR_NUMBER=str(PR))
        for text in (PREREG_TEXT.replace("REG2_REGISTRATION_PR=7\n", ""), PREREG_TEXT + "REG2_REGISTRATION_PR=7\n"):
            repo.write(PREREG_REL, text)
            self.assert_refused(repo, "exactly one REG2_REGISTRATION_PR= line")

    def test_b06_an_unmerged_pull_request_is_refused(self):
        repo = self.repo()
        self.assert_refused(repo, "is not merged", api=FakeApi(repo, merged=False))

    def test_b07_a_wrong_repository_in_the_record_is_refused(self):
        repo = self.repo()
        self.assert_refused(repo, "base.repo.full_name", api=FakeApi(repo, base={"ref": "main", "repo": {"full_name": "fork/btc-signal-lab"}}))

    def test_b08_a_wrong_base_is_refused(self):
        repo = self.repo()
        self.assert_refused(repo, "base.ref", api=FakeApi(repo, base={"ref": "dev", "repo": {"full_name": OFFICIAL}}))

    def test_b09_a_wrong_merge_commit_is_refused(self):
        repo = self.repo()
        self.assert_refused(repo, "merge_commit_sha", api=FakeApi(repo, merge_commit_sha=repo.base))

    def test_b10_a_merged_timestamp_differing_by_one_second_is_refused(self):
        repo = self.repo()
        self.assert_refused(repo, "merged_at", api=FakeApi(repo, merged_at="2040-03-05T08:09:11Z"))

    def test_b11_a_wrong_approved_head_is_refused(self):
        repo = self.repo()
        self.assert_refused(repo, "head.sha", api=FakeApi(repo, head={"sha": repo.base}))

    def test_b12_an_absent_or_unrelated_merge_commit_is_refused(self):
        repo = self.repo()
        repo.write_binding(MERGE_COMMIT_SHA="0123456789" * 4)
        self.assert_refused(repo, "is not in this repository")
        repo2 = self.repo()
        repo2.git("checkout", "-q", "-b", "elsewhere", repo2.base)
        repo2.git("merge", "-q", "--no-ff", "-m", "an unrelated merge of the same head", "reg2/pr-b")
        other = repo2.git("rev-parse", "HEAD")
        repo2.git("checkout", "-q", "main")
        repo2.write_binding(MERGE_COMMIT_SHA=other)
        self.assert_refused(repo2, "is not an ancestor")

    def test_b13_a_squash_merge_or_another_second_parent_is_refused(self):
        repo = self.repo(style="squash")
        self.assert_refused(repo, r"not merged with a merge commit: 1 parent")
        repo2 = self.repo()
        repo2.write_binding(APPROVED_HEAD_SHA=repo2.base)
        self.assert_refused(repo2, "the second parent of the merge commit is")

    def test_b14_a_wrong_preregistration_hash_is_refused(self):
        repo = self.repo()
        repo.write_binding(PREREG_SHA256="0" * 64)
        self.assert_refused(repo, "does not have the hash PREREG_SHA256")

    def test_b15_a_modified_preregistration_is_refused(self):
        repo = self.repo()
        repo.write(PREREG_REL, PREREG_TEXT + "one more line\n")
        self.assert_refused(repo, "working tree differs from the registered one")

    def test_b16_a_missing_e0_file_is_refused(self):
        repo = self.repo()
        (repo.root / E0_REL).unlink()
        self.assert_refused(repo, "missing file: " + E0_REL)

    def test_b17_an_e0_differing_by_one_second_is_refused(self):
        repo = self.repo()
        repo.write(E0_REL, e0_text("2040-03-05T08:09:11Z"))
        self.assert_refused(repo, "E0 is 2040-03-05T08:09:11Z")
        for text in (e0_text() + "STEP3_END=" + ENDS[2] + "\n", e0_text().replace("STEP3_END", "STEP4_END"), "E0=" + MERGED_AT + "\n"):
            repo.write(E0_REL, text)
            self.assert_refused(repo, "E0_REG2.txt")

    def test_b18_an_end_differing_by_one_day_is_refused(self):
        repo = self.repo()
        for i, key in enumerate(("STEP2_END_12M", "STEP2_END_24M", "STEP3_END")):
            for day in ("04", "06"):
                with self.subTest(key=key, day=day):
                    ends = list(ENDS)
                    ends[i] = ends[i].replace("-03-05T", f"-03-{day}T")
                    repo.write(E0_REL, e0_text(MERGED_AT, ends))
                    self.assert_refused(repo, key + " is ")

    def test_b19_the_first_attempt_value_or_an_earlier_one_is_refused(self):
        for value, ends in (("2026-12-04T11:03:16Z", ("2027-12-04T00:00:00Z", "2028-12-04T00:00:00Z", "2029-12-04T00:00:00Z")),
                            ("2026-12-04T11:03:15Z", ("2027-12-04T00:00:00Z", "2028-12-04T00:00:00Z", "2029-12-04T00:00:00Z"))):
            with self.subTest(value=value):
                repo = self.repo(merged_at=value)
                repo.write(E0_REL, e0_text(value, ends))
                self.assert_refused(repo, "is not later than the E0 of the closed first attempt")

    def test_b20_a_registered_file_changed_after_the_merge_is_refused(self):
        for rel in BEFORE_PR + ["specs/trend-setup/D_MIN_REG2.txt"]:
            with self.subTest(path=rel):
                repo = self.repo()
                repo.write(rel, "changed after the registration\n")
                repo.commit("change " + rel)
                self.assert_refused(repo, "registered file changed after the registration")

    def test_b20_a_registered_file_absent_from_the_merge_commit_is_refused(self):
        repo = self.repo()
        api = FakeApi(repo)
        with mock.patch.object(B, "REGISTERED_SET", B.REGISTERED_SET + ("research/trend-setup/never_committed.py",)):
            self.assert_refused(repo, "registered file is not in the merge commit", api=api)

    def test_b21_an_e0_or_binding_file_inside_the_merge_commit_is_refused(self):
        repo = self.repo(in_pr={E0_REL: e0_text()})
        self.assert_refused(repo, "E0_REG2.txt already exists in the merge commit")
        repo2 = self.repo(in_pr={BINDING_REL: "placeholder\n"})
        self.assert_refused(repo2, "REG2_BINDING.txt already exists in the merge commit")

    def test_b22_a_consistent_record_passes_and_the_output_is_complete(self):
        repo = self.repo()
        api = FakeApi(repo)
        summary = self.dir / "summary.md"
        status, out = self.run_check(repo, api, env=dict(ENV, GITHUB_STEP_SUMMARY=str(summary)))
        self.assertEqual(status, 0, out)
        blob = lambda rel: hashlib.sha256((repo.root / rel).read_bytes()).hexdigest()
        for needle in ("PASSED", f"#{PR} https://github.com/{OFFICIAL}/pull/{PR}", repo.merge, MERGED_AT, repo.head, repo.binding["PREREG_SHA256"],
                       blob("research/trend-setup/evaluate_trend_steps_reg2.py"), blob("research/trend-setup/verify_reg2_binding.py"), blob(".github/workflows/run-trend-eval-reg2.yml")):
            self.assertIn(needle, out)
            self.assertIn(needle, summary.read_text())
        self.assertNotIn("synthetic-token", out + summary.read_text())
        self.assertEqual([u for u, _ in api.calls], [f"https://api.github.com/repos/{OFFICIAL}/pulls/{PR}"])
        self.assertEqual(api.calls[0][1]["Authorization"], "Bearer synthetic-token")

    def test_b23_every_api_failure_mode_is_refused(self):
        repo = self.repo()

        def raising(exc):
            def call(url, headers):
                raise exc
            return call

        def answering(status, body):
            return lambda url, headers: (status, body)

        good = FakeApi(repo)
        http = lambda code: urllib.error.HTTPError("https://api.github.com/x", code, "x", email.message.Message(), None)
        cases = {"404": raising(http(404)), "rate limit": raising(http(403)), "429": answering(429, b"{}"), "500": answering(500, b"{}"), "timeout": raising(TimeoutError()),
                 "connection": raising(urllib.error.URLError("down")), "unexpected": raising(RuntimeError("x")), "not json": answering(200, b"<html>"), "a list": answering(200, b"[]"),
                 "a rate limit body": answering(200, b'{"message": "API rate limit exceeded"}'), "not utf-8": answering(200, b"\xff")}
        for field in ("merged", "base", "merge_commit_sha", "merged_at", "head"):
            record = dict(good.record)
            del record[field]
            cases["missing " + field] = answering(200, json.dumps(record).encode())
        for field, value in (("merged", "true"), ("merged", 1), ("base", None), ("base", "main"), ("merge_commit_sha", None), ("merged_at", None), ("head", {"sha": None}), ("head", [])):
            cases[f"type {field}={value!r}"] = answering(200, json.dumps(dict(good.record, **{field: value})).encode())
        for status in (201, 202, 500):  # a complete and matching record under another status is still refused
            cases[f"status {status} with a good body"] = answering(status, json.dumps(good.record).encode())
        for name, api in cases.items():
            with self.subTest(case=name):
                self.assert_refused(repo, "REFUSED", api=api)
        self.assert_refused(repo, "GITHUB_TOKEN is not set", env={k: v for k, v in ENV.items() if k != "GITHUB_TOKEN"})

    def test_b24_nothing_is_opened_for_writing_except_the_step_summary(self):
        repo = self.repo()
        summary = self.dir / "summary.md"
        written = []
        armed = [True]

        def hook(event, args):
            if not armed[0]:
                return
            if event == "open":
                path, mode, flags = args
                writing = any(c in mode for c in "wax+") if isinstance(mode, str) else bool(flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_APPEND | os.O_TRUNC))
                if writing and not isinstance(path, int):
                    written.append(os.fsdecode(path))
            elif event in ("os.remove", "os.rename", "os.mkdir", "os.rmdir", "os.truncate", "os.link", "os.symlink"):
                written.append(f"{event} {args[0]}")

        def tree():
            return {p.relative_to(repo.root).as_posix(): p.read_bytes() for p in sorted(repo.root.rglob("*")) if p.is_file()}

        before = tree()
        api = FakeApi(repo)
        sys.addaudithook(hook)
        try:
            status, out = self.run_check(repo, api, env=dict(ENV, GITHUB_STEP_SUMMARY=str(summary)))
        finally:
            armed[0] = False
        self.assertEqual(status, 0, out)
        self.assertEqual(written, [str(summary)])
        self.assertEqual(tree(), before, "the repository, including .git, is unchanged")

    def test_b25_the_default_transport_issues_only_get_requests_to_api_github_com(self):
        repo = self.repo()
        seen = []
        answers = [(200, json.dumps(FakeApi(repo).record).encode(), {})]

        def do_open(handler, http_class, req, **kwargs):
            seen.append((req.get_method(), req.full_url))
            code, body, headers = answers[0]
            message = email.message.Message()
            for k, v in headers.items():
                message[k] = v
            resp = urllib.response.addinfourl(io.BytesIO(body), message, req.full_url, code)
            resp.msg = "synthetic"
            return resp

        with mock.patch.object(urllib.request.AbstractHTTPHandler, "do_open", do_open):
            out = io.StringIO()
            with redirect_stdout(out):
                status = B.main(env=dict(ENV), root=repo.root)
            self.assertEqual(status, 0, out.getvalue())
            self.assertEqual(seen, [("GET", f"https://api.github.com/repos/{OFFICIAL}/pulls/{PR}")])
            seen.clear()
            answers[0] = (302, b"", {"Location": "https://elsewhere.invalid/x"})
            out = io.StringIO()
            with redirect_stdout(out):
                status = B.main(env=dict(ENV), root=repo.root)
            self.assertEqual(status, 1, out.getvalue())
            self.assertIn("answered 302", out.getvalue())
            self.assertEqual(len(seen), 1, "the redirect is not followed")
            seen.clear()
            for url in ("https://api.github.com.elsewhere.invalid/x", "http://api.github.com/x", "https://elsewhere.invalid/"):
                with self.assertRaises(B.Refused):
                    B.default_transport(url, {})
            self.assertEqual(seen, [])


# ----------------------------------------------------------------------------- E0 and calendar
def when(text):
    return dt.datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)


def third_reference(d0, months):
    """Calendar-table reference: a day number beyond the length of the target month becomes the first day of the next month."""
    y, m0 = divmod(d0.year * 12 + d0.month - 1 + months, 12)
    if d0.day <= calendar.monthrange(y, m0 + 1)[1]:
        return dt.date(y, m0 + 1, d0.day)
    return dt.date(y, m0 + 1, calendar.monthrange(y, m0 + 1)[1]) + dt.timedelta(days=1)


EXAMPLES = (  # the eight worked examples of section 10.6: E0, three end dates, three L
    ("2023-06-01T09:30:00Z", ("2024-06-01", "2025-06-01", "2026-06-01"), (365, 730, 1095)),
    ("2020-02-29T12:00:00Z", ("2021-03-01", "2022-03-01", "2023-03-01"), (365, 730, 1095)),
    ("2019-02-28T12:00:00Z", ("2020-02-28", "2021-02-28", "2022-02-28"), (364, 730, 1095)),
    ("2019-03-01T12:00:00Z", ("2020-03-01", "2021-03-01", "2022-03-01"), (365, 730, 1095)),
    ("2020-02-28T12:00:00Z", ("2021-02-28", "2022-02-28", "2023-02-28"), (365, 730, 1095)),
    ("2020-03-01T00:00:01Z", ("2021-03-01", "2022-03-01", "2023-03-01"), (364, 729, 1094)),
    ("2023-12-31T23:59:59Z", ("2024-12-31", "2025-12-31", "2026-12-31"), (365, 730, 1095)),
    ("2026-12-04T11:03:16Z", ("2027-12-04", "2028-12-04", "2029-12-04"), (364, 730, 1095)),
)
FROZEN_KEYS = ("STEP2_END_12M", "STEP2_END_24M", "STEP3_END")
DAY_MS = 86_400_000


def counted_days(e0, end):
    """Days of a synthetic daily grid with E0 < t[j] < END, t[j] = 00:00:00Z of day j."""
    day = dt.datetime(e0.year, e0.month, e0.day, tzinfo=dt.timezone.utc) - dt.timedelta(days=3)
    out = []
    while day < end + dt.timedelta(days=3):
        if e0 < day < end:
            out.append(day.date())
        day += dt.timedelta(days=1)
    return out


class Calendar(unittest.TestCase):
    def test_e01_only_the_exact_utc_format_is_accepted(self):
        self.assertEqual(B.parse_stamp("2040-03-05T08:09:10Z", "x"), when("2040-03-05T08:09:10Z"))
        for bad in ("2040-03-05T08:09:10+00:00", "2040-03-05T08:09:10.000Z", "2040-03-05T08:09:10z", "2040-03-05t08:09:10Z", "2040-03-05", "2040-3-5T8:9:10Z", " 2040-03-05T08:09:10Z",
                    "2040-03-05T08:09:10Z\n", "2040-02-30T00:00:00Z", "2040-03-05T24:00:00Z", "", None):
            with self.subTest(bad=bad), self.assertRaises(B.Refused):
                B.parse_stamp(bad, "x")

    def test_e02_the_worked_examples_agree_in_three_implementations(self):
        for e0_text_, ends, lengths in EXAMPLES:
            e0 = when(e0_text_)
            frozen = FROZEN.expected_ends(int(e0.timestamp() * 1000))
            for months, key, end, length in zip((12, 24, 36), FROZEN_KEYS, ends, lengths):
                with self.subTest(e0=e0_text_, months=months):
                    want = when(end + "T00:00:00Z")
                    self.assertEqual(B.window_end(e0.date(), months), want)
                    self.assertEqual(frozen[key], int(want.timestamp() * 1000))
                    self.assertEqual(third_reference(e0.date(), months), want.date())
                    self.assertEqual((want.date() - e0.date()).days - 1, length)

    def test_e03_a_sweep_of_dates_agrees_with_the_frozen_rule(self):
        d, last = dt.date(2000, 1, 1), dt.date(2101, 12, 31)  # fixed range: contains leap years and the century year 2100, which is not one
        while d <= last:
            frozen = FROZEN.expected_ends(int(dt.datetime(d.year, d.month, d.day, 12, tzinfo=dt.timezone.utc).timestamp() * 1000))
            for months, key in zip((12, 24, 36), FROZEN_KEYS):
                got = B.window_end(d, months)
                self.assertEqual(int(got.timestamp() * 1000), frozen[key], (d, months))
            d += dt.timedelta(days=1)
        for months in (0, 1, 11, 13, 48):
            with self.assertRaises(B.Refused):
                B.window_end(dt.date(2030, 1, 31), months)

    def test_e04_the_length_formula_equals_the_counted_days(self):
        for e0_text_, ends, lengths in EXAMPLES:
            e0 = when(e0_text_)
            for months, length in zip((12, 24, 36), lengths):
                with self.subTest(e0=e0_text_, months=months):
                    self.assertEqual(len(counted_days(e0, B.window_end(e0.date(), months))), length)

    def test_e05_one_second_across_midnight_changes_the_date_and_the_ends(self):
        a, b = when("2023-12-31T23:59:59Z"), when("2024-01-01T00:00:00Z")
        self.assertNotEqual(a.date(), b.date())
        for months in (12, 24, 36):
            self.assertNotEqual(B.window_end(a.date(), months), B.window_end(b.date(), months))
        self.assertEqual(B.window_end(a.date(), 12).date(), dt.date(2024, 12, 31))
        self.assertEqual(B.window_end(b.date(), 12).date(), dt.date(2025, 1, 1))

    def test_e06_leap_day_rules(self):
        leap = dt.date(2020, 2, 29)
        for months in (12, 24, 36):
            end = B.window_end(leap, months).date()
            self.assertEqual((end.month, end.day), (3, 1))
            for d0 in (dt.date(2020, 2, 28), dt.date(2020, 3, 1)):
                other = B.window_end(d0, months).date()
                self.assertEqual((other.month, other.day), (d0.month, d0.day))
        inside = lambda d0, months: leap in counted_days(dt.datetime(d0.year, d0.month, d0.day, 12, tzinfo=dt.timezone.utc), B.window_end(d0, months))
        self.assertEqual([inside(dt.date(2019, 2, 28), m) for m in (12, 24, 36)], [False, True, True])
        self.assertEqual([inside(dt.date(2019, 3, 1), m) for m in (12, 24, 36)], [True, True, True])
        length = lambda d0, m: (B.window_end(d0, m).date() - d0).days - 1
        self.assertEqual([length(dt.date(2020, 2, 28), m) for m in (12, 24, 36)], [length(dt.date(2020, 2, 29), m) for m in (12, 24, 36)])

    def test_e07_the_clock_guard_of_the_reg2_evaluator(self):
        class Reached(Exception):
            pass

        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "synthetic_e0.txt"
            p.write_text(e0_text("2023-06-01T09:30:00Z", ("2024-06-01T00:00:00Z", "2025-06-01T00:00:00Z", "2026-06-01T00:00:00Z")))
            limit = int(when("2026-06-01T00:00:00Z").timestamp() * 1000) + DAY_MS
            argv = ["x", "step3", "--e0-file", str(p), "--label", "synthetic"]
            with mock.patch.object(E.V, "load_universe_v1", side_effect=Reached()) as load:
                with mock.patch.object(E.time, "time", return_value=(limit - 1) / 1000), self.assertRaisesRegex(SystemExit, "not complete"):
                    E.main(argv)
                load.assert_not_called()
                with mock.patch.object(E.time, "time", return_value=limit / 1000), self.assertRaises(Reached):
                    E.main(argv)
                load.assert_called_once_with(limit)

    def test_e08_no_non_test_reg2_file_contains_an_e0_record(self):
        pattern = re.compile(r"(E0|STEP2_END|STEP2_END_12M|STEP2_END_24M|STEP3_END)=[0-9]{4}-")
        first_attempt = (REPO / "specs" / "trend-setup" / "E0.txt").read_text(encoding="utf-8").split()  # read only; the only values that may be quoted
        always = ["research/trend-setup/evaluate_trend_steps_reg2.py", "research/trend-setup/CODE_SHA256_EVAL_REG2.txt", "research/trend-setup/verify_reg2_binding.py",
                  ".github/workflows/run-trend-eval-reg2.yml", ".github/workflows/verify-trend-setup-v1-reg2.yml", ".github/workflows/run-trend-eval.yml",
                  "research/trend-setup/run_official_reg2.py", ".github/workflows/verify-trend-setup-v1-reg2-runner.yml"]
        later = ["specs/trend-setup/PREREG_TREND_STEPS_v1_REG2.md", "specs/trend-setup/D_MIN_REG2.txt", "research/trend-setup/diagnose_uncounted_days_reg2.py",
                 "research/trend-setup/CODE_SHA256_DIAG_REG2.txt", ".github/workflows/run-trend-diagnostic-reg2.yml", "research/trend-setup/fetch_official_run_reg2.py"]
        for rel in always + [r for r in later if (REPO / r).exists()]:
            with self.subTest(path=rel):
                text = (REPO / rel).read_text(encoding="utf-8")  # a missing file of this stage is an error
                for value in first_attempt:
                    text = text.replace(value, "")
                self.assertIsNone(pattern.search(text))


if __name__ == "__main__":
    unittest.main(verbosity=1)
