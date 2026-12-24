"""Полный перебор назначений. Порядок задач задан в README."""
from itertools import product
from pathlib import Path
import json

def solve(rows):
    if len(rows) != 8:
        raise ValueError('Нужно ровно восемь строк')
    for i, row in enumerate(rows, 1):
        if (len(row) != 3 or any(type(v) is not int for v in row)
                or row[0] <= 0 or any(not 1 <= v <= 5 for v in row[1:])):
            raise ValueError(f'Задача {i}. Нужны целые минуты > 0 и два балла от 1 до 5')
    options = []
    for x in product((0, 1), repeat=8):
        if x[0] == x[1] or x[2] == x[3]:
            continue
        n = sum(r[0]*b for r,b in zip(rows,x))
        d = sum(r[0] for r in rows) - n
        score = sum(r[0]*r[2-b] for r,b in zip(rows,x))
        options.append((abs(n-d), -score, x, n, d))
    return min(options)

if __name__ == '__main__':
    rows = json.loads(Path(__file__).with_name('input.json').read_text(encoding='utf8'))
    try:
        gap, neg, assignment, n, d = solve(rows)
    except ValueError as err:
        raise SystemExit(str(err))
    print('| № | Ответственный | Минуты | Интерес |\n|---|---|---:|---:|')
    for i,(r,b) in enumerate(zip(rows,assignment),1):
        print('|',i,'|',('Давид','Николай')[b],'|',r[0],'|',r[2-b],'|')
    print(f'\nНиколай {n} мин, Давид {d} мин. Разрыв {gap} мин. Взвешенная сумма {-neg}.')
