"""Validate the actual NeoSaniye upload, including both audio and video durations."""
import json
import pathlib
import subprocess
import sys


def validate(probe):
    streams = probe["streams"]
    video, = [s for s in streams if s["codec_type"] == "video"]
    audio, = [s for s in streams if s["codec_type"] == "audio"]
    if (video["width"], video["height"]) != (1080, 1920):
        raise ValueError("expected 1080x1920")
    lengths = [float(s["duration"]) for s in (probe["format"], video, audio)]
    if not all(35 <= n <= 45 for n in lengths) or max(lengths)-min(lengths) > .25:
        raise ValueError(f"expected 35-45s with matching audio and video, got {lengths}")
    return lengths[0]


def main(folder):
    video, = pathlib.Path(folder).glob("*_1080x1920.mp4")
    probe = subprocess.check_output(["ffprobe", "-v", "error", "-show_streams",
                                     "-show_format", "-of", "json", video])
    duration = validate(json.loads(probe))
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", video,
                    "-map", "0:v:0", "-map", "0:a:0", "-f", "null", "-"], check=True)
    print(f"{video.name} OK, {duration:.3f}s")


if __name__ == "__main__":
    main(sys.argv[1])
