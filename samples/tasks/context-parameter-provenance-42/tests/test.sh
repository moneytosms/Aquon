#!/usr/bin/env bash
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
printf '%s %s
' "$reg" "$feat" > "$logs/exit-codes.txt"
"$python" "$here/score.py" "$logs"
