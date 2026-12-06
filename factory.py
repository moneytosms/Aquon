#!/usr/bin/env python3
"""Generate and locally verify Harbor-style tasks from a tracked Click base."""
import argparse
import gzip
import hashlib
import json
import os
import random
import subprocess
import tempfile
import sys

from extra_families import families as extra_families

UPSTREAM = 'https://github.com/pallets/click.git'
from pathlib import Path

SOURCE = "src/click/types.py"

def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args])

def variants(seed):
    rng = random.Random(seed)
    limit = rng.choice([3, 4, 5])
    sep = rng.choice([";", "|", ":"])
    origin = rng.choice([-5, -3, 2])
    step = rng.choice([3, 4, 5])
    end = origin + 3 * step + 1
    yield (
        "delimited-choice", SOURCE,
        f"""# DelimitedChoice
Add `click.types.DelimitedChoice(choices, *, separator={sep!r}, max_items={limit})`
as an opt-in Click parameter type. Parse a single option value into a tuple in
input order. Trim whitespace around each part. Choices are case-sensitive.
Reject empty tokens, unknown choices, duplicates, and lists longer than
`max_items` using Click's normal BadParameter reporting. Accept custom one-character
separators and positive integer limits; reject invalid configuration with ValueError.
Do not change existing parameter types. Example: `--colors 'red {sep} blue'`.
""",
        f"""
class DelimitedChoice(ParamType):
    name = "delimited choice"

    def __init__(self, choices, *, separator={sep!r}, max_items={limit}):
        if not isinstance(separator, str) or len(separator) != 1:
            raise ValueError("separator must be one character")
        if type(max_items) is not int or max_items < 1:
            raise ValueError("max_items must be a positive integer")
        self.choices = tuple(choices)
        self.separator = separator
        self.max_items = max_items

    def convert(self, value, param, ctx):
        if isinstance(value, str):
            value = value.split(self.separator)
        if isinstance(value, (tuple, list)):
            tokens = tuple(v.strip() if isinstance(v, str) else v for v in value)
        else:
            self.fail("expected a delimited choice list", param, ctx)
        if not tokens or len(tokens) > self.max_items:
            self.fail("invalid number of choices", param, ctx)
        seen = set()
        for token in tokens:
            if not isinstance(token, str) or not token or token not in self.choices:
                self.fail(f"invalid choice: {{token!r}}", param, ctx)
            if token in seen:
                self.fail(f"duplicate choice: {{token!r}}", param, ctx)
            seen.add(token)
        return tokens
""",
        f"""
import click
import pytest
from click.testing import CliRunner

def invoke(value, **kwargs):
    t = click.types.DelimitedChoice(["red", "blue", "green", "gold", "ivory", "pink"], **kwargs)
    @click.command()
    @click.option("--colors", type=t, required=True)
    def cmd(colors):
        click.echo(repr(colors))
    return CliRunner().invoke(cmd, ["--colors", value])

@pytest.mark.parametrize(("text", "result"), [
    ("red {sep} blue", "('red', 'blue')"),
    ("green{sep}red", "('green', 'red')"),
    ("gold", "('gold',)"),
])
def test_valid(text, result):
    r = invoke(text)
    assert r.exit_code == 0, r.output
    assert r.output.strip() == result

@pytest.mark.parametrize("text", [
    "red{sep}{sep}blue", "yellow", "RED", "red{sep}red",
    {sep.join(["red", "blue", "green", "gold", "ivory", "pink"][:limit+1])!r},
])
def test_rejects(text):
    r = invoke(text)
    assert r.exit_code == 2 and "Invalid value" in r.output, r.output

def test_configuration():
    assert invoke("red/blue", separator="/", max_items=2).exit_code == 0
    assert invoke("red/blue", separator="/", max_items=1).exit_code == 2
    with pytest.raises(ValueError):
        click.types.DelimitedChoice(["red"], separator="")
    with pytest.raises(ValueError):
        click.types.DelimitedChoice(["red"], max_items=0)
""",
        "if token in seen:", "if False:", 
    )
    yield (
        "stepped-int-range", SOURCE,
        f"""# SteppedIntRange
Add `click.types.SteppedIntRange(min={origin}, max={end}, *, step={step})` as an
opt-in Click parameter type. CLI input must parse as an integer, be between the
inclusive bounds, and satisfy `(value - min) % step == 0`. Reject off-grid
values even when they're in range. Anchoring at min must work for negative and
positive minima. Support other integer bounds and positive integer steps.
Reject non-integer configuration, inverted bounds, and nonpositive step with
ValueError. Invalid CLI inputs use normal Click BadParameter reporting.
Leave existing IntRange behavior unchanged.
""",
        f"""
class SteppedIntRange(IntRange):
    name = "stepped integer range"

    def __init__(self, min={origin}, max={end}, *, step={step}):
        if any(type(value) is not int for value in (min, max, step)):
            raise ValueError("min, max, and step must be integers")
        if min > max or step < 1:
            raise ValueError("bounds must be ordered and step positive")
        super().__init__(min=min, max=max)
        self.step = step

    def convert(self, value, param, ctx):
        value = super().convert(value, param, ctx)
        if (value - self.min) % self.step:
            self.fail(f"{{value}} is not on the allowed step grid", param, ctx)
        return value
""",
        f"""
import click
import pytest
from click.testing import CliRunner

def invoke(value, **kwargs):
    t = click.types.SteppedIntRange(**kwargs)
    @click.command()
    @click.option("--count", type=t, required=True)
    def cmd(count):
        click.echo(str(count))
    return CliRunner().invoke(cmd, [f"--count={{value}}"])

@pytest.mark.parametrize("value", [{origin}, {origin+step}, {origin+3*step}])
def test_valid(value):
    r = invoke(value)
    assert r.exit_code == 0 and r.output.strip() == str(value), r.output

@pytest.mark.parametrize("value", [{origin-1}, {origin+1}, {end}, {end+1}, "not-a-number"])
def test_rejects(value):
    r = invoke(value)
    assert r.exit_code == 2 and "Invalid value" in r.output, r.output

def test_custom_and_legacy():
    assert invoke(7, min=5, max=9, step=2).exit_code == 0
    assert invoke(6, min=5, max=9, step=2).exit_code == 2
    assert click.IntRange(0, 3).convert("2", None, None) == 2

@pytest.mark.parametrize("kwargs", [{{"step": 0}}, {{"step": True}}, {{"min": 9, "max": 0}}])
def test_bad_configuration(kwargs):
    with pytest.raises(ValueError):
        click.types.SteppedIntRange(**kwargs)
""",
        "(value - self.min) % self.step", "False",
    )

    yield from extra_families(rng)

