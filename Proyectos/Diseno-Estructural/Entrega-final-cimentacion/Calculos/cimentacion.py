# -*- coding: utf-8 -*-
"""
Diseno de la cimentacion — Grupo 2 (zapatas aisladas + vigas de amarre).
Unidades: kN, m, kPa; esfuerzos de materiales en MPa donde se indica.
"""
import itertools
import json
import math
from collections import OrderedDict, defaultdict

import numpy as np

# ---------------------------------------------------------------- datos
FC = 21.0          # MPa
FY = 420.0         # MPa
GC = 24.0          # kN/m3
GS = 18.0          # kN/m3 suelo de relleno sobre la zapata
QADM = 210.0       # kPa
QSIS = 2 * QADM    # kPa, H.4.7-1: FS 1.5 en vez de 3.0
DF = 1.70          # m, desde NE+0.00 hasta el fondo de la zapata
REC = 0.075        # m, C.7.7.1(a)
AA = 0.15
R = 5.0
CP_D = 0.10 * GC + 0.80   # contrapiso 0.10 m + baldosa (kN/m2)
CP_L = 2.00               # oficinas (kN/m2)
VA_B, VA_H = 0.50, 0.80   # viga de amarre
VA_TOP = -0.10        # cara superior de la viga de amarre (bajo el contrapiso)
BRAZO_V = 0.10 + 0.80 / 2   # m, de NE+0.00 al eje de la viga de amarre

BARRAS = OrderedDict([(3, (9.5, 71)), (4, (12.7, 129)), (5, (15.9, 199)), (6, (19.1, 284)),
                      (7, (22.2, 387)), (8, (25.4, 510)), (9, (28.7, 645))])

PAT = ('D', 'L', 'Lr', 'G', 'Fx', 'Fxn', 'Fy', 'Fyn')

# ---------------------------------------------------------------- combinaciones


def combos_sismo(fe):
    """32 combinaciones de signo/excentricidad, 100 % + 30 %. fe = factor sobre F (0.2 = 1/R)."""
    out = []
    for prim in ('x', 'y'):
        for s1, e1, s2, e2 in itertools.product((1, -1), (0, 1), (1, -1), (0, 1)):
            c = defaultdict(float)
            if prim == 'x':
                c[('Fx', 'Fxn')[e1]] += s1 * fe
                c[('Fy', 'Fyn')[e2]] += s2 * 0.3 * fe
                lab = '%sEx(e%s) %s 0.3Ey(e%s)' % ('+' if s1 > 0 else '-', '+-'[e1], '+' if s2 > 0 else '-', '+-'[e2])
            else:
                c[('Fy', 'Fyn')[e1]] += s1 * fe
                c[('Fx', 'Fxn')[e2]] += s2 * 0.3 * fe
                lab = '%sEy(e%s) %s 0.3Ex(e%s)' % ('+' if s1 > 0 else '-', '+-'[e1], '+' if s2 > 0 else '-', '+-'[e2])
            out.append((lab, dict(c)))
    return out


def comb(base, extra=None):
    c = defaultdict(float)
    for k, v in base.items():
        c[k] += v
    if extra:
        for k, v in extra.items():
            c[k] += v
    return dict(c)


def combos_servicio(fe):
    """B.2.3 con el factor sismico fe (0.2 para E = Fs/R; 1.0 para H.2.4.3)."""
    L = []
    L.append(('D', {'D': 1}))
    L.append(('D + L', {'D': 1, 'L': 1}))
    L.append(('D + Lr', {'D': 1, 'Lr': 1}))
    L.append(('D + G', {'D': 1, 'G': 1}))
    L.append(('D + 0.75L + 0.75Lr', {'D': 1, 'L': .75, 'Lr': .75}))
    L.append(('D + 0.75L + 0.75G', {'D': 1, 'L': .75, 'G': .75}))
    for lab, e in combos_sismo(0.7 * fe):
        L.append(('D ' + lab.replace('E', '0.7E', 1).replace(' 0.3E', ' 0.21E'), comb({'D': 1}, e)))
    for lab, e in combos_sismo(0.75 * 0.7 * fe):
        L.append(('D + 0.75L + 0.75G ' + lab, comb({'D': 1, 'L': .75, 'G': .75}, e)))
        L.append(('D + 0.75L + 0.75Lr ' + lab, comb({'D': 1, 'L': .75, 'Lr': .75}, e)))
    for lab, e in combos_sismo(0.7 * fe):
        L.append(('0.6D ' + lab, comb({'D': .6}, e)))
    return L


