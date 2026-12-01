# Native CineCode film production

The earlier engine.py is only a low-level capture/mux bridge. It is not the full
CineCode creative workflow. Use native.py for new NeoSaniye productions.

## Install and initialize

```bash
python3 neosaniye_cinecode/native.py install
python3 neosaniye_cinecode/native.py probe
python3 neosaniye_cinecode/native.py init /tmp/neo-earth-v2 --title "What If Earth Suddenly Stopped Spinning?"
```

Use the path printed by the installer as KIT. Open the film folder in Codex
or another coding agent with a shell, and read KIT/SKILL.md, then STATE.md and
KIT/references/film-mode.md. Full Film mode is the default; --quick is optional.
The original kit (including references, style library, starter engines,
scripts and MIT license) is fetched at the pinned revision, not approximated.

## Editorial brief for episode 001, version 2

- 45 seconds, 9:16, 1080x1920, 24 fps, English narration.
- A counterfactual physics explainer: assume only the solid Earth suddenly
  stops rotating. Distinguish initial inertia of air and water from later
  changes. Do not depict a scientifically exact forecast.
- Motion-led original visual storytelling: lit 3D globe, orbital camera,
  latitude-dependent speed, atmospheric motion and ocean visualization.
  Avoid a slideshow, generic cards and exaggerated unsupported claims.
- Research and record sources before locking narration, including the
  equatorial rotation speed and limits of the hypothetical scenario.
- Free-first: offline narration and original sound design; no paid APIs
  or uploading without approval. Confirm any outside asset's license.
- Draft in the native workflow, not the earlier preview HTML.

## Native gates

1. Interview and roadmap: lock purpose, medium, look, sound and format.
2. Script and shot list: record exact timing and camera/action in shots.json;
   run python3 tools/validate_shots.py shots.json.
3. Style frame and typography: use the kit references and engine/scene.html;
   capture real keyframes and review on a phone-sized canvas.
4. Animatic: python3 tools/animatic.py shots.json --out renders/animatic-v1.mp4.
   Use the actual approved stills and timed narration when available.
5. Draft: render authored shots with tools/capture.mjs, mix with tools/mix.py,
   master using tools/master_audio.py and run
   python3 tools/make.py check renders/draft-v1.mp4.
6. Fix held checks and show the draft for approval. Only then render final
   resolution and deliver MP4, poster, subtitle file and source/credit list.

The agent, not the installer, makes creative decisions and writes scenes.
Do not mark a gate approved until it was actually approved. Do not publish a
starter scene, an animatic, or a technically passing smoke fixture as a Short.
The native CI checks installation, initialization and the starter GPU probe;
it does not assert that a finished film exists.
