"""Submit the English NeoSaniye short to YouTube for its Istanbul publication date."""
import datetime as dt
import pathlib
import re
import sys
from zoneinfo import ZoneInfo

import yaml

# Do not shadow the standard library queue with bin/queue.py.
sys.path = [p for p in sys.path if pathlib.Path(p).resolve() != pathlib.Path(__file__).resolve().parent]
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "daily/lib"))
import youtube


def prepare(folder):
    spec = yaml.safe_load((folder/"spec.yaml").read_text())
    slug = folder.name
    if not re.fullmatch(r'ns-en-\d{4}-\d\d-\d\d', slug) or spec["slug"] != slug or spec["language"] != "en":
        raise ValueError("expected matching English dated slot")
    when = dt.datetime.combine(dt.date.fromisoformat(slug[6:]), dt.time(20), ZoneInfo("Europe/Istanbul"))
    if when <= dt.datetime.now(dt.timezone.utc):
        raise ValueError("Slot has passed. Do not backfill.")
    copy = spec["copy"]
    meta = youtube.build_metadata(copy["title"], copy["description"], copy["hashtags"], "private")
    meta["snippet"].update(defaultLanguage="en", defaultAudioLanguage="en")
    meta["status"]["publishAt"] = when.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    video, = folder.glob("*_1080x1920.mp4")
    return video, meta


if __name__ == "__main__":
    video, metadata = prepare(pathlib.Path(sys.argv[1]))
    print("YouTube publication slot", metadata["status"]["publishAt"], flush=True)
    if sys.argv[2] == "youtube":
        vid = youtube.upload(video, metadata)
        print("Scheduled https://youtube.com/shorts/" + vid)
    elif sys.argv[2] != "none":
        sys.exit("YouTube only")