def put(root, name, content, executable=False):
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(content, bytes):
        path.write_bytes(content)
    else:
        path.write_text(content, encoding="utf-8")
    if executable:
        path.chmod(0o755)
    return path

def collect(directory, target, python, env):
    result = subprocess.run([python, "-m", "pytest", "--collect-only", "-q", str(target)],
        cwd=directory, env=env, capture_output=True, text=True, check=True)
    return [line.strip() for line in result.stdout.splitlines() if "::" in line and ".py::" in line]

def archive_tests(archive, target, python, env):
    with tempfile.TemporaryDirectory() as temp:
        a = put(Path(temp), "base.tar.gz", archive)
        subprocess.run(["tar", "-xzf", str(a), "-C", temp], check=True)
        return collect(Path(temp), target, python, dict(env, PYTHONPATH=str(Path(temp)/"src")))

def create(repo, revision, seed, out):
    sha = git(repo, "rev-parse", "--verify", f"{revision}^{{commit}}").decode().strip()
    original = git(repo, "show", f"{sha}:{SOURCE}")
    if b"class IntRange(" not in original or b"class ParamType(" not in original:
        raise ValueError("Unsupported checkout: this adapter targets Click's Python types module")
    archive = gzip.compress(git(repo, "archive", sha), mtime=0)
    regression = gzip.compress(git(repo, "archive", sha, "tests", "pyproject.toml"), mtime=0)
    regression_nodes = archive_tests(archive, "tests", sys.executable, os.environ)
    if not regression_nodes:
        raise RuntimeError("No upstream regression tests collected")
    for family, source, prompt, solution, tests, good, bad in variants(seed):
        original = git(repo, "show", f"{sha}:{source}")
        task = out / f"{family}-{seed}"
        task.mkdir(parents=True, exist_ok=False)
        put(task, "instruction.md", prompt)
        put(task, "task.toml", f"""schema_version = "1.4"
[metadata]
author_name = "Team Optional"
project = "Aquon"
repository = "{UPSTREAM}"
license = "BSD-3-Clause"
difficulty = "medium"
category = "software-engineering"
tags = ["python", "click", "cli"]
base_commit = "{sha}"
seed = {seed}
[verifier]
timeout_sec = 180.0
[agent]
timeout_sec = 600.0
[environment]
build_timeout_sec = 300.0
cpus = 2
memory_mb = 2048
storage_mb = 5120
""")
        put(task, "environment/base.tar.gz", archive)
        put(task, "environment/Dockerfile", f"""FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends git less ca-certificates && rm -rf /var/lib/apt/lists/*
WORKDIR /app
RUN git init -q && git remote add origin {UPSTREAM} && git fetch --depth=1 origin {sha} && git checkout --detach FETCH_HEAD && test "$(git rev-parse HEAD)" = "{sha}"
RUN pip install --no-cache-dir -e . pytest==8.4.2
ENV PYTHONPATH=/app/src
""")
        put(task, "tests/regression.tar.gz", regression)
        feature_file = put(task, "tests/test_feature.py", tests.strip() + "\n")
        with tempfile.TemporaryDirectory() as collect_area:
            dest = Path(collect_area)
            local = put(dest, "test_feature.py", feature_file.read_bytes())
            feature_nodes = collect(dest, local.name, sys.executable, os.environ)
        if not feature_nodes or not regression_nodes:
            raise RuntimeError("Missing test IDs")
        put(task, "tests/fail_to_pass.json", json.dumps(feature_nodes, indent=2) + "\n")
        put(task, "tests/pass_to_pass.json", json.dumps(regression_nodes, indent=2) + "\n")
        put(task, "tests/score.py", Path(__file__).with_name("score.py").read_bytes())
        put(task, "tests/test.sh", """#!/usr/bin/env bash
set -eu
here="$(cd -- "$(dirname -- "$0")" && pwd)"
repo="${REPO_DIR:-/app}"
logs="${LOG_DIR:-/logs/verifier}"
python="${PYTHON_BIN:-python}"
mkdir -p "$logs"
rm -f -- "$logs/reward.txt"
regression_dir="$(mktemp -d)"
trap 'rm -r -- "$regression_dir"' EXIT
tar -xzf "$here/regression.tar.gz" -C "$regression_dir"
mkdir -p "$regression_dir/tmp"
export TMPDIR="$regression_dir/tmp"
cd "$repo"
export PYTHONPATH="$repo/src"
reg=0; feat=0
(cd "$regression_dir" && "$python" -m pytest -q tests --junitxml="$logs/regression.xml") > "$logs/regression.txt" 2>&1 || reg=$?
"$python" -m pytest -q "$here/test_feature.py" --junitxml="$logs/feature.xml" > "$logs/feature.txt" 2>&1 || feat=$?
printf '%s %s\n' "$reg" "$feat" > "$logs/exit-codes.txt"
"$python" "$here/score.py" "$logs"
""", True)
        candidate = original.rstrip(b"\n") + b"\n\n\n" + solution.strip().encode() + b"\n"
        with tempfile.TemporaryDirectory() as d:
            sandbox = Path(d)
            put(sandbox, "a/" + source, original)
            put(sandbox, "b/" + source, candidate)
            p = subprocess.run(["diff", "-u", "a/" + source, "b/" + source],
                               cwd=sandbox, capture_output=True, check=False)
            if p.returncode != 1:
                raise RuntimeError(p.stderr.decode())
            put(task, "solution/reference.patch", p.stdout)
        put(task, "solution/solve.sh", """#!/usr/bin/env bash
set -eu
here="$(cd -- "$(dirname -- "$0")" && pwd)"
cd "${REPO_DIR:-/app}"
git apply "$here/reference.patch"
""", True)
        yield task, (source, good, bad), sha

