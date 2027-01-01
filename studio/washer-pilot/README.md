# How Does a Washing Machine Stay Balanced?

**HOLD for owner review.** No posting or scheduling entry point. One English working-principle Short. Use the approved project only for preview, never for a full-size export from these preview plates.

## Provenance and scope

[The dated engine master and description](https://github.com/ashina61/neosaniye/tree/ae43294c97daed30000493f5adeef2717fc0d0d7/productions/ns-en-2027-01-01) identify the reference. Its actual streams are 44.75 seconds, 1080×1920 and 24 fps. Its opening contrasts a straight piston stroke with wheel rotation. Here one wet towel makes the cabinet move, the cutaway exposes the load and suspension, then the glass illustrates the result. No frames or audio were borrowed from the piston film.

[The original drawing guide](https://github.com/ashina61/neosaniye/blob/ae43294c97daed30000493f5adeef2717fc0d0d7/art/studio3d/GUIDE.md) documents the piston typography, tag, one leader, progress bar and Kokoro am_michael at 1.06. The original editable engine timeline and exact mastering chain were not located. This project adapts the existing channel drawings and soundtrack. The only production engine here is the pinned CineCode Quick kit. The Blender shots below are already-rendered inputs. There is no automatic fallback or publishing workflow.

| Input | Pinned source and use |
| --- | --- |
| [Channel 3D plates](https://github.com/ashina61/neosaniye/tree/18c3ad3c67863598b5c135219b2b5ecf036c7737) | Git blob 77c6f488fd3df676fcd51d9980f577478f49b288. A 432×768 preview every other frame. Restore source time with two 24 fps ticks per plate. Camera movement and cloth are 12 distinct frames/s. |
| [Matching camera](https://github.com/ashina61/neosaniye/tree/111e7a1ccfc1a7c32fe32e0b2c681ab408c6e329/art/studio3d/films/washer) | Use its anchor map, including the heavy-side marker, with this take. Newer camera coordinates would point at the wrong parts. |
| [Narration and effects](https://github.com/ashina61/neosaniye/tree/ae43294c97daed30000493f5adeef2717fc0d0d7/art/studio3d) | Existing channel take, US English, 12 groups with 100 ms gaps. Original high-pass, saturation and ducked motor, cloth, cabinet and panel cues. No music. The Quick music bus contains only the empty page score. |
| Channel marks | Same revision, art/example. Layout adapted from overlay.py and edit.py for native canvas at draft resolution. DejaVu Sans Bold is a system font. |

Read the original [source ledger](https://github.com/ashina61/neosaniye/blob/ae43294c97daed30000493f5adeef2717fc0d0d7/art/studio3d/films/washer/SOURCES.md). [Whirlpool](https://producthelp.whirlpool.com/%40api/deki/pages/16429/pdf/Washer%2BWalking%2Band%252For%2BVibrating%2B-%2BFront%2BLoad%2BWasher.pdf) covers walking and installation. [Samsung](https://www.samsung.com/uk/support/home-appliances/what-to-do-if-your-washing-machine-is-not-spinning/) covers unbalanced loads and spin control. [Experimental work](https://pmc.ncbi.nlm.nih.gov/articles/PMC3267187/) covers detection before high-speed spin. [Suspension and counterweight details](https://www.ifixit.com/Troubleshooting/Washing_Machine/Shaking/500571) vary by machine. This is a slowed illustration. The speed comparison assumes fixed eccentric mass and offset. Perfect cancellation is an idealization, so the picture says “largely.” The glass illustrates reduced vibration and is not a test or an instruction. A single towel is one possible cause.

## Run from a fresh checkout

Use Node 22+, Python 3.12, NumPy, Pillow, FFmpeg, ffprobe, DejaVu Sans Bold and Chrome. Only fetch the listed project assets from the authorized channel repository. Keep the artwork revisions pinned. They include Python modules loaded during preparation. Inspect them before running. No credentials, model downloads or paid API needed beyond normal repository read access.

```sh
git submodule update --init --recursive
git fetch --no-tags --depth=1 origin 18c3ad3c67863598b5c135219b2b5ecf036c7737 111e7a1ccfc1a7c32fe32e0b2c681ab408c6e329 ae43294c97daed30000493f5adeef2717fc0d0d7
python3 studio/washer-pilot/prepare.py
python3 -m unittest discover -s studio/washer-pilot -v
node --check studio/washer-pilot/washer.js
node --test studio/washer-pilot/test_graphics.mjs
cd productions/washer
python3 tools/make.py stills --at 0.5,6.8,13.6,18.9,24.4,35,41,45.6
# Inspect the sheet before moving on.
python3 tools/make.py draft --workers 1
python3 ../../studio/washer-pilot/check.py renders/draft-v1.mp4
```

Where browser policy disallows file URLs, use a loopback-only static source for this project's HTML and frames per the channel guide. The render uses local images and the kit's unmodified tools. Preserve any existing draft and use a fresh worktree for revisions.

## Review

The source is 1,072 ticks. The revised cut adds 34 ticks of the result at the end, keeping all original speech times. The spoken script ends at 43.916 s. At the damper close-up, the foley starts 50 ms earlier and sits 4 dB lower. A short 1.1 dB level ride softens the same spoken phrase. English.srt carries the exact recorded lines and times. The visible cards summarize the mechanical point as in the reference. Check the native report and watch the camera settle on the glass. The independent decoded check verifies the actual streams, cue matches, master and speech alignment. Its output is review/decoded.json. Passing these tests leaves publication on HOLD.

Suggested title: **How Does a Washing Machine Stay Balanced?**

Alternate: **Why Does a Washer Shake Before It Spins?**

Cover: freeze the open cabinet at 7 s, with the steel basket and spring visible. Use “Inside the drum” above it. Alternate: use the wet bundle at 11 s with “One heavy side”. Check lettering at phone size.

A final requires human approval, fresh full-resolution artwork at every tick with matching anchors, a new native project and another QC pass. Do not upscale the review cut.
