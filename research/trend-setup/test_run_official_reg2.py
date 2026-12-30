"""Differential and transparency tests of run_official_reg2.py: RUN-1 to RUN-10 of section 13.4A of docs/reviews/TREND_V1_REG2_FINAL_PLAN.md. Synthetic data and a fake network only; no market data.
Same author as the code: NOT independent evidence.

A whole run happens in a child process (python -I -B) started through a small harness that replaces urllib.request.urlopen, the clock and sleep before anything is loaded. "Evaluator-direct" is the same
child process calling evaluate_trend_steps_reg2.main with the same arguments.

Run: python -I -B research/trend-setup/test_run_official_reg2.py"""
import ast
import hashlib
import importlib.util
import json
import os
import py_compile
import random
import shutil
import subprocess
import sys
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run_official_reg2 as R  # noqa: E402  (importing it starts nothing)
import trendsetup as T  # noqa: E402
import trendsetup_v1 as V  # noqa: E402

DAY = T.DAY_MS
NOW = 1_893_456_000  # synthetic clock, 2030-01-01T00:00:00Z
E0_TEXT = "E0=2019-06-01T09:30:00Z\nSTEP2_END_12M=2020-06-01T00:00:00Z\nSTEP2_END_24M=2021-06-01T00:00:00Z\nSTEP3_END=2022-06-01T00:00:00Z\n"  # synthetic
STEPS = {"step2-12": ["step2", "--window", "12", "--d-min-file", "{dmin}"], "step2-24": ["step2", "--window", "24", "--d-min-file", "{dmin}"], "step3": ["step3"]}
PINNED = ("trendsetup.py", "trendsetup_v1.py", "evaluate_trend_steps_reg2.py", "CODE_SHA256_V1.txt", "CODE_SHA256_EVAL_REG2.txt", "run_official_reg2.py")

