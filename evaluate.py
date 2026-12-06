#!/usr/bin/env python3
"""Score a trusted local candidate patch without exposing the reference patch."""
import argparse
import os
import subprocess
import sys
import tempfile
from pathlib import Path

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("task", type=Path)
p.add_argument("patch", type=Path)
p.add_argument("--logs", required=True, type=Path)
args = p.parse_args()
task, patch, logs = args.task.resolve(), args.patch.resolve(), args.logs.resolve()
logs.mkdir(parents=True, exist_ok=False)
with tempfile.TemporaryDirectory() as checkout:
    subprocess.run(["tar", "-xzf", str(task / "environment/base.tar.gz"), "-C", checkout], check=True)
    subprocess.run(["git", "apply", "--check", str(patch)], cwd=checkout, check=True)
    subprocess.run(["git", "apply", str(patch)], cwd=checkout, check=True)
    subprocess.run(["bash", str(task / "tests/test.sh")], check=True,
                   env=dict(os.environ, REPO_DIR=checkout, LOG_DIR=str(logs), PYTHON_BIN=sys.executable))
    reward = float((logs / "reward.txt").read_text())
    print(f"Reward: {reward}; regression and feature output in {logs}")
    sys.exit(0 if reward == 1 else 1)
