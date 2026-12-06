"""Require one healthy Harbor 0.25 trial with the expected reward."""
import json
from pathlib import Path
import sys

directory, task, mode = sys.argv[1:]
expected = {"nop": 0.0, "oracle": 1.0}[mode]
trials = []
for path in Path(directory).rglob("result.json"):
    row = json.loads(path.read_text())
    if "verifier_result" in row and "trial_name" in row:
        trials.append(row)
if len(trials) != 1:
    raise SystemExit(f"{task}/{mode}: expected one trial result, found {len(trials)}")
trial, = trials
if trial.get("exception_info"):
    raise SystemExit(f"{task}/{mode}: Harbor reported an exception")
rewards = (trial.get("verifier_result") or {}).get("rewards") or {}
reward = rewards.get("reward")
if reward != expected:
    raise SystemExit(f"{task}/{mode}: reward {reward!r}, expected {expected}")
print(f"{task:35} {mode:7} {reward:.1f}")
