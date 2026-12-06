# Aquon

![Aquon, Coding Task Factory](assets/aquon.svg)

Aquon turns one clean revision of [Click](https://github.com/pallets/click) into five coding-agent benchmark tasks. **Before a task goes into the benchmark, Aquon checks that unchanged code fails, a correct patch passes, and a plausible wrong patch loses credit.**

**Start here:** [One worked task](samples/tasks/json-output-42/instruction.md) · [Recorded scores](samples/summary.json) · [Judge checklist](SUBMISSION.md) · [Design notes](TECHNICAL.md) · [Pitch deck PDF](docs/assets/Aquon-Pitch.pdf) · [Demo MP4](docs/assets/Aquon-Demo.mp4)

## What judges can verify

| Task | What the feature must do | Clean | Reference | Near miss |
|---|---|---:|---:|---:|
| [Delimited choices](samples/tasks/delimited-choice-42/instruction.md) | Keep input order and reject duplicates | 0 | 1 | 0.89 |
| [Stepped integer ranges](samples/tasks/stepped-int-range-42/instruction.md) | Validate a step grid anchored at the lower bound | 0 | 1 | 0.75 |
| [Structured JSON output](samples/tasks/json-output-42/instruction.md) | Preserve Unicode and honor stdout/stderr routing | 0 | 1 | 0.50 |
| [Explicit command aliases](samples/tasks/explicit-command-aliases-42/instruction.md) | Resolve aliases without shadowing real commands | 0 | 1 | 0.75 |
| [Context parameter-source lookup](samples/tasks/context-parameter-provenance-42/instruction.md) | Find the nearest matching source in the parent chain | 0 | 1 | 0 |

These are **local pytest** results for seed 42, rounded to two decimals. Each trial passed 2,434 upstream regression tests under Click's default profile (24 skipped, 31,000 stress cases deselected, one expected failure). The five reference patches passed all 31 feature checks. [Seed 17](samples/second-seed-summary.json) reproduced the score pattern with different parameters. These results do not represent Docker trials or model performance.

The JSON near miss still emits valid JSON but escapes Unicode. That passes two of four feature tests and the entire upstream regression run. See the [assertions](samples/tasks/json-output-42/tests/test_feature.py) and [failure log](samples/evidence/json-output-42/mutant/feature.txt).

## Reproduce

Requirements: Python 3.12, Git, Bash, tar and diff. On Windows, use WSL. Docker is only needed for the Harbor trial.

```bash
git clone https://github.com/moneytosms/aquon.git
cd aquon
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install 'pytest==8.4.2'
python scripts/audit_release.py

git clone --depth 1 --branch 8.5.1 https://github.com/pallets/click.git /tmp/aquon-click
python factory.py --repo /tmp/aquon-click \
  --revision cf19179e8e2fd54c601378cec9e0d21bb12b6fb1 \
  --seed 42 --out run-42 --progress
```

Use a fresh output directory for each run. Try `--seed 17 --out run-17` to reproduce the second set. Generation needs no model or API key. The five task families are authored templates; the seed varies their inputs and requirements. Aquon does not invent arbitrary new feature families.

### Run the official Docker checks

[GitHub Actions verified all ten trials](https://github.com/moneytosms/Aquon/actions/runs/47652310080/job/146090925142): every no-op earned 0 and every oracle earned 1.

```bash
python -m pip install 'harbor==0.25.0'
docker info
./validate_harbor.sh samples/tasks harbor-jobs
```

The check requires **ten trial results**: a no-op reward of 0 and an oracle reward of 1 for each of the five tasks. It fails on missing, crashed, or incorrect trials. Inspect `harbor-jobs/` or the Docker workflow artifacts for evidence. **Do not substitute a local pytest pass or schema parse for a Docker result.**

## How it fits together

1. **Generate.** Aquon records the Click SHA, renders requirements and tests, and packages a separate reference patch.
2. **Score.** The verifier runs new behavior checks and a fresh copy of the upstream regression suite. If a regression fails, the reward is zero. Otherwise, the reward is the fraction of feature tests passed. Infrastructure failure leaves the reward unset.
3. **Audit.** Use the manifests, local logs, and independent no-op and oracle runs to check the package. The candidate workspace contains the instruction and starting code. Keep the verifier and reference out of candidate inputs for independent evaluation. The public competition repository is not a secrecy boundary.

Each package includes `instruction.md`, `task.toml`, an `environment/Dockerfile`, `solution/solve.sh` with a patch, and `tests/test.sh` with the feature and regression manifests. The upstream [Click license](CLICK-LICENSE.txt) accompanies the preserved source archives. Claude Crew is an optional way to author independent candidate diffs from the [plain Markdown tickets](samples/crew-tickets); Aquon does not invoke Crew, its researcher, or any model during generation or scoring. Only run `evaluate.py` locally on trusted patches.
