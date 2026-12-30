"""Recording runner of TREND-V1-REG2 (docs/reviews/TREND_V1_REG2_FINAL_PLAN.md, sections 7 (F21) and 12.3; class O: output-only instrumentation of the official path).

Run: python -I -B research/trend-setup/run_official_reg2.py <the arguments of evaluate_trend_steps_reg2.py>

It starts the REG2 evaluator unchanged and keeps, during that same run, the exact decoded text of every successful response the frozen loader receives and the type and message of every failed call:
(1) it refuses to start unless Python is isolated, this directory holds nothing that could be imported instead of the three pinned files, and those three files have their registered hashes; it loads each of
them from exactly the bytes it hashed; (2) it passes sys.argv to the evaluator unchanged; (3) it replaces one module attribute, trendsetup_v1.load_universe_v1, by a wrapper that calls the original with the
same arguments and gives it a recording http_get; (4) the recorder is a transparent pass-through; (5) afterwards it restores the attribute and writes manifest.json and SHA256SUMS into its own directory
eval_reg2_snapshot_out/. It decides nothing and computes no result. Exit status: that of the evaluator; 3 if the evaluator succeeded but the snapshot is incomplete."""
import datetime
import hashlib
import importlib.abc
import importlib.util
import json
import os
import stat
import sys
import time
from pathlib import Path

VERSION = "run-official-reg2-1"
SCHEMA = "reg2-snapshot-1"
HERE = Path(__file__).resolve().parent
SNAPSHOT_DIR = "eval_reg2_snapshot_out"  # relative to the working directory, like the evaluator's --out
EXIT_INCOMPLETE = 3
MODULES = (("trendsetup", "CODE_SHA256_V1.txt"), ("trendsetup_v1", "CODE_SHA256_V1.txt"), ("evaluate_trend_steps_reg2", "CODE_SHA256_EVAL_REG2.txt"))  # load order
ENV_NAMES = ("GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT", "GITHUB_SHA", "GITHUB_REF", "GITHUB_WORKFLOW_REF", "GITHUB_WORKFLOW_SHA", "GITHUB_REPOSITORY", "GITHUB_EVENT_NAME")


def refuse(reason):
    raise SystemExit("run_official_reg2.py refuses to run: " + reason)


# ----------------------------------------------------------------------------- (1) load exactly the pinned bytes
def check_directory(directory):
    """Nothing in the directory may be importable instead of, or besides, the pinned files."""
    for entry in os.scandir(directory):
        name = entry.name
        if entry.is_symlink():
            refuse("symbolic link in the code directory: " + name)
        if entry.is_dir(follow_symlinks=False):
            if name != "__pycache__":
                refuse("sub-directory in the code directory: " + name)
            continue
        if name.endswith((".pyc", ".pyo", ".pyd", ".so")):
            refuse("compiled file in the code directory: " + name)
        if name.endswith(".py") and (name[:-3] in sys.stdlib_module_names or name[:-3] == "numpy"):
            refuse("a file in the code directory has the name of a library module: " + name)


def registered_hash(directory, hash_file, file_name):
    found = []
    for line in (directory / hash_file).read_text(encoding="utf-8").split("\n"):
        parts = line.split()
        if len(parts) == 2 and parts[1] == file_name:
            found.append(parts[0])
    if len(found) != 1:
        refuse(f"{hash_file} must name {file_name} exactly once, found {len(found)}")
    return found[0]


def read_pinned(directory):
    """{module name: bytes}; all three are checked before any of them runs."""
    sources = {}
    for name, hash_file in MODULES:
        path = directory / (name + ".py")
        try:
            mode = os.lstat(path).st_mode
        except OSError:
            refuse("missing file: " + path.name)
        if not stat.S_ISREG(mode):
            refuse("not a regular file: " + path.name)
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != registered_hash(directory, hash_file, path.name):
            refuse(f"{path.name} does not have the hash written in {hash_file}")
        sources[name] = data
    return sources


class PinnedLoader(importlib.abc.InspectLoader):
    """Executes the bytes that were hashed; no path search, no cached bytecode, no second read."""

    def __init__(self, path, data):
        self.path, self.data = str(path), data

    def get_source(self, fullname):
        return importlib.util.decode_source(self.data)

    def get_code(self, fullname):
        return self.source_to_code(self.data, self.path)


