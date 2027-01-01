# NeoSaniye daily English Shorts

The channel owner authorized automatic publication for these new English Shorts at 20:00 Europe/Istanbul. This replaces individual approval for this series. The old queue, art-* approvals and other channels are separate. Work from origin/neosaniye/shorts-35-45. Keep main untouched. Use the Istanbul date, one slug ns-en-YYYY-MM-DD, one topic per day. Check prior dated folders, the remote slot tag and recent workflow runs before starting. Never publish the same topic or file twice.

## Draw

Drawings come from the 3D kit in art/studio3d. Read art/studio3d/GUIDE.md first and pass its gate before the full render. The flat front-on cutaway used up to 1 January 2027 is retired.

## Produce

Use the upstream CineCode skill in /workspace/neosaniye-tooling/cinecode (or install with neosaniye_cinecode/install_skill.py if absent). Use a fresh project, not a prior episode. The engine-en project and art/example assets show the logo and pacing. Draw original topic-specific animation. Do not reuse the engine script as a generic template. Use short English on-screen explanations with a clear causal payoff. Check sources and rights. Only use original or licensed assets. Avoid copying music. Aim for 40 seconds, 1080x1920, 24 fps. Render a draft and review stills, motion, voice pronunciation, sync and legibility. Revise problems before delivery.

Use Kokoro am_michael for natural English male narration. From the repo root set KOKORO_DIR=/workspace/neosaniye-tooling/voices/kokoro and PYTHONPATH to the absolute repo root. Use /workspace/neosaniye-tooling/venv/bin/python. If missing, create a virtual environment, install kokoro-onnx and use daily.lib.kokoro_tts.fetch() to get the model. The sample narrate.py reads audio/lines.txt from the film folder. Time cuts to the actual narration. Capture with upstream tools/capture.mjs, a loopback-only server in the film folder and Chromium if file URLs fail. Mix original effects under narration around -14 LUFS. No paid services.

## Schedule

Use productions/ns-en-2027-01-01/spec.yaml as a field example. Set language en, a unique title, description and tags. Include one matching *_1080x1920.mp4. Run bin/check-short.py on the directory and bin/check-copy.py on spec.yaml. Use Python with PyYAML and requests to run bin/schedule-short.py DIRECTORY none as a local date check. Commit only that dated folder and push to neosaniye/shorts-35-45. Never modify workflow code as part of daily generation.

Dispatch publish-production.yml at that branch once with slug, upload=youtube, privacy=private. The dated path sets private plus publishAt for 17:00 UTC and does not post comments. Verify the job and the Scheduled URL in its log. A slot tag reserves the day before upload. If YouTube responds ambiguously, retain it and report the issue. Never retry a claimed slot blindly. If validation fails, the slot has passed or access is missing, save the draft and report the blocker. Never post late or to another destination.
