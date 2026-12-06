#!/usr/bin/env python3
"""Fail on broken Aquon packages, inconsistent evidence or scoring controls."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import tomllib
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SHA = "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
FAMILIES = ("delimited-choice", "stepped-int-range", "json-output",
            "explicit-command-aliases", "context-parameter-provenance")
FILES = ("instruction.md", "task.toml", "environment/Dockerfile", "environment/base.tar.gz",
         "solution/solve.sh", "solution/reference.patch", "tests/test.sh", "tests/score.py",
         "tests/test_feature.py", "tests/regression.tar.gz", "tests/fail_to_pass.json",
         "tests/pass_to_pass.json")
MODES = ("baseline", "reference", "mutant")

def require(condition, message):
    if not condition:
        raise SystemExit(f"Aquon audit failed: {message}")

def read_json(path):
    return json.loads(path.read_text())

def tally(path):
    cases = ET.parse(path).findall(".//testcase")
    return sum(not any(case.find(tag) is not None for tag in ("failure", "error", "skipped"))
               for case in cases), len(cases)

def check_summary(data, seed):
    require(set(data) == {f"{f}-{seed}" for f in FAMILIES}, f"expected exactly five families for seed {seed}")
    for name, trial in data.items():
        require(trial["seed"] == seed and trial["base_commit"] == SHA, f"{name}: incorrect seed or base")
        for mode in MODES:
            row = trial["validation"][mode]
            require(row["regression_exit"] == 0, f"{name}/{mode}: upstream regression")
            reward = row["reward"]
            expected = ((reward == 0 and row["feature_exit"] == 1) if mode == "baseline"
                        else (reward == 1 and row["feature_exit"] == 0) if mode == "reference"
                        else (0 <= reward < 1 and row["feature_exit"] == 1))
            require(expected, f"{name}/{mode}: invalid exit or reward")
    return {name: [item["validation"][m]["reward"] for m in MODES] for name, item in data.items()}

def check_score_controls():
    tests = {
        "partial": ("0 1", "<testcase/><testcase><failure/></testcase>", "<testcase/>", 0.5),
        "regression": ("1 0", "<testcase/>", "<testcase><failure/></testcase>", 0.0),
        "infra": ("0 2", "<testcase/>", "<testcase/>", None),
    }
    for name, (codes, feature, regression, expected) in tests.items():
        with tempfile.TemporaryDirectory() as parent:
            d = Path(parent)
            (d / "exit-codes.txt").write_text(codes)
            for prefix, contents in (("feature", feature), ("regression", regression)):
                (d / (prefix + ".xml")).write_text(f"<testsuite>{contents}</testsuite>")
            proc = subprocess.run([sys.executable, str(ROOT / "score.py"), str(d)],
                                  capture_output=True, text=True)
            reward = d / "reward.txt"
            require((proc.returncode != 0 and not reward.exists()) if expected is None else
                    (proc.returncode == 0 and reward.exists() and float(reward.read_text()) == expected),
                    f"synthetic score control '{name}'")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--harbor", action="store_true", help="parse packages with Harbor 0.25.x (no Docker)")
    parser.add_argument("--compare", type=Path, help="compare a fresh run against recorded scores for its seed")
    args = parser.parse_args()
    s = ROOT / "samples"
    recorded = {42: read_json(s / "summary.json"), 17: read_json(s / "second-seed-summary.json")}
    expected = {i: check_summary(data, i) for i, data in recorded.items()}
    actual_files = set(p.name for p in (s / "tasks").iterdir() if p.is_dir())
    require(actual_files == set(recorded[42]), "sample directory must contain exactly the five seed-42 tasks")
    reference_feature_count = 0
    for name, row in recorded[42].items():
        task = s / "tasks" / name
        for file in FILES:
            require((task / file).is_file() and (task / file).stat().st_size > 0, f"{name}: missing {file}")
        metadata = tomllib.loads((task / "task.toml").read_text())["metadata"]
        require(metadata["base_commit"] == SHA and metadata["license"] == "BSD-3-Clause"
                and metadata["seed"] == 42, f"{name}: metadata mismatch")
        require(SHA in (task / "environment/Dockerfile").read_text(), f"{name}: missing Docker base pin")
        require(hashlib.sha256((task / "environment/base.tar.gz").read_bytes()).hexdigest() ==
                row["archive_sha256"], f"{name}: base archive hash mismatch")
        for file in ("fail_to_pass", "pass_to_pass"):
            ids = read_json(task / "tests" / (file + ".json"))
            require(isinstance(ids, list) and ids and all(isinstance(x, str) and "::" in x for x in ids)
                    and len(ids) == len(set(ids)), f"{name}: invalid {file}")
        if args.harbor:
            from importlib.metadata import version
            from harbor.models.task.task import Task
            require(version("harbor").startswith("0.25."), "Harbor version is not 0.25.x")
            Task(task)
        for mode in MODES:
            logs = s / "evidence" / name / mode
            feature_pass, feature_total = tally(logs / "feature.xml")
            _, regression_count = tally(logs / "regression.xml")
            require(regression_count > 2000 and feature_total > 0 and
                    abs(feature_pass / feature_total - row["validation"][mode]["reward"]) < 1e-8,
                    f"{name}/{mode}: JUnit does not support the recorded reward")
            require(float((logs / "reward.txt").read_text()) == row["validation"][mode]["reward"],
                    f"{name}/{mode}: reward file disagrees")
            if mode == "reference":
                reference_feature_count += feature_pass
    check_score_controls()
    if args.compare:
        comparable = read_json(args.compare)
        seed = next(iter(comparable.values()))["seed"]
        require(seed in expected and check_summary(comparable, seed) == expected[seed],
                "fresh run does not reproduce recorded rewards")
        print(f"Fresh seed {seed} scores match recorded evidence")
    print(f"PASS: five tasks, 15 audited local trials, two seed summaries, {reference_feature_count} reference feature checks")
    print("PASS: partial reward, regression zero, and infrastructure error controls")
    if args.harbor:
        print("PASS: five shipped task configs parsed with Harbor 0.25.x (Docker not run by this script)")

if __name__ == "__main__":
    main()
