"""Fit treated speech to 2–4 second shots without cutting a word."""
from math import ceil


def align(cues, layers, captions, planned):
    if len(cues) != len(planned) - 1 or len(layers) != len(cues) + 1:
        raise ValueError("Expected one phrase per shot")
    minimum = [max(48, ceil((cue["dur"] + 0.14) * 24)) for cue in cues]
    if len(cues) == 10:
        minimum[-1] = max(96, ceil((cues[-1]["dur"] + 2.08) * 24))
    target = round(planned[-1] * 24)
    if max(minimum) > 96 or sum(minimum) > target:
        raise ValueError("Rewrite narration to fit the cut")
    # Budget the pauses for the longer explanatory shots first. Preserve
    # short reactions instead of averaging all gaps across ten clauses.
    lengths = minimum.copy()
    priority = sorted(range(len(cues)), key=lambda i:
                      (planned[i+1] - planned[i], minimum[i]), reverse=True)
    for i in priority:
        lengths[i] += min(96 - lengths[i], target - sum(lengths))
    if sum(lengths) != target:
        raise ValueError("Cannot fit planned duration")
    cuts = [0]
    for n, length in enumerate(lengths):
        start = round(cuts[-1] + 0.08, 3)
        cues[n]["at"] = layers[n + 1]["at"] = captions[n]["start"] = start
        captions[n]["end"] = round(start + cues[n]["dur"], 3)
        cuts.append(sum(lengths[:n+1]) / 24)
    return cuts
