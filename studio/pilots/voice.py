"""Bind the existing provisional Kokoro / CineCode treatment to one reviewed pilot."""
import json
from functools import partial
from timing import align
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import prepare_narration as voice

if __name__ == "__main__":
    episodes = json.loads((HERE / "briefs.json").read_text())
    brief = next(b for b in episodes if b["id"] == sys.argv[1])
    voice.FILM = voice.ROOT / "productions" / ("science-" + brief["id"])
    # Generate at natural speed with a per-shot ceiling, then fit measured takes.
    voice.BEATS = [(0.08, 3.93, [phrase]) for phrase in brief["beats"]]
    voice.BEATS[-1] = (0.08, 1.98, [brief["beats"][-1]])
    voice.main(duration_seconds=brief["cuts"][-1], align=partial(align, planned=brief["cuts"]))
