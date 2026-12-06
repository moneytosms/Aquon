#!/usr/bin/env bash
set -euo pipefail
tasks="$(cd -- "${1:?usage: validate_harbor.sh TASKS_DIRECTORY NEW_JOBS_DIRECTORY}" && pwd)"
out="${2:?pass a new jobs output directory}"
case "$(harbor --version)" in 0.25.*) ;; *) echo 'Install Harbor 0.25.x' >&2; exit 2;; esac
docker info >/dev/null
shopt -s nullglob
task_dirs=("$tasks"/*/)
if [[ "${#task_dirs[@]}" -ne 5 ]]; then
  printf 'Expected exactly five task directories, got %s\n' "${#task_dirs[@]}" >&2; exit 2
fi
if [[ -e "$out" ]]; then echo 'Jobs directory already exists; use a fresh path.' >&2; exit 2; fi
mkdir -p "$out"
for task in "${task_dirs[@]}"; do
  name="$(basename "$task")"
  for mode in nop oracle; do
    harbor run -p "$task" -a "$mode" -k 1 -o "$out/$name/$mode" -y
    python "$(dirname "$0")/scripts/check_harbor_results.py" "$out/$name/$mode" "$name" "$mode"
  done
done
echo 'PASS: all five Docker no-op trials earned 0 and all five Docker oracle trials earned 1.'
