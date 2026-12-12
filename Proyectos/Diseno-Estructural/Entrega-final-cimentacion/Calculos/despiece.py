# -*- coding: utf-8 -*-
"""Despiece y cantidades de acero de la cimentacion."""
import json
import math
from collections import OrderedDict

import vigas_amarre as VA

R = json.load(open('resultados.json'))
MASA = {3: 0.560, 4: 0.994, 5: 1.552, 6: 2.235, 7: 3.042, 8: 3.973, 9: 5.060}
GANCHO_Z = 0.25          # extension del gancho de 90 de la parrilla (>= 12 db = 0.229 m)
GANCHO_VA = 0.30         # gancho de 90 de las barras No. 8 (12 db = 0.305 -> 0.30 + doblez)
L_COM = 12.0


def zapatas():
    out = OrderedDict()
    for t, z in R['zapatas'].items():
        e = z['env']
        L = round(z['B'] - 2 * 0.075 + 2 * GANCHO_Z, 2)
        nb = e['nb']
        n_z = len(z['cols'])
        n_tot = 2 * nb * n_z
        out[t] = dict(tipo=t, B=z['B'], h=z['h'], nb=nb, s=e['s'], L=L, n_por_zapata=2 * nb, n_z=n_z,
                      n_tot=n_tot, kg=n_tot * L * MASA[6], conc=z['B'] ** 2 * z['h'] * n_z)
    return out


def vigas():
    V = VA.disenar(R)
    an = VA.anclajes()
    lt_inf = math.ceil(an['lt_inf'] * 20) / 20      # 1.80
    lt_sup = math.ceil(an['lt_sup'] * 20) / 20      # 2.35
    lin = OrderedDict()
    for k, v in V.items():
        lin.setdefault(v['linea'], []).append(v)
    out = OrderedDict()
    cols = R['columnas']
    for nombre, tramos in lin.items():
        tipo = tramos[0]['tipo']
        n = tramos[0]['n']
        c0, c1 = cols[tramos[0]['i']], cols[tramos[-1]['j']]
        Lej = sum(t['L'] for t in tramos)
        Ldes = Lej + c0['bc'] / 2 + c1['bc'] / 2 - 2 * 0.05 + 2 * GANCHO_VA
        nl_inf = max(math.ceil((Ldes - L_COM) / (L_COM - lt_inf)), 0)
        nl_sup = max(math.ceil((Ldes - L_COM) / (L_COM - lt_sup)), 0)
        Linf = round(Ldes + nl_inf * lt_inf, 2)      # longitudes de corte al centimetro
        Lsup = round(Ldes + nl_sup * lt_sup, 2)
        long_kg = n * (Linf + Lsup) * MASA[8]
        piel_kg = 2 * round(Ldes - 2 * GANCHO_VA + 2 * 0.15, 2) * MASA[4]
        est = []
        n_est = 0
        for t in tramos:
            n_conf = 2 * (math.floor((1.60 - 0.05) / t['s1'] + 1e-9) + 1)
            lc = t['ln'] - 2 * 1.60
            n_cen = max(math.ceil(lc / t['s2'] - 1e-9) - 1, 0)
            est.append(dict(tramo='%s-%s' % (t['i'], t['j']), ln=t['ln'], s1=t['s1'], s2=t['s2'], n_conf=n_conf,
                            n_cen=n_cen, n=n_conf + n_cen))
            n_est += n_conf + n_cen
        L_est = 2 * ((0.50 - 2 * 0.05) + (0.80 - 2 * 0.05)) + 2 * 0.10 + 0.05
        out[nombre] = dict(tipo=tipo, n=n, Lej=Lej, Ldes=Ldes, nl_inf=nl_inf, nl_sup=nl_sup, Linf=Linf, Lsup=Lsup,
                           lt_inf=lt_inf, lt_sup=lt_sup, long_kg=long_kg, piel_kg=piel_kg, est=est, n_est=n_est,
                           L_est=L_est, est_kg=n_est * L_est * MASA[4],
                           conc=sum(t['ln'] for t in tramos) * 0.50 * 0.80)
    return out


if __name__ == '__main__':
    Zs = zapatas()
    tot = 0
    for t, z in Zs.items():
        print(t, z)
        tot += z['kg']
    Vs = vigas()
    for k, v in Vs.items():
        print(k, {a: (round(b, 2) if isinstance(b, float) else b) for a, b in v.items() if a != 'est'})
        tot += v['long_kg'] + v['piel_kg'] + v['est_kg']
    print('acero total cimentacion %.0f kg; con 10%% %.0f kg' % (tot, tot * 1.1))
    print('concreto zapatas %.2f m3, vigas %.2f m3' % (sum(z['conc'] for z in Zs.values()), sum(v['conc'] for v in Vs.values())))