def load_pinned(directory, sources):
    modules = {}
    for name, _ in MODULES:
        path = directory / (name + ".py")
        spec = importlib.util.spec_from_loader(name, PinnedLoader(path, sources[name]), origin=str(path), is_package=False)
        module = importlib.util.module_from_spec(spec)
        module.__file__ = str(path)
        sys.modules[name] = module
        spec.loader.exec_module(module)
        modules[name] = module
    return modules


def check_identity(directory, modules):
    for name, module in modules.items():
        if sys.modules.get(name) is not module:
            refuse("another module has taken the name " + name)
    base, v1, evaluator = (modules[name] for name, _ in MODULES)
    if v1.T is not base or evaluator.T is not base or evaluator.V is not v1:
        refuse("the frozen modules do not use each other")
    for name, module in modules.items():
        if module.__spec__ is None or module.__spec__.origin != str(directory / (name + ".py")):
            refuse("unexpected origin of " + name)
    own = Path(__file__).resolve()
    for name, module in list(sys.modules.items()):
        file = getattr(module, "__file__", None)
        if name in modules or not isinstance(file, str) or not os.path.exists(file):
            continue
        real = Path(file).resolve()
        if real != own and real.is_relative_to(directory):
            refuse("a further module was loaded from the code directory: " + name)


