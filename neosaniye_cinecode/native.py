#!/usr/bin/env python3
"""Install the full pinned CineCode kit and initialize native film projects."""
import argparse
from pathlib import Path
import subprocess
import sys
import tempfile

URL = "https://github.com/sarpstar/cinecode.git"
REV = "c8a3e7552699360a2b0142c9620882af2069eedb"
DEFAULT_KIT = Path.home() / ".cache" / "neosaniye" / ("cinecode-" + REV[:12])

def run(*args, **kwargs):
    return subprocess.run([str(x) for x in args], check=True, **kwargs)

def install(path):
    path = path.resolve()
    if path.exists():
        actual = subprocess.check_output(["git", "-C", str(path), "rev-parse", "HEAD"], text=True).strip()
        if actual != REV or not (path / "SKILL.md").is_file():
            raise SystemExit("Existing kit is not the pinned CineCode checkout; choose a new --kit path.")
        if subprocess.check_output(["git", "-C", str(path), "status", "--porcelain"], text=True).strip():
            raise SystemExit("Kit contains local changes; use a clean --kit path.")
        return path
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as work:
        stage = Path(work) / "kit"
        run("git", "init", "--quiet", stage)
        run("git", "-C", stage, "fetch", "--depth=1", URL, REV)
        run("git", "-C", stage, "checkout", "--quiet", "--detach", "FETCH_HEAD")
        stage.rename(path)
    return path

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--kit", type=Path, default=DEFAULT_KIT)
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("install")
    probe = sub.add_parser("probe")
    probe.add_argument("--software", action="store_true", help="Enable SwiftShader WebGL on trusted local scenes in headless CI")
    init = sub.add_parser("init")
    init.add_argument("directory", type=Path)
    init.add_argument("--title", required=True)
    init.add_argument("--quick", action="store_true")
    a = p.parse_args()
    kit = install(a.kit)
    if a.command == "probe":
        cmd = ["node", kit / "scripts/capture.mjs", "--url", kit / "starter/index.html", "--probe"]
        if a.software:
            cmd += ["--flags", "--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader"]
        run(*cmd)
    if a.command == "init":
        dest = a.directory.resolve()
        if dest.exists():
            p.error("Choose a new project directory; existing films are not overwritten.")
        cmd = [sys.executable, kit / "scripts/init_film.py", dest, "--title", a.title]
        if a.quick:
            cmd.append("--quick")
        run(*cmd)
        print(f"Authoring guide: {kit / 'SKILL.md'}")
        print(f"Project state: {dest / 'STATE.md'}")
    print(f"Full CineCode kit: {kit}")

if __name__ == "__main__":
    main()
