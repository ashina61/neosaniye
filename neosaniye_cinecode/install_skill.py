#!/usr/bin/env python3
"""Install the full upstream CineCode skill into an agent's normal discovery directory.

No scene generation, replacement render pipeline or TTS fallback is implemented here.
The upstream checkout and its original SKILL.md are the production system.
"""
import argparse
from pathlib import Path
from native import install, REV

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--agent",choices=["claude","codex","cursor"],required=True)
    args=ap.parse_args()
    folder={"claude":".claude","codex":".agents","cursor":".cursor"}[args.agent]
    path=Path.home()/folder/"skills"/"cinecode"
    kit=install(path)
    for rel in ("SKILL.md","AGENTS.md","references/film-mode.md","references/quick-mode.md",
                "scripts/init_film.py","scripts/make.py","scripts/tts.py","scripts/voice_treat.py",
                "scripts/direction.py","scripts/deal.py","scripts/asset_search.py","scripts/qc.py",
                "starter/scene.html","starter/looks.mjs","starter/camera.mjs"):
        if not (kit/rel).is_file():
            raise SystemExit(f"Incomplete upstream kit: {rel}")
    print(f"CineCode {REV} installed unchanged at {kit}")
    print("Open a new agent session and read SKILL.md. Do not run the legacy film pipeline.")
if __name__=="__main__":
    main()
