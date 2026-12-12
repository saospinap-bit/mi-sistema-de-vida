# -*- coding: utf-8 -*-
"""Diseno definitivo de la cimentacion. Genera resultados.json para Excel, Word y planos."""
import json
import math
from collections import OrderedDict

import numpy as np

import cimentacion as Z

Z.VA_B, Z.VA_H = 0.50, 0.80
import amarre as A
A.B_VA, A.H_VA = Z.VA_B, Z.VA_H

HZ = 0.80
TIPOS = OrderedDict([
    ('Z1', dict(B=3.00, cols=['A-1', 'B-1', 'C-1', 'D-1', 'E-2'])),
    ('Z2', dict(B=3.30, cols=['A-2', 'A-3', 'E-3', 'A-4', 'E-4'])),
    ('Z3', dict(B=4.00, cols=['B-2', 'D-2', 'B-3', 'B-4', 'D-4'])),
    ('Z4', dict(B=4.20, cols=['C-2', 'C-3', 'D-3', 'C-4'])),
])
BARRA_Z = 6
EST = 3


def r3(x):
    return float(round(x, 3))


def disenar():
    cim = Z.Cimentacion()
    R = OrderedDict()
    R['parametros'] = dict(fc=Z.FC, fy=Z.FY, gc=Z.GC, gs=Z.GS, qadm=Z.QADM, qsis=Z.QSIS, Df=Z.DF, rec=Z.REC,
                           Aa=Z.AA, R=Z.R, cpD=Z.CP_D, cpL=Z.CP_L, hz=HZ, va_b=Z.VA_B, va_h=Z.VA_H)
    # ---------------- columnas: reacciones por patron y parrilla
    cols = OrderedDict()
    for n in sorted(cim.cols, key=lambda s: (-cim.cols[s]['y'], cim.cols[s]['x'])):
        c = cim.cols[n]
        cols[n] = dict(x=c['x'], y=c['y'], sec=c['sec'], bc=Z.lado_col(c['sec']),
                       reac={p: [r3(v) for v in c['casos'][p]] for p in Z.PAT},
                       grid={p: r3(cim.gridR[p][n]) for p in Z.PAT})
    R['columnas'] = cols
    # ---------------- zapatas
    zap = OrderedDict()
    for t, info in TIPOS.items():
        B = info['B']
        filas = []
        for n in info['cols']:
            bc = Z.lado_col(cim.cols[n]['sec'])
            Breq = cim.dimensionar(n, h=HZ)[0]
            q1, qmin, qH = cim.revisar(n, B, HZ)
            (pu, lab), (pumin, labmin) = cim.Pu_env(n)
            d = Z.disenar_zapata(B, HZ, bc, pu, barra=BARRA_Z)
            Wz, Wped, Ws, Wcp, Lcp = cim.pesos(n, B, HZ)
            PD = cim.P_col(n, {'D': 1}) + cim.P_grid(n, {'D': 1})
            PL = cim.P_col(n, {'L': 1}) + cim.P_grid(n, {'L': 1})
            filas.append(OrderedDict(col=n, sec=cim.cols[n]['sec'], bc=bc, Breq=Breq,
                                     PD=r3(PD), PL=r3(PL), PLr=r3(cim.P_col(n, {'Lr': 1})), PG=r3(cim.P_col(n, {'G': 1})),
                                     Wz=r3(Wz), Wped=r3(Wped), Ws=r3(Ws), Wcp=r3(Wcp), Lcp=r3(Lcp),
                                     q1=r3(q1[0]), q1c=q1[1], qmin=r3(qmin[0]), qminc=qmin[1], qH=r3(qH[0]), qHc=qH[1],
                                     Pu=r3(pu), Puc=lab, Pumin=r3(pumin), Puminc=labmin,
                                     dis={k: (float(v) if isinstance(v, float) else v) for k, v in d.items()}))
        # fila de control: la columna con mayor Pu
        crit = max(filas, key=lambda f: f['Pu'])
        bc_min = min(f['bc'] for f in filas)
        env = Z.disenar_zapata(B, HZ, bc_min, crit['Pu'], barra=BARRA_Z)
        zap[t] = dict(B=B, h=HZ, cols=info['cols'], filas=filas, crit=crit['col'], bc_env=bc_min,
                      Pu_env=crit['Pu'], env={k: (float(v) if isinstance(v, float) else v) for k, v in env.items()})
    R['zapatas'] = zap
    # ---------------- vigas de amarre
    D1 = A.demandas(cim, 0.2)
    D2 = A.demandas(cim, 0.4)
    AP = A.asentamiento_parrilla(cim)
    va = OrderedDict()
    for k, v in D1.items():
        nom, ni, nj = k
        Tu, Pu = A.axial(cim, ni, nj)
        a = AP[k]
        Msup = max(-v['Mmin'].min(), -a['Mmin'].min(), 0)     # traccion arriba
        Minf = max(v['Mmax'].max(), a['Mmax'].max(), 0)       # traccion abajo
        Vu_E = max(abs(v['Vmax']).max(), abs(v['Vmin']).max())
        Vu_2E = max(abs(D2[k]['Vmax']).max(), abs(D2[k]['Vmin']).max())
        Vu_as = max(abs(a['Vmax']).max(), abs(a['Vmin']).max())
        va[' '.join(k)] = dict(linea=nom, i=ni, j=nj, L=r3(v['L']), ln=r3(v['ln']), Tu=r3(Tu), Pu=r3(Pu),
                               MsupE=r3(-v['Mmin'].min()), MinfE=r3(v['Mmax'].max()),
                               MsupA=r3(-a['Mmin'].min()), MinfA=r3(a['Mmax'].max()),
                               Msup=r3(Msup), Minf=r3(Minf), VuE=r3(Vu_E), Vu2E=r3(Vu_2E), VuA=r3(Vu_as),
                               env=dict(xs=[r3(x) for x in v['xs']], Mmax=[r3(x) for x in v['Mmax']],
                                        Mmin=[r3(x) for x in v['Mmin']], Vmax=[r3(x) for x in v['Vmax']],
                                        Vmin=[r3(x) for x in v['Vmin']],
                                        AMmax=[r3(x) for x in a['Mmax']], AMmin=[r3(x) for x in a['Mmin']]))
    R['vigas'] = va
    return cim, R


