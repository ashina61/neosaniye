#!/usr/bin/env python3
"""NeoSaniye's isolated CineCode adapter. No paid APIs or upload side effects."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

UPSTREAM = "https://github.com/sarpstar/cinecode.git"
REVISION = "c8a3e7552699360a2b0142c9620882af2069eedb"
ROOT = Path(__file__).resolve().parent

def run(*args, **kw):
    return subprocess.run([str(a) for a in args], check=True, **kw)

def install_kit(path):
    run("git", "init", "--quiet", path)
    run("git", "-C", path, "fetch", "--depth=1", UPSTREAM, REVISION)
    run("git", "-C", path, "checkout", "--quiet", "--detach", "FETCH_HEAD")

def require_tools():
    for tool in ("git", "node", "ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            raise SystemExit(f"Missing executable: {tool}")
    version = subprocess.check_output(["node", "--version"], text=True).strip()
    if int(version.lstrip("v").split(".")[0]) < 22:
        raise SystemExit("Node 22+ required")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    init = sub.add_parser("init", help="Create a new CineCode Quick film")
    init.add_argument("directory", type=Path)
    render = sub.add_parser("render", help="Render a self-contained CineCode HTML film")
    render.add_argument("source", type=Path)
    render.add_argument("output", type=Path)
    render.add_argument("--size", choices=["360x640", "540x960", "1080x1920"], default="1080x1920")
    render.add_argument("--workers", type=int, choices=[1,2,3,4], default=2)
    args = parser.parse_args()
    require_tools()
    if args.command == "render":
        source = args.source.resolve(strict=True)
        output = args.output.resolve()
        if output.suffix.lower() != ".mp4" or output.exists():
            parser.error("Output must be a new .mp4 file")
        output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="neo-cinecode-") as work:
        kit = Path(work) / "kit"
        install_kit(kit)
        if args.command == "init":
            dest = args.directory.resolve()
            if dest.exists():
                parser.error("Choose a new film directory")
            run("python3", kit / "scripts/init_film.py", dest, "--quick")
            return
        picture = Path(work) / "picture.mp4"
        audio = Path(work) / "audio.wav"
        staged = Path(work) / "final.mp4"
        w,h = args.size.split("x")
        capture = kit / "scripts/capture.mjs"
        opts = ["--url", source, "--params", f"w={w}&h={h}"]
        run("node", capture, *opts, "--probe")
        run("node", capture, *opts, "--video", picture, "--audio", audio,
            "--format", "jpeg", "--quality", "0.92", "--workers", args.workers)
        run("ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-i", picture, "-i", audio,
            "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-af",
            "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k",
            "-movflags", "+faststart", "-shortest", staged)
        info = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_streams",
            "-show_format", "-of", "json", str(staged)], text=True))
        videos = [s for s in info["streams"] if s["codec_type"] == "video"]
        audios = [s for s in info["streams"] if s["codec_type"] == "audio"]
        if not videos or not audios or (videos[0]["width"], videos[0]["height"]) != (int(w), int(h)):
            raise RuntimeError("Render failed stream/dimension validation")
        if float(info["format"]["duration"]) <= 0:
            raise RuntimeError("Empty render")
        # Publish the local result only after validation; never upload to YouTube.
        with output.open("xb") as f, staged.open("rb") as s:
            shutil.copyfileobj(s, f)
        print(json.dumps({"engine": "cinecode", "revision": REVISION, "file": str(output),
            "width": int(w), "height": int(h), "duration": float(info["format"]["duration"])}, indent=2))

if __name__ == "__main__":
    main()