def verify(task, mutant, evidence, python):
    report = {}
    for mode in ("baseline", "reference", "mutant"):
        with tempfile.TemporaryDirectory() as d:
            repo = Path(d)
            subprocess.run(["tar", "-xzf", str(task / "environment/base.tar.gz"),
                            "-C", d], check=True)
            log = evidence / task.name / mode
            env = dict(os.environ, REPO_DIR=d, LOG_DIR=str(log),
                       PYTHON_BIN=python)
            if mode != "baseline":
                subprocess.run(["bash", str(task / "solution/solve.sh")], env=env, check=True)
            if mode == "mutant":
                source, good, bad = mutant
                path = repo / source
                code = path.read_text()
                head, sep, tail = code.rpartition(good)
                if not sep:
                    raise ValueError(f"missing mutation target {good!r}")
                path.write_text(head + bad + tail)
            subprocess.run(["bash", str(task / "tests/test.sh")], env=env, check=True)
            codes = tuple(map(int, (log / "exit-codes.txt").read_text().split()))
            reward = float((log / "reward.txt").read_text())
            expected = (codes == (0, 0) and reward == 1) if mode == "reference" else (
                codes == (0, 1) and (reward == 0 if mode == "baseline" else 0 <= reward < 1))
            report[mode] = {
                "regression_exit": codes[0], "feature_exit": codes[1],
                "reward": reward, "expected": expected,
                "regression_summary": (log / "regression.txt").read_text().splitlines()[-1],
                "feature_summary": (log / "feature.txt").read_text().splitlines()[-1],
            }
    return report

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", required=True, type=Path)
    p.add_argument("--revision", default="HEAD")
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--out", type=Path, required=True, help="new output directory")
    p.add_argument("--no-verify", action="store_true")
    p.add_argument("--progress", action="store_true")
    args = p.parse_args()
    if args.seed < 0:
        p.error("seed must be nonnegative")
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    summary = {}
    for task, mutant, sha in create(args.repo.resolve(), args.revision, args.seed, out / "tasks"):
        put(out, f"crew-tickets/{task.name}.md",
            (task / "instruction.md").read_text() +
            f"\nBase commit: `{sha}`. Return a candidate diff; run the upstream regression suite.\n")
        if args.progress:
            print(f"Generated {task.name} from {sha[:12]}", file=sys.stderr, flush=True)
        summary[task.name] = {"base_commit": sha, "seed": args.seed,
            "archive_sha256": hashlib.sha256((task / "environment/base.tar.gz").read_bytes()).hexdigest()}
        if not args.no_verify:
            summary[task.name]["validation"] = verify(task, mutant, out / "evidence", sys.executable)
            if args.progress:
                print("  " + " | ".join(f"{mode}: {v['reward']:.2f}" for mode,v in
                    summary[task.name]["validation"].items()), file=sys.stderr, flush=True)
    print(json.dumps(summary, indent=2))
    put(out, "summary.json", json.dumps(summary, indent=2) + "\n")
    if any(not mode["expected"] for task in summary.values()
           for mode in task.get("validation", {}).values()):
        raise SystemExit("Validation mismatch; inspect the logs.")

if __name__ == "__main__":
    main()
