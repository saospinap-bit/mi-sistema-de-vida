# -*- coding: utf-8 -*-
"""Reacciones en la base (NE+0.00) por patron de carga, modelo de la entrega 2."""
import json
import numpy as np
import modelo_e2 as M

EJES_X = {0.0: 'A', 6.35: 'B', 13.6: 'C', 22.0: 'D', 27.0: 'E'}
EJES_Y = {3.0: '4', 9.75: '3', 17.0: '2', 22.0: '1'}


def modelo():
    m = M.ModeloE2()
    for f, d in m.F.items():          # variante calibrada: columnas con zona rigida automatica
        if d['vertical']:
            d['oI'] = m._auto_off(f, d['I'])
            d['oJ'] = m._auto_off(f, d['J'])
    m.build()
    return m


def calcular():
    m = modelo()
    cs = m.casos()
    out = {}
    sec_col = {}
    for f, d in m.F.items():
        if d['vertical']:
            for j in (d['I'], d['J']):
                if j in m.restr:
                    sec_col[j] = d['sec']
    for k, C in cs.items():
        r = m.solve(C)
        R = m.reacciones(r)
        for j, v in R.items():
            x, y, _ = m.J[j]
            name = EJES_X[round(x, 2)] + '-' + EJES_Y[round(y, 2)]
            out.setdefault(name, dict(joint=str(j), x=float(x), y=float(y), sec=sec_col[j], casos={}))
            # fuerzas que la columna transmite a la cimentacion = -reaccion
            # guardo la reaccion tal cual (convencion SAP: F3 > 0 hacia arriba)
            out[name]['casos'][k] = [float(a) for a in v]
    return m, out


if __name__ == '__main__':
    m, out = calcular()
    json.dump(out, open('reacciones_e2.json', 'w'), indent=1)
    print('%-5s %-11s ' % ('col', 'seccion') + ' '.join('%9s' % k for k in ('D', 'L', 'Lr', 'G')) +
          '   | F1(Fx)  F2(Fy)  M2(Fx)  M1(Fy)  F3(Fx)  F3(Fy)')
    tot = np.zeros(6)
    for n in sorted(out, key=lambda s: (-out[s]['y'], out[s]['x'])):
        c = out[n]['casos']
        print('%-5s %-11s ' % (n, out[n]['sec']) + ' '.join('%9.1f' % c[k][2] for k in ('D', 'L', 'Lr', 'G')) +
              '   | %7.1f %7.1f %7.1f %7.1f %7.1f %7.1f' % (c['Fx'][0], c['Fy'][1], c['Fx'][4], c['Fy'][3], c['Fx'][2], c['Fy'][2]))
    for k in ('D', 'L', 'Lr', 'G', 'Fx', 'Fy'):
        s = sum(np.array(out[n]['casos'][k]) for n in out)
        print('suma %-3s F1=%9.1f F2=%9.1f F3=%9.1f' % (k, s[0], s[1], s[2]))