def disenar_viga(R, barra=8, b=0.50, h=0.80):
    db, Ab = Z.BARRAS[barra]
    rec = 0.05
    d = h - rec - Z.BARRAS[EST][0] / 1000 - db / 2000
    fc, fy = Z.FC, Z.FY
    rho_min = max(0.25 * math.sqrt(fc) / fy, 1.4 / fy)
    out = OrderedDict()
    for k, v in R['vigas'].items():
        Tu = v['Tu']
        As_T = Tu / (0.9 * fy * 1000) / 2           # m2 por cara
        As_s = Z.As_flexion(v['Msup'], b, d) + As_T
        As_i = Z.As_flexion(v['Minf'], b, d) + As_T
        As_min = rho_min * b * d
        out[k] = dict(d=d, As_s=max(As_s, As_min), As_i=max(As_i, As_min), As_min=As_min,
                      As_T=As_T, rho_s=max(As_s, As_min) / (b * d))
    return out


if __name__ == '__main__':
    cim, R = disenar()
    json.dump(R, open('resultados.json', 'w'), indent=1, ensure_ascii=False)
    for t, z in R['zapatas'].items():
        print('%s  B=%.2f h=%.2f' % (t, z['B'], z['h']))
        for f in z['filas']:
            d = f['dis']
            print('   %-4s Breq=%.2f q=%.1f qH=%.1f qmin=%.1f Pu=%.0f punz=%.2f 1dir=%.2f Mu=%.0f As=%.0f %d#6 s=%.3f apl=%.2f ld=%.2f/%.2f'
                  % (f['col'], f['Breq'], f['q1'], f['qH'], f['qmin'], f['Pu'], d['Vu_p'] / d['phiVc_p'],
                     d['Vu_1'] / d['phiVc_1'], d['Mu'], d['As'] * 1e6, d['nb'], d['s'], f['Pu'] / d['phiBn_z'],
                     d['ld'], d['ld_disp']))
    dv = disenar_viga(R)
    print('\nVigas de amarre %.2f x %.2f (barra No. 8, d = %.3f m)' % (Z.VA_B, Z.VA_H, list(dv.values())[0]['d']))
    for k, v in R['vigas'].items():
        x = dv[k]
        print('  %-18s Msup=%6.1f Minf=%6.1f Tu=%5.1f  As sup=%5.0f inf=%5.0f mm2 (rho %.4f)  Vu E/2E/As=%5.1f/%5.1f/%5.1f'
              % (k, v['Msup'], v['Minf'], v['Tu'], x['As_s'] * 1e6, x['As_i'] * 1e6, x['rho_s'], v['VuE'], v['Vu2E'], v['VuA']))
