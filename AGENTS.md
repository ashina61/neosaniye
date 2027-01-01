# NeoSaniye agent entry point

## Video and film production: upstream CineCode only

For a film, Short, animation, explainer, advertising or video production request, use the unmodified upstream CineCode skill as the production authority. Do not route these requests through OpenMontage, PRODUCE.md, old episode scripts, or a replacement Python orchestration pipeline.

- Claude Code: read `~/.claude/skills/cinecode/SKILL.md`.
- Codex: read `~/.agents/skills/cinecode/SKILL.md` (or the project's installed CineCode skill).
- Cursor: read `~/.cursor/skills/cinecode/SKILL.md`.

If it is not installed, run `python3 neosaniye_cinecode/install_skill.py --agent <claude|codex|cursor>`, then load the installed SKILL.md and follow its actual mode, purpose, references, creative gates and tools. A session restart may be necessary for automatic skill discovery. Do not replace the skill's creative work with a fixed CI script.

Create a separate film workspace under `projects/cinecode-films/`, never inside the skill. Use the upstream init and production tools directly. Follow the user's chosen pace. Use actual style/reference boards, voice auditions and treatment, scene review and independent viewer where available; never claim a gate passed without the relevant evidence. Render drafts before final, preserve quality checks and licensing. No paid services or external API calls that incur charges without explicit authorization. Do not silently fall back to raw eSpeak or the old NeoSaniye engine. Native TTS requires its own configured key for English. Ask for or accept approved narration if no suitable authorized voice provider is available. The user has authorized automatic YouTube scheduling for the daily English ns-en-YYYY-MM-DD series only (see art/DAILY.md). Other productions still require review before publishing.

For non-film maintenance and legacy OpenMontage work, read AGENT_GUIDE.md and follow its applicable rules. CineCode film requests are explicitly exempt from OpenMontage Rule Zero. Do not apply both production systems to the same film.
