# -*- coding: utf-8 -*-
"""
Solucionador elastico lineal de porticos 3D que reproduce el modelo de SAP2000.

Replica: Timoshenko 3D (areas de cortante AS2/AS3), punto de insercion
(8 = top center, con transformacion de rigidez), longitudes de extremo
automaticas con factor de zona rigida, diafragmas rigidos por nivel,
cargas de area "uniform to frame / one way" y "uniform" (a nudos),
peso propio, cargas distribuidas en frames y cargas sismicas en el CM
con excentricidad adicional.
Unidades: kN, m.
"""
import copy
import math
from collections import defaultdict

import numpy as np

import s2k

TOL = 1e-6


def skew(r):
    x, y, z = r
    return np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]], float)


class Modelo:
    def __init__(self, T=None, offset_rule='all', ecc_sign=+1, rigid_factor=None,
                 insertion=True, shear=True):
        self.T = T if T is not None else s2k.load()
        self.offset_rule = offset_rule
        self.ecc_sign = ecc_sign
        self.rf_override = rigid_factor
        self.insertion = insertion
        self.shear = shear
        self._parse()

    # ------------------------------------------------------------ lectura
    def _parse(self):
        T = self.T
        self.J = {}
        for j in T["JOINT COORDINATES"]:
            self.J[j['Joint']] = np.array([j['XorR'], j['Y'], j['Z']], float)
        mat = {m['Material']: m for m in T["MATERIAL PROPERTIES 02 - BASIC MECHANICAL PROPERTIES"]}
        self.sec = {}
        for s in T["FRAME SECTION PROPERTIES 01 - GENERAL"]:
            m = mat[s['Material']]
            self.sec[s['SectionName']] = dict(
                t3=s['t3'], t2=s['t2'], A=s['Area'] * s.get('AMod', 1),
                J=s['TorsConst'] * s.get('JMod', 1), I33=s['I33'] * s.get('I3Mod', 1),
                I22=s['I22'] * s.get('I2Mod', 1), AS2=s['AS2'] * s.get('A2Mod', 1),
                AS3=s['AS3'] * s.get('A3Mod', 1), E=m['E1'], G=m['G12'],
                gamma=m['UnitWeight'] * s.get('WMod', 1))
        asg = {a['Frame']: a['AnalSect'] for a in T["FRAME SECTION ASSIGNMENTS"]}
        ins = {a['Frame']: a for a in T["FRAME INSERTION POINT ASSIGNMENTS"]}
        off = {a['Frame']: a for a in T["FRAME OFFSET ALONG LENGTH ASSIGNMENTS"]}
        self.F = {}
        for c in T["CONNECTIVITY - FRAME"]:
            f = c['Frame']
            self.F[f] = dict(I=c['JointI'], J=c['JointJ'], sec=asg[f],
                             cp=ins.get(f, {}).get('CardinalPt', '10 (centroid)'),
                             off=off.get(f, {'Type': 'None'}))
        self.restr = {r['Joint'] for r in T["JOINT RESTRAINT ASSIGNMENTS"]}
        self.diaph = {c['Joint']: c['Constraint'] for c in T["JOINT CONSTRAINT ASSIGNMENTS"]}
        self.areas = []
        asec = {a['Area']: a['Section'] for a in T["AREA SECTION ASSIGNMENTS"]}
        for a in T["CONNECTIVITY - AREA"]:
            js = [a[k] for k in ('Joint1', 'Joint2', 'Joint3', 'Joint4') if k in a]
            self.areas.append(dict(id=a['Area'], joints=js, sec=asec.get(a['Area'])))
        self._geom()

    def _geom(self):
        # ejes locales y longitudes
        for f, d in self.F.items():
            pI, pJ = self.J[d['I']], self.J[d['J']]
            v = pJ - pI
            L = np.linalg.norm(v)
            e1 = v / L
            if abs(e1[2]) > 1 - 1e-9:          # vertical: local 2 = +X
                e2 = np.array([1.0, 0, 0])
                e3 = np.cross(e1, e2)
            else:                              # local 2 = proyeccion de +Z
                z = np.array([0, 0, 1.0])
                e2 = z - np.dot(z, e1) * e1
                e2 /= np.linalg.norm(e2)
                e3 = np.cross(e1, e2)
            d['L'] = L
            d['R'] = np.vstack([e1, e2, e3])
            d['vertical'] = abs(e1[2]) > 0.5
        # frames por nudo
        self.at = defaultdict(list)
        for f, d in self.F.items():
            self.at[d['I']].append(f)
            self.at[d['J']].append(f)
        # longitudes de extremo automaticas
        for f, d in self.F.items():
            oi = oj = 0.0
            if d['off'].get('Type') == 'Automatic':
                oi = self._auto_off(f, d['I'])
                oj = self._auto_off(f, d['J'])
            rf = d['off'].get('RigidFactor', 0.0) if self.rf_override is None else self.rf_override
            d['oI'], d['oJ'], d['rf'] = oi, oj, rf
            # desplazamiento del eje por punto de insercion
            s = self.sec[d['sec']]
            ins = np.zeros(3)
            if self.insertion and str(d['cp']).startswith('8'):
                ins = -0.5 * s['t3'] * d['R'][1]
            d['ins'] = ins

    def _auto_off(self, f, joint):
        d = self.F[f]
        e1 = d['R'][0]
        best = 0.0
        for g in self.at[joint]:
            if g == f:
                continue
            dg = self.F[g]
            if self.offset_rule == 'perp' and abs(np.dot(dg['R'][0], e1)) > 0.99:
                continue
            s = self.sec[dg['sec']]
            if self.offset_rule == 'proj':
                # dimension del otro elemento medida en la direccion de este elemento
                dim = abs(np.dot(e1, dg['R'][1])) * s['t3'] + abs(np.dot(e1, dg['R'][2])) * s['t2']
                if abs(np.dot(dg['R'][0], e1)) > 0.99:
                    dim = 0.0
            else:
                dim = max(s['t2'], s['t3'])
            best = max(best, 0.5 * dim)
        return best

    # ------------------------------------------------------------ rigidez
    def k_local(self, s, L):
        E, G = s['E'], s['G']
        A, Jt, I3, I2 = s['A'], s['J'], s['I33'], s['I22']
        ph2 = 12 * E * I3 / (G * s['AS2'] * L ** 2) if self.shear else 0.0   # flexion plano 1-2
        ph3 = 12 * E * I2 / (G * s['AS3'] * L ** 2) if self.shear else 0.0   # flexion plano 1-3
        k = np.zeros((12, 12))
        k[0, 0] = k[6, 6] = E * A / L
        k[0, 6] = k[6, 0] = -E * A / L
        k[3, 3] = k[9, 9] = G * Jt / L
        k[3, 9] = k[9, 3] = -G * Jt / L
        # plano 1-2 (v2, theta3) -> I33
        a = E * I3 / (L ** 3 * (1 + ph2))
        idx = [1, 5, 7, 11]
        kb = a * np.array([[12, 6 * L, -12, 6 * L],
                           [6 * L, (4 + ph2) * L * L, -6 * L, (2 - ph2) * L * L],
                           [-12, -6 * L, 12, -6 * L],
                           [6 * L, (2 - ph2) * L * L, -6 * L, (4 + ph2) * L * L]])
        for i in range(4):
            for j in range(4):
                k[idx[i], idx[j]] = kb[i, j]
        # plano 1-3 (v3, theta2) -> I22 (signos opuestos)
        a = E * I2 / (L ** 3 * (1 + ph3))
        idx = [2, 4, 8, 10]
        kb = a * np.array([[12, -6 * L, -12, -6 * L],
                           [-6 * L, (4 + ph3) * L * L, 6 * L, (2 - ph3) * L * L],
                           [-12, 6 * L, 12, 6 * L],
                           [-6 * L, (2 - ph3) * L * L, 6 * L, (4 + ph3) * L * L]])
        for i in range(4):
            for j in range(4):
                k[idx[i], idx[j]] = kb[i, j]
        return k

    def elem(self, f):
        """Rigidez en coordenadas globales referida a los nudos (con enlaces rigidos)."""
        d = self.F[f]
        s = self.sec[d['sec']]
        R = d['R']
        aI, aJ = d['rf'] * d['oI'], d['rf'] * d['oJ']
        Lf = d['L'] - aI - aJ
        kl = self.k_local(s, Lf)
        Tm = np.zeros((12, 12))
        for b in range(4):
            Tm[3 * b:3 * b + 3, 3 * b:3 * b + 3] = R
        kg = Tm.T @ kl @ Tm
        rI = d['ins'] + aI * R[0]
        rJ = d['ins'] - aJ * R[0]
        Gm = np.eye(12)
        Gm[0:3, 3:6] = -skew(rI)
        Gm[6:9, 9:12] = -skew(rJ)
        d['Lf'], d['aI'], d['aJ'] = Lf, aI, aJ
        d['Tm'], d['Gm'], d['kl'] = Tm, Gm, kl
        return Gm.T @ kg @ Gm

    # ------------------------------------------------------------ ensamble
    def build(self):
        self.jid = {j: i for i, j in enumerate(self.J)}
        n = 6 * len(self.J)
        K = np.zeros((n, n))
        for f in self.F:
            ke = self.elem(f)
            d = self.F[f]
            dofs = list(range(6 * self.jid[d['I']], 6 * self.jid[d['I']] + 6)) + \
                list(range(6 * self.jid[d['J']], 6 * self.jid[d['J']] + 6))
            K[np.ix_(dofs, dofs)] += ke
        self.K = K
        # transformacion por diafragma rigido
        groups = defaultdict(list)
        for j, c in self.diaph.items():
            if j in self.restr:
                continue
            groups[c].append(j)
        cols = []           # columnas del vector reducido
        T = []
        self.master = {}
        free_map = {}
        rows = n
        Tmat = []
        colidx = 0
        Tdict = defaultdict(dict)   # dof completo -> {col: coef}
        # maestros
        for c, js in groups.items():
            P = np.array([self.J[j] for j in js])
            xm, ym = P[:, 0].mean(), P[:, 1].mean()
            self.master[c] = dict(x=xm, y=ym, cols=(colidx, colidx + 1, colidx + 2),
                                  z=P[0, 2], joints=js)
            cux, cuy, crz = colidx, colidx + 1, colidx + 2
            colidx += 3
            for j in js:
                b = 6 * self.jid[j]
                x, y = self.J[j][0], self.J[j][1]
                Tdict[b + 0] = {cux: 1.0, crz: -(y - ym)}
                Tdict[b + 1] = {cuy: 1.0, crz: (x - xm)}
                Tdict[b + 5] = {crz: 1.0}
        for j in self.J:
            b = 6 * self.jid[j]
            if j in self.restr:
                continue
            for k in range(6):
                if (b + k) in Tdict:
                    continue
                Tdict[b + k] = {colidx: 1.0}
                colidx += 1
        Tm = np.zeros((n, colidx))
        for r, cs in Tdict.items():
            for c, v in cs.items():
                Tm[r, c] = v
        self.Tr = Tm
        self.Kr = Tm.T @ K @ Tm
        return self

    # ------------------------------------------------------------ cargas
    def nueva_carga(self):
        return dict(P=np.zeros(6 * len(self.J)), dist=defaultdict(list), pts=defaultdict(list))

    def add_dist(self, C, f, wglob, a=0.0, b=None):
        """Carga distribuida global uniforme wglob (kN/m) entre distancias a y b desde I."""
        d = self.F[f]
        b = d['L'] if b is None else b
        C['dist'][f].append((np.array(wglob, float), a, b))

    def self_weight(self, C, mult=1.0):
        for f, d in self.F.items():
            s = self.sec[d['sec']]
            w = s['gamma'] * s['A'] * mult
            self.add_dist(C, f, [0, 0, -w])

    def area_one_way(self, C, pat, span_axis='Y'):
        """Cargas 'uniform to frame / one way' del patron pat; la losa trabaja en span_axis."""
        rows = [r for r in self.T["AREA LOADS - UNIFORM TO FRAME"] if r['LoadPat'] == pat]
        amap = {a['id']: a for a in self.areas}
        for r in rows:
            a = amap[r['Area']]
            q = r['UnifLoad']
            P = np.array([self.J[j] for j in a['joints']])
            x1, x2 = P[:, 0].min(), P[:, 0].max()
            y1, y2 = P[:, 1].min(), P[:, 1].max()
            z = P[0, 2]
            self.panel_one_way(C, x1, x2, y1, y2, z, q, span_axis)

    def panel_one_way(self, C, x1, x2, y1, y2, z, q, span_axis='Y'):
        if span_axis == 'Y':
            w = q * (y2 - y1) / 2.0
            for yy in (y1, y2):
                self._edge_load(C, 'X', yy, x1, x2, z, w)
        else:
            w = q * (x2 - x1) / 2.0
            for xx in (x1, x2):
                self._edge_load(C, 'Y', xx, y1, y2, z, w)

    def _edge_load(self, C, along, const, s1, s2, z, w):
        got = 0.0
        for f, d in self.F.items():
            pI, pJ = self.J[d['I']], self.J[d['J']]
            if abs(pI[2] - z) > TOL or abs(pJ[2] - z) > TOL:
                continue
            if along == 'X':
                if abs(pI[1] - const) > TOL or abs(pJ[1] - const) > TOL:
                    continue
                u1, u2 = pI[0], pJ[0]
            else:
                if abs(pI[0] - const) > TOL or abs(pJ[0] - const) > TOL:
                    continue
                u1, u2 = pI[1], pJ[1]
            lo, hi = max(min(u1, u2), s1), min(max(u1, u2), s2)
            if hi - lo < TOL:
                continue
            # distancias desde I
            a = abs(lo - u1)
            b = abs(hi - u1)
            a, b = min(a, b), max(a, b)
            self.add_dist(C, f, [0, 0, -w], a, b)
            got += hi - lo
        if got < (s2 - s1) - 1e-3:
            raise RuntimeError('borde sin frames: %s=%g [%g,%g] z=%g (cubierto %g)'
                               % (along, const, s1, s2, z, got))

    def area_uniform_joints(self, C, pat):
        rows = [r for r in self.T["AREA LOADS - UNIFORM"] if r['LoadPat'] == pat]
        amap = {a['id']: a for a in self.areas}
        for r in rows:
            a = amap[r['Area']]
            P = np.array([self.J[j] for j in a['joints']])
            x1, x2 = P[:, 0].min(), P[:, 0].max()
            y1, y2 = P[:, 1].min(), P[:, 1].max()
            Q = r['UnifLoad'] * (x2 - x1) * (y2 - y1)
            for j in a['joints']:
                C['P'][6 * self.jid[j] + 2] -= Q / len(a['joints'])

    def frame_loads(self, C, pat):
        for r in self.T["FRAME LOADS - DISTRIBUTED"]:
            if r['LoadPat'] != pat:
                continue
            assert r['Dir'] == 'Gravity' and r['FOverLA'] == r['FOverLB']
            d = self.F[r['Frame']]
            a = r['RelDistA'] * d['L']
            b = r['RelDistB'] * d['L']
            self.add_dist(C, r['Frame'], [0, 0, -r['FOverLA']], a, b)

    def joint_force(self, C, j, F6):
        C['P'][6 * self.jid[j]:6 * self.jid[j] + 6] += np.asarray(F6, float)

    # masas y centro de masa (fuente: patron DEAD, solo cargas)
    def nodal_vertical(self, C):
        """Reparte cargas verticales de C a los nudos (estatico) -> vector de pesos nodales."""
        W = defaultdict(float)
        for j in self.J:
            W[j] += -C['P'][6 * self.jid[j] + 2]
        for f, lst in C['dist'].items():
            d = self.F[f]
            for (w, a, b) in lst:
                Ptot = -w[2] * (b - a)
                xc = 0.5 * (a + b)
                W[d['I']] += Ptot * (1 - xc / d['L'])
                W[d['J']] += Ptot * (xc / d['L'])
        return W

    def centro_masa(self, Cdead):
        W = self.nodal_vertical(Cdead)
        cm = {}
        for c, m in self.master.items():
            js = m['joints']
            wt = sum(W[j] for j in js)
            x = sum(W[j] * self.J[j][0] for j in js) / wt
            y = sum(W[j] * self.J[j][1] for j in js) / wt
            cm[c] = (x, y, wt)
        return cm

    def sismo_usuario(self, C, pat, Cdead, ecc_sign=None):
        es = self.ecc_sign if ecc_sign is None else ecc_sign
        cm = self.centro_masa(Cdead)
        for r in self.T["AUTO SEISMIC - USER LOADS"]:
            if r['LoadPat'] != pat:
                continue
            c = r['Diaphragm']
            if c not in self.master:
                continue
            FX, FY = r['FX'], r['FY']
            if FX == 0 and FY == 0:
                continue
            js = self.master[c]['joints']
            P = np.array([self.J[j] for j in js])
            Bx = P[:, 0].max() - P[:, 0].min()
            By = P[:, 1].max() - P[:, 1].min()
            xcm, ycm, _ = cm[c]
            # fuerza aplicada en el CM; excentricidad adicional perpendicular a la carga
            # SAP desplaza el punto de aplicacion +e en la direccion perpendicular:
            # FX en (x, y + e*By) -> Mz = -FX*e*By ; FY en (x + e*Bx, y) -> Mz = +FY*e*Bx
            Mz = 0.0
            if FX:
                Mz += -es * FX * r['AddEcc'] * By
            if FY:
                Mz += es * FY * r['AddEcc'] * Bx
            self._apply_diaph(C, c, FX, FY, Mz, xcm, ycm)

    def _apply_diaph(self, C, c, FX, FY, Mz, x, y):
        m = self.master[c]
        if 'Pr' not in C:
            C['Pr'] = defaultdict(float)
        cux, cuy, crz = m['cols']
        C['Pr'][cux] += FX
        C['Pr'][cuy] += FY
        # momento por aplicar la fuerza en (x,y) en vez del maestro
        C['Pr'][crz] += Mz + FY * (x - m['x']) - FX * (y - m['y'])

    # ------------------------------------------------------------ solucion
    def _fef(self, f, lst):
        """Cargas nodales equivalentes (local, 12) de la parte de la carga sobre el tramo flexible."""
        d = self.F[f]
        R = d['R']
        aI, aJ, Lf = d['aI'], d['aJ'], d['Lf']
        fl_tot = np.zeros(12)
        for (w, a, b) in lst:
            wl = R @ w
            s1 = max(a, aI) - aI
            s2 = min(b, d['L'] - aJ) - aI
            if s2 - s1 > 1e-9:
                fl_tot += self._fef_partial(wl, s1, s2, Lf)
        return fl_tot

    def _rigid_loads(self, f, lst):
        """Carga sobre las zonas rigidas: va directo al nudo (fuerza + momento por excentricidad)."""
        d = self.F[f]
        e1 = d['R'][0]
        aI, aJ, L = d['aI'], d['aJ'], d['L']
        outI, outJ = np.zeros(6), np.zeros(6)
        for (w, a, b) in lst:
            for lo, hi, out, ref in ((a, min(b, aI), outI, 0.0), (max(a, L - aJ), b, outJ, L)):
                if hi - lo <= 1e-9:
                    continue
                Fv = w * (hi - lo)
                xc = 0.5 * (lo + hi) - ref
                r = d['ins'] + xc * e1
                out[0:3] += Fv
                out[3:6] += np.cross(r, Fv)
        return outI, outJ

    @staticmethod
    def _fef_partial(wl, s1, s2, L, n=24):
        """Cargas nodales equivalentes (local) por integracion numerica de carga parcial."""
        out = np.zeros(12)
        xs = np.linspace(s1, s2, n + 1)
        ws = np.full(n + 1, (s2 - s1) / n)
        ws[0] *= 0.5
        ws[-1] *= 0.5
        for x, h in zip(xs, ws):
            xi = x / L
            N1 = 1 - 3 * xi ** 2 + 2 * xi ** 3
            N2 = L * (xi - 2 * xi ** 2 + xi ** 3)
            N3 = 3 * xi ** 2 - 2 * xi ** 3
            N4 = L * (-xi ** 2 + xi ** 3)
            Na1, Na2 = 1 - xi, xi
            p1, p2, p3 = wl * h
            # axial
            out[0] += p1 * Na1
            out[6] += p1 * Na2
            # plano 1-2 (v2, th3)
            out[1] += p2 * N1
            out[5] += p2 * N2
            out[7] += p2 * N3
            out[11] += p2 * N4
            # plano 1-3 (v3, th2): th2 = -dv3/dx
            out[2] += p3 * N1
            out[4] -= p3 * N2
            out[8] += p3 * N3
            out[10] -= p3 * N4
        return out

    def solve(self, C):
        P = C['P'].copy()
        self._eq = {}
        for f, lst in C['dist'].items():
            d = self.F[f]
            feq_loc = self._fef(f, lst)              # equivalentes en extremos flexibles (local)
            feq_glob_end = d['Tm'].T @ feq_loc
            feq_joint = d['Gm'].T @ feq_glob_end
            self._eq[f] = feq_loc
            iI, iJ = 6 * self.jid[d['I']], 6 * self.jid[d['J']]
            P[iI:iI + 6] += feq_joint[0:6]
            P[iJ:iJ + 6] += feq_joint[6:12]
            rI, rJ = self._rigid_loads(f, lst)
            P[iI:iI + 6] += rI
            P[iJ:iJ + 6] += rJ
        Pr = self.Tr.T @ P
        for c, v in C.get('Pr', {}).items():
            Pr[c] += v
        ur = np.linalg.solve(self.Kr, Pr)
        u = self.Tr @ ur
        res = dict(u=u, C=C)
        return res

    def disp(self, res, j):
        i = 6 * self.jid[j]
        return res['u'][i:i + 6]

    # ------------------------------------------------------------ fuerzas internas
    def end_forces(self, res, f):
        """Fuerzas en los extremos del tramo flexible, ejes locales, convencion de elemento."""
        d = self.F[f]
        iI, iJ = 6 * self.jid[d['I']], 6 * self.jid[d['J']]
        uj = np.concatenate([res['u'][iI:iI + 6], res['u'][iJ:iJ + 6]])
        ue = d['Gm'] @ uj
        ul = d['Tm'] @ ue
        fe = d['kl'] @ ul
        C = res['C']
        if f in C['dist']:
            fe = fe - self._fef(f, C['dist'][f])
        return fe

    def stations(self, res, f, n=11, face=True):
        """Fuerzas internas SAP-like (P, V2, V3, T, M2, M3) en estaciones de la luz libre."""
        d = self.F[f]
        fe = self.end_forces(res, f)
        R = d['R']
        Lf = d['Lf']
        # cargas locales distribuidas sobre el tramo flexible (para integrar)
        loads = []
        for (w, a, b) in res['C']['dist'].get(f, []):
            wl = R @ w
            s1 = max(a, d['aI']) - d['aI']
            s2 = min(b, d['L'] - d['aJ']) - d['aI']
            if s2 > s1:
                loads.append((wl, s1, s2))
        x0 = (d['oI'] - d['aI']) if face else 0.0
        x1 = Lf - ((d['oJ'] - d['aJ']) if face else 0.0)
        xs = np.linspace(x0, x1, n)
        out = []
        for x in xs:
            # equilibrio del segmento [0, x]: fuerzas internas en x (cara positiva)
            F = -fe[0:3].copy()          # fuerza que el resto del elemento ejerce... signo SAP abajo
            M = -fe[3:6].copy()
            for (wl, s1, s2) in loads:
                lo, hi = s1, min(s2, x)
                if hi > lo:
                    p = wl * (hi - lo)
                    xc = 0.5 * (lo + hi)
                    F -= p
                    # momento respecto al punto x de la carga en xc (brazo a lo largo de e1)
                    arm = np.array([xc - x, 0, 0])
                    M -= np.cross(arm, p)
            # momentos por fuerzas del extremo I respecto a x
            arm = np.array([0 - x, 0, 0])
            M -= np.cross(arm, fe[0:3])
            # Convencion SAP: P(+) traccion; V2,V3; T; M2; M3 (M3 positivo = traccion abajo)
            P_ = F[0]
            V2 = F[1]
            V3 = F[2]
            Tq = M[0]
            M2 = M[1]
            M3 = M[2]
            out.append((x - x0 + d['oI'], P_, V2, V3, Tq, M2, M3))
        return out
