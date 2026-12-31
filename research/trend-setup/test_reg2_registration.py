"""TREND-V1-REG2 identity, registration and workflow tests: F-1 to F-18 (section 13.2) and W-1 to W-12 and W-14 to W-16 (section 13.4) of docs/reviews/TREND_V1_REG2_FINAL_PLAN.md (W-13 is in the diagnostic's own tests).
Version reg2-registration-tests-1. No network, no market data. Written by the same author as the code under test: NOT independent evidence and not a review.

Stage rule (section 13.1). A: none of the registration files exists. B: the REG2 preregistration and D_MIN_REG2.txt exist. C: E0_REG2.txt and REG2_BINDING.txt exist too. Any other combination fails, and so does a stage below the
floor that the merge commits on the first-parent history of origin/main have already reached. A stage-dependent test is skipped only through the stage value; the set of skipped tests of each stage is written out below and checked.
The 70 adapted evaluator tests run inside this file; at stage A exactly the two that read the REG2 preregistration are not run.

Run: python -I -B research/trend-setup/test_reg2_registration.py"""
import ast
import difflib
import hashlib
import importlib.util
import io
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
import evaluate_trend_steps_reg2 as E  # noqa: E402
import trendsetup as T  # noqa: E402
import verify_reg2_binding as B  # noqa: E402

WF = REPO / ".github" / "workflows"
SPECS = REPO / "specs" / "trend-setup"
PLAN = REPO / "docs" / "reviews" / "TREND_V1_REG2_FINAL_PLAN.md"

PREREG_OLD_REL = "specs/trend-setup/PREREG_TREND_STEPS_v1.md"
PREREG_REL = "specs/trend-setup/PREREG_TREND_STEPS_v1_REG2.md"
D_MIN_REL = "specs/trend-setup/D_MIN_REG2.txt"
E0_REL = "specs/trend-setup/E0_REG2.txt"
BINDING_REL = "specs/trend-setup/REG2_BINDING.txt"
STAGE_FILES = (PREREG_REL, D_MIN_REL, E0_REL, BINDING_REL)
STAGE_SETS = {"A": frozenset(), "B": frozenset({PREREG_REL, D_MIN_REL}), "C": frozenset(STAGE_FILES)}

# Baseline 90062d2987157804feaec81d871ff2839e2eb0f9, Appendix E.1 of the plan: the 13 frozen files.
FROZEN = {
    "research/trend-setup/trendsetup.py": "e5e17e3de5d8ed36b33712726cfe81256a0ee7ec8ad66cf87f2885fd3fc2bc6f",
    "research/trend-setup/trendsetup_v1.py": "c2289ef185cd2d75b09b43d3e7b239cb244e1f2b92cdfa23379c731740e9b9dd",
    "research/trend-setup/evaluate_trend_steps.py": "d2a024f072eee94e90a1ed1c4e2ef646841b8a5a7a34b518186863dbeea755e0",
    "research/trend-setup/test_evaluate_trend_steps.py": "47bff8bb0439d73a5f51834f7d492824229f0b66891e70b84d13619444fda932",
    "specs/trend-setup/PREREG_TREND_STEPS_v1.md": "1e4bd2c8ee927378ceb0c84c569fc215b928b33c6c6553a71a966e1c966ff569",
    "specs/trend-setup/D_MIN.txt": "d56cfd4e1ba388ed4031583e7643533d39f0d5af9fa04513c0926bfc22b184b4",
    "specs/trend-setup/E0.txt": "04dcf31b56d318333dd0b828201c13c80e86fc7edc5670352615bad1dfcfc995",
    "research/trend-setup/RUN_REQUEST_V1.txt": "ace6c3e65c4a48ff77d9739cd0169d4ce36469a86055d845eb0a1cdba6999936",
    "research/trend-setup/CODE_SHA256_EVAL.txt": "28e92fa7801835b53d40eb65fa7e0a92b2b50a1584ecc568ae42c1aad722d6cf",
    "research/trend-setup/CODE_SHA256_V1.txt": "07f06099589d15f83525b5e872f7f3ad518dd20c652b6b47fcb1f454080c4523",
    "research/trend-setup/CODE_SHA256.txt": "7b1db5ec0dbfb72ed786d346b1ac001d83398cffe196c9443cd93ff628c93661",
}
OLD_EVAL_WF = ".github/workflows/run-trend-eval.yml"
OLD_SNAP_WF = ".github/workflows/run-trend-setup-v1.yml"
OLD_EVAL_BASELINE = "eff3d240de790f66088cfbcf8b2992ebe4cb44235499972b26a635ccaeecf923"
OLD_SNAP_BASELINE = "c05f48f4d8301fcadff8f9264fd126cae3abd81444a9a82bc99d67f414b20f59"

NEW_EVAL_WF = ".github/workflows/run-trend-eval-reg2.yml"
VERIFY_WF = ".github/workflows/verify-trend-setup-v1-reg2.yml"
RUNNER_WF = ".github/workflows/verify-trend-setup-v1-reg2-runner.yml"
DIAG_WF = ".github/workflows/run-trend-diagnostic-reg2.yml"

REG2_EVAL = "research/trend-setup/evaluate_trend_steps_reg2.py"
REG2_TESTS = "research/trend-setup/test_evaluate_trend_steps_reg2.py"
HASH_FILE = "research/trend-setup/CODE_SHA256_EVAL_REG2.txt"
BINDING_PY = "research/trend-setup/verify_reg2_binding.py"
RUNNER_PY = "research/trend-setup/run_official_reg2.py"

# Section 7.2: F1-F7, F9, F13, F14, F21, F22, F23, CODE_SHA256_V1.txt, trendsetup_v1.py, trendsetup.py. Not F17-F20, not F24.
REGISTERED_SET = {
    REG2_EVAL, HASH_FILE, REG2_TESTS, "research/trend-setup/test_reg2_registration.py", BINDING_PY, "research/trend-setup/test_verify_reg2_binding.py",
    NEW_EVAL_WF, OLD_EVAL_WF, PREREG_REL, D_MIN_REL, RUNNER_PY, "research/trend-setup/test_run_official_reg2.py", "research/trend-setup/test_frozen_data_behaviour_reg2.py",
    "research/trend-setup/CODE_SHA256_V1.txt", "research/trend-setup/trendsetup_v1.py", "research/trend-setup/trendsetup.py",
}
EXCLUDED_FROM_SET = ("diagnose_uncounted_days_reg2.py", "test_diagnose_uncounted_days_reg2.py", "CODE_SHA256_DIAG_REG2.txt", "run-trend-diagnostic-reg2.yml", "fetch_official_run_reg2.py")

STAGE_A_IDS = ("PreregistrationConsistency.test_constants_match_the_preregistration",
               "RegisteredDMin.test_the_committed_preregistration_has_one_line_and_matches_a_committed_d_min_file")

# Identity substitutions (token rules with boundaries), declared counts in the frozen evaluator (7.3 F1).
SUBSTITUTIONS = {
    "evaluate-trend-steps-v1": "evaluate-trend-steps-v1-reg2",
    "E0.txt": "E0_REG2.txt",
    "D_MIN.txt": "D_MIN_REG2.txt",
    "PREREG_TREND_STEPS_v1.md": "PREREG_TREND_STEPS_v1_REG2.md",
    "run-trend-eval.yml": "run-trend-eval-reg2.yml",
    "CODE_SHA256_EVAL.txt": "CODE_SHA256_EVAL_REG2.txt",
    "evaluate_trend_steps.py": "evaluate_trend_steps_reg2.py",
}
EVAL_COUNTS = {"evaluate-trend-steps-v1": 1, "E0.txt": 8, "D_MIN.txt": 6, "PREREG_TREND_STEPS_v1.md": 2, "run-trend-eval.yml": 4, "CODE_SHA256_EVAL.txt": 2, "evaluate_trend_steps.py": 5}
TEST_EXTRA = {"test_evaluate_trend_steps.py": "test_evaluate_trend_steps_reg2.py", "evaluate_trend_steps": "evaluate_trend_steps_reg2"}


def substitute(text: str, mapping: dict) -> str:
    """Each token of the mapping, not preceded or followed by a letter, digit or underscore, is replaced; longest token first."""
    pattern = "|".join(re.escape(k) for k in sorted(mapping, key=len, reverse=True))
    return re.sub(r"(?<![A-Za-z0-9_])(?:" + pattern + r")(?![A-Za-z0-9_])", lambda m: mapping[m.group(0)], text)


def count_tokens(text: str, mapping: dict) -> dict:
    found = {}
    pattern = "|".join(re.escape(k) for k in sorted(mapping, key=len, reverse=True))
    for m in re.finditer(r"(?<![A-Za-z0-9_])(?:" + pattern + r")(?![A-Za-z0-9_])", text):
        found[m.group(0)] = found.get(m.group(0), 0) + 1
    return found


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_sha(root: Path, rel: str) -> str:
    return sha256((root / rel).read_bytes())


def read(rel: str, root: Path = REPO) -> str:
    return (root / rel).read_text(encoding="utf-8")


# ----------------------------------------------------------------------------- stage rule
class StageError(Exception):
    pass


def stage_of(present) -> str:
    present = frozenset(present)
    for name, files in STAGE_SETS.items():
        if present == files:
            return name
    raise StageError("impossible combination of registration files: %s" % sorted(present))


def computed_stage(root: Path) -> str:
    return stage_of(rel for rel in STAGE_FILES if (root / rel).is_file())


def git(root: Path, *args: str) -> str:
    done = subprocess.run(["git", "--no-replace-objects", "-C", str(root), *args], capture_output=True, text=True)
    if done.returncode != 0:
        raise StageError("git %s failed: %s" % (" ".join(args), done.stderr.strip()))
    return done.stdout


