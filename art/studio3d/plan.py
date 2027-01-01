"""Split a render request into parallel jobs: film, total, jobs, scale, samples, step.
Each job takes every Nth frame, so heavy and light shots are shared out evenly."""
import json, re, sys
r = json.load(open(sys.argv[1])); assert re.fullmatch(r'[a-z0-9_-]+', r['film'])
s, n = int(r.get('step', 1)), int(r.get('jobs', 19))
print('jobs='+json.dumps([dict(id=f'{i:02d}', film=r['film'], a=0, b=r['total']-1, scale=float(r.get('scale', 1)),
                               samples=int(r.get('samples', 14)), step=s*n, phase=s*i) for i in range(n)]))
