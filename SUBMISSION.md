# Innodata Track 1 audit

Use the [organizer's Track 1 brief](https://hack2skill.com/event/innodata?sectionid=6aeb0aaf6808a5c6d6557fbe) and [participant guide](https://docs.google.com/document/d/1dk_C057AJFQsL5UzmNZ1YoQB7AWSml7go0NUrX-UrCM/edit) as requirements. The [Hack2skill form](https://hack2skill.com/event/innodata/dashboard/submissions/6aeb0aaf6808a5c6d6557fd3) controls actual submission and deadlines.

| Requirement | Where to verify | State |
|---|---|---|
| Approved public repository, exact clean base, license | `pallets/click`, Click 8.5.1 at `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`; per-task metadata and `CLICK-LICENSE.txt` | Included |
| Exactly five distinct working feature tasks | `samples/tasks/` plus generator, task instructions and two seed summaries | Included |
| Required folders, Dockerfile, requirements, reference patches and manifests | `task.toml`, `environment/`, `tests/`, `solution/`; `python scripts/audit_release.py --harbor` | Local artifact checks |
| Regression-aware partial reward, no reward on infrastructure errors | `score.py`, audit’s synthetic regression and error controls, and captured local trials | Locally verified; Docker not implied |
| Harbor 0.25 no-op = 0 and oracle = 1 on all five | `./validate_harbor.sh samples/tasks harbor-jobs`; per-trial result JSON | [Verified on GitHub Actions](https://github.com/moneytosms/Aquon/actions/runs/47652310080/job/146090925142) |
| Inspectable source, sample packages, evidence and explainability | README, design notes, instruction manifests, [local evidence](samples/evidence/) | Included |
| Public GitHub URL, external demo video, PDF deck under 5 MB | Verify both links signed out, then upload PDF in the form | Check live links and portal |
| Signed-out deploy URL | Companion evidence and video player; not a required separate field | Optional |

Practical demo guidance: show a working end-to-end path early, explain the track fit, and demonstrate a concrete outcome ([Devpost demo tips](https://perplexityhackathon.devpost.com/updates/36239-lights-camera-action-submission-video-tips-for-hackers)). Use the static site to make the evidence discoverable, not to imply that a server is running Harbor on demand. Follow the organizer's own rules for eligibility and links.
