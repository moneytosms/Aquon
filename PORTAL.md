# Hack2skill field copy

- **Team:** Optional. **Track:** Coding Task Factory.
- **Public repository:** `https://github.com/moneytosms/aquon` after the source commit is visible.
- **Video:** verified signed-out playback URL. The project Pages `demo/` page is designed to play the video directly. The portal does not specify a host.
- **Solution PDF:** `docs/assets/Aquon-Pitch.pdf`, portal cap 5 MB.
- Honor the live portal timer. Use 11:55 pm IST on 6 December as the conservative send-by target.

## Prototype brief

Aquon generates five distinct coding-agent challenges from a pinned Click release: delimited choices, stepped ranges, JSON output, command aliases, and parameter-source lookup. Each Harbor-format package contains a plain-language instruction, exact starting commit, reference patch, feature checks and a pinned regression suite. Before a task is accepted, the unchanged checkout must score zero, the reference must score one, and a deliberately flawed patch must lose credit. Our local pytest evidence covers all five tasks and two seeds. Official Harbor container evidence is tracked separately.

## Technology stack

Python 3.12, Git, pytest, Bash, Dockerfiles and Harbor 0.25.0. The factory generates packages without calling a model or paid API. GitHub Actions has separate local and Docker verification jobs. The static project Pages demo presents the task examples, recorded scores and walkthrough.