def stage_floor(root: Path) -> str:
    """The highest stage whose files are in the tree of any merge commit on the first-parent history of origin/main."""
    if git(root, "rev-parse", "--is-shallow-repository").strip() != "false":
        raise StageError("the clone is shallow: the history of origin/main cannot be read completely")
    git(root, "rev-parse", "--verify", "refs/remotes/origin/main^{commit}")
    floor = "A"
    for commit in git(root, "rev-list", "--first-parent", "--merges", "refs/remotes/origin/main").split():
        present = set(git(root, "ls-tree", "-r", "--name-only", commit, "--", "specs/trend-setup").split("\n"))
        for name in ("B", "C"):
            if STAGE_SETS[name] <= present and name > floor:
                floor = name
    return floor


def check_stage(root: Path) -> str:
    stage = computed_stage(root)
    floor = stage_floor(root)
    if stage < floor:
        raise StageError("stage %s is below the floor %s that a merge commit on origin/main has reached" % (stage, floor))
    return stage


STAGE = check_stage(REPO)  # an impossible state stops the whole file


def stages(*names):
    """Run only at the named stages. The skipped set of every stage is written out in EXPECTED_SKIPPED and checked."""
    def decorate(function):
        function.reg2_stages = frozenset(names)
        return unittest.skipUnless(STAGE in names, "stage %s: this test runs at stage %s" % (STAGE, "/".join(names)))(function)
    return decorate


EXPECTED_SKIPPED = {
    "A": {"StageB.test_f08_the_preregistration_differs_only_inside_the_declared_hunks", "StageB.test_f09_the_d_min_file_and_the_registered_line",
          "StageB.test_f10_every_hash_of_the_registered_set_is_in_the_preregistration", "StageB.test_f11_the_owner_decisions_are_quoted_word_for_word",
          "StageC.test_f18_the_e0_record_is_consistent"},
    "B": {"StageC.test_f18_the_e0_record_is_consistent"},
    "C": {"StageAB.test_f12_there_is_no_e0_record_before_stage_c"},
}


# ----------------------------------------------------------------------------- a small reader for the workflow files (no YAML library in CI)
class Step:
    def __init__(self, raw: str):
        self.raw = raw
        self.keys = {}
        lines = raw.split("\n")
        i = 0
        while i < len(lines):
            line = lines[i]
            m = re.match(r"^(?:      - |        )([A-Za-z_-]+):(?: (.*))?$", line)
            if m:
                key, value = m.group(1), (m.group(2) or "").strip()
                if value in ("|", ""):
                    block = []
                    j = i + 1
                    while j < len(lines) and (lines[j].startswith("          ") or lines[j] == ""):
                        block.append(lines[j][10:])
                        j += 1
                    value = "\n".join(block).rstrip("\n") + "\n" if block else ""
                    i = j - 1
                self.keys[key] = value
            i += 1

    name = property(lambda self: self.keys.get("name", ""))
    run = property(lambda self: self.keys.get("run", ""))
    uses = property(lambda self: self.keys.get("uses", "").split("#")[0].strip())

    def mapping(self, key: str) -> dict:
        """The `key:` block of the step (env or with) as a dict of strings."""
        out = {}
        for line in self.keys.get(key, "").splitlines():
            m = re.match(r"^([A-Za-z0-9_-]+): (.*)$", line)
            if m:
                out[m.group(1)] = m.group(2).strip().strip("'\"")
        return out


def jobs_of(text: str) -> dict:
    """{job id: (job header text, [Step, ...])} of the workflow text."""
    body = text.split("\njobs:\n", 1)[1]
    parts = re.split(r"(?m)^  ([A-Za-z0-9_-]+):\n", body)
    out = {}
    for name, chunk in zip(parts[1::2], parts[2::2]):
        head, _, rest = chunk.partition("    steps:\n")
        steps = [Step("      - " + s.rstrip("\n")) for s in re.split(r"(?m)^      - ", rest)[1:]]
        out[name] = (head, steps)
    return out


def only_job(text: str):
    jobs = jobs_of(text)
    assert len(jobs) == 1, "exactly one job, found %s" % sorted(jobs)
    return next(iter(jobs.values()))


def shell_part(script: str) -> str:
    """The run script without the bodies of its here-documents (those are not shell)."""
    out, end = [], None
    for line in script.split("\n"):
        if end is None:
            out.append(line)
            m = re.search(r"<<-?\s*'?([A-Za-z_]+)'?", line)
            if m:
                end = m.group(1)
        elif line.strip() == end:
            end = None
    return "\n".join(out)


def run_bash(script: str, cwd: Path, env: dict):
    base = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(cwd)}
    base.update(env)
    return subprocess.run(["bash", "--noprofile", "--norc", "-e", "-c", script], cwd=str(cwd), env=base, capture_output=True, text=True, timeout=60)


ATTEMPT1_NAMES = re.compile(r"(?<![A-Za-z0-9_])(E0\.txt|D_MIN\.txt|PREREG_TREND_STEPS_v1\.md|CODE_SHA256_EVAL\.txt|evaluate_trend_steps\.py)(?![A-Za-z0-9_])")


def paths_of(text: str, trigger: str) -> list:
    """The `paths:` list of a trigger (pull_request or push) of the `on:` block."""
    block = text.split("\non:\n", 1)[1].split("\npermissions:", 1)[0]
    m = re.search(r"(?m)^  %s:\n((?:    .*\n?)+)" % trigger, block)
    if not m:
        return []
    inside = m.group(1).split("    paths:\n", 1)
    return re.findall(r"(?m)^      - '([^']+)'$", inside[1]) if len(inside) == 2 else []


def matched(rel: str, patterns) -> bool:
    for p in patterns:
        if p.endswith("/**") and rel.startswith(p[:-2]):
            return True
        if p == rel:
            return True
    return False


def top_block(text: str, key: str) -> list:
    """The indented lines under a top-level key."""
    m = re.search(r"(?m)^%s:\n((?:  .*\n)+)" % key, text)
    return [line.strip() for line in m.group(1).splitlines()] if m else []


