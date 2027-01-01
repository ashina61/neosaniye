# NeoSaniye | English Shorts studio

Clean rebuild. The original [CineCode](https://github.com/sarpstar/cinecode) is pinned at `610a8504f8348475ba788082deb576d3ea28348b` as a complete Git submodule. Its code, reference library, tools and MIT licence are unchanged. No legacy renderer is used.

## Start
```bash
git submodule update --init --recursive
python3 studio/prepare_pilot.py
cd productions/moon-phases
python3 tools/make.py stills --at 1,11
```
Node 22+, Python 3.9+, FFmpeg and Chrome/Chromium are needed. Read `cinecode/SKILL.md` and `cinecode/references/quick-mode.md`. The Claude Code guard is not active in GitHub Actions or a standalone checkout. Keep the original approval and quality gates; never use --force to hide failed checks.

## English-first production
See [studio/PROFILE.md](studio/PROFILE.md) and [pilot brief](studio/pilot/STATE.md). All public titles, narration, descriptions, subtitles and visuals are English. Turkish is only for owner-facing communication. Target 30–50 seconds, 1080×1920, 24 fps, no paid service by default. A native CineCode preview workflow produces the first two stills as an artifact; it does not publish or approve a video. Narration and music are not selected yet. After visual and voice approval, use the native draft and final commands from the film folder.

[Actions](https://github.com/ashina61/neosaniye/actions?query=branch%3Acinecode-clean)

The old main branch is unchanged. Do not merge until tests and an actual draft have been reviewed.

## Provisional English draft

After preparing the pilot and installing the tested local voice requirements, run `python3 studio/prepare_narration.py` from the repository root, then `python3 tools/make.py draft` from `productions/moon-phases`. The GitHub workflow does the same. The pinned CineCode kit remains unchanged; Kokoro is a local narration input, not a replacement renderer. The draft uses Michael provisionally and no music; final approval and listening are still required. A held draft is included with logs for diagnosis, never declared delivered.

## Science and comedy pilot lab

[Six English drafts, selection, source notes and QC](studio/pilots/README.md).
Use `node studio/pilots/lab.mjs all list` to see the slate. The existing
moon-phases pilot and documentary commands remain separate.
