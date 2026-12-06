"""Compute the event reward from pytest JUnit reports; runs in verifier."""
import sys
from pathlib import Path
from xml.etree import ElementTree

root = Path(sys.argv[1])
reg, feature = map(int, (root / "exit-codes.txt").read_text().split())
if reg not in (0, 1) or feature not in (0, 1):
    raise SystemExit(f"Invalid run: pytest exit codes {reg}, {feature}")
def cases(file):
    return ElementTree.parse(file).findall(".//testcase")
baseline = cases(root / "regression.xml")
features = cases(root / "feature.xml")
if not baseline or not features:
    raise SystemExit("Empty regression or feature suite")
bad = ("failure", "error", "skipped")
passes = sum(not any(case.find(tag) is not None for tag in bad) for case in features)
reward = passes / len(features) if reg == 0 and not any(
    case.find("failure") is not None or case.find("error") is not None for case in baseline
) else 0.0
(root / "reward.txt").write_text(f"{reward:.9f}\n")
