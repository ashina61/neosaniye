"""Native licensed sound sourcing, previously verified on CI; no old video or speech engine."""
import shutil, subprocess, sys
from pathlib import Path
from review import run

def prepare_effects():
    """Preflight actual CC0 media before any full-frame render."""
    import os, tempfile, zipfile, io, urllib.request, importlib.util
    from argparse import Namespace
    mirror = "https://github.com/Mcamento8/open-game-sfx-index.git"
    revision = "34bbe8b525b5ceff3804915ea745532af11f6055"
    packs = {
        "scifi": ("sci-fi-sounds", "6b296f9ecf-1677589334"),
        "interface": ("interface-sounds", "fa43c1dd4d-1677589452"),
        "impact": ("impact-sounds", "87b4ddecda-1677589768"),
        "digital": ("digital-audio", "216eac4753-1677590265"),
    }
    cache = Path("assets/kenney-cache").resolve()
    os.environ["CINECODE_SOUNDS_CACHE"] = str(cache)
    spec = importlib.util.spec_from_file_location("native_sounds", Path("tools/sounds.py").resolve())
    native = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(native)
    # Only request the four packs relevant to this film.
    native.PACKS = {k: native.PACKS[k] for k in packs}
    with tempfile.TemporaryDirectory() as tmp:
        clone = Path(tmp) / "mirror"
        try:
            run("git","init","--quiet",clone)
            run("git","-C",clone,"fetch","--depth=1",mirror,revision)
            run("git","-C",clone,"checkout","--quiet","--detach","FETCH_HEAD")
        except subprocess.CalledProcessError as exc:
            print(f"Mirror unavailable: {exc}; trying original Kenney archives", flush=True)
        for prefix,(slug,version) in packs.items():
            dest = cache / "kenney" / slug
            dest.mkdir(parents=True,exist_ok=True)
            src = clone / "audio" / slug
            for f in sorted(src.rglob("*")):
                if f.suffix.lower() in (".ogg",".wav") and not f.stem.lower().startswith("preview"):
                    shutil.copy2(f,dest/f.name)
            if not any(dest.glob("*.ogg")) and not any(dest.glob("*.wav")):
                url = f"https://kenney.nl/media/pages/assets/{slug}/{version}/kenney_{slug}.zip"
                try:
                    req=urllib.request.Request(url,headers={"User-Agent":"NeoSaniye/1.0"})
                    with urllib.request.urlopen(req,timeout=45) as response:
                        archive=response.read()
                    with zipfile.ZipFile(io.BytesIO(archive)) as z:
                        for item in z.namelist():
                            name=Path(item).name
                            if Path(name).suffix.lower() in (".ogg",".wav") and not name.lower().startswith("preview"):
                                (dest/name).write_bytes(z.read(item))
                except Exception as exc:
                    print(f"Pack {slug} unavailable: {exc}",flush=True)
    library=native.library(fetch=False)
    if len(library)<12:
        raise RuntimeError(f"Audio preflight: only {len(library)} licensed sound files; need 12")
    print(f"Audio preflight: {len(library)} CC0 assets available",flush=True)
    # Disable network lookups after preflight, without modifying upstream scripts.
    native.PACKS={k:v for k,v in native.PACKS.items() if any(x.startswith(k+"/") for x in library)}
    preferences=[("scifi",("engine","thruster")),("interface",("click",)),
                 ("digital",("tone","power")),("interface",("switch","click")),
                 ("impact",("metal","impact")),("interface",("click",)),
                 ("scifi",("thruster","engine")),("interface",("toggle","click")),
                 ("scifi",("engine","thruster")),("interface",("select","click")),
                 ("digital",("tone","power")),("interface",("confirmation","click"))]
    selected=[]; used=set()
    for pack,terms in preferences:
        candidates=[sid for sid in library if sid not in used and sid.startswith(pack+"/")]
        if not candidates:
            candidates=[sid for sid in library if sid not in used]
        sid=min(candidates,key=lambda x:(-sum(term in x.lower() for term in terms),x))
        native.get(Namespace(id=sid,dest="assets/sound",licenses="LICENSES.csv"))
        name=f"assets/sound/{sid.replace('/','-')}.wav"
        if not Path(name).is_file(): raise RuntimeError(f"Missing converted effect: {name}")
        used.add(sid)
        selected.append((sid,name))
    return selected

