# NeoSaniye — clean CineCode workspace

This branch intentionally contains no legacy NeoSaniye video pipeline. The entire upstream [CineCode](https://github.com/sarpstar/cinecode) repository is pinned as a Git submodule at `610a8504f8348475ba788082deb576d3ea28348b` (MIT; see cinecode/LICENSE). No upstream files are rewritten.

## Setup in GitHub Codespaces or a terminal

```bash
git submodule update --init --recursive
git -C cinecode rev-parse HEAD
node --version
python3 --version
ffmpeg -version
```

Required by upstream: Node.js 22+, Python 3.9+, FFmpeg and Chrome/Chromium/Edge. Verify Chromium can render before production. Use an AI coding agent with local terminal access and read `cinecode/SKILL.md` and `cinecode/README.en.md` (or `cinecode/README.md` in Turkish). Follow the upstream workflow; do not substitute a generic template or old engine. Guard hooks are Claude Code-specific; other agents must not claim guard is active.

## NeoSaniye production profile

- Quick mode for 30–50-second Turkish 9:16 educational Shorts.
- Research factual claims, prepare a timed beat table and director card; render two distinct style frames before full draft.
- Design each scene independently using CineCode Canvas/three.js, motion, typography, cue table and sound.
- Prefer a free Turkish narration option; audition it before use. No paid API by default.
- Review draft visually and aurally, run upstream quality checks, then render final 1080×1920 MP4 if the machine supports it.
- No automated publishing. Keep film workspaces separate from the pinned kit.

## If you want the exact upstream files at repository root instead

From a clean checkout of this branch, with push access, the following replaces this branch's tracked tree (not main) with the exact upstream tree while preserving NeoSaniye commit history:

```bash
git switch cinecode-clean
git status --short
git fetch https://github.com/sarpstar/cinecode.git 610a8504f8348475ba788082deb576d3ea28348b
git read-tree --reset -u FETCH_HEAD
git diff --cached --stat
git commit -m "Import pristine CineCode upstream"
git push origin cinecode-clean
```

Only run this optional import in a clean working tree. The submodule checkout above already provides all original files. No old pipeline is used. Main remains intact until an explicit merge.