HARNESS = r'''
import hashlib, json, os, random, sys, time, types, urllib.error, urllib.request

cfg = json.load(open(sys.argv[1]))
DAY, START = 86_400_000, 1_502_928_000_000
CODE = cfg["code"]
events = dict(requests=0, executed=[], main=None, after_main=None, writes=[], env_before=None, env_after=None, swapped=False)
time.time = lambda: cfg["now"]
time.sleep = lambda seconds: None
cache, seen = {}, {}


def series(symbol):
    if symbol not in cache:
        rng, price, rows = random.Random(symbol), 100.0, []
        for i in range(1900):
            t = START + i * DAY
            close = price * (1.0 + rng.gauss(0.0015, 0.02))
            rows.append([t, repr(price), repr(max(price, close) * 1.001), repr(min(price, close) * 0.999), repr(close), "1", t + DAY - 1, "1", 1, "1", "1", "0"])
            price = close
        cache[symbol] = rows
    return cache[symbol]


class Answer:
    def __init__(self, body):
        self.body = body

    def read(self):
        return self.body

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def urlopen(request, timeout=None, **kwargs):
    url = request.full_url
    events["requests"] += 1
    symbol = url.split("symbol=")[1].split("&")[0]
    first, last = int(url.split("startTime=")[1].split("&")[0]), int(url.split("endTime=")[1].split("&")[0])
    seen[symbol] = seen.get(symbol, 0) + 1
    fault = cfg["faults"].get(symbol)
    rows = [r for r in series(symbol) if first <= r[0] <= last][:1000]
    if fault == "dead":
        raise urllib.error.URLError("synthetic: unreachable")
    if fault == "flaky" and seen[symbol] <= 4:
        raise [urllib.error.URLError("synthetic url"), ConnectionResetError("synthetic reset"), ValueError("synthetic value"), TimeoutError("synthetic timeout")][seen[symbol] - 1]
    if fault == "bad_rows":
        rows = [list(rows[0])] + rows[1:]
        rows[0][2] = "0.000001"
    if fault == "bad_time":
        rows = [list(rows[0])] + rows[1:]
        rows[0][0] = "not-a-number"
    return Answer(json.dumps(rows).encode("utf-8"))


urllib.request.urlopen = urlopen

for name in cfg.get("preload", []):
    sys.modules[name] = types.ModuleType(name)
if cfg.get("preimport"):
    sys.path.insert(0, CODE)

if cfg.get("swap_after_hash"):
    target = os.path.join(CODE, cfg["swap_after_hash"])
    original = open(target, "rb").read()
    real_sha256 = hashlib.sha256

    def sha256(data=b"", *args, **kwargs):
        digest = real_sha256(data, *args, **kwargs)
        if data == original and not events["swapped"]:
            events["swapped"] = True
            with open(target, "wb") as handle:
                handle.write(cfg["evil"].encode())
        return digest

    hashlib.sha256 = sha256

if cfg.get("break_record_after") is not None:
    real_dumps, written = json.dumps, [0]

    def dumps(obj, *args, **kwargs):
        if isinstance(obj, dict) and "seq" in obj:
            written[0] += 1
            if written[0] > cfg["break_record_after"]:
                raise OSError("synthetic: disk full")
        return real_dumps(obj, *args, **kwargs)

    json.dumps = dumps

state = dict(main_returned=False, loader=None)
out_dir = os.path.abspath("out")
real_open = open


def profile(frame, event, arg):
    code = frame.f_code
    if event not in ("call", "return") or not code.co_filename.startswith(CODE):
        return
    base = os.path.basename(code.co_filename)
    if code.co_name == "<module>" and base != "run_official_reg2.py":
        if event == "call":
            events["executed"].append(base)
        elif base == "trendsetup_v1.py":
            state["loader"] = frame.f_globals.get("load_universe_v1")
    if code.co_name == "main" and base == "evaluate_trend_steps_reg2.py":
        if event == "call":
            events["main"] = dict(argv=list(frame.f_locals["argv"]), is_sys_argv=frame.f_locals["argv"] is sys.argv, env=dict(os.environ))
            if cfg.get("bypass"):
                sys.modules["trendsetup_v1"].load_universe_v1 = state["loader"]
        else:
            state["main_returned"] = True
            events["after_main"] = {n: real_open(os.path.join(out_dir, n), "rb").read().hex() for n in (os.listdir(out_dir) if os.path.isdir(out_dir) else [])}


def audit(event, args):
    if event == "open":
        path, mode, flags = args
        writing = any(c in mode for c in "wax+") if isinstance(mode, str) else bool(flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_APPEND | os.O_TRUNC))
        if not writing or isinstance(path, int):
            return
        full = os.path.abspath(os.fsdecode(path))
        if full == cfg["report"]:
            return
        if cfg.get("readonly_after_main") and state["main_returned"] and full.startswith(out_dir + os.sep):
            raise PermissionError("synthetic: the output directory is read-only now")
        events["writes"].append(full)
    elif event in ("os.mkdir", "os.remove", "os.rename", "os.rmdir", "os.truncate", "os.link", "os.symlink"):
        events["writes"].append(os.path.abspath(os.fsdecode(args[0])))


if cfg.get("watch"):
    sys.setprofile(profile)
if cfg.get("watch_writes"):
    sys.addaudithook(audit)

events["env_before"] = dict(os.environ)
try:
    if cfg.get("preimport"):
        for name in cfg["preimport"]:
            __import__(name)
    if cfg["mode"] == "direct":
        sys.path.insert(0, CODE)
        import evaluate_trend_steps_reg2 as E
        sys.argv = [os.path.join(CODE, "evaluate_trend_steps_reg2.py")] + cfg["args"]
        sys.exit(E.main(sys.argv))
    import runpy
    sys.argv = [os.path.join(CODE, "run_official_reg2.py")] + cfg["args"]
    runpy.run_path(os.path.join(CODE, "run_official_reg2.py"), run_name="__main__")
finally:
    sys.setprofile(None)
    events["env_after"] = dict(os.environ)
    with real_open(cfg["report"], "w") as handle:
        json.dump(events, handle)
'''


