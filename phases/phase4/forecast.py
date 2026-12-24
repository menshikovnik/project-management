"""Две оценки длительности подготовки плана. Стандартная библиотека Python."""
import csv, random, json, math
from pathlib import Path
from collections import Counter
root=Path(__file__).resolve().parent
def read(name):
    with (root/name).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f,delimiter=';'))
hist=read('history.csv')
tasks=read('estimates.csv')
tri=[tuple(int(t[k]) for k in ('low','mode','high')) for t in tasks]
assert all(0<a<=m<=b for a,m,b in tri)
assert all(set(t['after'].split()) <= {v['id'] for v in tasks[:i]} for i,t in enumerate(tasks))
def simulate(rows,by_time,n=100000):
    rng=random.Random(421+int(by_time))
    samples=[int(r['minutes' if by_time else 'completed']) for r in rows]
    assert min(samples)>=0 and max(samples)>0
    freq=Counter()
    for _ in range(n):
        left=sum(rng.triangular(a,b,m) for a,m,b in tri) if by_time else len(tasks)
        week=0
        while left>0:
            left-=rng.choice(samples)
            week+=1
        freq[week]+=1
    cumulative={i:sum(freq[j] for j in range(1,i+1))/n for i in range(1,max(freq)+1)}
    return dict(weeks=dict(sorted(freq.items())),cdf=cumulative,
                quantiles=[next(i for i,v in cumulative.items() if v>=q) for q in (.5,.8,.9)])
if __name__=='__main__':
    result={name:[simulate(rows,b) for b in (False,True)] for name,rows in
            [('base',hist),('full_week',hist[:1])]}
    print(json.dumps(result,indent=2))
    (root/'forecast.json').write_text(json.dumps(result,indent=2)+'\n')