# ----------------------------------------------------------------------------- (3) to (5) record, never influence
def utc_now():
    return datetime.datetime.fromtimestamp(time.time(), datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def sha256_hex(data):
    return hashlib.sha256(data).hexdigest()


class Snapshot:
    """The runner's own record. A failure inside it only sets 'incomplete'; nothing is raised towards the loader, and no existing file is overwritten."""

    def __init__(self, directory, out_dir):
        self.directory = Path(directory)
        self.incomplete = False
        self.calls = self.ok = self.error = 0
        self.loader_calls = []
        self.raw = None
        try:
            if Path(out_dir).resolve() == self.directory.resolve():
                raise OSError("the evaluator's output directory is the snapshot directory")
            self.directory.mkdir(exist_ok=False)
            self.raw = open(self.directory / "raw_responses.jsonl", "xb")
        except Exception:
            self.incomplete = True

    def append(self, record):
        try:
            self.raw.write((json.dumps(record) + "\n").encode("utf-8"))
            self.raw.flush()
        except Exception:
            self.incomplete = True

    def add_ok(self, seq, url, started, text):
        self.ok += 1
        try:
            data = text.encode("utf-8")
            record = dict(seq=seq, url=url, host=url.split("//", 1)[-1].split("/", 1)[0], requested_utc=started, completed_utc=utc_now(), outcome="ok", bytes=len(data), sha256=sha256_hex(data), text=text)
        except Exception:
            self.incomplete = True
            return
        self.append(record)

    def add_error(self, seq, url, started, err):
        self.error += 1
        try:
            family = "OSError" if isinstance(err, OSError) else "ValueError" if isinstance(err, ValueError) else "other"
            record = dict(seq=seq, url=url, host=url.split("//", 1)[-1].split("/", 1)[0], requested_utc=started, completed_utc=utc_now(), outcome="error", bytes=0, sha256=None,
                          error_type=type(err).__name__, error_family=family, error_message=str(err))
        except Exception:
            self.incomplete = True
            return
        self.append(record)

    def seal(self, facts):
        """Writes manifest.json and SHA256SUMS. Returns the SHA-256 of the manifest, or None."""
        try:
            self.raw.close()
            raw = (self.directory / "raw_responses.jsonl").read_bytes()
            manifest = dict(facts, schema=SCHEMA, runner_version=VERSION, loader_calls=self.loader_calls, calls=self.calls, calls_ok=self.ok, calls_error=self.error, raw_responses_sha256=sha256_hex(raw))
            body = (json.dumps(manifest, indent=1, sort_keys=True) + "\n").encode("utf-8")
            with open(self.directory / "manifest.json", "xb") as handle:
                handle.write(body)
            sums = f"{sha256_hex(raw)}  raw_responses.jsonl\n{sha256_hex(body)}  manifest.json\n"
            with open(self.directory / "SHA256SUMS", "xb") as handle:
                handle.write(sums.encode("ascii"))
            if raw.count(b"\n") != self.calls:
                self.incomplete = True
            return sha256_hex(body)
        except Exception:
            self.incomplete = True
            return None


def make_recorder(real, snapshot):
    """A transparent pass-through around 'real': the same arguments in, the identical text or the identical exception out."""

    def recorder(url, *args, **kwargs):
        snapshot.calls += 1
        seq, started = snapshot.calls, utc_now()
        try:
            text = real(url, *args, **kwargs)
        except BaseException as err:
            snapshot.add_error(seq, url, started, err)
            raise
        snapshot.add_ok(seq, url, started, text)
        return text

    return recorder


def make_wrapper(original, recorder, snapshot, default_symbols):
    """The loader with the recorder: the caller's arguments unchanged, http_get added, the loader's own result objects returned."""

    def load_universe_v1(end_ms, *args, **kwargs):
        try:
            snapshot.loader_calls.append(dict(end_ms=end_ms, symbols=list(kwargs.get("symbols", default_symbols))))
        except Exception:
            snapshot.incomplete = True
        return original(end_ms, *args, http_get=recorder, **kwargs)

    return load_universe_v1


def evaluate_with_recording(loader_module, evaluator_main, argv, snapshot, real_http_get, default_symbols):
    original = loader_module.load_universe_v1
    loader_module.load_universe_v1 = make_wrapper(original, make_recorder(real_http_get, snapshot), snapshot, default_symbols)
    try:
        return evaluator_main(argv)
    finally:
        loader_module.load_universe_v1 = original


def output_files(argv):
    """The two files the evaluator writes for these arguments (read only, to hash them)."""
    command = argv[1] if len(argv) > 1 else ""
    if command not in ("step2", "step3"):
        return Path("evaluate_trend_out"), []
    out_dir = Path(dict(zip(argv[2::2], argv[3::2])).get("--out", "evaluate_trend_out"))
    return out_dir, [out_dir / f"eval_{command}.md", out_dir / f"eval_{command}.json"]


def describe(path):
    try:
        data = path.read_bytes()
    except OSError:
        return None
    return dict(sha256=sha256_hex(data), bytes=len(data))


def run(modules, sources):
    base, v1, evaluator = (modules[name] for name, _ in MODULES)
    out_dir, produced = output_files(sys.argv)
    snapshot = Snapshot(SNAPSHOT_DIR, out_dir)
    facts = dict({name: os.environ.get(name) for name in ENV_NAMES}, started_utc=utc_now(),
                 modules=[dict(file=name + ".py", code_sha256=sha256_hex(sources[name]), code_git_blob_sha=hashlib.sha1(b"blob %d\0" % len(sources[name]) + sources[name]).hexdigest())
                          for name, _ in MODULES],
                 python="%d.%d.%d" % sys.version_info[:3], numpy=getattr(sys.modules.get("numpy"), "__version__", None))

    def seal(exit_status):
        facts.update(finished_utc=utc_now(), exit_status=exit_status, outputs={path.name: describe(path) for path in produced})
        digest = snapshot.seal(facts)
        if digest is not None:
            print("SNAPSHOT_MANIFEST_SHA256=" + digest, file=sys.stderr, flush=True)

    try:
        status = evaluate_with_recording(v1, evaluator.main, sys.argv, snapshot, base.default_http_get, base.UNIVERSE)
    except SystemExit as stop:
        code = stop.code
        seal(code if isinstance(code, int) else 0 if code is None else 1)
        if code not in (None, 0) or not (snapshot.incomplete or snapshot.calls == 0):
            raise
        return EXIT_INCOMPLETE
    except BaseException:
        seal(1)
        raise
    seal(status)
    if status in (None, 0) and (snapshot.incomplete or snapshot.calls == 0 or None in facts["outputs"].values()):
        return EXIT_INCOMPLETE  # the verdict files stay exactly as the evaluator wrote them
    return status


def main():
    if not sys.flags.isolated:
        refuse("start Python with -I")
    check_directory(HERE)
    for name, _ in MODULES:
        if name in sys.modules:
            refuse(name + " is already loaded")
    sources = read_pinned(HERE)
    modules = load_pinned(HERE, sources)
    check_identity(HERE, modules)
    return run(modules, sources)


if __name__ == "__main__":
    sys.exit(main())
