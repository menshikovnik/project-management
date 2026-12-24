"""Последовательная схема построения расписания с возобновляемыми ресурсами."""
import csv,random,statistics,json
from pathlib import Path
from datetime import date,timedelta
from collections import Counter
root=Path(__file__).resolve().parent
def read(p):
    with p.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f,delimiter=';'))
def write(name,rows):
    with (root/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter=';',lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
data=read(root/'tasks.csv')
I=[r['id'] for r in data]
assert len(I)==len(set(I))
pred={r['id']:set(r['after'].split()) for r in data}
assert all(pred[i]<=set(I[:j]) for j,i in enumerate(I)), 'Нужен топологический порядок'
succ={i:{j for j in I if i in pred[j]} for i in I}
roles=['server','ui','qa']
h={r['id']:[int(r[k]) for k in roles] for r in data}
assert all(min(v)>=0 and max(v)>0 for v in h.values())
dur={i:(max(h[i])+7)//8 for i in I}
mask={i:sum(1<<j for j,v in enumerate(h[i]) if v) for i in I}
need={i:sum(v>0 for v in h[i]) for i in I}
totals=Counter()
for r in data: totals[r['source']]+=sum(h[r['id']])
assert totals=={r['Код']:int(r['Согласовано, ч']) for r in read(root.parent/'phase3/consensus.csv')}
es,ef,ls,lf={},{},{},{}
for i in I:
    es[i]=max((ef[j] for j in pred[i]),default=0)
    ef[i]=es[i]+dur[i]
cp=max(ef.values())
for i in reversed(I):
    lf[i]=min((ls[j] for j in succ[i]),default=cp)
    ls[i]=lf[i]-dur[i]
names='SLK FREE LST LFT LSTLFT GRPW LPT MIS GRD GRWC GCRWC ROT'.split()
def keys(i):
    return [ls[i]-es[i],min((es[j] for j in succ[i]),default=cp)-ef[i],
            ls[i],lf[i],ls[i]+lf[i],-dur[i]-sum(dur[j] for j in succ[i]),
            -dur[i],-len(succ[i]),-dur[i]*need[i],-need[i],
            -need[i]-sum(need[j] for j in succ[i]),-need[i]/dur[i]]
def schedule(order):
    busy=[0]*sum(dur.values())
    start,end={},{}
    seq=[]
    while order:
        i=next(i for i in order if pred[i]<=end.keys())
        order.remove(i)
        seq.append(i)
        a=max((end[j] for j in pred[i]),default=0)
        while True:
            conflict=next((k for k in range(a,a+dur[i]) if mask[i]&busy[k]),None)
            if conflict is None:break
            a=conflict+1
        start[i],end[i]=a,a+dur[i]
        for k in range(a,end[i]):busy[k]|=mask[i]
    return max(end.values()),start,end,seq
def verify(s):
    length,start,end,seq=s
    assert set(seq)==set(I) and length==max(end.values())
    for i in I:
        assert end[i]-start[i]==dur[i] and start[i]>=0
        assert all(end[j]<=start[i] for j in pred[i])
        for j in I:
            if i!=j and mask[i]&mask[j]:
                assert end[i]<=start[j] or end[j]<=start[i]
def day(k):
    return (date(2027,1,11)+timedelta(days=k//5*7+k%5)).isoformat()
if __name__=='__main__':
    scores={i:keys(i) for i in I}
    trials={}
    for j,name in enumerate(names):
        trials[name]=schedule(sorted(I,key=lambda i:scores[i][j]))
    rng=random.Random(2027)
    for n in range(1000):
        trials[f'R{n+1:04}']=schedule(rng.sample(I,len(I)))
    for s in trials.values():verify(s)
    best=min(trials,key=lambda name:trials[name][0])
    length,start,end,seq=trials[best]
    write('trials.csv',[dict(rule=k,days=s[0],sequence=' '.join(s[3])) for k,s in trials.items()])
    write('schedule.csv',[dict(**r,days=dur[i],ES=es[i],EF=ef[i],LS=ls[i],LF=lf[i],
          SLK=ls[i]-es[i],FREE=keys(i)[1],start=start[i],end=end[i],first=day(start[i]),last=day(end[i]-1))
          for r in data for i in [r['id']]])
    stages=[]
    for group in dict.fromkeys(r['stage'] for r in data):
        ids=[r['id'] for r in data if r['stage']==group]
        a,b=min(start[i] for i in ids),max(end[i] for i in ids)
        stages.append([group,sum(sum(h[i]) for i in ids),day(a),day(b-1)])
    rand=[v[0] for v in list(trials.values())[12:]]
    loads=[sum(dur[i] for i in I if h[i][j]) for j in range(3)]
    result=dict(best=best,days=length,sequence=seq,cp=cp,loads=loads,stages=stages,
                rules={n:trials[n][0] for n in names},random=[min(rand),statistics.mean(rand),max(rand),rand.count(length)])
    print(result)
    (root/'summary.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
