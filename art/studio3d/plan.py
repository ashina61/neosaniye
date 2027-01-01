"""Split a render request into parallel jobs. request: film, total, jobs, scale, samples, step, only (optional [[a,b],...])."""
import json, re, sys
r = json.load(open(sys.argv[1]))
assert re.fullmatch(r'[a-z0-9_-]+', r['film'])
spans = r.get('only') or [[0, r['total']-1]]
fr = [f for a, b in spans for f in range(a, b+1) if f % r.get('step', 1) == 0]
n = min(r.get('jobs', 20), len(fr)); out = []
for i in range(n):
    c = fr[len(fr)*i//n:len(fr)*(i+1)//n]
    # a chunk may cross a gap between spans: cut it there
    runs = [[c[0], c[0]]]
    for f in c[1:]:
        if f-runs[-1][1] > r.get('step', 1): runs.append([f, f])
        else: runs[-1][1] = f
    for k, (a, b) in enumerate(runs):
        out.append(dict(id=f'{i:02d}-{k}', film=r['film'], a=a, b=b, scale=float(r.get('scale', 1)), samples=int(r.get('samples', 24)), step=int(r.get('step', 1))))
print('jobs='+json.dumps(out))
