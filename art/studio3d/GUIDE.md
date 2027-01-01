# NeoSaniye 3D drawing guide

The piston Short had the right format and flat drawings. This kit keeps the format
(logo, tag, two-line title, leader line with one part label, progress bar, Kokoro
am_michael at 1.06) and replaces the drawing with a lit, physical, moving model.

| File | What it holds |
|---|---|
| `ns3d.py` | scene set-up, materials, lights, part builders, camera, label projection |
| `overlay.py` | lettering, grade, leader lines, progress bar |
| `brand/logo-mark.png` | the channel's own logo, white to cyan (0, 245, 255). Never recolour it |
| `music.py` | original quiet score. Moods: curious, tense, hope, calm |
| `foley.py` | synthesized effects, speech ducking, loudness |
| `narrate.py` | the channel's Kokoro voice and line timings |
| `run.py` | shot table, label anchors, stills, frames |
| `finish.py` | plates + lettering + sound → the 1080x1920 file |
| `films/washer/` | a complete film to copy the structure from, not the script |

## Make a new film

1. Write the narration first (110 to 125 words, one claim per line) and check every claim at a source. Save it as `films/NAME/lines.txt` and run `narrate.py NAME`: it writes `narration.wav` and `timing.json`.
2. `model.py`: build the machine from `ns3d` parts. Look up real proportions before modelling. 1 unit = 10 cm.
3. `scene.py`: one shot per beat, cut on the narration. `build(shot, frames, samples, scale)` returns the scene, a frame setter and the label anchors.
4. `edit.py`: one card per beat. `sound.py`: the cue sheet, and `mood(S)`: which music mood starts at which shot.
5. `python run.py NAME anchors`, then `python run.py NAME stills sheet.png`. Fix the drawing here, while a frame costs seconds.
6. Set `render-request.json` to `scale .4, samples 10, step 2` and push: a moving draft. Watch it with sound.
7. Set `scale 1, samples 14, step 1` (32 samples look the same after denoising and take three times as long), `total` from the plan, and push. The render workflow splits the film over 19 free runners and leaves `plates.mp4` on the branch `render/NAME`.
8. `python finish.py NAME plates.mp4 productions/SLUG/NAME_1080x1920.mp4 films/NAME/narration.wav`, then the checks in `art/DAILY.md`.

Needs Python 3.13, `bpy==5.2.6`, numpy, pillow and ffmpeg. Everything is free and runs on CPU.

## What makes a drawing good here

- **Real object first.** Open on the thing a viewer owns, doing something odd. Then open it up.
- **Every edge is rounded.** `rbox` and `revolve` bevel by default. A hard edge reads as clip art.
- **No plain surface.** Each material has uneven roughness and a fine bump. Steel is brushed, drums have real holes, cloth has loops.
- **One colour for cuts.** Sawn edges are always gold (`cutface`). Force is always red. Accents are teal. Nothing else is saturated except the thing to watch.
- **Three lights.** Warm key high and to one side, cool rim from behind, weak fill. Add a light inside anything hollow. `window_light` gives a plain wall depth.
- **Move the part, not the picture.** The mechanism moves for the reason the voice gives. Springs stretch between their real ends. Camera moves are slow and only support.
- **Let physics do cloth, rope and liquid.** Solve them once, save the result (`films/washer/sim.py`), replay it.
- **Change distance and side.** No two neighbouring shots share the same framing, except a deliberate before and after.
- **Fill the height.** Subject between y 450 and y 1600. Titles sit above, labels end at y 1540, and the app covers the rest.
- **Close the loop.** The last shot answers the first one with the same object.

## Gate before the full render

Look at the stills sheet at phone size and answer yes to all:

1. Would someone name the object without the title?
2. Is the part being named the brightest or most colourful thing in the frame?
3. Does each leader line end on its part, at the start, middle and end of the shot?
4. Is nothing cut through, floating or passing through something else?
5. Do at least eight shots differ in distance or side?
6. Is no text over a bright surface?
7. Do the words on screen agree with the voice, and with the source?

Music stays at about 18 dB under the voice and carries no licence: `music.py` composes it note by note. Change `seed`, `bpm` and the moods per film so two films never share a track.

Then watch the moving draft once without sound (is it still clear?) and once without looking (does the voice stand alone?).

## Relation to CineCode

`CLAUDE.md` still names CineCode as the production authority for films. This kit does not use it: the
frames come from Blender and the edit from `finish.py`. The owner saw and approved the look of the washer film made this
way on 2 January 2027; changing `CLAUDE.md` itself is the owner's decision.

## Limits

The workflow renders only. It holds no YouTube secrets and never publishes. Rendering is not
approval: scheduling follows `art/DAILY.md` and the owner's word. Work on `neosaniye/visual-system-3d` or a
`neosaniye/film-NAME` branch. Do not merge to `main`, a push there starts the old publisher.
