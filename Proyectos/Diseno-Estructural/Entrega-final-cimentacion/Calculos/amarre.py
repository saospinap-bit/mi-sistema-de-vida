# -*- coding: utf-8 -*-
"""Diseno de las vigas de amarre a partir de la parrilla de cimentacion."""
import math
from collections import OrderedDict

import numpy as np

import cimentacion as Z

B_VA, H_VA = Z.VA_B, Z.VA_H
REC_VA = 0.05            # C.7.7.1(b): expuesto al suelo, barras No. 6 y mayores, sobre concreto de limpieza
EST = 3                  # estribo No. 3


def d_va(barra):
    return H_VA - REC_VA - Z.BARRAS[EST][0] / 1000 - Z.BARRAS[barra][0] / 2000


def demandas(cim, fe=0.2, npts=41):
    """Envolventes por tramo: M en caras (sup/inf), M en la luz, V en caras, por combinacion."""
    combos = Z.combos_resistencia(fe)
    out = OrderedDict()
    for ln in cim.lin:
        for e in range(len(ln.L)):
            ni, nj = ln.names[e], ln.names[e + 1]
            bi = Z.lado_col(cim.cols[ni]['sec']) / 2
            bj = Z.lado_col(cim.cols[nj]['sec']) / 2
            Le = ln.L[e]
            xs = np.linspace(bi, Le - bj, npts)
            Mp = {p: None for p in Z.PAT}
            for p in Z.PAT:
                tr, cg = cim.gridT[(ln.nombre, p)]
                Mp[p] = ln.momentos(tr, cg, e, xs)
            env = dict(Mmax=np.full(npts, -1e9), Mmin=np.full(npts, 1e9), Vmax=np.full(npts, -1e9),
                       Vmin=np.full(npts, 1e9))
            for lab, c in combos:
                M = sum(f * Mp[p][0] for p, f in c.items())
                V = sum(f * Mp[p][1] for p, f in c.items())
                env['Mmax'] = np.maximum(env['Mmax'], M)
                env['Mmin'] = np.minimum(env['Mmin'], M)
                env['Vmax'] = np.maximum(env['Vmax'], V)
                env['Vmin'] = np.minimum(env['Vmin'], V)
            out[(ln.nombre, ni, nj)] = dict(L=Le, ln=Le - bi - bj, xs=xs, **env)
    return out


def asentamiento(cim):
    """Caso de control de asentamientos: 10 % de Pu (1.2D + 1.6L) de cada columna sin apoyo,
    mas 1.2 veces el peso propio de la viga. Envolvente de momentos por tramo."""
    res = OrderedDict()
    for ln in cim.lin:
        cg = cim.cargas_parrilla(ln, 'D')
        cg = [(a, b, 1.2 * w) for (a, b, w) in cg] + \
             [(a, b, 1.6 * w) for (a, b, w) in cim.cargas_parrilla(ln, 'L')]
        env = {}
        for i, n in enumerate(ln.names):
            Pu = cim.P_col(n, {'D': 1.2, 'L': 1.6})
            dP = 0.10 * Pu
            s = ln.s[i]
            carga = cg + [(s - 0.005, s + 0.005, dP / 0.01)]
            sop = [k for k in range(ln.n) if k != i]
            reac, tramos, u = ln.resolver(np.zeros(ln.n), carga, soportes=sop)
            for e in range(len(ln.L)):
                ni, nj = ln.names[e], ln.names[e + 1]
                bi = Z.lado_col(cim.cols[ni]['sec']) / 2
                bj = Z.lado_col(cim.cols[nj]['sec']) / 2
                xs = np.linspace(bi, ln.L[e] - bj, 41)
                M, V = ln.momentos(tramos, carga, e, xs)
                k = (ln.nombre, ni, nj)
                if k not in env:
                    env[k] = dict(Mmax=M.copy(), Mmin=M.copy(), Vmax=V.copy(), Vmin=V.copy(), caso={})
                else:
                    env[k]['Mmax'] = np.maximum(env[k]['Mmax'], M)
                    env[k]['Mmin'] = np.minimum(env[k]['Mmin'], M)
                    env[k]['Vmax'] = np.maximum(env[k]['Vmax'], V)
                    env[k]['Vmin'] = np.minimum(env[k]['Vmin'], V)
        res.update(env)
    return res