# ----------------------------------------------------------------------------- F-1 to F-7, F-13 to F-17 (stage A)
class Identity(unittest.TestCase):
    def test_f01_the_frozen_files_are_unchanged_and_the_two_workflows_differ_only_by_the_block_step(self):
        for rel, digest in FROZEN.items():
            with self.subTest(rel=rel):
                self.assertEqual(file_sha(REPO, rel), digest)
        self.assertEqual(len(FROZEN) + 2, 13)
        for rel, digest in ((OLD_EVAL_WF, OLD_EVAL_BASELINE), (OLD_SNAP_WF, OLD_SNAP_BASELINE)):
            with self.subTest(rel=rel):
                self.assertEqual(sha256(remove_first_step(read(rel)).encode("utf-8")), digest)

    def test_f02_the_evaluator_is_the_frozen_one_under_its_own_names(self):
        old = read("research/trend-setup/evaluate_trend_steps.py")
        new = read(REG2_EVAL)
        self.assertEqual(sorted(SUBSTITUTIONS.items()), [  # exactly the declared rules, no more and no fewer
            ("CODE_SHA256_EVAL.txt", "CODE_SHA256_EVAL_REG2.txt"), ("D_MIN.txt", "D_MIN_REG2.txt"), ("E0.txt", "E0_REG2.txt"),
            ("PREREG_TREND_STEPS_v1.md", "PREREG_TREND_STEPS_v1_REG2.md"), ("evaluate-trend-steps-v1", "evaluate-trend-steps-v1-reg2"),
            ("evaluate_trend_steps.py", "evaluate_trend_steps_reg2.py"), ("run-trend-eval.yml", "run-trend-eval-reg2.yml")])
        self.assertEqual(count_tokens(old, SUBSTITUTIONS), EVAL_COUNTS)
        self.assertEqual(substitute(old, SUBSTITUTIONS), new)
        reverse = {v: k for k, v in SUBSTITUTIONS.items()}
        self.assertEqual(sha256(substitute(new, reverse).encode("utf-8")), FROZEN["research/trend-setup/evaluate_trend_steps.py"])

    def test_f03_the_adapted_tests_are_the_frozen_tests_under_the_new_names(self):
        old = read("research/trend-setup/test_evaluate_trend_steps.py")
        mapping = dict(SUBSTITUTIONS, **TEST_EXTRA)
        self.assertEqual(substitute(old, mapping), read(REG2_TESTS))

    def test_f04_the_seventy_adapted_tests_run_under_the_stage_rule(self):
        def names(rel):
            tree = ast.parse(read(rel))
            return {(c.name, f.name) for c in tree.body if isinstance(c, ast.ClassDef) for f in c.body if isinstance(f, ast.FunctionDef) and f.name.startswith("test_")}

        self.assertEqual(names(REG2_TESTS), names("research/trend-setup/test_evaluate_trend_steps.py"))
        self.assertEqual(len(names(REG2_TESTS)), 70)
        module = load_module("reg2_adapted_tests", REPO / REG2_TESTS)
        tests = list(flatten(unittest.defaultTestLoader.loadTestsFromModule(module)))
        self.assertEqual(len(tests), 70)
        held = [t for t in tests if STAGE == "A" and t.id().split(".", 1)[1] in STAGE_A_IDS]
        self.assertEqual(sorted(t.id().split(".", 1)[1] for t in held), sorted(STAGE_A_IDS) if STAGE == "A" else [])
        run = [t for t in tests if t not in held]
        log = io.StringIO()
        result = unittest.TextTestRunner(stream=log, verbosity=1).run(unittest.TestSuite(run))
        self.assertEqual(result.testsRun, 68 if STAGE == "A" else 70)
        self.assertEqual((result.failures, result.errors, result.skipped, result.unexpectedSuccesses), ([], [], [], []), log.getvalue()[-4000:])
        print("adapted evaluator tests: %d run, %d held back at stage %s: %s" % (result.testsRun, len(held), STAGE, sorted(t.id().split(".", 1)[1] for t in held)))

    def test_f05_the_hash_file_has_three_lines_and_they_match(self):
        lines = read(HASH_FILE).splitlines()
        names = ["evaluate_trend_steps_reg2.py", "verify_reg2_binding.py", "run_official_reg2.py"]
        self.assertEqual([line.split("  ")[1] for line in lines], names)
        for line in lines:
            digest, name = line.split("  ")
            self.assertEqual(digest, file_sha(REPO, "research/trend-setup/" + name), name)
        tool = ["sha256sum", "-c"] if shutil.which("sha256sum") else ["shasum", "-a", "256", "-c"]
        done = subprocess.run(tool + ["CODE_SHA256_EVAL_REG2.txt"], cwd=str(HERE), capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

    def test_f06_no_reg2_file_names_an_attempt_1_input(self):
        files = [REG2_EVAL, BINDING_PY, NEW_EVAL_WF, VERIFY_WF, RUNNER_PY, RUNNER_WF]
        if (REPO / PREREG_REL).is_file():
            files.append(PREREG_REL)
        for rel in files:
            with self.subTest(rel=rel):
                text = read(rel)
                if rel == PREREG_REL:  # the registration history and the line about the blocked old route may name the old files
                    continue
                self.assertEqual(ATTEMPT1_NAMES.findall(text), [])

    def test_f07_the_constants_of_the_evaluator(self):
        self.assertEqual((E.COVERAGE_MIN, E.RATIO_MAX, E.BLOCK, E.N_BOOT, E.SEED, E.LOWER_PCT, E.UPPER_PCT, E.REQUIRED_NUMPY),
                         (1.0, 0.6, 30, 10000, 20261201, 5.0, 95.0, "2.5.3"))
        self.assertEqual((T.C_SIDE, T.MIN_ACTIVE, len(T.UNIVERSE), len(set(T.UNIVERSE))), (0.0008, 3, 26, 26))

    def test_f13_the_strategy_hashes_are_those_of_decision_d6(self):
        lines = dict((name, digest) for digest, name in (line.split("  ") for line in read("research/trend-setup/CODE_SHA256_V1.txt").splitlines()))
        self.assertEqual(lines, {"trendsetup_v1.py": FROZEN["research/trend-setup/trendsetup_v1.py"], "trendsetup.py": FROZEN["research/trend-setup/trendsetup.py"]})
        for name, digest in lines.items():
            self.assertEqual(file_sha(REPO, "research/trend-setup/" + name), digest)
            self.assertIn(digest, OWNER_DECISIONS[6])

    def test_f14_the_workflows_pin_numpy_and_run_python_isolated(self):
        files = [NEW_EVAL_WF, VERIFY_WF, RUNNER_WF] + ([DIAG_WF] if (REPO / DIAG_WF).is_file() else [])
        for rel in files:
            text = read(rel)
            runs = [shell_part(s.run) for _, steps in jobs_of(text).values() for s in steps if s.run]
            calls = [m.group(0) for r in runs for m in re.finditer(r"\bpython3?\b(?: -I -B\b)?", r)]
            with self.subTest(rel=rel):
                self.assertTrue(calls)
                self.assertEqual(set(calls), {"python -I -B"})
                pins = re.findall(r"numpy==([0-9][0-9A-Za-z.]*)", text)
                installs = [r for r in runs if re.search(r"\bpip\b", r)]
                if rel == RUNNER_WF:
                    self.assertEqual((pins, installs), ([], []))
                else:
                    self.assertEqual(set(pins), {"2.5.3"})

    def test_f16_the_inventory_and_documentation_checks_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / "repo"
            shutil.copytree(REPO, copy, ignore=shutil.ignore_patterns(".git", "__pycache__", ".pytest_cache", ".venv", "venv"), symlinks=True)
            done = subprocess.run([sys.executable, "-I", "-B", str(copy / "scripts" / "generate_inventory.py")], capture_output=True, text=True)
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertEqual(read("docs/FILE_INVENTORY_SHA256.csv", copy), read("docs/FILE_INVENTORY_SHA256.csv"),
                             "docs/FILE_INVENTORY_SHA256.csv differs from a fresh regeneration")
        done = subprocess.run([sys.executable, "-I", "-B", str(REPO / "scripts" / "check_docs.py")], capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

    def test_f17_the_registered_set_is_the_one_of_section_7_2(self):
        self.assertEqual(len(B.REGISTERED_SET), len(set(B.REGISTERED_SET)))
        self.assertEqual(set(B.REGISTERED_SET), REGISTERED_SET)
        self.assertEqual(len(REGISTERED_SET), 16)
        for name in EXCLUDED_FROM_SET:
            self.assertFalse(any(rel.endswith(name) for rel in B.REGISTERED_SET), name)


# ----------------------------------------------------------------------------- F-15
class StageRule(unittest.TestCase):
    def repo(self, tmp: Path):
        def run(*args):
            subprocess.run(["git", "-C", str(tmp), *args], check=True, capture_output=True)

        def write(rel, text="x\n"):
            (tmp / rel).parent.mkdir(parents=True, exist_ok=True)
            (tmp / rel).write_text(text)

        def commit(message):
            run("add", "-A")
            run("commit", "-q", "-m", message)

        run("init", "-q", "-b", "main")
        for k, v in (("user.name", "stage test"), ("user.email", "stage@invalid"), ("commit.gpgsign", "false")):
            run("config", k, v)
        write("README.md")
        commit("base")
        return run, write, commit

    def publish(self, run):
        run("update-ref", "refs/remotes/origin/main", "HEAD")

    def test_f15_the_stage_is_one_of_three_and_partial_sets_fail(self):
        self.assertEqual([stage_of([]), stage_of([PREREG_REL, D_MIN_REL]), stage_of(STAGE_FILES)], ["A", "B", "C"])
        for partial in ([PREREG_REL], [D_MIN_REL], [E0_REL], [BINDING_REL], [PREREG_REL, D_MIN_REL, E0_REL], [PREREG_REL, D_MIN_REL, BINDING_REL],
                        [E0_REL, BINDING_REL], [PREREG_REL, E0_REL, BINDING_REL]):
            with self.subTest(partial=partial), self.assertRaises(StageError):
                stage_of(partial)

    def test_f15_a_merged_stage_is_a_floor_and_deleting_its_files_fails(self):
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            run, write, commit = self.repo(tmp)
            self.publish(run)
            self.assertEqual(check_stage(tmp), "A")
            run("checkout", "-q", "-b", "pr-b")
            write(PREREG_REL)
            write(D_MIN_REL)
            commit("registration")
            run("checkout", "-q", "main")
            run("merge", "-q", "--no-ff", "-m", "Merge B", "pr-b")
            self.publish(run)
            self.assertEqual((computed_stage(tmp), stage_floor(tmp), check_stage(tmp)), ("B", "B", "B"))
            (tmp / PREREG_REL).unlink()
            (tmp / D_MIN_REL).unlink()
            self.assertEqual(computed_stage(tmp), "A")
            with self.assertRaises(StageError):
                check_stage(tmp)
            write(PREREG_REL)  # one of the two files only
            with self.assertRaises(StageError):
                check_stage(tmp)

    def test_f15_a_file_added_and_removed_inside_one_branch_does_not_raise_the_floor(self):
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            run, write, commit = self.repo(tmp)
            run("checkout", "-q", "-b", "feature")
            for rel in STAGE_FILES:
                write(rel)
            commit("add")
            for rel in STAGE_FILES:
                (tmp / rel).unlink()
            write("other.txt")
            commit("remove")
            run("checkout", "-q", "main")
            run("merge", "-q", "--no-ff", "-m", "Merge feature", "feature")
            self.publish(run)
            self.assertEqual((stage_floor(tmp), check_stage(tmp)), ("A", "A"))

    def test_f15_an_unreadable_history_fails(self):
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            run, write, commit = self.repo(tmp)
            with self.assertRaises(StageError):  # no origin/main
                stage_floor(tmp)
            self.publish(run)
            write("second.txt")
            commit("second")
            self.publish(run)
            with tempfile.TemporaryDirectory() as e:
                shallow = Path(e) / "shallow"
                subprocess.run(["git", "clone", "-q", "--depth", "1", "file://" + str(tmp), str(shallow)], check=True, capture_output=True)
                with self.assertRaises(StageError):
                    stage_floor(shallow)

    def test_f15_the_skipped_set_of_every_stage_is_the_written_one(self):
        module = sys.modules[__name__]
        tests = list(flatten(unittest.defaultTestLoader.loadTestsFromModule(module)))
        for stage in STAGE_SETS:
            skipped = set()
            for t in tests:
                wanted = getattr(getattr(t, t._testMethodName), "reg2_stages", None)
                if wanted is not None and stage not in wanted:
                    skipped.add("%s.%s" % (type(t).__name__, t._testMethodName))
            with self.subTest(stage=stage):
                self.assertEqual(skipped, EXPECTED_SKIPPED[stage])
        marked = [t for t in tests if getattr(getattr(t, t._testMethodName), "__unittest_skip__", False)]
        self.assertEqual({"%s.%s" % (type(t).__name__, t._testMethodName) for t in marked}, EXPECTED_SKIPPED[STAGE], "a test is skipped outside the stage rule")


# ----------------------------------------------------------------------------- W-1 to W-6 and W-10: the block step of the two old workflows
def remove_first_step(text: str) -> str:
    """The text without the first step of its only job (the inserted block step)."""
    head, _, rest = text.partition("    steps:\n")
    starts = [m.start() for m in re.finditer(r"(?m)^      - ", rest)]
    return head + "    steps:\n" + rest[starts[1]:]


class BlockedWorkflows(unittest.TestCase):
    CASES = ((OLD_EVAL_WF, OLD_EVAL_BASELINE), (OLD_SNAP_WF, OLD_SNAP_BASELINE))

    def check(self, rel, baseline):
        text = read(rel)
        head, steps = only_job(text)
        first = steps[0]
        # W-1: first entry, before any uses: and before every other step
        self.assertTrue(first.name.startswith("BLOCKED - attempt 1 of Trend v1 is closed"), first.name)
        self.assertEqual(first.uses, "")
        self.assertLess(text.index(first.raw), text.index("uses:"))
        for other in ("Official runs happen in this repository", "actions/checkout", "Official evaluation"):
            if other in text:
                self.assertLess(text.index(first.raw), text.index(other), other)
        # W-2: unconditional, fails, nothing turns it green
        self.assertNotIn("if", first.keys)
        self.assertIsNone(re.search(r"(?m)^    if:", head))
        for weak in ("continue-on-error", "|| true", "set +e"):
            self.assertNotIn(weak, text if weak == "continue-on-error" else first.raw)
        self.assertEqual(first.run.rstrip().split("\n")[-1].strip(), "exit 1")
        self.assertEqual(first.run.count("exit"), 1)
        # W-3: the three facts, and none of the strings the frozen tests count or order
        for needle in ("NOT_REGISTERED_AT_E0", "permanently blocked", "only future official route", "run-trend-eval-reg2.yml"):
            self.assertIn(needle, first.run)
        for needle in ("Official evaluation", "actions/checkout", "--label", "--d-min "):
            self.assertNotIn(needle, first.raw)
        # W-4: nothing but the one step was added
        self.assertEqual(sha256(remove_first_step(text).encode("utf-8")), baseline)
        # W-6: the script itself
        with tempfile.TemporaryDirectory() as d:
            done = run_bash(first.run, Path(d), {})
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn("permanently blocked", done.stdout)
        self.assertIn("NOT_REGISTERED_AT_E0", done.stdout)

    def test_w01_to_w04_and_w06_the_old_evaluation_workflow_is_blocked(self):
        self.check(*self.CASES[0])

    def test_w10_the_old_snapshot_workflow_is_blocked_the_same_way(self):
        self.check(*self.CASES[1])

    def test_w05_and_w10_the_frozen_workflow_tests_still_pass(self):
        module = load_module("frozen_evaluator_tests", HERE / "test_evaluate_trend_steps.py")
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(module.WorkflowConsistency)
        log = io.StringIO()
        result = unittest.TextTestRunner(stream=log, verbosity=1).run(suite)
        self.assertEqual(result.testsRun, 6)
        self.assertEqual((result.failures, result.errors, result.skipped), ([], [], []), log.getvalue()[-4000:])


# ----------------------------------------------------------------------------- W-7 to W-9, W-12, W-14: the official REG2 workflow
RECORD_KEYS = ("OFFICIAL_ARTIFACT_ID", "SNAPSHOT_ARTIFACT_ID", "OFFICIAL_ARTIFACT_DIGEST", "SNAPSHOT_ARTIFACT_DIGEST", "SNAPSHOT_MANIFEST_SHA256", "GITHUB_WORKFLOW_SHA")
CHECKOUT = "actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1"
SETUP_PYTHON = "actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0"
UPLOAD = "actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9"


def record_env(**extra):
    env = {"RUN_ID": "4242", "RUN_ATTEMPT": "2", "OFFICIAL_ID": "111", "SNAPSHOT_ID": "222", "OFFICIAL_DIGEST": "a" * 64, "SNAPSHOT_DIGEST": "b" * 64, "GITHUB_WORKFLOW_SHA": "c" * 40}
    env.update(extra)
    return env


def expected_block(manifest: str) -> list:
    values = ["111", "222", "a" * 64, "b" * 64, manifest, "c" * 40]
    return ["REG2-RECORD-BEGIN run=4242 attempt=2"] + ["%s=%s" % kv for kv in zip(RECORD_KEYS, values)] + ["REG2-RECORD-END run=4242 attempt=2"]


class OfficialWorkflow(unittest.TestCase):
    def setUp(self):
        self.text = read(NEW_EVAL_WF)
        self.head, self.steps = only_job(self.text)

    def step(self, needle: str):
        found = [s for s in self.steps if s.name.startswith(needle) or s.uses.startswith(needle)]
        self.assertEqual(len(found), 1, needle)
        return found[0]

    def index(self, step):
        return self.steps.index(step)

    def test_w07_order_permissions_inputs_and_triggers(self):
        guard = self.steps[0]
        self.assertTrue(guard.name.startswith("Official runs happen in this repository"))
        order = [guard.run.index(n) for n in ('"$GITHUB_REPOSITORY" != ', '"$GITHUB_WORKFLOW_REF" != ', '"$GITHUB_REF" != ', '"$GITHUB_EVENT_NAME" != ')]
        self.assertEqual(order, sorted(order))
        self.assertEqual(self.steps[1].uses, CHECKOUT)
        binding = self.step("The registered files and E0_REG2.txt")
        tests = self.step("Synthetic tests must pass first")
        evaluation = self.step("Official evaluation")
        hashes = self.step("Code and workflow hashes")
        self.assertLess(self.index(hashes), self.index(binding))
        self.assertLess(self.index(binding), self.index(tests))
        self.assertLess(self.index(tests), self.index(evaluation))
        self.assertEqual(top_block(self.text, "permissions"), ["contents: read", "pull-requests: read"])
        self.assertNotIn("permissions:", self.head)
        on = self.text.split("\non:\n", 1)[1].split("\npermissions:", 1)[0]
        self.assertEqual(re.findall(r"(?m)^  ([a-z_]+):", on), ["workflow_dispatch"])
        self.assertEqual(re.findall(r"(?m)^      ([A-Za-z_-]+):", on), ["step"])
        self.assertEqual(re.findall(r"(?m)^          - (\S+)$", on), ["step2-12", "step2-24", "step3"])
        self.assertIn("type: choice", on)
        self.assertNotIn("--label", self.text)
        self.assertNotIn("--d-min ", self.text)
        self.assertEqual(binding.run.strip(), "python -I -B research/trend-setup/verify_reg2_binding.py")
        self.assertEqual(binding.mapping("env"), {"GITHUB_TOKEN": "${{ github.token }}"})
        self.assertEqual(self.text.count("github.token"), 1)
        self.assertNotIn("secrets.", self.text)

    def test_w07_the_guard_script_accepts_only_the_official_context(self):
        good = {"GITHUB_REPOSITORY": "aminshahsaheb/btc-signal-lab", "GITHUB_REF": "refs/heads/main", "GITHUB_EVENT_NAME": "workflow_dispatch",
                "GITHUB_WORKFLOW_REF": "aminshahsaheb/btc-signal-lab/.github/workflows/run-trend-eval-reg2.yml@refs/heads/main",
                "GITHUB_SHA": "1" * 40, "GITHUB_WORKFLOW_SHA": "2" * 40}
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(run_bash(self.steps[0].run, Path(d), good).returncode, 0)
            for key, value in (("GITHUB_REPOSITORY", "someone/btc-signal-lab"), ("GITHUB_REF", "refs/heads/dev"), ("GITHUB_EVENT_NAME", "push"),
                               ("GITHUB_WORKFLOW_REF", good["GITHUB_WORKFLOW_REF"].replace("-reg2", "")),
                               ("GITHUB_WORKFLOW_REF", "someone/fork/.github/workflows/run-trend-eval-reg2.yml@refs/heads/main")):
                with self.subTest(key=key, value=value):
                    self.assertEqual(run_bash(self.steps[0].run, Path(d), dict(good, **{key: value})).returncode, 1)

    def test_w08_the_workflow_names_no_attempt_1_input(self):
        self.assertEqual(ATTEMPT1_NAMES.findall(self.text), [])

    def hash_tree(self, tmp: Path, leave_out=None):
        for rel in ("research/trend-setup/CODE_SHA256_V1.txt", HASH_FILE, "research/trend-setup/trendsetup.py", "research/trend-setup/trendsetup_v1.py", REG2_EVAL, BINDING_PY, RUNNER_PY, NEW_EVAL_WF, OLD_EVAL_WF):
            (tmp / rel).parent.mkdir(parents=True, exist_ok=True)
            (tmp / rel).write_bytes((REPO / rel).read_bytes())
        hashes = [line.split()[0] for rel in ("research/trend-setup/CODE_SHA256_V1.txt", HASH_FILE) for line in read(rel).splitlines()]
        hashes += [file_sha(REPO, NEW_EVAL_WF), file_sha(REPO, OLD_EVAL_WF)]
        self.assertEqual(len(set(hashes)), 7)
        (tmp / "specs" / "trend-setup").mkdir(parents=True, exist_ok=True)
        (tmp / PREREG_REL).write_text("".join("- `%s`\n" % h for h in hashes if h != leave_out))
        return hashes

    def test_w09_the_hash_step_checks_every_hash(self):
        script = self.step("Code and workflow hashes").run
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            hashes = self.hash_tree(tmp)
            done = run_bash(script, tmp, {})
            self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
            for h in hashes:
                self.hash_tree(tmp, leave_out=h)
                with self.subTest(missing=h[:12]):
                    self.assertNotEqual(run_bash(script, tmp, {}).returncode, 0)
            self.hash_tree(tmp)
            (tmp / REG2_EVAL).write_bytes(b"changed\n")
            self.assertNotEqual(run_bash(script, tmp, {}).returncode, 0)
            self.hash_tree(tmp)
            (tmp / "research/trend-setup/trendsetup_v1.py").write_bytes(b"changed\n")
            self.assertNotEqual(run_bash(script, tmp, {}).returncode, 0)

    def test_w12_the_official_evaluation_starts_the_runner_with_the_frozen_arguments(self):
        step = self.step("Official evaluation")
        self.assertEqual(step.mapping("env"), {"STEP": "${{ inputs.step }}"})
        common = ["--e0-file", "specs/trend-setup/E0_REG2.txt", "--out", "eval_reg2_official_out"]
        d_min = ["--d-min-file", "specs/trend-setup/D_MIN_REG2.txt"]
        expected = {"step2-12": ["step2", "--window", "12"] + d_min + common, "step2-24": ["step2", "--window", "24"] + d_min + common, "step3": ["step3"] + common}
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            (tmp / "bin").mkdir()
            fake = tmp / "bin" / "python"
            fake.write_text('#!/bin/sh\nfor a in "$@"; do printf "%s\\n" "$a"; done > argv.txt\n')
            fake.chmod(fake.stat().st_mode | stat.S_IXUSR)
            path = str(tmp / "bin") + os.pathsep + os.environ.get("PATH", "/usr/bin:/bin")
            for choice, argv in expected.items():
                with self.subTest(step=choice):
                    done = run_bash(step.run, tmp, {"STEP": choice, "PATH": path})
                    self.assertEqual(done.returncode, 0, done.stderr)
                    self.assertEqual((tmp / "argv.txt").read_text().split("\n")[:-1], ["-I", "-B", "research/trend-setup/run_official_reg2.py"] + argv)
            (tmp / "argv.txt").unlink()
            self.assertEqual(run_bash(step.run, tmp, {"STEP": "step2", "PATH": path}).returncode, 1)
            self.assertFalse((tmp / "argv.txt").exists())
        for s in self.steps:
            self.assertNotIn("evaluate_trend_steps_reg2.py $", s.run)
            if s is not step:
                self.assertNotIn("run_official_reg2.py", s.run)
            self.assertIsNone(re.search(r"python -I -B research/trend-setup/evaluate_trend_steps_reg2\.py", s.run), s.name)

    def test_w12_two_uploads_then_the_record_step(self):
        uploads = [s for s in self.steps if s.uses == UPLOAD]
        self.assertEqual(len(uploads), 2)
        wanted = (("official", "trend-eval-reg2-official-${{ inputs.step }}-a${{ github.run_attempt }}", "eval_reg2_official_out/"),
                  ("snapshot", "trend-eval-reg2-snapshot-${{ inputs.step }}-a${{ github.run_attempt }}", "eval_reg2_snapshot_out/"))
        for upload, (ident, name, path) in zip(uploads, wanted):
            self.assertEqual(upload.keys.get("id"), ident)
            self.assertEqual(upload.keys.get("if"), "always()")
            self.assertEqual(upload.mapping("with"), {"name": name, "path": path, "retention-days": "90"})
        record = self.step("Record artifact identity")
        self.assertEqual(record.name, "Record artifact identity")
        self.assertEqual([self.index(u) for u in uploads] + [self.index(record)], [len(self.steps) - 3, len(self.steps) - 2, len(self.steps) - 1])
        self.assertEqual(record.keys.get("if"), "always()")
        self.assertEqual(record.mapping("env"), {"RUN_ID": "${{ github.run_id }}", "RUN_ATTEMPT": "${{ github.run_attempt }}",
                                                 "OFFICIAL_ID": "${{ steps.official.outputs.artifact-id }}", "SNAPSHOT_ID": "${{ steps.snapshot.outputs.artifact-id }}",
                                                 "OFFICIAL_DIGEST": "${{ steps.official.outputs.artifact-digest }}", "SNAPSHOT_DIGEST": "${{ steps.snapshot.outputs.artifact-digest }}"})
        self.assertNotIn("${{", record.run)
        self.assertEqual([s.name for s in self.steps if "REG2-RECORD" in s.raw], ["Record artifact identity"])
        self.assertNotIn("REG2-RECORD-BEGIN", record.raw)
        self.assertNotIn("REG2-RECORD-END", record.raw)

    def test_w12_the_record_block(self):
        record = self.step("Record artifact identity")
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            (tmp / "eval_reg2_snapshot_out").mkdir()
            (tmp / "eval_reg2_snapshot_out" / "manifest.json").write_bytes(b'{"synthetic": true}\n')
            summary = tmp / "summary.md"
            done = run_bash(record.run, tmp, record_env(GITHUB_STEP_SUMMARY=str(summary)))
            self.assertEqual(done.returncode, 0, done.stderr)
            manifest = sha256(b'{"synthetic": true}\n')
            self.assertEqual(done.stdout.splitlines(), expected_block(manifest))
            self.assertEqual(summary.read_text().splitlines(), expected_block(manifest)[1:-1])
            (tmp / "eval_reg2_snapshot_out" / "manifest.json").unlink()
            done = run_bash(record.run, tmp, record_env(GITHUB_STEP_SUMMARY=str(summary)))
            self.assertEqual(done.stdout.splitlines()[5], "SNAPSHOT_MANIFEST_SHA256=")

    def test_w14_no_condition_or_weakening_construct(self):
        allowed_if = {"Step summary", "Upload the official verdict files", "Upload the input snapshot of the official run", "Record artifact identity"}
        self.assertIsNone(re.search(r"(?m)^    if:", self.head))
        for s in self.steps:
            with self.subTest(step=s.name or s.uses):
                self.assertEqual("if" in s.keys, s.name in allowed_if)
                if s.name in allowed_if:
                    self.assertEqual(s.keys["if"], "always()")
                self.assertNotIn("|", shell_part(s.run), "a pipe or || would discard an exit status")
        self.assertEqual({s.name for s in self.steps if "if" in s.keys}, allowed_if)
        for weak in ("continue-on-error", "|| true", "set +e", "hashFiles", "shell:"):
            self.assertNotIn(weak, self.text)


# ----------------------------------------------------------------------------- W-11 and W-15: the verify workflow (F8)
class VerifyWorkflow(unittest.TestCase):
    RUNS = ["python -I -B -m pip install numpy==2.5.3",
            "(cd research/trend-setup && sha256sum -c CODE_SHA256_V1.txt && sha256sum -c CODE_SHA256_EVAL_REG2.txt)",
            "python -I -B research/trend-setup/test_trendsetup.py",
            "python -I -B research/trend-setup/test_trendsetup_v1.py",
            "python -I -B research/trend-setup/test_reg2_registration.py",
            "python -I -B research/trend-setup/test_verify_reg2_binding.py",
            "python -I -B research/trend-setup/test_run_official_reg2.py",
            "python -I -B research/trend-setup/test_frozen_data_behaviour_reg2.py"]

    def test_w11_triggers_permissions_commands_and_paths(self):
        text = read(VERIFY_WF)
        head, steps = only_job(text)
        on = text.split("\non:\n", 1)[1].split("\npermissions:", 1)[0]
        self.assertEqual(re.findall(r"(?m)^  ([a-z_]+):", on), ["pull_request", "push"])
        self.assertIn("    branches:\n      - main\n", on)
        self.assertEqual(top_block(text, "permissions"), ["contents: read"])
        self.assertNotIn("permissions:", head)
        for banned in ("github.token", "secrets.", "curl", "wget", "api.github.com", "GITHUB_TOKEN", "data-api.binance", "api.binance", "workflow_dispatch", "schedule:"):
            self.assertNotIn(banned, text)
        self.assertEqual([s.run.strip() for s in steps if s.run], self.RUNS)
        self.assertEqual([s.uses for s in steps if s.uses], [CHECKOUT, SETUP_PYTHON])
        paths = paths_of(text, "pull_request")
        self.assertTrue(paths)
        self.assertEqual(paths, paths_of(text, "push"))
        for rel in sorted(REGISTERED_SET) + [VERIFY_WF, RUNNER_WF, OLD_EVAL_WF, OLD_SNAP_WF, E0_REL, BINDING_REL, DIAG_WF, PLAN.relative_to(REPO).as_posix()] + ["research/trend-setup/" + n for n in EXCLUDED_FROM_SET if n.endswith((".py", ".txt"))]:
            self.assertTrue(matched(rel, paths), rel)

    def test_w15_no_condition_in_the_verify_and_runner_workflows(self):
        for rel in (VERIFY_WF, RUNNER_WF):
            text = read(rel)
            for weak in ("continue-on-error", "|| true", "set +e", "hashFiles", "shell:"):
                self.assertNotIn(weak, text, rel)
            self.assertIsNone(re.search(r"(?m)^\s+(?:- )?if:", text), rel)
            for _, steps in jobs_of(text).values():
                for s in steps:
                    shell = shell_part(s.run)
                    self.assertNotIn("|", shell, "%s: %s" % (rel, s.name))
                    self.assertIsNone(re.search(r";\s*(true|:)\s*$", shell, re.M), "%s: %s" % (rel, s.name))


# ----------------------------------------------------------------------------- W-16: action pins and the runner check (F25)
FAKE_GITHUB = r'''
def _install_fake_github():
    import hashlib, io, json, os, socket, urllib.error, urllib.request, zipfile
    socket.socket = None  # nothing may reach a network
    scenario = json.loads(os.environ["FAKE_SCENARIO"])
    run_id, repo_id = 4242, 99
    members = {"official": ["eval_step2.json", "eval_step2.md"], "snapshot": ["SHA256SUMS", "manifest.json", "raw_responses.jsonl"]}
    now = int(os.environ["GITHUB_RUN_ATTEMPT"])
    good_host = "productionresultssa7.blob.core.windows.net"
    ids = {(1, "official"): 11, (1, "snapshot"): 12, (2, "official"): 21, (2, "snapshot"): 22}

    def fixture(kind, attempt):
        out = io.BytesIO()
        with zipfile.ZipFile(out, "w") as z:
            names = list(members[kind])
            if scenario.get("member") == kind:
                names[0] = "other.json"
            for name in names:
                info = zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, attempt))
                info.external_attr = (0o120644 if scenario.get("mode") == kind else 0o100644) << 16
                info.compress_type = zipfile.ZIP_DEFLATED
                z.writestr(info, "synthetic %s %d\n" % (name, attempt))
        return out.getvalue()

    def sha(data):
        return hashlib.sha256(data).hexdigest()

    def meta_of(kind, attempt):
        data = fixture(kind, attempt)
        digest = "0" * 64 if scenario.get("digest") == kind and attempt == now else sha(data)
        return {"id": ids[(attempt, kind)], "name": "reg2-fixture-%s-a%d" % (kind, attempt), "expired": False, "size_in_bytes": len(data), "digest": "sha256:" + digest,
                "workflow_run": {"id": run_id, "repository_id": repo_id, "head_repository_id": repo_id}}

    def step_log():
        values = [("OFFICIAL_ARTIFACT_ID", "11"), ("SNAPSHOT_ARTIFACT_ID", "12"), ("OFFICIAL_ARTIFACT_DIGEST", sha(fixture("official", 1))),
                  ("SNAPSHOT_ARTIFACT_DIGEST", sha(fixture("snapshot", 1))), ("SNAPSHOT_MANIFEST_SHA256", "d" * 64), ("GITHUB_WORKFLOW_SHA", "e" * 40)]
        lines = ["##[group]Run P=REG2-RECORD", "##[endgroup]", "REG2-RECORD-BEGIN run=%d attempt=1" % run_id] + ["%s=%s" % v for v in values] + ["REG2-RECORD-END run=%d attempt=1" % run_id]
        if scenario.get("sentinel"):
            lines.append("REG2-SENTINEL-AFTER")
        return ("\ufeff" + "".join("2040-01-01T00:00:00.1234567Z " + line + "\n" for line in lines)).encode("utf-8")

    class Answer:
        def __init__(self, status, body):
            self.status, self.headers, self.body = status, {}, body

        def read(self, limit=None):
            return self.body if limit is None else self.body[:limit]

        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

    def answer(value):
        return Answer(200, json.dumps(value).encode())

    def redirect(url, target):
        location = "https://%s/%s?sig=SIGNED-SECRET" % (scenario.get("host", good_host), target)
        raise urllib.error.HTTPError(url, 302, "Found", {"Location": location}, None)

    class Opener:
        def open(self, request, timeout=None):
            url = request.full_url
            if not url.startswith("https://api.github.invalid"):
                assert request.get_header("Authorization") is None, "token sent to another host"
                target = url.split("/", 3)[3].split("?")[0]
                if target == "log":
                    return Answer(200, step_log())
                attempt, kind = target.split("-")
                return Answer(200, fixture(kind, int(attempt)))
            assert request.get_header("Authorization") == "Bearer synthetic-token" and request.get_method() == "GET"
            path = url[len("https://api.github.invalid"):]
            base = "/repos/owner/name/actions"
            if path == "/meta":
                return answer({"domains": {"actions": [scenario.get("listed", good_host), "*.blob.core.windows.net"], "actions_inbound": {"full_domains": []}}})
            if path == "%s/runs/%d/attempts/%d" % (base, run_id, now):
                repo = scenario.get("repository_id", repo_id)
                return answer({"repository": {"id": repo}, "head_repository": {"id": repo}})
            for (attempt, kind), ident in ids.items():
                if path == "%s/artifacts/%d" % (base, ident):
                    return answer(meta_of(kind, attempt))
                if path == "%s/artifacts/%d/zip" % (base, ident):
                    redirect(url, "%d-%s" % (attempt, kind))
            if path == "%s/runs/%d/artifacts?per_page=100" % (base, run_id):
                gone = scenario.get("attempt1_gone")
                listed = [meta_of(kind, attempt) for attempt, kind in ids if attempt <= now and not (attempt == 1 and kind == gone and now > 1)]
                return answer({"artifacts": listed})
            number = scenario.get("number", 6)
            if path == "%s/runs/%d/attempts/1/jobs?per_page=100" % (base, run_id):
                steps = [{"name": "Set up job", "number": 1}, {"name": "Record artifact identity", "number": number, "status": "completed", "conclusion": "success"}]
                return answer({"jobs": [{"id": 555, "name": "archive-fixture", "run_attempt": 1, "steps": steps}]})
            if path == "%s/jobs/555/steps/%d/logs" % (base, number):
                redirect(url, "log")
            raise urllib.error.HTTPError(url, 404, "Not Found", {}, None)

    os.environ["OFFICIAL_DIGEST"], os.environ["SNAPSHOT_DIGEST"] = sha(fixture("official", now)), sha(fixture("snapshot", now))
    urllib.request.build_opener = lambda *handlers: Opener()


_install_fake_github()
del _install_fake_github
'''


class RunnerWorkflow(unittest.TestCase):
    def script(self):
        _, steps = only_job(read(RUNNER_WF))
        run = steps[-1].run
        self.assertTrue(run.startswith("python -I -B - <<'PY'\n") and run.rstrip().endswith("\nPY"))
        return run.split("\n", 1)[1].rstrip()[: -len("\nPY")]

    def fake(self, attempt, **scenario):
        env = {"PATH": os.environ.get("PATH", ""), "GITHUB_API_URL": "https://api.github.invalid", "GITHUB_REPOSITORY": "owner/name", "GITHUB_REPOSITORY_ID": "99",
               "GITHUB_RUN_ID": "4242", "GITHUB_RUN_ATTEMPT": str(attempt), "GITHUB_TOKEN": "synthetic-token", "FAKE_SCENARIO": json.dumps(scenario)}
        env["OFFICIAL_ID"], env["SNAPSHOT_ID"] = {1: ("11", "12"), 2: ("21", "22")}[attempt]
        return subprocess.run([sys.executable, "-I", "-B", "-"], input=FAKE_GITHUB + "\n" + self.script(), capture_output=True, text=True, env=env, timeout=120)

    def test_w16_every_action_is_pinned_and_the_uploads_and_permissions_are_exact(self):
        for rel in (NEW_EVAL_WF, VERIFY_WF, RUNNER_WF):
            text = read(rel)
            found = [s.uses for _, steps in jobs_of(text).values() for s in steps if s.uses]
            self.assertEqual(len(found), len(re.findall(r"(?m)^\s+(?:- )?uses:", text)), rel)
            self.assertTrue(found, rel)
            self.assertLessEqual(set(found), {CHECKOUT, SETUP_PYTHON, UPLOAD}, rel)
            for _, steps in jobs_of(text).values():
                for s in steps:
                    if s.uses == CHECKOUT:
                        self.assertEqual(s.mapping("with").get("persist-credentials"), "false", rel)
                        self.assertEqual(s.mapping("with").get("fetch-depth"), "0", rel)
                    if s.uses == UPLOAD:
                        self.assertEqual({"archive", "overwrite"} & set(s.mapping("with")), set(), rel)
        text = read(RUNNER_WF)
        head, steps = only_job(text)
        self.assertEqual(re.findall(r"(?m)^permissions:.*$", text), ["permissions: {}"])
        self.assertIn("    permissions:\n      actions: read\n", head)
        self.assertEqual(re.findall(r"(?m)^      [a-z-]+: (?:read|write)$", head), ["      actions: read"])
        self.assertEqual({s.uses for s in steps if s.uses}, {UPLOAD})
        self.assertEqual(re.findall(r"(?m)^  ([a-z_]+):", text.split("\non:\n", 1)[1].split("\npermissions:", 1)[0]), ["pull_request"])
        self.assertEqual(paths_of(text, "pull_request"), [RUNNER_WF, NEW_EVAL_WF])
        self.assertEqual(text.count("github.token"), 1)
        self.assertEqual(steps[-1].mapping("env")["GITHUB_TOKEN"], "${{ github.token }}")
        for banned in ("secrets.", "://", "checkout", "pip install", "apt-get", "data-api", "binance"):
            self.assertNotIn(banned, text)
        self.assertEqual([s.name for s in steps][-4:-1], ["Sentinel before the record step", "Record artifact identity", "Sentinel after the record step"])

    def test_w16_the_record_step_prints_the_same_block_as_the_official_one(self):
        _, steps = only_job(read(RUNNER_WF))
        record = [s for s in steps if s.name == "Record artifact identity"]
        self.assertEqual(len(record), 1)
        self.assertNotIn("REG2-SENTINEL", record[0].raw)
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            (tmp / "fixture_snapshot").mkdir()
            (tmp / "fixture_snapshot" / "manifest.json").write_bytes(b'{"synthetic": true}\n')
            done = run_bash(record[0].run, tmp, record_env())
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertEqual(done.stdout.splitlines(), expected_block(sha256(b'{"synthetic": true}\n')))

    def test_w16_the_check_script_passes_on_a_faithful_fake_and_stops_on_each_difference(self):
        first = self.fake(1)
        self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
        self.assertIn("Re-run this job once", first.stdout)
        second = self.fake(2)
        self.assertEqual(second.returncode, 0, second.stdout + second.stderr)
        self.assertIn("W-16 step-log check passed", second.stdout)
        self.assertIn("held by domains.actions", second.stdout)
        self.assertNotIn("SIGNED-SECRET", first.stdout + first.stderr + second.stdout + second.stderr)
        cases = {"member": dict(member="official"), "file type": dict(mode="snapshot"), "digest": dict(digest="snapshot"), "sentinel": dict(sentinel=True),
                 "repository id": dict(repository_id=100), "host outside the pattern": dict(host="example.invalid", listed="example.invalid"),
                 "host not published": dict(host="productionresultssa8.blob.core.windows.net"),
                 "attempt-1 artifact gone": dict(attempt1_gone="official")}
        for label, scenario in cases.items():
            with self.subTest(case=label):
                done = self.fake(2, **scenario)
                self.assertNotEqual(done.returncode, 0, done.stdout)
                self.assertIn("W-16 FAILED", done.stderr)
                self.assertNotIn("SIGNED-SECRET", done.stdout + done.stderr)


# ----------------------------------------------------------------------------- F-8 to F-12 and F-18 (stages B and C)
OWNER_DECISIONS = {
    1: "I confirm D_MIN = 0.30 for TREND-V1-REG2. I did not choose it from the historical D_min analysis.",
    2: "I confirm item 4: a daily bar whose close time is not open + 1 day - 1 ms is dropped from the indicators and counted; its open price stays valid for profit and loss.",
    3: "I confirm item 6: strict 100% coverage; no imputation; no silent dropping; INCONCLUSIVE on every required unpriced day; the final report lists cause, source and asset of every uncounted day.",
    4: "I accept that the first E0 (2026-12-04T11:03:16Z) was not a valid registration start; it is a historical attempt, and days after it are descriptive only.",
    5: "I never lower the coverage criterion. Any future Data Recovery Policy is a new preregistered version, not an edit of this one.",
    6: "I confirm that TREND-V1-REG2 uses the unchanged Trend Setup v1 strategy: trendsetup_v1.py SHA-256 c2289ef185cd2d75b09b43d3e7b239cb244e1f2b92cdfa23379c731740e9b9dd and trendsetup.py SHA-256 e5e17e3de5d8ed36b33712726cfe81256a0ee7ec8ad66cf87f2885fd3fc2bc6f, the same 26-coin universe, 0.08% cost per side, Policy A, selection, entry and exit rules, missing-data policy and evaluation method. Any change to one of these is a new version or a new hypothesis, not REG2.",
    7: "I confirm that this registration authorises no live trading, no real-money use and no exchange connection. Real-money use of Policy A sizing needs my separate written acceptance of the risk described in the preregistration section \"Live use is separate\", and a separate decision.",
    8: "I accept the benchmark convention of comparator 2 (raw equal-weight buy-and-hold) exactly as the frozen code implements it. The hold set is the coins that are active at the decision before the first eligible day, with equal weights at the start, no rebalancing and no later change of the set. From the first eligible day on, every missing open of a hold-set coin in the daily grid \u2014 an internal gap between two observed opens as well as the opens after its last observed open \u2014 is replaced by that coin's most recent earlier observed open (forward-fill); if the open of the first eligible day itself is missing, that earlier open is the coin's base. During a run of missing opens the carried value stays and the coin adds no return. The return of the interval that ends at the first later observed open is computed from the carried value to that open, so the whole price change since the last observed open falls into that one interval. If no later open exists, the last observed open stays carried to the end of the loaded grid, with no further return and no exit cost; no fall towards zero is modelled. No cost is charged for the carry. In the official run, which starts flat (`start_flat=True`, the default, which the official call does not override), the only cost of comparator 2 is the entry cost, charged once, on the first eligible day. If the hold set is empty, comparator 2 has no return and no day of a window is counted. This convention applies to comparator 2 only. The rule and comparator 1 keep the strict behaviour: a held position without a valid open at j or j+1 makes the day UNPRICED and the window INCONCLUSIVE. When the diagnostic returns RECONCILED, it lists every internal carry, terminal carry, resumed-open event and carried base of the evaluated window; if it is not run or does not return RECONCILED, no per-day listing is claimed. I understand that the effect of the convention on the comparator-2 drawdown and on Step 2 is not established and may go either way.",
}
COMPARATOR2_TEXT = "*Comparator 2 (raw equal-weight buy-and-hold):* the hold set is the coins that are active at the decision before the first eligible day, with equal weights at the start, no rebalancing and no later change of the set. From the first eligible day on, every missing open of a hold-set coin in the daily grid, between two observed opens as well as after its last observed open, is replaced by that coin's most recent earlier observed open (forward-fill). While opens are missing the carried value stays constant and the coin adds no return. The return of the interval that ends at the first later observed open is computed from the carried value, so the whole price change since the last observed open falls into that one interval. If a hold-set coin has no observed open on the first eligible day, the carried earlier open is its base. If no later open exists, the last observed open stays carried to the end of the loaded grid, with no further return and no exit cost; no fall towards zero is modelled. A carry has no cost. In the official run, which starts flat (`start_flat=True`, the default, which the official call does not override), the only cost of comparator 2 is the entry cost, charged once, on the first eligible day. If the hold set is not empty, a missing open never leaves comparator 2 without a return. If the hold set is empty, comparator 2 has no return on any day, so no day of a window is counted. This convention applies to comparator 2 only. Its effect on the drawdown of comparator 2, and through it on Step 2, is not established and may go either way."

# Lines of the attempt-1 preregistration (90062d29) that the REG2 text may change, and nothing else (plan section 11.3).
FREE_OLD_LINES = {1: "C-K title", 3: "C-K status line", 70: "C-K names", 72: "C-G status", 74: "C-F, C-H", 75: "C-I",
                  80: "C-K hashes", 81: "C-K hashes", 82: "C-K hashes", 83: "C-K hashes"}
CHECKED_OLD_LINES = {15: "C-F", 20: "C-K", 23: "C-J", 29: "C-H"}


def changed_lines(old: str, new: str):
    """(changed old line numbers with their replacement, insertion points), comparing the lines that are not blank."""
    a = [(n, line) for n, line in enumerate(old.split("\n"), 1) if line.strip()]
    b = [line for line in new.split("\n") if line.strip()]
    replaced, inserted = {}, []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(a=[line for _, line in a], b=b, autojunk=False).get_opcodes():
        if tag == "equal":
            continue
        numbers = [a[i][0] for i in range(i1, i2)]
        if numbers:
            replaced[tuple(numbers)] = b[j1:j2]
        else:
            inserted.append((a[i1][0] if i1 < len(a) else len(old.split("\n")) + 1, b[j1:j2]))
    return replaced, inserted


def split_replaced(replaced: dict):
    """Pairs each replaced old line with its new line when a block has the same number of lines on both sides; otherwise returns the block."""
    pairs, blocks = {}, []
    for numbers, lines in replaced.items():
        if len(numbers) == len(lines):
            pairs.update(zip(numbers, lines))
        else:
            blocks.append((numbers, lines))
    return pairs, blocks


def check_prereg_hunks(old: str, new: str) -> list:
    """Problems of the REG2 preregistration against the declared changes; an empty list means only declared changes."""
    problems = []
    replaced, inserted = changed_lines(old, new)
    allowed = set(FREE_OLD_LINES) | set(CHECKED_OLD_LINES)
    for numbers in replaced:
        if not set(numbers) <= allowed:
            problems.append("lines %s of the attempt-1 text are changed or removed; only %s may change" % (list(numbers), sorted(allowed)))
    for at, lines in inserted:
        if not (at <= 7 or at >= 68):  # new paragraphs before section 1, or after section 8; never inside sections 1 to 8
            problems.append("new text inside sections 1 to 8, before attempt-1 line %d: %s" % (at, lines[0][:80]))
    pairs, blocks = split_replaced(replaced)
    for numbers, lines in blocks:
        if set(numbers) & set(CHECKED_OLD_LINES) or (min(numbers) < 68 and len(lines) > len(numbers) and min(numbers) > 6):
            problems.append("lines %s must be changed one line for one line" % list(numbers))
    old_lines = old.split("\n")
    for number in sorted(set(CHECKED_OLD_LINES) & {n for block in replaced for n in block}):
        if number not in pairs:
            continue
        before, after = old_lines[number - 1], pairs[number]
        if number == 20:
            want = substitute(before, SUBSTITUTIONS)
            rest = after[len(want):]
            if not (after.startswith(want) and (rest == "" or "snapshot" in rest)):
                problems.append("line 20: only the names may change (and a sentence about the input snapshot may follow)")
        elif number == 15:
            head, _, tail = before.partition("`E0` is the merge instant.")
            head, tail = substitute(head, SUBSTITUTIONS), substitute(tail, SUBSTITUTIONS)
            middle = after[len(head): len(after) - len(tail)]
            if not (after.startswith(head) and after.endswith(tail) and "merged_at" in middle):
                problems.append("line 15: only the sentence about E0 may change, and it must name merged_at")
        elif number == 23:
            head = before.partition("*Comparator 2 (raw buy-and-hold):*")[0]
            want = head + COMPARATOR2_TEXT
            rest = after[len(want):]
            if not (after.startswith(want) and (rest == "" or (rest.startswith(" (D8") and rest.endswith(")")))):
                problems.append("line 23: the comparator-2 sentences must be exactly the text of section 11.3")
        elif number == 29:
            head = before.partition("The owner told the implementation lead on 2026-12-03")[0]
            tail = " The number is read by the evaluator from" + before.partition(" The number is read by the evaluator from")[2]
            head, tail = substitute(head, SUBSTITUTIONS), substitute(tail, SUBSTITUTIONS)
            middle = after[len(head): len(after) - len(tail)]
            if not (after.startswith(head) and after.endswith(tail) and "D1" in middle and "never changed after E0" in middle):
                problems.append("line 29: only the delegation sentence may change; it must name D1 and keep 'never changed after E0'")
    return problems


def check_owner_decisions(prereg: str) -> list:
    problems = []
    numbers = re.findall(r"(?m)^REG2_REGISTRATION_PR=(\d+)$", prereg)
    if len(numbers) != 1 or len(re.findall("REG2_REGISTRATION_PR=", prereg)) != 1:
        return ["REG2_REGISTRATION_PR=<n> must occur exactly once, on its own line"]
    blocks = re.split(r"(?m)^(?:\*\*D([1-8])\*\*|### D([1-8])\b).*$", prereg)
    found, urls = {}, []
    for i in range(1, len(blocks), 3):
        number = int(blocks[i] or blocks[i + 1])
        if number in found:
            problems.append("D%d appears twice" % number)
        found[number] = re.split(r"(?m)^## ", blocks[i + 2])[0]
    if sorted(found) != list(range(1, 9)):
        return problems + ["the blocks D1 to D8 are needed, found %s" % sorted(found)]
    for number, block in found.items():
        quoted = [line[2:].strip() for line in block.split("\n") if line.startswith("> ")]
        if quoted != [OWNER_DECISIONS[number]]:
            problems.append("D%d: the quoted text is not the wording of section 6.3" % number)
        url = re.findall(r"https://github\.com/aminshahsaheb/btc-signal-lab/pull/(\d+)#issuecomment-(\d+)", block)
        if len(url) != 1 or url[0][0] != numbers[0]:
            problems.append("D%d: exactly one comment URL of pull request %s is needed" % (number, numbers[0]))
        urls += url
        if "aminshahsaheb" not in re.sub(r"https://\S+", "", block):
            problems.append("D%d: the author login is missing" % number)
        if not re.search(r"\b\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z\b", block.replace(OWNER_DECISIONS[number], "")):
            problems.append("D%d: the UTC time is missing" % number)
    if len(set(urls)) != len(urls):
        problems.append("two decisions have the same comment URL")
    return problems


def e0_lines(text: str) -> list:
    return re.findall(r"(?:E0|STEP2_END|STEP2_END_12M|STEP2_END_24M|STEP3_END)=\d{4}-[0-9T:Z-]*", text)


class Wording(unittest.TestCase):
    """Runs at every stage: the texts that the later stages compare with are those of the approved plan."""

    def test_the_decision_and_comparator_texts_are_those_of_the_plan(self):
        plan = PLAN.read_text(encoding="utf-8")
        section = plan.split("### 6.3 Exact wording", 1)[1].split("\n### 6.4", 1)[0]
        quoted = re.findall(r"(?m)^\*\*D([1-8])\*\*[^\n]*\n> ([^\n]*)$", section)
        self.assertEqual({int(n): t for n, t in quoted}, OWNER_DECISIONS)
        cj = plan.split("**Exact text of C-J**", 1)[1].split("```text\n", 1)[1].split("\n```", 1)[0]
        self.assertEqual(cj, COMPARATOR2_TEXT)

    def test_the_hunk_check_accepts_the_declared_changes_and_rejects_others(self):
        old = read(PREREG_OLD_REL)
        lines = old.split("\n")
        good = list(lines)
        good[0] = "# Preregistration: TREND-V1-REG2"
        good[14] = substitute(lines[14].replace("`E0` is the merge instant.", "`E0` is the exact `merged_at` of PR-B."), SUBSTITUTIONS)
        good[19] = substitute(lines[19], SUBSTITUTIONS)
        good[22] = lines[22].partition("*Comparator 2 (raw buy-and-hold):*")[0] + COMPARATOR2_TEXT
        good[28] = substitute(lines[28], SUBSTITUTIONS).replace(
            lines[28][lines[28].index("The owner told"):lines[28].index(" The number is read")], "See D1; it is never changed after E0.")
        good = "\n".join(good[:6] + ["## 0. Attempt 1", "", "Not a valid registration start.", ""] + good[6:]) + "\n## Owner decisions\n\nREG2_REGISTRATION_PR=7\n"
        self.assertEqual(check_prereg_hunks(old, good), [])
        self.assertEqual(check_prereg_hunks(old, old), [])
        mutations = {
            "a threshold": old.replace("PASS if < 0.6", "PASS if < 0.7"),
            "a removed rule": "\n".join(lines[:21] + lines[22:]),
            "a new line inside section 3": "\n".join(lines[:28] + ["- D_min may be revised."] + lines[28:]),
            "the extension rule": old.replace("there is no further extension", "there is one more extension"),
            "comparator text": "\n".join(lines[:22] + [lines[22] + " Extra."] + lines[23:]),
            "E0 line": "\n".join(lines[:14] + [lines[14].replace("12, 24 or 36", "13, 25 or 37")] + lines[15:]),
            "D_min sentence": "\n".join(lines[:28] + [lines[28].replace("0.30 (30%)", "0.35 (35%)")] + lines[29:]),
        }
        for label, text in mutations.items():
            with self.subTest(mutation=label):
                self.assertNotEqual(check_prereg_hunks(old, text), [])

    def test_the_owner_decision_check_accepts_exact_quotes_only(self):
        def text(change=None):
            out = ["REG2_REGISTRATION_PR=7", "## Owner decisions"]
            for n in range(1, 9):
                quote = OWNER_DECISIONS[n]
                if change == ("word", n):
                    quote = quote.replace("I ", "We ", 1)
                url = "https://github.com/aminshahsaheb/btc-signal-lab/pull/%d#issuecomment-%d" % (8 if change == ("pr", n) else 7, 100 + n)
                out += ["**D%d**" % n, "> " + quote, "%s by aminshahsaheb at %s" % (url, "" if change == ("time", n) else "2040-01-02T03:04:05Z"), ""]
            return "\n".join(out)

        self.assertEqual(check_owner_decisions(text()), [])
        for change in (("word", 3), ("pr", 5), ("time", 8), ("word", 8)):
            with self.subTest(change=change):
                self.assertNotEqual(check_owner_decisions(text(change)), [])
        self.assertNotEqual(check_owner_decisions(text().replace("**D4**", "**D5**")), [])
        self.assertNotEqual(check_owner_decisions(text() + "\nREG2_REGISTRATION_PR=7\n"), [])


class StageAB(unittest.TestCase):
    @stages("A", "B")
    def test_f12_there_is_no_e0_record_before_stage_c(self):
        self.assertFalse((REPO / E0_REL).exists())
        self.assertFalse((REPO / BINDING_REL).exists())
        if (REPO / PREREG_REL).is_file():
            old_values = set(e0_lines(read("specs/trend-setup/E0.txt")))
            self.assertEqual(set(e0_lines(read(PREREG_REL))) - old_values, set())


class StageB(unittest.TestCase):
    @stages("B", "C")
    def test_f08_the_preregistration_differs_only_inside_the_declared_hunks(self):
        self.assertEqual(check_prereg_hunks(read(PREREG_OLD_REL), read(PREREG_REL)), [])

    @stages("B", "C")
    def test_f09_the_d_min_file_and_the_registered_line(self):
        self.assertEqual((REPO / D_MIN_REL).read_bytes(), b"D_MIN=0.30\n")
        self.assertEqual(re.findall(r"(?m)^D_MIN_REGISTERED=(.*)$", read(PREREG_REL)), ["0.30"])
        self.assertEqual(E.parse_d_min_file(read(D_MIN_REL)), 0.30)

    @stages("B", "C")
    def test_f10_every_hash_of_the_registered_set_is_in_the_preregistration(self):
        prereg = read(PREREG_REL)
        for rel in sorted(REGISTERED_SET - {PREREG_REL}):  # a file cannot hold its own hash
            with self.subTest(rel=rel):
                self.assertIn(file_sha(REPO, rel), prereg)
                self.assertIn(rel.rsplit("/", 1)[1], prereg)
        section = prereg.split("Frozen analysis code", 1)[1]
        for name, digest in re.findall(r"`([A-Za-z0-9_./-]+\.(?:py|txt|yml|md))`[^\n]*?`([0-9a-f]{64})`", section):
            matches = [rel for rel in REGISTERED_SET | set(FROZEN) if rel == name or rel.endswith("/" + name)]
            with self.subTest(named=name):
                self.assertTrue(matches, "the preregistration gives a hash for a file that is not pinned")
                self.assertIn(digest, [file_sha(REPO, rel) for rel in matches])

    @stages("B", "C")
    def test_f11_the_owner_decisions_are_quoted_word_for_word(self):
        self.assertEqual(check_owner_decisions(read(PREREG_REL)), [])


class StageC(unittest.TestCase):
    @stages("C")
    def test_f18_the_e0_record_is_consistent(self):
        record = E.parse_e0_file(read(E0_REL))
        binding = dict(line.split("=", 1) for line in read(BINDING_REL).splitlines())
        text = dict(line.split("=", 1) for line in read(E0_REL).splitlines())
        self.assertEqual(text["E0"], binding["MERGED_AT"])
        ends = E.expected_ends(record["E0"])
        self.assertEqual({k: record[k] for k in ends}, ends)
        self.assertGreater(record["E0"], E.parse_e0_file(read("specs/trend-setup/E0.txt"))["E0"])


# ----------------------------------------------------------------------------- runner
def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def flatten(suite):
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            yield from flatten(item)
        else:
            yield item


def main() -> int:
    suite = unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__])
    result = unittest.TextTestRunner(verbosity=1).run(suite)
    skipped = sorted(".".join(t.id().split(".")[-2:]) for t, _ in result.skipped)
    print("stage %s (floor %s); skipped %d: %s" % (STAGE, stage_floor(REPO), len(skipped), ", ".join(skipped) or "none"))
    if set(skipped) != EXPECTED_SKIPPED[STAGE]:
        print("FAIL: the skipped tests are not the set of stage %s" % STAGE)
        return 1
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
