"""Bind the existing provisional Kokoro / CineCode treatment to one reviewed pilot."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import prepare_narration as voice

if __name__ == "__main__":
    episodes = json.loads((HERE / "briefs.json").read_text())
    brief = next(b for b in episodes if b["id"] == sys.argv[1])
    voice.FILM = voice.ROOT / "productions" / ("science-" + brief["id"])
    voice.BEATS = [(start + 0.08, end - 0.05, [phrase])
                   for start, end, phrase in zip(brief["cuts"], brief["cuts"][1:], brief["beats"])]
    voice.main(duration_seconds=brief["cuts"][-1])