def combos_resistencia(fe=0.2):
    L = []
    L.append(('U1: 1.4D', {'D': 1.4}))
    L.append(('U2: 1.2D + 1.6L + 0.5Lr', {'D': 1.2, 'L': 1.6, 'Lr': .5}))
    L.append(('U3: 1.2D + 1.6L + 0.5G', {'D': 1.2, 'L': 1.6, 'G': .5}))
    L.append(('U4: 1.2D + 1.0L + 1.6Lr', {'D': 1.2, 'L': 1.0, 'Lr': 1.6}))
    L.append(('U5: 1.2D + 1.0L + 1.6G', {'D': 1.2, 'L': 1.0, 'G': 1.6}))
    for lab, e in combos_sismo(fe):
        L.append(('U6: 1.2D + 1.0L ' + lab, comb({'D': 1.2, 'L': 1.0}, e)))
    for lab, e in combos_sismo(fe):
        L.append(('U7: 0.9D ' + lab, comb({'D': .9}, e)))
    return L


# ---------------------------------------------------------------- reacciones
def cargar_reacciones(path='reacciones_e2.json'):
    return json.load(open(path))


def lado_col(sec):
    return {'C1_70x70': 0.70, 'C2_85X85': 0.85, 'C3_100x100': 1.00}[sec]


# ---------------------------------------------------------------- parrilla de vigas de amarre
X_EJES = OrderedDict([('A', 0.0), ('B', 6.35), ('C', 13.6), ('D', 22.0), ('E', 27.0)])
Y_EJES = OrderedDict([('4', 3.0), ('3', 9.75), ('2', 17.0), ('1', 22.0)])


def lineas(cols):
    """Lineas de vigas de amarre: (nombre, direccion, [nombres de columna en orden])."""
    out = []
    for ey, y in Y_EJES.items():
        names = [n for n in cols if abs(cols[n]['y'] - y) < 1e-6]
        names.sort(key=lambda n: cols[n]['x'])
        out.append(('Eje ' + ey, 'X', names))
    for ex, x in X_EJES.items():
        names = [n for n in cols if abs(cols[n]['x'] - x) < 1e-6]
        names.sort(key=lambda n: cols[n]['y'])
        out.append(('Eje ' + ex, 'Y', names))
    return out