class Result:
    def __init__(self, done, cwd, report):
        self.status, self.stdout, self.stderr, self.cwd = done.returncode, done.stdout, done.stderr, cwd
        self.events = json.loads(report.read_text()) if report.exists() else None

    def output(self, name):
        p = self.cwd / "out" / name
        return p.read_bytes() if p.exists() else None

    def outputs(self):
        return {p.name: p.read_bytes() for p in (self.cwd / "out").glob("*")} if (self.cwd / "out").is_dir() else {}

    def snapshot(self, name):
        return (self.cwd / "eval_reg2_snapshot_out" / name).read_bytes()

    def manifest(self):
        return json.loads(self.snapshot("manifest.json"))

    def records(self):
        return [json.loads(ln) for ln in self.snapshot("raw_responses.jsonl").decode().splitlines()]

    def runner_lines(self):
        return [ln for ln in self.stderr.decode().splitlines() if ln.startswith("SNAPSHOT_MANIFEST_SHA256=")]

    def stderr_without_runner_line(self):
        return "".join(ln for ln in self.stderr.decode().splitlines(True) if not ln.startswith("SNAPSHOT_MANIFEST_SHA256="))


class Child(unittest.TestCase):
    def setUp(self):
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.dir = Path(td.name).resolve()
        (self.dir / "harness.py").write_text(HARNESS)
        (self.dir / "e0.txt").write_text(E0_TEXT)
        (self.dir / "dmin.txt").write_text("D_MIN=0.30\n")
        self.n = 0

    def args(self, step, label="synthetic"):
        rest = [a.format(dmin=self.dir / "dmin.txt") for a in STEPS[step]]
        return [rest[0], "--e0-file", str(self.dir / "e0.txt")] + rest[1:] + ["--out", "out", "--label", label]

    def child(self, mode, step="step2-12", code=HERE, faults=None, isolated=True, env=None, prepare=None, **options):
        self.n += 1
        cwd = self.dir / f"run{self.n}"
        cwd.mkdir()
        if prepare:
            prepare(cwd)
        report = self.dir / f"report{self.n}.json"
        cfg = dict(options, mode=mode, code=str(code), args=self.args(step), faults=faults or {}, now=NOW, report=str(report))
        cfg_path = self.dir / f"cfg{self.n}.json"
        cfg_path.write_text(json.dumps(cfg))
        flags = ["-I", "-B"] if isolated else ["-B"]
        environment = dict(os.environ, **(env or {}))
        done = subprocess.run([sys.executable, *flags, str(self.dir / "harness.py"), str(cfg_path)], cwd=cwd, capture_output=True, timeout=600, env=environment)
        return Result(done, cwd, report)


