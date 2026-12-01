# NeoSaniye — CineCode engine

This additive integration leaves OpenMontage and its existing pipelines untouched.
Use CineCode for original code-drawn Shorts and OpenMontage for footage-led
documentaries, stock footage, and existing Remotion/HyperFrames workflows.

## First render (Linux / Codespaces)

Requires Python 3.10+, Git, Node.js 22+, FFmpeg/ffprobe and Chrome/Chromium.
Set CHROME_PATH if browser autodetection fails.

```bash
python3 neosaniye_cinecode/engine.py render neosaniye_cinecode/smoke.html /tmp/neo-smoke.mp4 --size 360x640 --workers 1
```

The smoke clip is an original four-second animation with synthesized sound,
not a finished YouTube Short. The adapter fetches a pinned upstream commit,
uses CineCode's actual capture.mjs, normalizes audio, and checks the MP4 streams.
It uses no paid APIs, never uploads to YouTube, and does not overwrite an existing output.
Only render trusted local HTML; rendering executes its JavaScript.

For the full CineCode authoring workflow, install the upstream kit persistently:
```bash
git clone https://github.com/sarpstar/cinecode.git "$HOME/.agents/skills/cinecode"
git -C "$HOME/.agents/skills/cinecode" checkout c8a3e7552699360a2b0142c9620882af2069eedb
python3 "$HOME/.agents/skills/cinecode/scripts/init_film.py" /tmp/neo-film --quick
```
Use a coding agent with the kit's SKILL.md and generated STATE.md to write a
custom film.html, then use its tools/make.py stills, draft and final to run the
native creative QA and approval flow. The adapter is a low-level rendering
bridge, not a replacement for native creative QA. For trusted authored HTML
with READY, captureFrame and renderAudio:
```bash
python3 neosaniye_cinecode/engine.py render /tmp/neo-film/film.html /tmp/neo-short.mp4 --size 1080x1920
```

## CI

The NeoSaniye CineCode smoke workflow renders on pull requests touching the
integration, or manual dispatch after the workflow is on the default branch.
Download the MP4 from the run's Artifacts section. No API keys required.
A passing smoke test verifies technical rendering, not the quality of a full Short.

## Roadmap

1. Validate Chrome/FFmpeg smoke render on GitHub Actions.
2. Author an original 30–45 second English science explainer; verify factual
   sources, narration, subtitles and phone-safe text, native CineCode QC.
3. Add a job manifest and a studio review queue for multiple render engines.
4. Add opt-in publishing and analytics with YouTube OAuth, quota controls,
   originality review and explicit user approval.
5. Add scheduling only after successful render and approval workflow.

Upstream CineCode: MIT licensed, https://github.com/sarpstar/cinecode .
Existing OpenMontage repository license remains unchanged. No upstream source
is copied into this adapter; the original fixture is local.