class Linea:
    """Viga continua sobre apoyos verticales (zapatas), giro libre en los nudos."""

    def __init__(self, nombre, dirc, names, cols):
        self.nombre, self.dir, self.names = nombre, dirc, names
        key = 'x' if dirc == 'X' else 'y'
        self.s = np.array([cols[n][key] for n in names])
        self.n = len(names)
        self.L = np.diff(self.s)
        EI = 1.0
        nd = 2 * self.n
        K = np.zeros((nd, nd))
        for e, Le in enumerate(self.L):
            k = EI / Le ** 3 * np.array([[12, 6 * Le, -12, 6 * Le],
                                          [6 * Le, 4 * Le * Le, -6 * Le, 2 * Le * Le],
                                          [-12, -6 * Le, 12, -6 * Le],
                                          [6 * Le, 2 * Le * Le, -6 * Le, 4 * Le * Le]])
            idx = [2 * e, 2 * e + 1, 2 * e + 2, 2 * e + 3]
            K[np.ix_(idx, idx)] += k
        self.K = K

    def resolver(self, Mnod, cargas=(), soportes=None):
        """Mnod: momentos nodales en el plano (antihorario +). cargas: (s1, s2, w) hacia abajo (kN/m).
        soportes: indices de apoyos activos (por defecto todos). Devuelve reacciones (arriba +) y
        funcion de momentos por tramo."""
        nd = 2 * self.n
        F = np.zeros(nd)
        F[1::2] += np.asarray(Mnod, float)
        fef = [np.zeros(4) for _ in self.L]
        for (a, b, w) in cargas:
            for e, Le in enumerate(self.L):
                s0, s1_ = self.s[e], self.s[e + 1]
                lo, hi = max(a, s0), min(b, s1_)
                if hi - lo < 1e-9:
                    continue
                # integracion numerica de carga parcial uniforme (hacia abajo)
                xs = np.linspace(lo - s0, hi - s0, 41)
                h = (hi - lo) / 40
                wt = np.full(41, h); wt[0] = wt[-1] = h / 2
                for x, q in zip(xs, wt):
                    xi = x / Le
                    N = np.array([1 - 3 * xi ** 2 + 2 * xi ** 3, Le * (xi - 2 * xi ** 2 + xi ** 3),
                                  3 * xi ** 2 - 2 * xi ** 3, Le * (-xi ** 2 + xi ** 3)])
                    fef[e] += -w * q * N
        for e in range(len(self.L)):
            F[2 * e:2 * e + 4] += fef[e]
        sop = list(range(self.n)) if soportes is None else list(soportes)
        fix = [2 * i for i in sop]
        free = [i for i in range(nd) if i not in fix]
        u = np.zeros(nd)
        u[free] = np.linalg.solve(self.K[np.ix_(free, free)], F[free])
        Rr = self.K @ u - F
        reac = np.array([Rr[2 * i] if i in sop else 0.0 for i in range(self.n)])
        # fuerzas de extremo por tramo (convencion de viga: V y M en extremo izquierdo)
        tramos = []
        for e, Le in enumerate(self.L):
            k = 1.0 / Le ** 3 * np.array([[12, 6 * Le, -12, 6 * Le],
                                           [6 * Le, 4 * Le * Le, -6 * Le, 2 * Le * Le],
                                           [-12, -6 * Le, 12, -6 * Le],
                                           [6 * Le, 2 * Le * Le, -6 * Le, 4 * Le * Le]])
            fe = k @ u[2 * e:2 * e + 4] - fef[e]
            tramos.append(fe)       # [V_i, M_i, V_j, M_j] fuerzas sobre el elemento
        return reac, tramos, u

    def momentos(self, tramos, cargas, e, xs):
        """Momento flector (positivo traccion abajo) y cortante en el tramo e en posiciones locales xs."""
        Vi, Mi = tramos[e][0], tramos[e][1]
        s0 = self.s[e]
        M = []
        V = []
        for x in xs:
            m = -Mi + Vi * x
            v = Vi
            for (a, b, w) in cargas:
                lo, hi = max(a - s0, 0.0), min(b - s0, x)
                if hi > lo:
                    P = w * (hi - lo)
                    m -= P * (x - 0.5 * (lo + hi))
                    v -= P
            M.append(m)
            V.append(v)
        return np.array(M), np.array(V)


def momento_en_plano(dirc, Rm):
    """Momento que la columna aplica a la parrilla, expresado como momento antihorario del plano.
    Rm = (Mx, My) reaccion del apoyo sobre la estructura. La columna aplica -Rm a la cimentacion."""
    Mx, My = -Rm[0], -Rm[1]
    if dirc == 'X':       # plano x-z: antihorario = giro alrededor de -y
        return -My
    return Mx             # plano y-z: antihorario = giro alrededor de +x


# ---------------------------------------------------------------- utilidades de concreto
def As_flexion(Mu, b, d, fc=FC, fy=FY, phi=0.9):
    """Area de acero (m2) para Mu (kN.m) en seccion rectangular b x d (m)."""
    if Mu <= 0:
        return 0.0
    Rn = Mu / (phi * b * d * d) / 1000.0        # MPa
    disc = 1 - 2 * Rn / (0.85 * fc)
    if disc <= 0:
        return float('inf')
    rho = 0.85 * fc / fy * (1 - math.sqrt(disc))
    return rho * b * d


def phiMn(As, b, d, fc=FC, fy=FY, phi=0.9):
    a = As * fy / (0.85 * fc * b)
    return phi * As * fy * 1000 * (d - a / 2)


def ldh(db_mm, fc=FC, fy=FY):
    return 0.24 * fy * db_mm / (1.0 * math.sqrt(fc)) / 1000.0     # m (C.12.5.2)


