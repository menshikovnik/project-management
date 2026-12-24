"""Запуск без внешних зависимостей. Разделитель CSV — точка с запятой."""
import csv
from pathlib import Path
from math import ceil
root = Path(__file__).resolve().parent
def read(name):
    with (root / (name+'.csv')).open(encoding='utf-8-sig') as f:
        return list(csv.reader(f, delimiter=';'))[1:]
def count(s):
    return len(s.split('|')) if s else 0
cos = read('cosmic')
uc = read('ucp')
factors = read('ucp-factors')
hours = read('expert-estimates')
ids = [f'{i:02}' for i in range(1,13)]
assert [r[0] for r in uc] == [r[0] for r in hours] == ids
assert set(r[0] for r in cos)==set(ids)
assert len(factors)==21 and all(0<=int(r[3])<=5 for r in factors)
def factor(prefix):
    return sum(float(w)*int(v) for code,_,w,v,_ in factors if code.startswith(prefix))
tcf = .6+.01*factor('T')
ecf = 1.4-.03*factor('E')
def weight(n):
    return 5 if n<=3 else 10 if n<=7 else 15
def calc(skip=()):
    moves = [sum(count(r[j]) for r in cos if r[0] not in skip) for j in range(2,6)]
    uucw = sum(weight(count(s)) for i,s in uc if i not in skip)
    points = (uucw+6)*tcf*ecf
    components = [sum(int(r[j]) for r in hours if r[0] not in skip) for j in range(1,4)]
    base = sum(components)+160
    return moves,uucw,points,components,base
if __name__=='__main__':
    print('TCF, ECF',round(tcf,4),round(ecf,4))
    for skip in [(),('08','10')]:
        m,w,u,c,b = calc(skip)
        print('Исключены',skip,'E X R W',m,'CFP',sum(m),'UUCW',w,'UCP',round(u,5))
        print('Часы UCP', [round(u*n,2) for n in (16,20,24)])
        print('Сценарии',c,'с общими работами',b,'недель',ceil(b/60),ceil(u*20/60))

def review(skip=()):
    checks = read('review')
    assert [r[0] for r in checks] == ids
    rows = []
    for (i, ui, data, tests, _), (_, control, reason) in zip(hours, checks):
        if i in skip:
            continue
        first = int(ui) + int(data) + int(tests)
        second = int(control)
        rows.append(('UC'+i, first, second, (first+second)/2, reason))
    return rows

if __name__ == '__main__':
    for skip in [(), ('08','10')]:
        result = review(skip)
        print('Сводная оценка', skip, [sum(r[j] for r in result)+160 for j in (1,2,3)])

def consensus(skip=()):
    records = read('consensus')
    expected = review()
    assert [r[0] for r in records] == [r[0] for r in expected] + ['Общие']
    for row, (code, a, b, mean, _) in zip(records, expected):
        assert tuple(map(int, row[2:6])) == (a, b, abs(a-b), mean), code
    assert list(map(int, records[-1][2:6])) == [160,160,0,160]
    return tuple(sum(int(r[j]) for r in records if r[0] not in {'UC'+i for i in skip})
                 for j in (2,3,5))

if __name__ == '__main__':
    for skip in [(), ('08','10')]:
        print('Николай, Давид, согласовано', skip, consensus(skip))