class Parrilla:
    """Parrilla plana de vigas de amarre (GJ = 0). GDL por nudo: w (arriba +), rx (giro del plano y-z),
    ry (giro antihorario del plano x-z). Todas las vigas con la misma seccion."""

    def __init__(self, cim):
        self.cim = cim
        self.nodes = sorted(cim.cols, key=lambda n: (cim.cols[n]['y'], cim.cols[n]['x']))
        self.idx = {n: i for i, n in enumerate(self.nodes)}
        self.elems = []
        for ln in cim.lin:
            for e in range(len(ln.L)):
                self.elems.append((ln.nombre, ln.dir, ln.names[e], ln.names[e + 1], ln.L[e]))
        nd = 3 * len(self.nodes)
        K = np.zeros((nd, nd))
        for (_, dirc, a, b, Le) in self.elems:
            k = 1.0 / Le ** 3 * np.array([[12, 6 * Le, -12, 6 * Le],
                                           [6 * Le, 4 * Le * Le, -6 * Le, 2 * Le * Le],
                                           [-12, -6 * Le, 12, -6 * Le],
                                           [6 * Le, 2 * Le * Le, -6 * Le, 4 * Le * Le]])
            r = 2 if dirc == 'X' else 1
            dofs = [3 * self.idx[a], 3 * self.idx[a] + r, 3 * self.idx[b], 3 * self.idx[b] + r]
            K[np.ix_(dofs, dofs)] += k
        self.K = K

    def asentamiento(self, n_sin, dP, cargas_lin):
        """Retira el apoyo vertical de n_sin y aplica dP (hacia abajo) en ese nudo, junto con cargas
        distribuidas por linea {nombre: [(s1,s2,w)]}. Devuelve fuerzas de extremo por elemento."""
        nd = self.K.shape[0]
        F = np.zeros(nd)
        fefs = {}
        cim = self.cim
        for (nom, dirc, a, b, Le) in self.elems:
            key = 'x' if dirc == 'X' else 'y'
            s0 = cim.cols[a][key]
            fef = np.zeros(4)
            for (p, q, w) in cargas_lin.get(nom, []):
                lo, hi = max(p, s0), min(q, s0 + Le)
                if hi - lo < 1e-9:
                    continue
                xs = np.linspace(lo - s0, hi - s0, 41)
                hh = (hi - lo) / 40
                wt = np.full(41, hh); wt[0] = wt[-1] = hh / 2
                for x, qq in zip(xs, wt):
                    xi = x / Le
                    N = np.array([1 - 3 * xi ** 2 + 2 * xi ** 3, Le * (xi - 2 * xi ** 2 + xi ** 3),
                                  3 * xi ** 2 - 2 * xi ** 3, Le * (-xi ** 2 + xi ** 3)])
                    fef += -w * qq * N
            r = 2 if dirc == 'X' else 1
            dofs = [3 * self.idx[a], 3 * self.idx[a] + r, 3 * self.idx[b], 3 * self.idx[b] + r]
            F[dofs] += fef
            fefs[(nom, a, b)] = (dofs, fef, Le)
        F[3 * self.idx[n_sin]] -= dP
        fix = [3 * self.idx[n] for n in self.nodes if n != n_sin]
        # rotaciones sin rigidez (nudos sin vigas en una direccion) -> fijar para evitar singularidad
        for i in range(nd):
            if i not in fix and abs(self.K[i, i]) < 1e-12:
                fix.append(i)
        free = [i for i in range(nd) if i not in fix]
        u = np.zeros(nd)
        u[free] = np.linalg.solve(self.K[np.ix_(free, free)], F[free])
        out = {}
        for (nom, a, b), (dofs, fef, Le) in fefs.items():
            k = 1.0 / Le ** 3 * np.array([[12, 6 * Le, -12, 6 * Le],
                                           [6 * Le, 4 * Le * Le, -6 * Le, 2 * Le * Le],
                                           [-12, -6 * Le, 12, -6 * Le],
                                           [6 * Le, 2 * Le * Le, -6 * Le, 4 * Le * Le]])
            out[(nom, a, b)] = k @ u[dofs] - fef
        return out


def asentamiento_parrilla(cim):
    """Envolvente del caso de asentamiento con la parrilla completa."""
    par = Parrilla(cim)
    cargas = {}
    for ln in cim.lin:
        cg = [(a, b, 1.2 * w) for (a, b, w) in cim.cargas_parrilla(ln, 'D')] + \
             [(a, b, 1.6 * w) for (a, b, w) in cim.cargas_parrilla(ln, 'L')]
        cargas[ln.nombre] = cg
    env = OrderedDict()
    for n in par.nodes:
        dP = 0.10 * cim.P_col(n, {'D': 1.2, 'L': 1.6})
        fe = par.asentamiento(n, dP, cargas)
        for ln in cim.lin:
            for e in range(len(ln.L)):
                a, b = ln.names[e], ln.names[e + 1]
                f = fe[(ln.nombre, a, b)]
                bi = Z.lado_col(cim.cols[a]['sec']) / 2
                bj = Z.lado_col(cim.cols[b]['sec']) / 2
                xs = np.linspace(bi, ln.L[e] - bj, 41)
                tramos = [None] * len(ln.L)
                tramos[e] = f
                M, V = ln.momentos(tramos, cargas[ln.nombre], e, xs)
                k = (ln.nombre, a, b)
                if k not in env:
                    env[k] = dict(Mmax=M.copy(), Mmin=M.copy(), Vmax=V.copy(), Vmin=V.copy(), xs=xs)
                else:
                    env[k]['Mmax'] = np.maximum(env[k]['Mmax'], M)
                    env[k]['Mmin'] = np.minimum(env[k]['Mmin'], M)
                    env[k]['Vmax'] = np.maximum(env[k]['Vmax'], V)
                    env[k]['Vmin'] = np.minimum(env[k]['Vmin'], V)
    return env


def axial(cim, ni, nj):
    Pu = max(cim.Pu_env(ni)[0][0], cim.Pu_env(nj)[0][0])
    return 0.25 * Z.AA * Pu, Pu
