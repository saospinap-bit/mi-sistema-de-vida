# -*- coding: utf-8 -*-
"""
Reconstruccion del modelo de la ENTREGA 2 a partir del .$2k de la entrega 1,
con los cambios que describe la memoria de la entrega 2 (cap. 4 y 6.2):
  - eje 4 en y = 3.00 (voladizo de 3.00 m, Y1 = 6.75 m)
  - viga auxiliar VA en y = 5.05 (NE+4.00) y y = 5.90 (demas niveles)
  - sin elementos de area: cargas lineales sobre las vigas (Tablas 45 y 52-56)
  - nervio de borde del voladizo (y = 0) como cargas puntuales en la punta de las VR
  - diafragma rigido solo en los nudos viga-columna
  - sismo: Fx, Fxn, Fy, Fyn aplicados en (13.15, 10.97) con MZ = +/- F*1.35
Unidades kN, m.
"""
import copy
from collections import defaultdict

import numpy as np

import fem
import s2k

TOL = 1e-6
NIVELES = [4.0, 7.0, 10.0, 13.0, 16.0]
F_PISO = {4.0: 1186.186, 7.0: 1996.607, 10.0: 2888.079, 13.0: 3789.093, 16.0: 3641.273}
XCM, YCM, EXC = 13.15, 10.97, 1.35

# ---------------------------------------------------------------- cargas (Excel entrega 2)
# (x1, x2, D1, L1, Dt, Lt, Dc, Lc, Lrc, Gc)  -> piso1 / tipo / cubierta
VC = {
    3.0: [  # VC-4 (eje 4)
        (0.60, 5.75, 37.83, 12.89, 37.83, 12.89, 30.67, 0, 11.60, 6.444),
        (6.95, 13.00, 37.83, 12.89, 37.83, 12.89, 30.67, 0, 11.60, 6.444),
        (14.20, 21.40, 37.83, 12.89, 37.83, 12.89, 30.67, 0, 11.60, 6.444),
        (22.60, 23.20, 36.33, 12.38, 36.27, 12.36, 29.41, 0, 11.12, 6.178),
        (23.20, 25.80, 36.51, 12.44, 35.23, 12.00, 28.57, 0, 10.80, 6.002),
        (25.80, 26.40, 36.63, 12.48, 36.45, 12.42, 29.56, 0, 11.18, 6.210)],
    9.75: [  # VC-3 (eje 3)
        (0.60, 5.75, 40.74, 13.88, 40.74, 13.88, 33.04, 0, 12.49, 6.940),
        (6.95, 13.00, 40.74, 13.88, 40.74, 13.88, 33.04, 0, 12.49, 6.940),
        (14.20, 21.40, 40.74, 13.88, 40.74, 13.88, 33.04, 0, 12.49, 6.940),
        (22.60, 23.20, 39.63, 13.50, 38.68, 13.18, 31.37, 0, 11.86, 6.590),
        (23.20, 24.50, 17.10, 5.825, 17.10, 5.825, 13.86, 0, 5.243, 2.913),
        (24.50, 25.80, 18.75, 6.388, 18.75, 6.388, 15.20, 0, 5.749, 3.194),
        (25.80, 26.40, 41.10, 14.00, 40.35, 13.75, 32.72, 0, 12.37, 6.874),
        (23.25, 24.45, 13.63, 5.212, 13.63, 5.212, 0, 0, 0, 0),          # escalera tramo que sube
        (24.55, 25.75, 19.64, 6.488, 13.63, 5.212, 13.63, 5.212, 0, 0)],  # escalera tramo que llega
    17.0: [  # VC-2 (eje 2)
        (0.60, 5.75, 40.56, 13.82, 40.56, 13.82, 32.89, 0, 12.44, 6.910),
        (6.95, 13.00, 40.56, 13.82, 40.56, 13.82, 32.89, 0, 12.44, 6.910),
        (14.20, 21.40, 40.56, 13.82, 40.56, 13.82, 32.89, 0, 12.44, 6.910),
        (22.60, 23.20, 40.84, 13.91, 41.04, 13.98, 33.28, 0, 12.58, 6.991),
        (23.20, 24.50, 46.20, 15.74, 46.20, 15.74, 37.46, 0, 14.17, 7.870),
        (24.50, 25.80, 38.48, 13.11, 38.48, 13.11, 31.21, 0, 11.80, 6.556),
        (25.80, 26.40, 35.14, 11.97, 35.23, 12.00, 28.57, 0, 10.80, 6.002)],
    22.0: [  # VC-1 (eje 1)
        (0.60, 5.75, 10.01, 3.412, 10.01, 3.412, 8.121, 0, 3.071, 1.706),
        (6.95, 13.00, 10.01, 3.412, 10.01, 3.412, 8.121, 0, 3.071, 1.706),
        (14.20, 21.40, 10.01, 3.412, 10.01, 3.412, 8.121, 0, 3.071, 1.706),
        (22.60, 23.20, 9.946, 3.389, 9.895, 3.372, 8.024, 0, 3.034, 1.686),
        (23.20, 24.50, 8.612, 2.934, 8.612, 2.934, 6.984, 0, 2.641, 1.467)],
}
# vigas de rigidez: franja de 1.20 m
VR_ENT = dict(D=7.044, L=2.40)
VR_CUB = dict(D=5.712, Lr=2.16, G=1.20)
VR_PUNTA = {0.0: 3.81, 6.35: 8.16, 13.6: 9.39, 22.0: 8.04, 27.0: 3.00}   # D en y = 0, todos los niveles
# viga auxiliar VA (Tabla 45): tramos (x1, x2) y colgantes
VA_TRAMOS = [(22.60, 23.20), (23.20, 25.80), (25.80, 26.40)]
VA_Q = {  # por tramo
    'p1': dict(D=(2.39, -6.87, 1.60), L=(0.81, -2.34, 0.55)),
    'tipo': dict(D=(3.26, -0.60, 2.43), L=(1.11, -0.20, 0.83)),
    'cub': dict(D=(2.64, -0.48, 1.97), Lr=(1.00, -0.18, 0.75), G=(0.55, -0.10, 0.41)),
}
VA_COLG = {'p1': dict(D=25.71, L=7.79), 'tipo': dict(D=18.25, L=6.25), 'cub': dict(D=18.25, L=6.25)}
X_COLG = (23.125, 25.875)
B_COLG = 0.25