class Differential(Child):
    def test_run01_direct_and_via_runner_are_byte_identical(self):
        for step in STEPS:
            with self.subTest(step=step):
                direct, runner = self.child("direct", step), self.child("runner", step)
                self.assertEqual(direct.status, 0, direct.stderr.decode())
                self.assertEqual(runner.status, 0, runner.stderr.decode())
                self.assertEqual(runner.stdout, direct.stdout)
                self.assertEqual(sorted(direct.outputs()), sorted(f"eval_{STEPS[step][0]}.{s}" for s in ("json", "md")))
                self.assertEqual(runner.outputs(), direct.outputs())
                digest = hashlib.sha256(runner.snapshot("manifest.json")).hexdigest()
                self.assertEqual(runner.stderr, direct.stderr + f"SNAPSHOT_MANIFEST_SHA256={digest}\n".encode())
                self.check_snapshot(runner, step)

    def check_snapshot(self, runner, step):
        manifest, records = runner.manifest(), runner.records()
        self.assertEqual(manifest["schema"], "reg2-snapshot-1")
        self.assertEqual(manifest["runner_version"], "run-official-reg2-1")
        self.assertEqual(manifest["calls"], len(records))
        self.assertEqual(manifest["calls"], runner.events["requests"])
        self.assertEqual((manifest["calls_ok"], manifest["calls_error"], manifest["exit_status"]), (len(records), 0, 0))
        self.assertEqual([r["seq"] for r in records], list(range(1, len(records) + 1)))
        for r in records:
            self.assertEqual((r["outcome"], r["bytes"], r["sha256"]), ("ok", len(r["text"].encode()), hashlib.sha256(r["text"].encode()).hexdigest()))
            self.assertEqual(r["host"], "data-api.binance.vision")
        sums = dict(line.split("  ")[::-1] for line in runner.snapshot("SHA256SUMS").decode().splitlines())
        self.assertEqual(sums, {name: hashlib.sha256(runner.snapshot(name)).hexdigest() for name in ("raw_responses.jsonl", "manifest.json")})
        self.assertEqual(manifest["raw_responses_sha256"], sums["raw_responses.jsonl"])
        for name, data in runner.outputs().items():
            self.assertEqual(manifest["outputs"][name], dict(sha256=hashlib.sha256(data).hexdigest(), bytes=len(data)))
        for entry in manifest["modules"]:
            data = (HERE / entry["file"]).read_bytes()
            self.assertEqual(entry["code_sha256"], hashlib.sha256(data).hexdigest())
            self.assertEqual(entry["code_git_blob_sha"], hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest())
        self.assertEqual([c["end_ms"] for c in manifest["loader_calls"]], [{"step2-12": 1_591_056_000_000, "step2-24": 1_622_592_000_000, "step3": 1_654_128_000_000}[step]])
        self.assertEqual(manifest["loader_calls"][0]["symbols"], list(T.UNIVERSE))
        self.assertEqual(manifest["python"], "%d.%d.%d" % sys.version_info[:3])

    def test_run02_every_loader_failure_looks_the_same(self):
        cases = {"a coin excluded by a DataError": {"ETHUSDT": "bad_rows"}, "retries after host failures": {"BTCUSDT": "flaky", "ADAUSDT": "flaky"}, "a coin with no host": {"LTCUSDT": "dead"},
                 "fewer than eight coins": {s: "dead" for s in T.UNIVERSE[:20]}, "the uncaught ValueError of a bad open time": {"XRPUSDT": "bad_time"}}
        for name, faults in cases.items():
            with self.subTest(case=name):
                direct, runner = self.child("direct", faults=faults), self.child("runner", faults=faults)
                self.assertEqual(runner.status, direct.status, runner.stderr.decode())
                self.assertEqual(runner.stdout, direct.stdout)
                self.assertEqual(runner.outputs(), direct.outputs())
                self.assertEqual(len(runner.runner_lines()), 1)
                self.assertEqual(runner.events["requests"], direct.events["requests"])
                mine, theirs = runner.stderr_without_runner_line(), direct.stderr.decode()
                if "Traceback" in theirs:  # the outer frames differ by construction; the exception type and message must not
                    self.assertEqual(mine.strip().splitlines()[-1], theirs.strip().splitlines()[-1])
                else:
                    self.assertEqual(mine, theirs)
                self.assertEqual(runner.manifest()["exit_status"], direct.status)
                self.assertEqual(runner.manifest()["calls"], runner.events["requests"])
                if name == "retries after host failures":
                    self.assertEqual(direct.status, 0)
                    self.assertGreater(runner.manifest()["calls_error"], 0)
                else:
                    self.assertEqual(direct.status, 1)
                    self.assertEqual(runner.outputs(), {})
        self.assertIn("ValueError", self.child("direct", faults={"XRPUSDT": "bad_time"}).stderr.decode())

    def test_run05_arguments_and_environment_are_untouched(self):
        env = {"GITHUB_RUN_ID": "11", "GITHUB_RUN_ATTEMPT": "2", "GITHUB_SHA": "a" * 40, "GITHUB_REF": "refs/heads/main", "GITHUB_REPOSITORY": "x/y", "GITHUB_EVENT_NAME": "workflow_dispatch",
               "GITHUB_WORKFLOW_REF": "x/y/.github/workflows/w.yml@refs/heads/main", "GITHUB_WORKFLOW_SHA": "b" * 40}
        runner = self.child("runner", env=env, watch=True)
        self.assertEqual(runner.status, 0, runner.stderr.decode())
        self.assertEqual(runner.events["main"]["argv"], [str(HERE / "run_official_reg2.py")] + self.args("step2-12"))
        self.assertTrue(runner.events["main"]["is_sys_argv"])
        self.assertEqual(runner.events["env_after"], runner.events["env_before"])
        self.assertEqual(runner.events["main"]["env"], runner.events["env_before"])
        self.assertEqual({k: runner.manifest()[k] for k in env}, env)

    def test_run07_every_file_the_runner_creates_is_in_its_own_directory(self):
        runner = self.child("runner", watch=True, watch_writes=True, readonly_after_main=True)
        self.assertEqual(runner.status, 0, runner.stderr.decode())
        files = sorted(p.relative_to(runner.cwd).as_posix() for p in runner.cwd.rglob("*") if p.is_file())
        self.assertEqual(files, ["eval_reg2_snapshot_out/SHA256SUMS", "eval_reg2_snapshot_out/manifest.json", "eval_reg2_snapshot_out/raw_responses.jsonl", "out/eval_step2.json", "out/eval_step2.md"])
        allowed = {str(runner.cwd / f) for f in files} | {str(runner.cwd / "out"), str(runner.cwd / "eval_reg2_snapshot_out")}
        self.assertEqual({w for w in runner.events["writes"]} - allowed, set())
        self.assertEqual({k: bytes.fromhex(v) for k, v in runner.events["after_main"].items()}, runner.outputs(), "the verdict files are not touched after the evaluator returned")

    def test_run09_the_wrapper_is_really_in_the_path(self):
        direct, bypassed = self.child("direct"), self.child("runner", watch=True, bypass=True)
        self.assertEqual(bypassed.status, 3, bypassed.stderr.decode())
        self.assertEqual(bypassed.outputs(), direct.outputs(), "a verdict was produced and stays as produced")
        self.assertEqual(bypassed.records(), [])
        self.assertEqual(bypassed.manifest()["calls"], 0)
        active = self.child("runner")
        self.assertEqual(active.status, 0, active.stderr.decode())
        self.assertEqual(len(active.records()), active.events["requests"])
        self.assertGreater(active.events["requests"], 26)

    def test_run10_a_recording_failure_never_reaches_the_loader_and_exits_3(self):
        direct = self.child("direct")

        def a_file_in_the_way(cwd):
            (cwd / "eval_reg2_snapshot_out").write_text("not a directory")

        def an_old_snapshot(cwd):
            (cwd / "eval_reg2_snapshot_out").mkdir()
            (cwd / "eval_reg2_snapshot_out" / "manifest.json").write_text("old")

        for name, kwargs in (("unwritable", dict(prepare=a_file_in_the_way)), ("exists", dict(prepare=an_old_snapshot)), ("write error", dict(break_record_after=5))):
            with self.subTest(case=name):
                runner = self.child("runner", **kwargs)
                self.assertEqual(runner.status, 3, runner.stderr.decode())
                self.assertEqual(runner.outputs(), direct.outputs())
                self.assertEqual(runner.stdout, direct.stdout)
                self.assertEqual(runner.events["requests"], direct.events["requests"])
                self.assertNotIn("synthetic", runner.stderr.decode())
                if name == "exists":
                    self.assertEqual(runner.snapshot("manifest.json"), b"old")
                if name == "write error":
                    self.assertEqual(runner.manifest()["calls"], direct.events["requests"])
                    self.assertEqual(len(runner.records()), 5, "the manifest shows that the snapshot is incomplete")


