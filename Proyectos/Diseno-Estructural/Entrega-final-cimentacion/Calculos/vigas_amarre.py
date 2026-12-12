# -*- coding: utf-8 -*-
"""Diseno definitivo de las vigas de amarre (0.50 x 0.80): flexion, cortante DMO, anclajes y traslapos."""
import json
import math
from collections import OrderedDict

import cimentacion as Z

B, H = 0.50, 0.80
REC = 0.05
FC, FY = Z.FC, Z.FY
DBL = 25.4          # No. 8
ABL = 510.0
DBE = 12.7          # estribo No. 4
ABE = 129.0
D = H - REC - DBE / 1000 - DBL / 2000

TIPOS_VA = OrderedDict([
    ('VA-1', dict(lineas=['Eje 4'], n=7)),
    ('VA-2', dict(lineas=['Eje A', 'Eje B', 'Eje C', 'Eje D', 'Eje E', 'Eje 3', 'Eje 2'], n=6)),
    ('VA-3', dict(lineas=['Eje 1'], n=4)),
])


def tipo_de(linea):
    for t, v in TIPOS_VA.items():
        if linea in v['lineas']:
            return t


def Mn(As):
    a = As * FY / (0.85 * FC * B * 1e6)
    return As * 1e-6 * FY * 1000 * (D - a / 2), a


def disenar(R):
    out = OrderedDict()
    rho_min = max(0.25 * math.sqrt(FC) / FY, 1.4 / FY)
    for k, v in R['vigas'].items():
        t = tipo_de(v['linea'])
        n = TIPOS_VA[t]['n']
        As = n * ABL
        Mn_, a = Mn(As)
        phiMn = 0.9 * Mn_
        # demanda de flexion con traccion axial: As requerida por cara
        AsT = v['Tu'] / (0.9 * FY) * 1000 / 2          # mm2 por cara
        As_s = Z.As_flexion(v['Msup'], B, D) * 1e6 + AsT
        As_i = Z.As_flexion(v['Minf'], B, D) * 1e6 + AsT
        As_min = rho_min * B * D * 1e6
        # cortante C.21.3.3
        ln = v['ln']
        wg = 1.2 * Z.GC * B * H                          # peso propio mayorado
        Vg = wg * ln / 2
        if v['linea'] == 'Eje 3' and v['i'] == 'D-3':
            Vg += 1.2 * 19.64 * 1.2 + 1.6 * 6.49 * 1.2    # arranque de la escalera
        Va = 2 * Mn_ / ln + Vg                           # Mn en ambos extremos (refuerzo simetrico)
        Vb = v['Vu2E']
        Vu = max(min(Va, Vb), v['VuA'], v['VuE'])
        Nu = -v['Tu'] * 1000                             # N, traccion negativa
        Ag = B * H * 1e6
        Vc = 0.17 * (1 + 0.29 * Nu / Ag) * math.sqrt(FC) * B * D * 1000   # kN (C.11.2.2.3)
        Vs = max(Vu / 0.75 - Vc, 0)
        Av = 2 * ABE
        s_req = Av * FY * D / (Vs * 1000) if Vs > 0 else 9.9            # m  (mm2*MPa*m / N)
        s_conf = min(D / 4, 8 * DBL / 1000, 24 * DBE / 1000, 0.30)
        s_cent = min(D / 2, min(B, H) / 2, 0.30)
        if Vs > 0.33 * math.sqrt(FC) * B * D * 1000:
            s_cent = min(s_cent, D / 4)
        s1 = math.floor(min(s_conf, s_req) * 100 / 5) * 5 / 100       # multiplos de 5 cm
        s2 = math.floor(min(s_cent, s_req) * 100 / 5) * 5 / 100
        out[k] = OrderedDict(tipo=t, linea=v['linea'], i=v['i'], j=v['j'], L=v['L'], ln=ln, n=n, As=As,
                             phiMn=phiMn, a=a, As_s=As_s, As_i=As_i, As_min=As_min, AsT=AsT,
                             Msup=v['Msup'], Minf=v['Minf'], Tu=v['Tu'], Pu=v['Pu'],
                             Va=Va, Vb=Vb, VuA=v['VuA'], VuE=v['VuE'], Vu=Vu, Vg=Vg, Vc=Vc, Vs=Vs,
                             s_req=s_req, s_conf=s_conf, s_cent=s_cent, s1=s1, s2=s2,
                             ok_flex=(As >= As_s and As >= As_i and phiMn >= max(v['Msup'], v['Minf'])),
                             ok_v=(Vs <= 0.66 * math.sqrt(FC) * B * D * 1000))
    return out


def anclajes():
    """Longitudes de desarrollo y traslapo de la barra No. 8 (C.12.2.2, C.12.5.2, C.12.15.1)."""
    ld_inf = FY * 1.0 * 1.0 / (1.7 * 1.0 * math.sqrt(FC)) * DBL / 1000
    ld_sup = 1.3 * ld_inf                                    # psi_t = 1.3 barras superiores
    ldh = 0.24 * 1.0 * FY / (1.0 * math.sqrt(FC)) * DBL / 1000
    return dict(ld_inf=ld_inf, ld_sup=ld_sup, ldh=ldh, lt_inf=1.3 * ld_inf, lt_sup=1.3 * ld_sup)


if __name__ == '__main__':
    R = json.load(open('resultados.json'))
    out = disenar(R)
    print('d = %.4f m' % D)
    print(anclajes())
    for k, v in out.items():
        print('%-4s %-16s n=%d As=%4.0f phiMn=%6.1f | req sup=%4.0f inf=%4.0f | Va=%5.1f Vb=%5.1f VuA=%5.1f -> Vu=%5.1f Vc=%5.1f Vs=%5.1f s_req=%.3f -> E#4 c/%.2f (2h) c/%.2f  %s %s'
              % (v['tipo'], k, v['n'], v['As'], v['phiMn'], v['As_s'], v['As_i'], v['Va'], v['Vb'], v['VuA'], v['Vu'],
                 v['Vc'], v['Vs'], v['s_req'], v['s1'], v['s2'], 'OK' if v['ok_flex'] else 'FLEX!', 'OK' if v['ok_v'] else 'V!'))
