# Six English science pilots

This is an editorial experiment. All entries remain on HOLD. No job publishes,
schedules, or accesses an account. The matrix on the experiment branch is
for diagnostic artifacts, including any held drafts. Use the original CineCode
Quick skill at the pinned submodule revision for creative review.

## Reproduce from the repository root

Use Node 22+, Python 3.12, FFmpeg including ffprobe and Chrome. For narration
use the same CPU torch, espeak-ng phonemizer and Kokoro packages as English
pilot CI. The first model download requires network access. No paid services.

```sh
git submodule update --init --recursive
node --test studio/pilots/test.mjs
node studio/pilots/lab.mjs all list
node studio/pilots/lab.mjs A list
node studio/pilots/lab.mjs orbit stills
# Review productions/science-orbit/review/stills-1.jpg and card.json
python -m pip install --index-url https://download.pytorch.org/whl/cpu torch==2.6.0
python -m pip install -r studio/requirements-voice.txt
node studio/pilots/lab.mjs orbit voice
node studio/pilots/lab.mjs orbit draft
node studio/pilots/lab.mjs orbit qc
```

Select all, A/B/C or a single ID. Skip voice only for a deliberately
unvoiced technical study. Voice failures stop CI. The provisional Michael
input passes through the same native close/dry treatment. English.srt
uses measured phrases. Compare the recorded cue to the on-screen line,
which stays up throughout its beat. Preserve an existing workspace before
a revision. Use a fresh checkout for a clean run. Native make.py decides
whether a diagnostic cut can be delivered. Inspect the native log and QC
sheet even when the stream checks succeed. A failed step in batch mode
stops that invocation. The CI matrix isolates each pilot.

## Director cards

Read briefs.json as ten timed shots per film. Each label marks the visual
focus and each beat supplies the English spoken line. Cuts are in seconds.
Review the first two seconds without audio and the explanation at phone size.
All art is original Canvas geometry inside the pinned Quick starter. Sound
is an original procedural room or air bed plus contact and movement cues.
No music or external clips. Labels and progress strips share safe margins.

| Film | Visual test | Check before accepting |
| --- | --- | --- |
| orbit | Pink donut trails around a sea-green globe | White tangent and red inward vector stay distinct. Illustration only, no real launch claim. |
| feather | Brass hammer races a cyan plume on slate | Both reach the ground together. Time stretched for explanation. |
| wing | Gold wake turns under an ivory airfoil | Airflow direction and red lift arrow refer to different objects. |
| chute | Top-down circular areas and a separate force comparison | Radius scales by square root of two. Force lengths compare fixed conditions. |
| sky | Solar beam becomes oblique above a curved horizon | Blue dots indicate scattering, not measured particle trajectories. |
| moon | Vermilion mark turns toward Earth | The object rotates once per orbit. View omits libration. |

## Review and comparison

review.json maps numbered lines to evidence in the corresponding NASA URL.
Fiction includes jokes, framing and visual directions. Review the source
and assumptions manually after any change. The digest covers the script,
URL, shot list and review record excluding the digest itself. It detects
drift, not truth or future link availability. If evidence is missing or
inaccessible, hold the cut. Prior-title protection covers the recorded
list and this batch. Extend the list after publication. Check semantic
similarity manually against the channel before approving.

Inspect the native hook, action, repeat, brightness, text and audio reports.
Check the voiced mix on headphones and a phone. Require rights review,
independent viewer notes and explicit owner approval before the native
final command in the individual project. Then run the final-qc stage for
1080×1920 at 24 fps. Approval and scheduling are external manual decisions.
No automated step clears HOLD.

manifest.csv is a suggested counterbalanced order. Keep publication times
and any results in private copies outside Git. Capture cumulative metrics
at exactly 24 and 72 hours from each publication. Use comparable time slots.
Average percentage may exceed 100. Use subscriber gains attributed to
the video. Leave unavailable rows empty and enter zero only when observed.

```sh
node studio/pilots/measure.mjs /path/to/private.csv
```

Read each age separately. Compare the two pilots within a format first.
Topic and visual treatment vary together here. Repeat a promising subject
with one change at a time before inferring a design effect.