class Transparency(unittest.TestCase):
    def setUp(self):
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.dir = Path(td.name)

    def snapshot(self):
        snapshot = R.Snapshot(self.dir / "s", self.dir / "out")
        self.addCleanup(snapshot.raw.close)
        return snapshot

    def records(self, snapshot):
        snapshot.raw.flush()
        return [json.loads(ln) for ln in (snapshot.directory / "raw_responses.jsonl").read_text().splitlines()]

    def test_run03_the_recorder_passes_everything_through(self):
        snapshot = self.snapshot()
        text = "  [1, 2]\n"
        failures = [urllib.error.URLError("u"), FileNotFoundError(2, "gone"), TimeoutError("late"), ValueError("v"), KeyError("outside the loader's except tuple")]
        answers, seen = [text] + failures, []

        def real(url, *args, **kwargs):
            seen.append((url, args, kwargs))
            answer = answers[len(seen) - 1]
            if isinstance(answer, BaseException):
                raise answer
            return answer

        recorder = R.make_recorder(real, snapshot)
        url = "https://api.binance.com/api/v3/klines?symbol=X"
        self.assertIs(recorder(url, 7, timeout=3), text)
        for failure in failures:
            with self.assertRaises(type(failure)) as raised:
                recorder(url)
            self.assertIs(raised.exception, failure)
        self.assertEqual(seen, [(url, (7,), {"timeout": 3})] + [(url, (), {})] * len(failures), "one call of the real function per call, with the same arguments")
        records = self.records(snapshot)
        self.assertEqual([r["seq"] for r in records], [1, 2, 3, 4, 5, 6])
        self.assertEqual((records[0]["outcome"], records[0]["text"], records[0]["bytes"], records[0]["sha256"], records[0]["host"], records[0]["url"]),
                         ("ok", text, len(text), hashlib.sha256(text.encode()).hexdigest(), "api.binance.com", url))
        self.assertEqual([(r["error_type"], r["error_family"], r["error_message"]) for r in records[1:]],
                         [(type(f).__name__, "OSError" if isinstance(f, OSError) else "ValueError" if isinstance(f, ValueError) else "other", str(f)) for f in failures])
        self.assertFalse(snapshot.incomplete)
        self.assertEqual((snapshot.calls, snapshot.ok, snapshot.error), (6, 1, 5))

    def test_run04_the_wrapper_adds_only_the_recorder_and_the_attribute_is_restored(self):
        result, seen = (object(), object()), []

        class Loader:
            pass

        def original(*args, **kwargs):
            seen.append((args, kwargs))
            return result

        Loader.load_universe_v1 = original
        snapshot = self.snapshot()
        real = lambda url: "text of " + url
        got = R.evaluate_with_recording(Loader, lambda argv: (Loader.load_universe_v1(123_456), argv), ["a", "b"], snapshot, real, ("S1", "S2"))
        self.assertIs(got[0], result)
        self.assertEqual(got[1], ["a", "b"])
        self.assertEqual(seen[0][0], (123_456,))
        self.assertEqual(list(seen[0][1]), ["http_get"])
        self.assertEqual(seen[0][1]["http_get"]("u"), "text of u")
        self.assertEqual(self.records(snapshot)[0]["text"], "text of u")
        self.assertEqual(snapshot.loader_calls, [{"end_ms": 123_456, "symbols": ["S1", "S2"]}])
        self.assertIs(Loader.load_universe_v1, original, "restored after main returned")

        def failing(argv):
            raise ZeroDivisionError

        with self.assertRaises(ZeroDivisionError):
            R.evaluate_with_recording(Loader, failing, [], snapshot, real, ())
        self.assertIs(Loader.load_universe_v1, original, "restored after main raised")

    def test_run08_the_record_replays_to_the_same_universe(self):
        symbols = tuple(f"S{i}USDT" for i in range(9))
        start, end = T.START_MS, T.START_MS + 1_300 * DAY
        count = {}

        def rows(symbol):
            rng, price, out = random.Random(symbol), 50.0, []
            for i in range(1_300):
                t = start + i * DAY
                close = price * (1.0 + rng.gauss(0.001, 0.02))
                out.append([t, repr(price), repr(max(price, close) * 1.01), repr(min(price, close) * 0.99), repr(close), "1", t + DAY - 1])
                price = close
            return out

        data = {s: rows(s) for s in symbols}

        def real(url):
            symbol = url.split("symbol=")[1].split("&")[0]
            count[symbol] = count.get(symbol, 0) + 1
            if symbol == "S1USDT" and count[symbol] <= 4:
                raise [urllib.error.URLError("a"), ConnectionResetError("b"), ValueError("c"), TimeoutError("d")][count[symbol] - 1]
            if symbol == "S2USDT":
                raise urllib.error.HTTPError(url, 451, "blocked", None, None)
            first, last = int(url.split("startTime=")[1].split("&")[0]), int(url.split("endTime=")[1].split("&")[0])
            return json.dumps([r for r in data[symbol] if first <= r[0] <= last][:1000])

        snapshot = self.snapshot()
        datas, notes = V.load_universe_v1(end, http_get=R.make_recorder(real, snapshot), sleep=lambda s: None, symbols=symbols)
        records = self.records(snapshot)
        self.assertTrue(any(r["outcome"] == "error" for r in records) and len(records) > 2 * len(symbols))
        queue = list(records)

        def replay(url):
            record = queue.pop(0)
            self.assertEqual(url, record["url"])
            if record["outcome"] == "ok":
                return record["text"]
            family = {"OSError": OSError, "ValueError": ValueError}[record["error_family"]]
            raise type(record["error_type"], (family,), {})(record["error_message"])

        again, notes_again = V.load_universe_v1(end, http_get=replay, sleep=lambda s: None, symbols=symbols)
        self.assertEqual(queue, [], "every record is used")
        self.assertEqual(notes_again, notes)
        self.assertEqual({s: V.data_hash_v1(d) for s, d in again.items()}, {s: V.data_hash_v1(d) for s, d in datas.items()})
        self.assertEqual(len(datas), 8)


