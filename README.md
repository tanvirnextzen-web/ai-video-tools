# Video Tools — পুচুর উল্টা বুঝ Cartoon Pipeline

Code-based Bangla cartoon studio. Cut-out rigs built from the locked model sheets are staged and
animated on the animeStudio vector engine (`cartoon/packages`), with Bangla TTS voices, mouth sync,
SFX, BGM and Bangla subtitles mixed with FFmpeg.

**Agents start with [AGENT.md](AGENT.md)**: the rules, setup and the daily story → video run.

## Layout
- `cartoon/packages`, `cartoon/apps`: the animeStudio engine, the `toon` CLI and the three.js stage.
- `cartoon/demo-arif-puchu/rig-*`: the 9 character rigs (Arif, Puchu, Karim, Ma, Mitu, Rasel,
  Rahim Dadu, Bhulu, Mini); `rig-<name>/side/` holds its side rig (all 9; candidates, not locked).
- `cartoon/stories`: one short story file per daily video (`python -m staging daily`).
- `cartoon/demo-arif-puchu/pilot-akp`: the pilot (Arif, Puchu, Karim at the tea stall).
- `cartoon/tools/staging`: an episode as data (`<ep>.staging.json` + `<ep>.episode.json`):
  sets, marks, shots, lines, props and acting beats. See its README.
- `cartoon/tools/layers`, `cartoon/tools/qa`: rig building, staging and video checks.
- `cartoon/assets-library`: locked characters, backgrounds, props, sets and Gemini candidates.
- `cartoon/docs/HYBRID-PLAN.md`: the current plan and status.

## Setup
```bash
npm install                      # repo root (three, Remotion)
cd cartoon && pnpm install       # engine packages
python -m venv cartoon/.venv     # Python tools; pip only into this venv
cartoon/.venv/Scripts/python.exe -m pip install -r cartoon/tools/requirements.txt
```
Requires Node.js, FFmpeg and Python 3. Rendered videos, audio and images are not committed; they
are generated locally (scratch output goes to `.scratch/`).

## Build and check the pilot
See `cartoon/demo-arif-puchu/pilot-akp/README.md`.
