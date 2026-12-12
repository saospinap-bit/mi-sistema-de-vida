# -*- coding: utf-8 -*-
"""Parser del formato de texto de SAP2000 (.$2k / .s2k)."""
import re
import shlex

F = "/projects/sandbox/work/modelo_e1.$2k"

_tok = re.compile(r'(\w[\w\-\.]*)=("([^"]*)"|\S+)')


def _num(v):
    try:
        if re.fullmatch(r'[-+]?\d+', v):
            return int(v)
        return float(v)
    except (ValueError, TypeError):
        return v


def load(path=F):
    tables = {}
    cur = None
    buf = ''
    with open(path, encoding='utf-8', errors='replace') as fh:
        lines = fh.read().splitlines()
    for raw in lines:
        line = raw.rstrip()
        if line.startswith('TABLE:'):
            m = re.search(r'"([^"]+)"', line)
            cur = m.group(1)
            tables.setdefault(cur, [])
            buf = ''
            continue
        if cur is None:
            continue
        if not line.strip():
            continue
        if line.strip().startswith('END TABLE DATA'):
            cur = None
            continue
        if line.endswith('_'):
            buf += line[:-1] + ' '
            continue
        line = buf + line
        buf = ''
        rec = {}
        for m in _tok.finditer(line):
            k = m.group(1)
            v = m.group(3) if m.group(3) is not None else m.group(2)
            rec[k] = _num(v)
        if rec:
            tables[cur].append(rec)
    return tables


if __name__ == '__main__':
    import sys
    T = load()
    for name in sys.argv[1:]:
        rows = T.get(name, [])
        print('##', name, len(rows))
        for r in rows[:60]:
            print('   ', r)