ALLOWED_IMPORTS = {"datetime", "hashlib", "importlib.abc", "importlib.util", "json", "os", "pathlib", "stat", "sys", "time"}
FORBIDDEN_NAMES = {"evaluate_step2", "evaluate_step3", "paper_track", "window", "grid", "socket", "urllib", "http", "requests", "subprocess"}
FORBIDDEN_BUILTINS = {"eval", "exec", "compile", "__import__"}


class Isolation(Child):
    def test_run06_the_source_uses_only_what_it_may(self):
        tree = ast.parse((HERE / "run_official_reg2.py").read_text(encoding="utf-8"))
        imported = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported |= {a.name for a in node.names}
            elif isinstance(node, ast.ImportFrom):
                imported.add(node.module)
            elif isinstance(node, ast.Name):
                self.assertNotIn(node.id, FORBIDDEN_NAMES | FORBIDDEN_BUILTINS)
                self.assertNotEqual(node.id, "builtins")
            elif isinstance(node, ast.Attribute):
                self.assertNotIn(node.attr, FORBIDDEN_NAMES)
                if isinstance(node.value, ast.Name) and node.value.id in ("builtins", "__builtins__"):
                    self.assertNotIn(node.attr, FORBIDDEN_BUILTINS)
            elif isinstance(node, ast.Constant) and isinstance(node.value, str):
                self.assertNotIn(node.value, FORBIDDEN_NAMES | FORBIDDEN_BUILTINS)
        self.assertEqual(imported - ALLOWED_IMPORTS, set())

    def copy(self, name):
        code = self.dir / name / "research" / "trend-setup"
        code.mkdir(parents=True)
        for f in PINNED:
            shutil.copyfile(HERE / f, code / f)
        return code

    def evil(self):
        marker = self.dir / "marker"
        return marker, f"open({str(marker)!r}, 'w').write('ran')\n"

    def assert_stopped(self, result, reason, executed=()):
        self.assertEqual(result.status, 1, result.stderr.decode())
        self.assertIn("run_official_reg2.py refuses to run: " + reason, result.stderr.decode())
        self.assertEqual(result.events["executed"], list(executed), "no code of the directory may run")
        self.assertIsNone(result.events["main"])
        self.assertEqual(result.outputs(), {})
        self.assertFalse((self.dir / "marker").exists())

    def test_run06_an_unchanged_copy_runs(self):
        result = self.child("runner", code=self.copy("clean"), watch=True)
        self.assertEqual(result.status, 0, result.stderr.decode())
        self.assertEqual(result.events["executed"], ["trendsetup.py", "trendsetup_v1.py", "evaluate_trend_steps_reg2.py"])

    def test_run06_a_start_without_isolation_stops(self):
        self.assert_stopped(self.child("runner", code=self.copy("noi"), isolated=False, watch=True), "start Python with -I")

    def test_run06_anything_importable_besides_the_pinned_files_stops(self):
        marker, source = self.evil()
        (self.dir / "evil.py").write_text(source)

        def missing_source_with_bytecode(code):
            (code / "trendsetup.py").unlink()
            py_compile.compile(str(self.dir / "evil.py"), cfile=str(code / "trendsetup.pyc"), doraise=True)

        cases = [("missing .py with a .pyc", missing_source_with_bytecode, "compiled file in the code directory"),
                 ("an added .pyc", lambda c: py_compile.compile(str(self.dir / "evil.py"), cfile=str(c / "extra.pyc"), doraise=True), "compiled file in the code directory"),
                 ("an added .so", lambda c: (c / "extra.cpython-312-x86_64-linux-gnu.so").write_bytes(b"\x7fELF"), "compiled file in the code directory"),
                 ("a sub-directory", lambda c: (c / "package").mkdir(), "sub-directory in the code directory"),
                 ("a symbolic link", lambda c: (c / "link.py").symlink_to(c / "trendsetup.py"), "symbolic link in the code directory"),
                 ("a file named like a library module", lambda c: (c / "json.py").write_text(source), "a file in the code directory has the name of a library module"),
                 ("a file named numpy", lambda c: (c / "numpy.py").write_text(source), "a file in the code directory has the name of a library module")]
        for i, (name, change, reason) in enumerate(cases):
            with self.subTest(case=name):
                code = self.copy(f"c{i}")
                change(code)
                self.assert_stopped(self.child("runner", code=code, watch=True), reason)

    def test_run06_one_changed_byte_in_any_pinned_module_stops(self):
        for i, name in enumerate(("trendsetup.py", "trendsetup_v1.py", "evaluate_trend_steps_reg2.py")):
            with self.subTest(file=name):
                code = self.copy(f"b{i}")
                (code / name).write_bytes((code / name).read_bytes() + b"\n")
                self.assert_stopped(self.child("runner", code=code, watch=True), f"{name} does not have the hash")

    def test_run06_a_name_that_is_already_loaded_stops(self):
        for i, name in enumerate(("trendsetup", "trendsetup_v1", "evaluate_trend_steps_reg2")):
            with self.subTest(name=name):
                self.assert_stopped(self.child("runner", code=self.copy(f"p{i}"), preload=[name], watch=True), f"{name} is already loaded")

    def test_run06_planted_cached_bytecode_is_never_executed(self):
        code = self.copy("cache")
        marker, source = self.evil()
        (self.dir / "evil.py").write_text(source)
        for name in ("trendsetup.py", "trendsetup_v1.py", "evaluate_trend_steps_reg2.py"):
            py_compile.compile(str(self.dir / "evil.py"), cfile=importlib.util.cache_from_source(str(code / name)), dfile=str(code / name), doraise=True,
                               invalidation_mode=py_compile.PycInvalidationMode.UNCHECKED_HASH)
        result = self.child("runner", code=code)
        self.assertEqual(result.status, 0, result.stderr.decode())
        self.assertFalse(marker.exists())

    def test_run06_a_further_module_from_the_directory_stops_before_main(self):
        code = self.copy("further")
        (code / "helper_module.py").write_text("VALUE = 1\n")
        result = self.child("runner", code=code, preimport=["helper_module"], watch=True)
        self.assertEqual(result.status, 1, result.stderr.decode())
        self.assertIn("a further module was loaded from the code directory: helper_module", result.stderr.decode())
        self.assertIsNone(result.events["main"])
        self.assertEqual(result.outputs(), {})

    def test_run06_a_file_replaced_after_hashing_never_runs(self):
        marker, source = self.evil()
        for i, name in enumerate(("trendsetup.py", "trendsetup_v1.py", "evaluate_trend_steps_reg2.py")):
            with self.subTest(file=name):
                code = self.copy(f"swap{i}")
                result = self.child("runner", code=code, swap_after_hash=name, evil=source)
                self.assertTrue(result.events["swapped"], "the replacement happened")
                self.assertEqual((code / name).read_text(), source)
                self.assertFalse(marker.exists(), result.stderr.decode())


if __name__ == "__main__":
    unittest.main(verbosity=1)
