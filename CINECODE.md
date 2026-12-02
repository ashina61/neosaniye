# CineCode — NeoSaniye

This is the real upstream **agent skill**, not a fixed renderer. The upstream kit is pinned to `c8a3e7552699360a2b0142c9620882af2069eedb` and kept unchanged. The old OpenMontage and Earth prototype are not the film entry point.

## Start a session

Use a terminal with Git, Node 22+, Python 3.9+, Chrome/Chromium and FFmpeg. From this repository:

```sh
python3 neosaniye_cinecode/install_skill.py --agent codex
```

For Claude Code use `--agent claude`; for Cursor use `--agent cursor`. Install for the agent you actually use, not all three. Existing nonmatching or modified skill checkouts are intentionally not overwritten. Open a fresh authenticated agent session in the repository. The agent is responsible for authoring the film and using the actual skill tools; Actions does not replace the agent.

Prompt:

> CineCode ile NeoSaniye için İngilizce, dikey 45 saniyelik bilim videosu üret: Dünya'nın dönüşü aniden dursa ne olur? Önce gerçek görsel yön ve ses örneklerini değerlendir. CineCode'un SKILL.md dosyasını aynen uygula. Eski OpenMontage, Earth v1/v2 üretim betikleri ve ham robot sesi kullanma. Ücretsiz kaynaklarla ilerle, ücretli servis açma. Çıktı MP4 ve künye olsun. Yayınlama.

The original skill chooses Quick/Film and guides visual references, script, voice audition, typography, style frames, animation, sound and reviews. Use its own tools, not a new production orchestrator. A film workspace goes under projects/cinecode-films, outside the skill.

## Voice and restrictions

The pinned original `tts.py` supports Gemini, ElevenLabs and the optional offline Turkish EMA voice. English native narration needs a suitable configured provider key or an approved externally recorded narration. Never commit keys. The free allowance of external services is not guaranteed; check before use. Native `voice_treat.py` is the treatment step. Do not claim a voice is approved without listening/review. Claude Code supports the native guard hooks; other agents may run the original tools but not all Claude-specific hooks.

## CI

The direct-skill workflow verifies installation and upstream tests. It does not pretend to create a film, choose a style, or listen to the voice. No automatic merge or upload to YouTube.
