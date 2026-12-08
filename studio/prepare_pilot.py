#!/usr/bin/env python3
"""Prepare an isolated native CineCode Quick film. Never edit the pinned kit."""
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT / "cinecode"
FILM = ROOT / "productions" / "moon-phases"
PILOT = ROOT / "studio" / "pilot"
def main():
    if not (KIT / "SKILL.md").is_file():
        raise SystemExit("Run git submodule update --init --recursive first")
    if FILM.exists():
        raise SystemExit(f"Refusing to overwrite an existing film: {FILM}")
    FILM.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([sys.executable, str(KIT / "scripts" / "init_film.py"), str(FILM),
                    "--quick", "--title", "Why the Moon Changes Shape"], cwd=ROOT, check=True)
    html = FILM / "film.html"
    source = html.read_text(encoding="utf-8")
    for old, new in [
        ("const TITLE = 'Untitled';", "const TITLE = 'Why the Moon Changes Shape';"),
        ("const DURATION = 8;", "const DURATION = 36;"),
        ("const TYPE = {\n  lang: 'tr',", "const TYPE = {\n  lang: 'en',"),
        ("const PALETTE = { ...LOOK.palette };", "const PALETTE = {bg:'#172838',ink:'#eee1c6',accent:'#e2aa58',dim:'#4e7990'};")
    ]:
        if source.count(old) != 1:
            raise SystemExit(f"Upstream template marker changed: {old}")
        source = source.replace(old, new, 1)
    start = source.index("const CUES =")
    end = source.index("// ============================== HELPERS (picture)", start)
    source = source[:start] + (PILOT / "scenes.js").read_text(encoding="utf-8") + "\n" + source[end:]
    marker = "ctx.save(); sc.draw(ctx, clamp((t - sc.from) / (sc.to - sc.from)), t, S); ctx.restore();"
    if source.count(marker) != 1:
        raise SystemExit("Upstream drawScene marker changed")
    source = source.replace(marker, marker + " nsCaption(ctx, t, S);", 1)
    html.write_text(source, encoding="utf-8")
    for name in ("STATE.md", "SOURCES.md"):
        shutil.copyfile(PILOT / name, FILM / name)
    print(FILM)
if __name__ == "__main__":
    main()