def ld_tension(db_mm, cb_ktr=2.5, psi_t=1.0, psi_s=None, fc=FC, fy=FY):
    """C.12.2.3 con (cb+Ktr)/db limitado a 2.5."""
    if psi_s is None:
        psi_s = 0.8 if db_mm <= 19.1 else 1.0
    return fy * psi_t * psi_s / (1.1 * 1.0 * math.sqrt(fc) * min(cb_ktr, 2.5)) * db_mm / 1000.0


def ldc(db_mm, fc=FC, fy=FY):
    return max(0.24 * fy / math.sqrt(fc), 0.043 * fy) * db_mm / 1000.0


# ---------------------------------------------------------------- analisis
class Cimentacion:
    def __init__(self, reac_path='reacciones_e2.json'):
        self.cols = cargar_reacciones(reac_path)
        self.lin = [Linea(n, d, names, self.cols) for (n, d, names) in lineas(self.cols)]
        self._grid()

    # ------------------------------------ parrilla por patron
    def cargas_parrilla(self, linea, pat):
        """Cargas gravitacionales sobre la viga de amarre: peso propio (D) y escalera (D, L) en eje 3, D-E."""
        out = []
        if pat == 'D':
            out.append((linea.s[0], linea.s[-1], GC * VA_B * VA_H))
            if linea.nombre == 'Eje 3':
                out.append((23.25, 24.45, 19.64))
        if pat == 'L' and linea.nombre == 'Eje 3':
            out.append((23.25, 24.45, 6.49))
        return out

    def _grid(self):
        """Respuesta de la parrilla por patron: reacciones en cada zapata y fuerzas por tramo."""
        self.gridR = {p: defaultdict(float) for p in PAT}
        self.gridT = {}
        for ln in self.lin:
            for p in PAT:
                # momento en el eje de la viga de amarre: M_base + V * brazo (reacciones del modelo en NE+0.00)
                Mnod = []
                for n in ln.names:
                    c = self.cols[n]['casos'][p]
                    M1 = c[3] - BRAZO_V * c[1]
                    M2 = c[4] + BRAZO_V * c[0]
                    Mnod.append(momento_en_plano(ln.dir, (M1, M2)))
                cg = self.cargas_parrilla(ln, p)
                reac, tramos, u = ln.resolver(Mnod, cg)
                for n, r in zip(ln.names, reac):
                    self.gridR[p][n] += r          # reaccion hacia arriba = carga hacia abajo sobre la zapata
                self.gridT[(ln.nombre, p)] = (tramos, cg)

    # ------------------------------------ cargas en la zapata
    def P_col(self, n, c):
        """Carga axial de la columna (compresion +) para la combinacion c."""
        return sum(f * self.cols[n]['casos'][p][2] for p, f in c.items())

    def P_grid(self, n, c):
        return sum(f * self.gridR[p][n] for p, f in c.items())

    def pesos(self, n, B, h):
        bc = lado_col(self.cols[n]['sec'])
        A = B * B
        Wz = GC * B * B * h
        Wped = GC * bc * bc * (DF - h)                  # columna entre la zapata y NE+0.00
        Ws = GS * (A - bc * bc) * (DF - h - 0.10)       # relleno hasta la cara inferior del contrapiso
        # restar el volumen de las vigas de amarre que ocupan el relleno sobre la zapata
        return Wz, Wped, Ws, CP_D * (A - bc * bc), CP_L * (A - bc * bc)

    def presion_servicio(self, n, B, h, c):
        Wz, Wped, Ws, Wcp, Lcp = self.pesos(n, B, h)
        fd = c.get('D', 0.0)
        fl = c.get('L', 0.0)
        P = self.P_col(n, c) + self.P_grid(n, c) + fd * (Wz + Wped + Ws + Wcp) + fl * Lcp
        return P / (B * B), P

    def revisar(self, n, B, h):
        """Presiones de servicio: B.2.3 con E = Fs/R y H.2.4.3 con E = Fs (solo capacidad portante)."""
        cS = combos_servicio(0.2)
        cH = [(lab, c) for lab, c in combos_servicio(1.0)
              if any(k.startswith('F') for k in c) and abs(c.get('D', 0) - 1.0) < 1e-9]
        q1 = max((self.presion_servicio(n, B, h, c)[0], lab) for lab, c in cS)
        qmin = min((self.presion_servicio(n, B, h, c)[0], lab) for lab, c in cS)
        qH = max((self.presion_servicio(n, B, h, c)[0], lab) for lab, c in cH)
        return q1, qmin, qH

    def dimensionar(self, n, h=0.80, paso=0.05):
        B = 1.0
        while True:
            q1, qmin, qH = self.revisar(n, B, h)
            if q1[0] <= QADM and qH[0] <= QSIS and qmin[0] >= 0:
                return B, q1, qH, qmin
            B = round(B + paso, 3)

    def Pu_env(self, n, fe=0.2):
        """Carga mayorada sobre la zapata (columna + parrilla), envolvente."""
        vals = []
        for lab, c in combos_resistencia(fe):
            vals.append((self.P_col(n, c) + self.P_grid(n, c), lab))
        return max(vals), min(vals)

    def Vbase(self, n, c):
        cs = self.cols[n]['casos']
        Vx = sum(f * cs[p][0] for p, f in c.items())
        Vy = sum(f * cs[p][1] for p, f in c.items())
        return Vx, Vy