def nivel(z):
    if abs(z - 4.0) < TOL:
        return 'p1'
    if abs(z - 16.0) < TOL:
        return 'cub'
    return 'tipo'


# ---------------------------------------------------------------- geometria
def tablas_e2():
    T = copy.deepcopy(s2k.load())
    # 1) eje 4: y = 2 -> 3 ; VA: 5.28 -> 5.05 (z=4) ; 5.98 -> 5.90 (z>4)
    for j in T["JOINT COORDINATES"]:
        if abs(j['Y'] - 2.0) < TOL:
            j['Y'] = 3.0
        elif abs(j['Y'] - 5.28) < TOL:
            j['Y'] = 5.05
        elif abs(j['Y'] - 5.98) < TOL:
            j['Y'] = 5.90
    J = {j['Joint']: j for j in T["JOINT COORDINATES"]}
    # 2) quitar el nervio de borde del voladizo (frames sobre y = 0, horizontales)
    quitar = set()
    for c in T["CONNECTIVITY - FRAME"]:
        a, b = J[c['JointI']], J[c['JointJ']]
        if abs(a['Y']) < TOL and abs(b['Y']) < TOL and abs(a['Z'] - b['Z']) < TOL:
            quitar.add(c['Frame'])
    for name in ("CONNECTIVITY - FRAME", "FRAME SECTION ASSIGNMENTS", "FRAME INSERTION POINT ASSIGNMENTS",
                 "FRAME OFFSET ALONG LENGTH ASSIGNMENTS", "FRAME LOADS - DISTRIBUTED"):
        T[name] = [r for r in T[name] if r['Frame'] not in quitar]
    # 3) sin areas ni cargas de area / cargas viejas
    T["CONNECTIVITY - AREA"] = []
    T["AREA SECTION ASSIGNMENTS"] = []
    T["AREA LOADS - UNIFORM TO FRAME"] = []
    T["AREA LOADS - UNIFORM"] = []
    T["FRAME LOADS - DISTRIBUTED"] = []
    # 4) diafragma solo en nudos de union viga-columna
    colj = set()
    asg = {a['Frame']: a['AnalSect'] for a in T["FRAME SECTION ASSIGNMENTS"]}
    for c in T["CONNECTIVITY - FRAME"]:
        a, b = J[c['JointI']], J[c['JointJ']]
        if abs(a['Z'] - b['Z']) > TOL:
            colj.add(c['JointI']); colj.add(c['JointJ'])
    T["JOINT CONSTRAINT ASSIGNMENTS"] = [r for r in T["JOINT CONSTRAINT ASSIGNMENTS"]
                                         if r['Joint'] in colj and r['Constraint'] != 'DIAPH1_0.']
    return T, quitar