# ---------------------------------------------------------------- diseno de una zapata
def disenar_zapata(B, h, bc, Pu, barra=6, fc=FC, fy=FY):
    """Zapata cuadrada B x B x h con columna cuadrada bc, carga mayorada Pu (kN) concentrica."""
    db, Ab = BARRAS[barra]
    db_m = db / 1000.0
    # altura efectiva promedio (dos capas)
    d1 = h - REC - db_m / 2               # capa inferior
    d2 = h - REC - 1.5 * db_m             # capa superior
    d = 0.5 * (d1 + d2)
    qu = Pu / (B * B)
    out = OrderedDict()
    out['qu'] = qu
    out['d1'], out['d2'], out['d'] = d1, d2, d
    # punzonamiento
    bo = 4 * (bc + d)
    Vu_p = Pu - qu * (bc + d) ** 2
    vc = [0.17 * (1 + 2 / 1.0), 0.083 * (40 * d / bo + 2), 0.33]
    vc_min = min(vc)
    phiVc_p = 0.75 * vc_min * math.sqrt(fc) * bo * d * 1000
    out.update(bo=bo, Vu_p=Vu_p, vc=vc, phiVc_p=phiVc_p)
    # cortante en una direccion (capa superior, d2, es la critica)
    x = (B - bc) / 2 - d2
    Vu_1 = qu * B * max(x, 0)
    phiVc_1 = 0.75 * 0.17 * math.sqrt(fc) * B * d2 * 1000
    out.update(x1=x, Vu_1=Vu_1, phiVc_1=phiVc_1)
    # flexion en la cara
    lv = (B - bc) / 2
    Mu = qu * B * lv ** 2 / 2
    As_req = As_flexion(Mu, B, d2)
    As_min = 0.0018 * B * h
    As = max(As_req, As_min)
    nb = math.ceil(As / (Ab * 1e-6))
    smax = min(3 * h, 0.45)
    s_lib = (B - 2 * REC - db_m) / (nb - 1)
    while s_lib > smax:
        nb += 1
        s_lib = (B - 2 * REC - db_m) / (nb - 1)
    As_col = nb * Ab * 1e-6
    out.update(lv=lv, Mu=Mu, As_req=As_req, As_min=As_min, As=As, nb=nb, s=s_lib, As_col=As_col,
               phiMn=phiMn(As_col, B, d2))
    # desarrollo del refuerzo desde la cara
    ld = ld_tension(db, cb_ktr=2.5)
    disp = lv - REC
    out.update(ld=ld, ld_disp=disp)
    # aplastamiento C.10.14
    A1 = bc * bc
    A2 = min(B, bc + 2 * 2 * h) ** 2      # piramide 1:2
    fac = min(math.sqrt(A2 / A1), 2.0)
    phiBn_z = 0.65 * 0.85 * fc * A1 * fac * 1000
    phiBn_c = 0.65 * 0.85 * fc * A1 * 1000
    out.update(phiBn_z=phiBn_z, phiBn_c=phiBn_c, fac_apl=fac)
    out['As_dowel_min'] = 0.005 * A1
    return out