class ModeloE2(fem.Modelo):
    def __init__(self, **kw):
        T, self.quitados = tablas_e2()
        super().__init__(T=T, **kw)
        for f, d in self.F.items():          # calibracion: columnas sin zona rigida
            if d['vertical']:
                d['oI'] = d['oJ'] = 0.0

    def _apply_diaph(self, C, c, FX, FY, Mz, x, y):
        super()._apply_diaph(C, c, FX, FY, Mz, x, y)

    # carga lineal parcial sobre una linea de vigas
    def linea(self, C, along, const, s1, s2, z, w):
        self._edge_load(C, along, const, s1, s2, z, w)

    def puntual(self, C, x, y, z, P):
        """Carga vertical puntual: al nudo si existe, si no sobre el frame que pasa por ahi."""
        for j, p in self.J.items():
            if abs(p[0] - x) < 1e-3 and abs(p[1] - y) < 1e-3 and abs(p[2] - z) < 1e-3:
                C['P'][6 * self.jid[j] + 2] -= P
                return
        raise RuntimeError('sin nudo en (%g,%g,%g)' % (x, y, z))

    def casos(self):
        """Patrones: D (con peso propio), L, Lr, G, Fx, Fxn, Fy, Fyn."""
        cs = {k: self.nueva_carga() for k in ('D', 'L', 'Lr', 'G', 'Fx', 'Fxn', 'Fy', 'Fyn')}
        self.self_weight(cs['D'])
        for z in NIVELES:
            nv = nivel(z)
            # vigas de carga
            for y, filas in VC.items():
                for (x1, x2, D1, L1, Dt, Lt, Dc, Lc, Lrc, Gc) in filas:
                    if nv == 'p1':
                        vals = dict(D=D1, L=L1)
                    elif nv == 'tipo':
                        vals = dict(D=Dt, L=Lt)
                    else:
                        vals = dict(D=Dc, L=Lc, Lr=Lrc, G=Gc)
                    for k, w in vals.items():
                        if w:
                            self.linea(cs[k], 'X', y, x1, x2, z, w)
            # vigas de rigidez
            for x in (0.0, 6.35, 13.6, 22.0, 27.0):
                y2 = 17.0 if abs(x - 27.0) < TOL else 22.0
                vals = VR_CUB if nv == 'cub' else VR_ENT
                for k, w in vals.items():
                    self.linea(cs[k], 'Y', x, 0.0, y2, z, w)
                self.puntual(cs['D'], x, 0.0, z, VR_PUNTA[x])
            # viga auxiliar
            yva = 5.05 if nv == 'p1' else 5.90
            for k, tr in VA_Q[nv].items():
                for (x1, x2), w in zip(VA_TRAMOS, tr):
                    self.linea(cs[k], 'X', yva, x1, x2, z, w)
            for k, Pc in VA_COLG[nv].items():
                for xc in X_COLG:
                    self.linea(cs[k], 'X', yva, xc - B_COLG / 2, xc + B_COLG / 2, z, Pc / B_COLG)
        # sismo
        for k, (dx, dy, s) in dict(Fx=(1, 0, 1), Fxn=(1, 0, -1), Fy=(0, 1, 1), Fyn=(0, 1, -1)).items():
            for c, m in self.master.items():
                z = round(m['z'], 3)
                if z not in F_PISO:
                    continue
                F = F_PISO[z]
                self._apply_diaph(cs[k], c, dx * F, dy * F, s * F * EXC, XCM, YCM)
        return cs

    def reacciones(self, res):
        """Reacciones en los apoyos (fuerzas que el apoyo ejerce sobre la estructura)."""
        R = self.K @ res['u'] - res['Pfull']
        out = {}
        for j in self.restr:
            i = 6 * self.jid[j]
            out[j] = R[i:i + 6]
        return out


# parche: guardar el vector de cargas completo en solve
_solve0 = fem.Modelo.solve


def _solve(self, C):
    P = C['P'].copy()
    for f, lst in C['dist'].items():
        d = self.F[f]
        feq = d['Gm'].T @ (d['Tm'].T @ self._fef(f, lst))
        iI, iJ = 6 * self.jid[d['I']], 6 * self.jid[d['J']]
        P[iI:iI + 6] += feq[0:6]
        P[iJ:iJ + 6] += feq[6:12]
        rI, rJ = self._rigid_loads(f, lst)
        P[iI:iI + 6] += rI
        P[iJ:iJ + 6] += rJ
    res = _solve0(self, C)
    # cargas en grados de libertad del maestro (Pr) -> equivalentes nodales no aplican a apoyos
    res['Pfull'] = P
    return res


fem.Modelo.solve = _solve
