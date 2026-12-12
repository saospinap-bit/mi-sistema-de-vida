# -*- coding: utf-8 -*-
"""Libro de calculo de la cimentacion (herramienta propia, formulas vivas)."""
import json
import math
from collections import OrderedDict

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as CL
from openpyxl.worksheet.properties import PageSetupProperties

import cimentacion as Z
import vigas_amarre as VA

OUT = 'Diseño cimentación grupo 2.xlsx'
F9 = Font(name='Arial', size=9)
F9B = Font(name='Arial', size=9, bold=True)
F10 = Font(name='Arial', size=10)
F10B = Font(name='Arial', size=10, bold=True)
GRIS = PatternFill('solid', fgColor='FFD9D9D9')
AZUL = PatternFill('solid', fgColor='FFDDEBF7')     # datos de entrada
THIN = Side(style='thin')
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
CEN = Alignment(horizontal='center', vertical='center', wrap_text=True)
LEFT = Alignment(horizontal='left', vertical='center', wrap_text=False)

R = json.load(open('resultados.json'))
COLS = list(R['columnas'].keys())
TIPO_COL = OrderedDict()
for t, z in R['zapatas'].items():
    for n in z['cols']:
        TIPO_COL[n] = t
ORDEN = sorted(COLS, key=lambda n: (list(R['zapatas']).index(TIPO_COL[n]), R['zapatas'][TIPO_COL[n]]['cols'].index(n)))
PAT = list(Z.PAT)


def encabezado(ws, contiene):
    ws.sheet_view.showGridLines = False
    for r, (a, b) in enumerate((('Proyecto:', 'Diseño estructural grupo 2'), ('Diseño:', 'Grupo 2'),
                                ('Contiene:', contiene)), 1):
        ws.cell(r, 2, a).font = F9
        ws.cell(r, 3, b).font = F9
    ws.column_dimensions['A'].width = 2.4


def titulo(ws, r, texto, c=2):
    x = ws.cell(r, c, texto)
    x.font = F10
    return x


def val(ws, r, c, v, fmt='0.00', entrada=False, bold=False):
    x = ws.cell(r, c, v)
    x.font = F9B if bold else F9
    x.border = BOX
    x.alignment = CEN
    if fmt:
        x.number_format = fmt
    if entrada:
        x.fill = AZUL
    return x


def txt(ws, r, c, v, align=LEFT, bold=False):
    x = ws.cell(r, c, v)
    x.font = F9B if bold else F9
    x.alignment = align
    return x


def hdr(ws, r, c, v):
    x = ws.cell(r, c, v)
    x.font = F9
    x.fill = GRIS
    x.border = BOX
    x.alignment = CEN
    return x


wb = openpyxl.Workbook()
# ======================================================================= Datos
ws = wb.active
ws.title = 'Datos'
encabezado(ws, 'Datos generales de la cimentación')
ws.column_dimensions['B'].width = 52
ws.column_dimensions['C'].width = 3
ws.column_dimensions['E'].width = 12
ws.column_dimensions['F'].width = 9
ws.column_dimensions['G'].width = 26
N = OrderedDict()   # nombre -> celda absoluta
fila = 5
titulo(ws, fila, '1. Materiales'); fila += 1
datos = [
    ('fc', "Resistencia del concreto de zapatas y vigas de amarre f'c", Z.FC, 'MPa', 'Entrega 1', '0.0'),
    ('fy', 'Resistencia de fluencia del acero fy (ASTM A706 Gr 60)', Z.FY, 'MPa', 'C.21.1.5.2', '0'),
    ('gc', 'Peso específico del concreto reforzado', Z.GC, 'kN/m³', 'B.3.2', '0.0'),
    ('lam', 'Factor de concreto liviano λ', 1.0, '', 'C.8.6.1', '0.00'),
    ('rec', 'Recubrimiento libre de las zapatas (contra el suelo)', Z.REC, 'm', 'C.7.7.1(a)', '0.000'),
    ('recva', 'Recubrimiento libre de las vigas de amarre (sobre solado)', VA.REC, 'm', 'C.7.7.1(b)', '0.000'),
]
for key, lab, v, u, ref, fmt in datos:
    txt(ws, fila, 2, lab); val(ws, fila, 5, v, fmt, entrada=True); txt(ws, fila, 6, u); txt(ws, fila, 7, ref)
    N[key] = "Datos!$E$%d" % fila; fila += 1
fila += 1
titulo(ws, fila, '2. Suelo de fundación y niveles'); fila += 1
datos = [
    ('qadm', 'Capacidad admisible del terreno, condición estática (FS = 3.0)', Z.QADM, 'kPa', 'Enunciado; Tabla H.4.7-1', '0.0'),
    ('fsest', 'Factor de seguridad indirecto, carga muerta + viva', 3.0, '', 'Tabla H.4.7-1', '0.0'),
    ('fssis', 'Factor de seguridad indirecto, con sismo seudoestático', 1.5, '', 'Tabla H.4.7-1', '0.0'),
    ('gs', 'Peso unitario del relleno compactado sobre la zapata', Z.GS, 'kN/m³', '', '0.0'),
    ('Df', 'Profundidad de desplante (NE+0.00 al fondo de la zapata)', Z.DF, 'm', '', '0.00'),
    ('ecp', 'Espesor del contrapiso (losa maciza sobre el terreno)', 0.10, 'm', 'Plano de cimentación', '0.00'),
    ('acab', 'Acabado de piso del primer nivel (baldosa sobre mortero)', 0.80, 'kN/m²', 'Tabla B.3.4.1-3', '0.00'),
    ('Lcp', 'Carga viva sobre el contrapiso (oficinas)', Z.CP_L, 'kN/m²', 'Tabla B.4.2.1-1', '0.00'),
    ('mu', 'Coeficiente de fricción concreto-suelo para el deslizamiento', 0.45, '', '', '0.00'),
]
for key, lab, v, u, ref, fmt in datos:
    txt(ws, fila, 2, lab); val(ws, fila, 5, v, fmt, entrada=True); txt(ws, fila, 6, u); txt(ws, fila, 7, ref)
    N[key] = "Datos!$E$%d" % fila; fila += 1
txt(ws, fila, 2, 'Capacidad admisible con sismo seudoestático, qadm · FSest / FSsis')
val(ws, fila, 5, '=%s*%s/%s' % (N['qadm'], N['fsest'], N['fssis']), '0.0'); txt(ws, fila, 6, 'kPa'); txt(ws, fila, 7, 'H.2.4.3, Tabla H.4.7-1')
N['qsis'] = "Datos!$E$%d" % fila; fila += 1
txt(ws, fila, 2, 'Carga muerta del contrapiso con su acabado')
val(ws, fila, 5, '=%s*%s+%s' % (N['ecp'], N['gc'], N['acab']), '0.00'); txt(ws, fila, 6, 'kN/m²')
N['cpD'] = "Datos!$E$%d" % fila; fila += 2
titulo(ws, fila, '3. Parámetros sísmicos'); fila += 1
datos = [('Aa', 'Coeficiente de aceleración horizontal pico efectiva Aa', Z.AA, '', 'Tabla A.2.3-2', '0.00'),
         ('R', 'Coeficiente de capacidad de disipación de energía R', Z.R, '', 'Entrega 1, A.3.3', '0.0')]
for key, lab, v, u, ref, fmt in datos:
    txt(ws, fila, 2, lab); val(ws, fila, 5, v, fmt, entrada=True); txt(ws, fila, 6, u); txt(ws, fila, 7, ref)
    N[key] = "Datos!$E$%d" % fila; fila += 1
fila += 1
titulo(ws, fila, '4. Vigas de amarre'); fila += 1
datos = [('bva', 'Ancho de las vigas de amarre', VA.B, 'm', '', '0.00'),
         ('hva', 'Altura de las vigas de amarre', VA.H, 'm', 'C.15.13.3.1', '0.00')]
for key, lab, v, u, ref, fmt in datos:
    txt(ws, fila, 2, lab); val(ws, fila, 5, v, fmt, entrada=True); txt(ws, fila, 6, u); txt(ws, fila, 7, ref)
    N[key] = "Datos!$E$%d" % fila; fila += 1
fila += 1
titulo(ws, fila, '5. Barras de refuerzo'); fila += 1
for c, h in zip(range(2, 6), ('Barra No.', 'db (mm)', 'Ab (mm²)', 'Masa (kg/m)')):
    pass
hdr(ws, fila, 2, 'Barra No.'); hdr(ws, fila, 4, 'db (mm)'); hdr(ws, fila, 5, 'Ab (mm²)'); hdr(ws, fila, 6, 'Masa (kg/m)')
fila += 1
MASA = {3: 0.560, 4: 0.994, 5: 1.552, 6: 2.235, 7: 3.042, 8: 3.973, 9: 5.060}
BAR0 = fila
for nb, (db, ab) in Z.BARRAS.items():
    val(ws, fila, 2, nb, '0'); val(ws, fila, 4, db, '0.0'); val(ws, fila, 5, ab, '0'); val(ws, fila, 6, MASA[nb], '0.000')
    fila += 1
BARS = "Datos!$B$%d:$B$%d" % (BAR0, fila - 1)
DBS = "Datos!$D$%d:$D$%d" % (BAR0, fila - 1)
ABS = "Datos!$E$%d:$E$%d" % (BAR0, fila - 1)
MAS = "Datos!$F$%d:$F$%d" % (BAR0, fila - 1)


def db_of(cell):
    return 'INDEX(%s,MATCH(%s,%s,0))' % (DBS, cell, BARS)


def ab_of(cell):
    return 'INDEX(%s,MATCH(%s,%s,0))' % (ABS, cell, BARS)


# ======================================================================= Reacciones
ws = wb.create_sheet('Reacciones')
encabezado(ws, 'Reacciones en la base de las columnas y cargas de la parrilla de vigas de amarre')
titulo(ws, 5, '1. Fuerza axial de las columnas sobre la cimentación por patrón de carga (kN, compresión positiva)')
titulo(ws, 6, '   P = reacción vertical del modelo en NE+0.00 + reacción de la parrilla de vigas de amarre (momentos de base, peso propio y escalera)')
r0 = 8
hdr(ws, r0, 2, 'Columna'); hdr(ws, r0, 3, 'x (m)'); hdr(ws, r0, 4, 'y (m)'); hdr(ws, r0, 5, 'Sección'); hdr(ws, r0, 6, 'b (m)')
c0 = 7
for k, p in enumerate(PAT):
    hdr(ws, r0 - 1, c0 + k, 'Modelo') if k == 0 else None
    hdr(ws, r0, c0 + k, p)
    hdr(ws, r0, c0 + 8 + k, p)
    hdr(ws, r0, c0 + 16 + k, p)
ws.cell(r0 - 1, c0).value = 'Reacción vertical del modelo, F3'
ws.cell(r0 - 1, c0 + 8).value = 'Reacción de la parrilla de vigas de amarre, ΔP'
ws.cell(r0 - 1, c0 + 16).value = 'Total sobre la zapata, P = F3 + ΔP'
for cc in (c0, c0 + 8, c0 + 16):
    ws.merge_cells(start_row=r0 - 1, start_column=cc, end_row=r0 - 1, end_column=cc + 7)
    ws.cell(r0 - 1, cc).font = F9; ws.cell(r0 - 1, cc).fill = GRIS; ws.cell(r0 - 1, cc).alignment = CEN
ROWCOL = {}
for i, n in enumerate(COLS):
    r = r0 + 1 + i
    ROWCOL[n] = r
    c = R['columnas'][n]
    val(ws, r, 2, n, None); val(ws, r, 3, c['x'], '0.00'); val(ws, r, 4, c['y'], '0.00')
    val(ws, r, 5, {'C1_70x70': 'C1', 'C2_85X85': 'C2', 'C3_100x100': 'C3'}[c['sec']], None); val(ws, r, 6, c['bc'], '0.00')
    for k, p in enumerate(PAT):
        val(ws, r, c0 + k, round(c['reac'][p][2], 2), '0.0')
        val(ws, r, c0 + 8 + k, round(c['grid'][p], 2), '0.0')
        val(ws, r, c0 + 16 + k, '=%s%d+%s%d' % (CL(c0 + k), r, CL(c0 + 8 + k), r), '0.0')
rS = r0 + 1 + len(COLS)
txt(ws, rS, 2, 'Suma', bold=True)
for k in range(24):
    val(ws, rS, c0 + k, '=SUM(%s%d:%s%d)' % (CL(c0 + k), r0 + 1, CL(c0 + k), rS - 1), '0.0', bold=True)
PTOT = {n: ("Reacciones!$%s$%d:$%s$%d" % (CL(c0 + 16), ROWCOL[n], CL(c0 + 23), ROWCOL[n])) for n in COLS}
FCOL = {n: ("Reacciones!$%s$%d:$%s$%d" % (CL(c0), ROWCOL[n], CL(c0 + 7), ROWCOL[n])) for n in COLS}
BCOL = {n: "Reacciones!$F$%d" % ROWCOL[n] for n in COLS}
# cortantes y momentos en la base
r1 = rS + 3
titulo(ws, r1, '2. Cortantes y momentos en la base por patrón de carga (reacciones del modelo; kN y kN·m)')
r1 += 2
heads = [('F1 (kN)', 0), ('F2 (kN)', 1), ('M1 (kN·m)', 3), ('M2 (kN·m)', 4)]
hdr(ws, r1, 2, 'Columna')
col = 3
for lab, idx in heads:
    ws.cell(r1 - 1, col).value = lab
    ws.merge_cells(start_row=r1 - 1, start_column=col, end_row=r1 - 1, end_column=col + 7)
    ws.cell(r1 - 1, col).font = F9; ws.cell(r1 - 1, col).fill = GRIS; ws.cell(r1 - 1, col).alignment = CEN
    for k, p in enumerate(PAT):
        hdr(ws, r1, col + k, p)
    col += 8
VROW = {}
for i, n in enumerate(COLS):
    r = r1 + 1 + i
    VROW[n] = r
    val(ws, r, 2, n, None)
    col = 3
    for lab, idx in heads:
        for k, p in enumerate(PAT):
            val(ws, r, col + k, round(R['columnas'][n]['reac'][p][idx], 2), '0.0')
        col += 8
rS2 = r1 + 1 + len(COLS)
txt(ws, rS2, 2, 'Suma', bold=True)
for k in range(32):
    val(ws, rS2, 3 + k, '=SUM(%s%d:%s%d)' % (CL(3 + k), r1 + 1, CL(3 + k), rS2 - 1), '0.0', bold=True)
FX_SUM = "Reacciones!$%s$%d" % (CL(3 + 4), rS2)    # F1 para Fx
FY_SUM = "Reacciones!$%s$%d" % (CL(3 + 8 + 6), rS2)  # F2 para Fy
ws.column_dimensions['B'].width = 9
for k in range(3, 3 + 33):
    ws.column_dimensions[CL(k)].width = 8.5
ws.freeze_panes = 'C9'

# ======================================================================= Combinaciones
ws = wb.create_sheet('Combinaciones')
encabezado(ws, 'Combinaciones de carga para la cimentación (NSR-10, B.2.3, B.2.4 y H.2.4.3)')
titulo(ws, 5, 'Coeficientes de cada patrón. Fx, Fxn, Fy y Fyn son las fuerzas sísmicas Fs sin reducir (excentricidad accidental + y −).')
titulo(ws, 6, 'Servicio: E = Fs/R (B.2.3.2). Seudoestático: E = Fs con R = 1.0 (H.2.4.3). Resistencia: E = Fs/R (B.2.4.2.1).')
r0 = 8
hdr(ws, r0, 2, 'No.'); hdr(ws, r0, 3, 'Grupo'); hdr(ws, r0, 4, 'Combinación')
for k, p in enumerate(PAT):
    hdr(ws, r0, 5 + k, p)
ws.column_dimensions['B'].width = 6
ws.column_dimensions['C'].width = 16
ws.column_dimensions['D'].width = 46
for k in range(8):
    ws.column_dimensions[CL(5 + k)].width = 8
GRUPOS = OrderedDict()
r = r0 + 1
num = 1
for grupo, lista in (('Servicio', Z.combos_servicio(0.2)),
                     ('Seudoestático', [(l, c) for l, c in Z.combos_servicio(1.0)
                                        if any(k.startswith('F') for k in c) and abs(c.get('D', 0) - 1) < 1e-9]),
                     ('Resistencia', Z.combos_resistencia(0.2)),
                     ('Resistencia 2E', [(l.replace('U6:', 'U6 (2E):').replace('U7:', 'U7 (2E):'), c)
                                         for l, c in Z.combos_resistencia(0.4) if l.startswith(('U6', 'U7'))])):
    ini = r
    for lab, c in lista:
        val(ws, r, 2, num, '0'); txt(ws, r, 3, grupo); txt(ws, r, 4, lab)
        for k, p in enumerate(PAT):
            val(ws, r, 5 + k, round(c.get(p, 0.0), 4), '0.000')
        r += 1
        num += 1
    GRUPOS[grupo] = (ini, r - 1)
ws.freeze_panes = 'E9'


def coef_rng(rr):
    return "Combinaciones!$E$%d:$L$%d" % (rr, rr)


def coef(rr, p):
    return "Combinaciones!$%s$%d" % (CL(5 + PAT.index(p)), rr)


# ======================================================================= Presiones (matriz)
ws = wb.create_sheet('Presiones')
encabezado(ws, 'Presión sobre el terreno y carga mayorada por combinación y por zapata')
titulo(ws, 5, 'q = [Σ coef·P + coef_D·(peso de zapata, columna, relleno y contrapiso) + coef_L·(carga viva del contrapiso)] / B²   (kPa)')
titulo(ws, 6, 'Pu = Σ coef·P (kN). Las presiones de servicio se comparan con qadm y las seudoestáticas con qadm·FSest/FSsis.')
r0 = 8
hdr(ws, r0, 2, 'No.'); hdr(ws, r0, 3, 'Combinación')
for i, n in enumerate(ORDEN):
    hdr(ws, r0, 4 + i, n)
ws.column_dimensions['B'].width = 6
ws.column_dimensions['C'].width = 46
for i in range(len(ORDEN)):
    ws.column_dimensions[CL(4 + i)].width = 8
# filas de peso por zapata (de la hoja Zapatas) se referencian por nombre
WD = {}
WL = {}
AREA = {}
RNG = {}
r = r0 + 1
for grupo in ('Servicio', 'Seudoestático', 'Resistencia', 'Resistencia 2E'):
    a, b = GRUPOS[grupo]
    titulo(ws, r, grupo)
    r += 1
    ini = r
    for rr in range(a, b + 1):
        val(ws, r, 2, '=Combinaciones!B%d' % rr, '0')
        txt(ws, r, 3, '=Combinaciones!D%d' % rr)
        for i, n in enumerate(ORDEN):
            Pexpr = 'SUMPRODUCT(%s,%s)' % (coef_rng(rr), PTOT[n])
            if grupo.startswith('Resistencia'):
                f = '=' + Pexpr
                fmt = '0'
            else:
                f = '=(%s+%s*Zapatas!$%s$%%(wd)d+%s*Zapatas!$%s$%%(wl)d)/Zapatas!$%s$%%(ar)d' % (
                    Pexpr, coef(rr, 'D'), '%(cwd)s', coef(rr, 'L'), '%(cwl)s', '%(car)s')
                fmt = '0.0'
            ws.cell(r, 4 + i).value = f          # se completa luego con filas de Zapatas
            val(ws, r, 4 + i, ws.cell(r, 4 + i).value, fmt)
        r += 1
    RNG[grupo] = (ini, r - 1)
    r += 1
ws.freeze_panes = 'D9'
PRES = ws

# ======================================================================= Zapatas
ws = wb.create_sheet('Zapatas')
encabezado(ws, 'Dimensionamiento de las zapatas y verificación de la presión sobre el terreno')
titulo(ws, 5, '1. Tipos de zapata (dimensiones adoptadas)')
r = 7
hdr(ws, r, 2, 'Tipo'); hdr(ws, r, 3, 'B (m)'); hdr(ws, r, 4, 'h (m)'); hdr(ws, r, 5, 'Barra No.')
TROW = {}
for t, z in R['zapatas'].items():
    r += 1
    TROW[t] = r
    val(ws, r, 2, t, None); val(ws, r, 3, z['B'], '0.00', entrada=True); val(ws, r, 4, z['h'], '0.00', entrada=True)
    val(ws, r, 5, 6, '0', entrada=True)
r += 3
titulo(ws, r, '2. Presión sobre el terreno por zapata')
r += 2
heads = ['Columna', 'Tipo', 'b col (m)', 'B (m)', 'h (m)', 'A (m²)', 'Zapata (kN)', 'Columna bajo NE+0.00 (kN)',
         'Relleno (kN)', 'Contrapiso D (kN)', 'Contrapiso L (kN)', 'Peso D adicional (kN)', 'q máx servicio (kPa)',
         'q mín servicio (kPa)', 'q máx seudoest. (kPa)', 'qadm (kPa)', 'q sismo adm (kPa)', 'Cumple', 'Pu máx (kN)', 'Pu mín (kN)']
for k, h in enumerate(heads):
    hdr(ws, r, 2 + k, h)
ws.row_dimensions[r].height = 36
ZROW = {}
for n in ORDEN:
    r += 1
    ZROW[n] = r
    t = TIPO_COL[n]
    val(ws, r, 2, n, None); val(ws, r, 3, t, None)
    val(ws, r, 4, '=%s' % BCOL[n], '0.00')
    val(ws, r, 5, '=VLOOKUP(C%d,$B$8:$E$11,2,FALSE)' % r, '0.00')
    val(ws, r, 6, '=VLOOKUP(C%d,$B$8:$E$11,3,FALSE)' % r, '0.00')
    val(ws, r, 7, '=E%d^2' % r, '0.00')
    val(ws, r, 8, '=%s*G%d*F%d' % (N['gc'], r, r), '0.0')
    val(ws, r, 9, '=%s*D%d^2*(%s-F%d)' % (N['gc'], r, N['Df'], r), '0.0')
    val(ws, r, 10, '=%s*(G%d-D%d^2)*(%s-F%d-%s)' % (N['gs'], r, r, N['Df'], r, N['ecp']), '0.0')
    val(ws, r, 11, '=%s*(G%d-D%d^2)' % (N['cpD'], r, r), '0.0')
    val(ws, r, 12, '=%s*(G%d-D%d^2)' % (N['Lcp'], r, r), '0.0')
    val(ws, r, 13, '=H%d+I%d+J%d+K%d' % (r, r, r, r), '0.0')
    col = 4 + ORDEN.index(n)
    a, b = RNG['Servicio']
    val(ws, r, 14, '=MAX(Presiones!%s%d:%s%d)' % (CL(col), a, CL(col), b), '0.0')
    val(ws, r, 15, '=MIN(Presiones!%s%d:%s%d)' % (CL(col), a, CL(col), b), '0.0')
    a, b = RNG['Seudoestático']
    val(ws, r, 16, '=MAX(Presiones!%s%d:%s%d)' % (CL(col), a, CL(col), b), '0.0')
    val(ws, r, 17, '=%s' % N['qadm'], '0.0')
    val(ws, r, 18, '=%s' % N['qsis'], '0.0')
    val(ws, r, 19, '=IF(AND(N%d<=Q%d,P%d<=R%d,O%d>=0),"Sí","No")' % (r, r, r, r, r), None)
    a, b = RNG['Resistencia']
    val(ws, r, 20, '=MAX(Presiones!%s%d:%s%d)' % (CL(col), a, CL(col), b), '0')
    val(ws, r, 21, '=MIN(Presiones!%s%d:%s%d)' % (CL(col), a, CL(col), b), '0')
ws.column_dimensions['B'].width = 9
for k in range(3, 23):
    ws.column_dimensions[CL(k)].width = 10.5
# completar formulas de Presiones con las filas de Zapatas
for rr in range(1, PRES.max_row + 1):
    for i, n in enumerate(ORDEN):
        c = PRES.cell(rr, 4 + i)
        if isinstance(c.value, str) and '%(wd)d' in c.value:
            c.value = c.value % dict(wd=ZROW[n], wl=ZROW[n], ar=ZROW[n], cwd='M', cwl='L', car='G')
# deslizamiento global
r += 3
titulo(ws, r, '3. Deslizamiento de la cimentación (verificación global)')
r += 1
txt(ws, r, 2, 'Cortante sísmico en la base, sin reducir por R (H.2.4.3), Vs'); val(ws, r, 5, '=ABS(%s)' % FX_SUM, '0.0'); txt(ws, r, 6, 'kN'); rV = r
r += 1
txt(ws, r, 2, 'Fuerza horizontal de servicio, 0.7·Vs (B.2.3-10)'); val(ws, r, 5, '=0.7*E%d' % rV, '0.0'); txt(ws, r, 6, 'kN'); rH = r
r += 1
txt(ws, r, 2, 'Carga vertical mínima, 0.6·(D + pesos de la cimentación)')
val(ws, r, 5, '=0.6*(Reacciones!%s%d+SUM(M%d:M%d))' % (CL(7 + 16), rS, min(ZROW.values()), max(ZROW.values())), '0.0'); txt(ws, r, 6, 'kN'); rN = r
r += 1
txt(ws, r, 2, 'Resistencia por fricción, μ·N'); val(ws, r, 5, '=%s*E%d' % (N['mu'], rN), '0.0'); txt(ws, r, 6, 'kN'); rF = r
r += 1
txt(ws, r, 2, 'Factor de seguridad al deslizamiento, μ·N / 0.7Vs'); val(ws, r, 5, '=E%d/E%d' % (rF, rH), '0.00'); rFS = r
r += 1
txt(ws, r, 2, 'Factor de seguridad mínimo (Tabla H.2.4-1, con sismo)'); val(ws, r, 5, 1.10, '0.00', entrada=True)
r += 1
txt(ws, r, 2, 'Cumple'); val(ws, r, 5, '=IF(E%d>=E%d,"Sí","No")' % (rFS, rFS + 1), None)
ws.freeze_panes = 'C1'

# ======================================================================= Diseño zapatas
ws = wb.create_sheet('Diseño zapatas')
encabezado(ws, 'Diseño estructural de las zapatas tipo (C.15, C.11.11, C.10.5.4, C.10.14, C.12)')
ws.column_dimensions['B'].width = 58
for k in range(4, 9):
    ws.column_dimensions[CL(k)].width = 12
ws.column_dimensions['I'].width = 22
r = 5
hdr(ws, r, 2, 'Concepto'); hdr(ws, r, 3, '')
for k, t in enumerate(R['zapatas']):
    hdr(ws, r, 4 + k, t)
hdr(ws, r, 8, 'Unidad'); hdr(ws, r, 9, 'Referencia')
lineas_d = []


def fila_d(label, expr_fn, unit, ref, fmt='0.000'):
    global r
    r += 1
    txt(ws, r, 2, label)
    for k, t in enumerate(R['zapatas']):
        c = CL(4 + k)
        val(ws, r, 4 + k, expr_fn(t, c, r), fmt)
    txt(ws, r, 8, unit); txt(ws, r, 9, ref)
    return r


RD = {}
RD['B'] = fila_d('Lado de la zapata, B', lambda t, c, rr: '=Zapatas!C%d' % TROW[t], 'm', 'Hoja Zapatas', '0.00')
RD['h'] = fila_d('Altura de la zapata, h', lambda t, c, rr: '=Zapatas!D%d' % TROW[t], 'm', '', '0.00')
RD['bar'] = fila_d('Barra del refuerzo inferior (No.)', lambda t, c, rr: '=Zapatas!E%d' % TROW[t], '', '', '0')
RD['db'] = fila_d('Diámetro de la barra, db', lambda t, c, rr: '=%s' % db_of('%s%d' % (c, RD['bar'])), 'mm', '', '0.0')
RD['ab'] = fila_d('Área de la barra, Ab', lambda t, c, rr: '=%s' % ab_of('%s%d' % (c, RD['bar'])), 'mm²', '', '0')


def maxcol_type(t, col_letter_fn, f='MAX'):
    rows = [ZROW[n] for n in R['zapatas'][t]['cols']]
    return '%s(%s)' % (f, ','.join('Zapatas!%s%d' % (col_letter_fn, x) for x in rows))


RD['bc'] = fila_d('Lado de la columna menor del tipo, b (envolvente)', lambda t, c, rr: '=' + maxcol_type(t, 'D', 'MIN'), 'm', '', '0.00')
RD['Pu'] = fila_d('Carga mayorada máxima de las columnas del tipo, Pu', lambda t, c, rr: '=' + maxcol_type(t, 'T'), 'kN', 'Hoja Zapatas', '0.0')
RD['qu'] = fila_d('Presión mayorada del suelo, qu = Pu / B²', lambda t, c, rr: '=%s%d/%s%d^2' % (c, RD['Pu'], c, RD['B']), 'kPa', 'CR15.2', '0.0')
RD['d1'] = fila_d('Altura efectiva capa inferior, d1 = h − r − db/2', lambda t, c, rr: '=%s%d-%s-%s%d/2000' % (c, RD['h'], N['rec'], c, RD['db']), 'm', 'C.7.7.1(a)')
RD['d2'] = fila_d('Altura efectiva capa superior, d2 = h − r − 1.5 db', lambda t, c, rr: '=%s%d-%s-1.5*%s%d/1000' % (c, RD['h'], N['rec'], c, RD['db']), 'm', '')
RD['d'] = fila_d('Altura efectiva promedio, d', lambda t, c, rr: '=(%s%d+%s%d)/2' % (c, RD['d1'], c, RD['d2']), 'm', '')
r += 1
txt(ws, r + 1, 2, 'Cortante en dos direcciones (punzonamiento)', bold=True); r += 1
RD['bo'] = fila_d('Perímetro crítico a d/2 de la cara, bo = 4(b + d)', lambda t, c, rr: '=4*(%s%d+%s%d)' % (c, RD['bc'], c, RD['d']), 'm', 'C.11.11.1.2')
RD['Vup'] = fila_d('Vu = Pu − qu (b + d)²', lambda t, c, rr: '=%s%d-%s%d*(%s%d+%s%d)^2' % (c, RD['Pu'], c, RD['qu'], c, RD['bc'], c, RD['d']), 'kN', '', '0.0')
RD['vc1'] = fila_d('vc (a) = 0.17 (1 + 2/β) λ √f\'c, β = 1', lambda t, c, rr: '=0.17*(1+2/1)*%s*SQRT(%s)' % (N['lam'], N['fc']), 'MPa', 'C.11-31')
RD['vc2'] = fila_d('vc (b) = 0.083 (αs d / bo + 2) λ √f\'c, αs = 40', lambda t, c, rr: '=0.083*(40*%s%d/%s%d+2)*%s*SQRT(%s)' % (c, RD['d'], c, RD['bo'], N['lam'], N['fc']), 'MPa', 'C.11-32')
RD['vc3'] = fila_d('vc (c) = 0.33 λ √f\'c', lambda t, c, rr: '=0.33*%s*SQRT(%s)' % (N['lam'], N['fc']), 'MPa', 'C.11-33')
RD['phiVcp'] = fila_d('φVc = 0.75 · mín(vc) · bo · d', lambda t, c, rr: '=0.75*MIN(%s%d,%s%d,%s%d)*%s%d*%s%d*1000' % (c, RD['vc1'], c, RD['vc2'], c, RD['vc3'], c, RD['bo'], c, RD['d']), 'kN', 'C.9.3.2.3', '0.0')
RD['rp'] = fila_d('Relación Vu / φVc', lambda t, c, rr: '=%s%d/%s%d' % (c, RD['Vup'], c, RD['phiVcp']), '', '', '0.00')
r += 1
txt(ws, r + 1, 2, 'Cortante en una dirección', bold=True); r += 1
RD['x1'] = fila_d('Distancia de la sección crítica al borde, (B − b)/2 − d2', lambda t, c, rr: '=(%s%d-%s%d)/2-%s%d' % (c, RD['B'], c, RD['bc'], c, RD['d2']), 'm', 'C.11.1.3.1')
RD['Vu1'] = fila_d('Vu = qu · B · x', lambda t, c, rr: '=%s%d*%s%d*MAX(%s%d,0)' % (c, RD['qu'], c, RD['B'], c, RD['x1']), 'kN', '', '0.0')
RD['phiVc1'] = fila_d('φVc = 0.75 · 0.17 λ √f\'c · B · d2', lambda t, c, rr: '=0.75*0.17*%s*SQRT(%s)*%s%d*%s%d*1000' % (N['lam'], N['fc'], c, RD['B'], c, RD['d2']), 'kN', 'C.11-3', '0.0')
RD['r1'] = fila_d('Relación Vu / φVc', lambda t, c, rr: '=%s%d/%s%d' % (c, RD['Vu1'], c, RD['phiVc1']), '', '', '0.00')
r += 1
txt(ws, r + 1, 2, 'Flexión en la cara de la columna', bold=True); r += 1
RD['lv'] = fila_d('Voladizo, lv = (B − b)/2', lambda t, c, rr: '=(%s%d-%s%d)/2' % (c, RD['B'], c, RD['bc']), 'm', 'C.15.4.2(a)')
RD['Mu'] = fila_d('Mu = qu · B · lv² / 2', lambda t, c, rr: '=%s%d*%s%d*%s%d^2/2' % (c, RD['qu'], c, RD['B'], c, RD['lv']), 'kN·m', '', '0.0')
RD['Rn'] = fila_d('Rn = Mu / (φ B d2²), φ = 0.90', lambda t, c, rr: '=%s%d/(0.9*%s%d*%s%d^2)/1000' % (c, RD['Mu'], c, RD['B'], c, RD['d2']), 'MPa', 'C.9.3.2.1', '0.0000')
RD['rho'] = fila_d("ρ = 0.85 f'c / fy · [1 − √(1 − 2Rn / (0.85 f'c))]", lambda t, c, rr: '=0.85*%s/%s*(1-SQRT(1-2*%s%d/(0.85*%s)))' % (N['fc'], N['fy'], c, RD['Rn'], N['fc']), '', '', '0.00000')
RD['Asr'] = fila_d('As requerida = ρ · B · d2', lambda t, c, rr: '=%s%d*%s%d*%s%d*1000000' % (c, RD['rho'], c, RD['B'], c, RD['d2']), 'mm²', '', '0')
RD['Asm'] = fila_d('As mínima = 0.0018 · B · h', lambda t, c, rr: '=0.0018*%s%d*%s%d*1000000' % (c, RD['B'], c, RD['h']), 'mm²', 'C.10.5.4, C.7.12.2.1', '0')
RD['As'] = fila_d('As de diseño', lambda t, c, rr: '=MAX(%s%d,%s%d)' % (c, RD['Asr'], c, RD['Asm']), 'mm²', '', '0')
RD['smax'] = fila_d('Separación máxima, mín(3h; 0.45 m)', lambda t, c, rr: '=MIN(3*%s%d,0.45)' % (c, RD['h']), 'm', 'C.10.5.4', '0.00')
RD['nb'] = fila_d('Número de barras', lambda t, c, rr: '=MAX(ROUNDUP(%s%d/%s%d,0),ROUNDUP((%s%d-2*%s-%s%d/1000)/%s%d,0)+1)' % (c, RD['As'], c, RD['ab'], c, RD['B'], N['rec'], c, RD['db'], c, RD['smax']), '', '', '0')
RD['s'] = fila_d('Separación entre centros, s = (B − 2r − db)/(n − 1)', lambda t, c, rr: '=(%s%d-2*%s-%s%d/1000)/(%s%d-1)' % (c, RD['B'], N['rec'], c, RD['db'], c, RD['nb']), 'm', '', '0.000')
RD['Asc'] = fila_d('As colocada', lambda t, c, rr: '=%s%d*%s%d' % (c, RD['nb'], c, RD['ab']), 'mm²', '', '0')
RD['a'] = fila_d("Profundidad del bloque, a = As fy / (0.85 f'c B)", lambda t, c, rr: '=%s%d*%s/(0.85*%s*%s%d*1000)' % (c, RD['Asc'], N['fy'], N['fc'], c, RD['B']), 'mm', '', '0.0')
RD['phiMn'] = fila_d('φMn = 0.90 As fy (d2 − a/2)', lambda t, c, rr: '=0.9*%s%d*%s*(%s%d-%s%d/2000)/1000' % (c, RD['Asc'], N['fy'], c, RD['d2'], c, RD['a']), 'kN·m', '', '0.0')
RD['rm'] = fila_d('Relación Mu / φMn', lambda t, c, rr: '=%s%d/%s%d' % (c, RD['Mu'], c, RD['phiMn']), '', '', '0.00')
r += 1
txt(ws, r + 1, 2, 'Desarrollo del refuerzo y transmisión de la carga de la columna', bold=True); r += 1
RD['ld'] = fila_d('ld = fy ψt ψs / (1.1 λ √f\'c · 2.5) · db, ψs = 0.8 (No. 6)', lambda t, c, rr: '=%s*1*IF(%s%d<=6,0.8,1)/(1.1*%s*SQRT(%s)*2.5)*%s%d/1000' % (N['fy'], c, RD['bar'], N['lam'], N['fc'], c, RD['db']), 'm', 'C.12.2.3')
RD['ldd'] = fila_d('Longitud disponible desde la cara, lv − r', lambda t, c, rr: '=%s%d-%s' % (c, RD['lv'], N['rec']), 'm', 'C.15.6.3', '0.000')
RD['ok_ld'] = fila_d('Cumple el desarrollo', lambda t, c, rr: '=IF(%s%d<=%s%d,"Sí","No")' % (c, RD['ld'], c, RD['ldd']), '', '', None)
RD['A2'] = fila_d('Área de apoyo A2 (pirámide 1:2 dentro de la zapata)', lambda t, c, rr: '=MIN(%s%d,%s%d+4*%s%d)^2' % (c, RD['B'], c, RD['bc'], c, RD['h']), 'm²', 'C.10.14.1', '0.00')
RD['fapl'] = fila_d('Factor √(A2/A1) ≤ 2', lambda t, c, rr: '=MIN(SQRT(%s%d/%s%d^2),2)' % (c, RD['A2'], c, RD['bc']), '', '', '0.00')
RD['phiBn'] = fila_d("φBn = 0.65 · 0.85 f'c A1 · √(A2/A1)", lambda t, c, rr: '=0.65*0.85*%s*%s%d^2*%s%d*1000' % (N['fc'], c, RD['bc'], c, RD['fapl']), 'kN', 'C.10.14.1', '0.0')
RD['rb'] = fila_d('Relación Pu / φBn', lambda t, c, rr: '=%s%d/%s%d' % (c, RD['Pu'], c, RD['phiBn']), '', '', '0.00')
RD['dow'] = fila_d('Refuerzo mínimo a través de la interfaz, 0.005 Ag', lambda t, c, rr: '=0.005*%s%d^2*1000000' % (c, RD['bc']), 'mm²', 'C.15.8.2.1', '0')
RD['ldh9'] = fila_d('ldh de barra No. 9 de columna = 0.24 fy db / (λ √f\'c)', lambda t, c, rr: '=0.24*%s*28.7/(%s*SQRT(%s))/1000' % (N['fy'], N['lam'], N['fc']), 'm', 'C.12.5.2', '0.000')
RD['ldc9'] = fila_d('ldc de barra No. 9 de columna', lambda t, c, rr: '=MAX(0.24*%s/(%s*SQRT(%s)),0.043*%s)*28.7/1000' % (N['fy'], N['lam'], N['fc'], N['fy']), 'm', 'C.12.3.2', '0.000')
RD['hdisp'] = fila_d('Altura disponible para el anclaje, h − r − 2 db', lambda t, c, rr: '=%s%d-%s-2*%s%d/1000' % (c, RD['h'], N['rec'], c, RD['db']), 'm', '', '0.000')
RD['ok_h'] = fila_d('Cumple el anclaje de la columna en la zapata', lambda t, c, rr: '=IF(MAX(%s%d,%s%d)<=%s%d,"Sí","No")' % (c, RD['ldh9'], c, RD['ldc9'], c, RD['hdisp']), '', 'C.15.8.1.3, C.12.17', None)
RD['h150'] = fila_d('Altura sobre el refuerzo inferior, h − r − db ≥ 0.15 m', lambda t, c, rr: '=%s%d-%s-%s%d/1000' % (c, RD['h'], N['rec'], c, RD['db']), 'm', 'C.15.7', '0.000')
ws.freeze_panes = 'D6'

# ======================================================================= Vigas de amarre
ws = wb.create_sheet('Vigas de amarre')
encabezado(ws, 'Diseño de las vigas de amarre (C.15.13, A.3.6.4.2, C.21.3.3, C.21.3.4)')
titulo(ws, 5, 'Momentos y cortantes de diseño de la parrilla de vigas de amarre: envolvente de las combinaciones de resistencia y del caso de asentamiento (10 % de Pu).')
VAR = VA.disenar(R)
r = 7
heads = ['Tramo', 'Tipo', 'L ejes (m)', 'ln (m)', 'Barras No. 8 arriba = abajo', 'Mu sup (kN·m)', 'Mu inf (kN·m)', 'Pu máx (kN)',
         'Tu = 0.25 Aa Pu (kN)', 'd (m)', 'As req sup (mm²)', 'As req inf (mm²)', 'As colocado (mm²)', 'ρ', 'a (mm)', 'φMn (kN·m)',
         'Cumple flexión', 'Vg (kN)', 'Va = 2Mn/ln + Vg (kN)', 'Vb con 2E (kN)', 'Vu asent. (kN)', 'Vu E (kN)', 'Vu diseño (kN)',
         'Vc (kN)', 'Vs (kN)', 's req (m)', 's zona 2h (m)', 's centro (m)', 'Estribos zona 2h', 'Estribos centro']
for k, h in enumerate(heads):
    hdr(ws, r, 2 + k, h)
ws.row_dimensions[r].height = 48
txt(ws, 6, 2, 'Estribos No. 4 de dos ramas; d = h − r − dbe − db/2')
for k, v in VAR.items():
    r += 1
    val(ws, r, 2, '%s %s–%s' % (v['linea'], v['i'], v['j']), None)
    val(ws, r, 3, v['tipo'], None)
    val(ws, r, 4, round(v['L'], 3), '0.00'); val(ws, r, 5, round(v['ln'], 3), '0.00')
    val(ws, r, 6, v['n'], '0', entrada=True)
    val(ws, r, 7, round(v['Msup'], 1), '0.0'); val(ws, r, 8, round(v['Minf'], 1), '0.0'); val(ws, r, 9, round(v['Pu'], 1), '0.0')
    val(ws, r, 10, '=0.25*%s*I%d' % (N['Aa'], r), '0.0')
    val(ws, r, 11, '=%s-%s-12.7/1000-25.4/2000' % (N['hva'], N['recva']), '0.0000')
    for col, mc in ((12, 'G'), (13, 'H')):
        val(ws, r, col, '=0.85*%s/%s*(1-SQRT(1-2*(%s%d/(0.9*%s*K%d^2)/1000)/(0.85*%s)))*%s*K%d*1000000+J%d/(0.9*%s)*1000/2'
            % (N['fc'], N['fy'], mc, r, N['bva'], r, N['fc'], N['bva'], r, r, N['fy']), '0')
    val(ws, r, 14, '=F%d*510' % r, '0')
    val(ws, r, 15, '=N%d/(%s*K%d*1000000)' % (r, N['bva'], r), '0.0000')
    val(ws, r, 16, '=N%d*%s/(0.85*%s*%s*1000)' % (r, N['fy'], N['fc'], N['bva']), '0.0')
    val(ws, r, 17, '=0.9*N%d*%s*(K%d-P%d/2000)/1000' % (r, N['fy'], r, r), '0.0')
    val(ws, r, 18, '=IF(AND(N%d>=L%d,N%d>=M%d,N%d>=MAX(0.25*SQRT(%s)/%s,1.4/%s)*%s*K%d*1000000,O%d<=0.025),"Sí","No")'
        % (r, r, r, r, r, N['fc'], N['fy'], N['fy'], N['bva'], r, r), None)
    val(ws, r, 19, round(v['Vg'], 2), '0.0')
    val(ws, r, 20, '=2*Q%d/0.9/E%d+S%d' % (r, r, r), '0.0')
    val(ws, r, 21, round(v['Vb'], 1), '0.0'); val(ws, r, 22, round(v['VuA'], 1), '0.0'); val(ws, r, 23, round(v['VuE'], 1), '0.0')
    val(ws, r, 24, '=MAX(MIN(T%d,U%d),V%d,W%d)' % (r, r, r, r), '0.0')
    val(ws, r, 25, '=0.17*(1-0.29*J%d*1000/(%s*%s*1000000))*%s*SQRT(%s)*%s*K%d*1000' % (r, N['bva'], N['hva'], N['lam'], N['fc'], N['bva'], r), '0.0')
    val(ws, r, 26, '=MAX(X%d/0.75-Y%d,0)' % (r, r), '0.0')
    val(ws, r, 27, '=IF(Z%d>0,2*129*%s*K%d/(Z%d*1000),9.99)' % (r, N['fy'], r, r), '0.000')
    val(ws, r, 28, '=FLOOR(MIN(K%d/4,8*25.4/1000,24*12.7/1000,0.3,AA%d),0.05)' % (r, r), '0.00')
    val(ws, r, 29, '=FLOOR(MIN(K%d/2,MIN(%s,%s)/2,0.3,AA%d,IF(Z%d>0.33*SQRT(%s)*%s*K%d*1000,K%d/4,1)),0.05)'
        % (r, N['bva'], N['hva'], r, r, N['fc'], N['bva'], r, r), '0.00')
    val(ws, r, 30, '="E#4 c/"&TEXT(AB%d,"0.00")' % r, None)
    val(ws, r, 31, '="E#4 c/"&TEXT(AC%d,"0.00")' % r, None)
ws.column_dimensions['B'].width = 15
for k in range(3, 33):
    ws.column_dimensions[CL(k)].width = 9.5
ws.freeze_panes = 'D8'
r += 3
an = VA.anclajes()
titulo(ws, r, 'Anclaje y traslapos de las barras No. 8 (C.12.2.2, C.12.5.2, C.12.15.1, C.15.13.2)')
r += 1
for lab, f, ref in (('ld, barras inferiores = fy ψt ψe / (1.7 λ √f\'c) · db', '=%s/(1.7*%s*SQRT(%s))*25.4/1000' % (N['fy'], N['lam'], N['fc']), 'C.12.2.2'),
                    ('ld, barras superiores (ψt = 1.3)', '=1.3*E%d' % (r + 0), 'C.12.2.4(a)'),
                    ('Traslapo clase B inferior = 1.3 ld', '=1.3*E%d' % (r + 0), 'C.12.15.1'),
                    ('Traslapo clase B superior = 1.3 ld', '=1.3*E%d' % (r + 1), 'C.12.15.1'),
                    ('ldh con gancho estándar de 90° = 0.24 ψe fy db / (λ √f\'c)', '=0.24*%s*25.4/(%s*SQRT(%s))/1000' % (N['fy'], N['lam'], N['fc']), 'C.12.5.2')):
    txt(ws, r, 2, lab); ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=4)
    val(ws, r, 5, f, '0.000'); txt(ws, r, 6, 'm'); txt(ws, r, 7, ref)
    r += 1

# ======================================================================= Cantidades
import despiece as DSP
VSD = DSP.vigas()
ws = wb.create_sheet('Cantidades')
encabezado(ws, 'Cantidades de concreto y acero de la cimentación (despiece del plano E-10)')
r = 5
heads = ['Elemento', 'Cantidad', 'Barras por unidad', 'L barra (m)', 'Barra No.', 'Acero (kg)', 'Concreto (m³)']
for k, h in enumerate(heads):
    hdr(ws, r, 2 + k, h)
txt(ws, 4, 2, 'Gancho de 90° de la parrilla de las zapatas (m)')
val(ws, 4, 6, DSP.GANCHO_Z, '0.00', entrada=True)
for t, z in R['zapatas'].items():
    r += 1
    rt = TROW[t]
    col = 4 + list(R['zapatas']).index(t)
    cc = CL(col)
    val(ws, r, 2, 'Zapata %s (%.2f × %.2f × %.2f m)' % (t, z['B'], z['B'], z['h']), None)
    val(ws, r, 3, len(z['cols']), '0')
    val(ws, r, 4, "=2*'Diseño zapatas'!%s%d" % (cc, RD['nb']), '0')
    val(ws, r, 5, "=Zapatas!C%d-2*%s+2*$F$4" % (rt, N['rec']), '0.00')
    val(ws, r, 6, "='Diseño zapatas'!%s%d" % (cc, RD['bar']), '0')
    val(ws, r, 7, '=C%d*D%d*E%d*INDEX(%s,MATCH(F%d,%s,0))' % (r, r, r, MAS, r, BARS), '0.0')
    val(ws, r, 8, '=C%d*Zapatas!C%d^2*Zapatas!D%d' % (r, rt, rt), '0.00')
for nombre, v in VSD.items():
    ln_tot = sum(e['ln'] for e in v['est'])
    r += 1
    val(ws, r, 2, '%s %s - barras inferiores' % (v['tipo'], nombre), None)
    val(ws, r, 3, 1, '0'); val(ws, r, 4, v['n'], '0'); val(ws, r, 5, round(v['Linf'], 2), '0.00'); val(ws, r, 6, 8, '0')
    val(ws, r, 7, '=C%d*D%d*E%d*INDEX(%s,MATCH(F%d,%s,0))' % (r, r, r, MAS, r, BARS), '0.0')
    val(ws, r, 8, '=%s*%s*%s' % (round(ln_tot, 3), N['bva'], N['hva']), '0.00')
    r += 1
    val(ws, r, 2, '%s %s - barras superiores' % (v['tipo'], nombre), None)
    val(ws, r, 3, 1, '0'); val(ws, r, 4, v['n'], '0'); val(ws, r, 5, round(v['Lsup'], 2), '0.00'); val(ws, r, 6, 8, '0')
    val(ws, r, 7, '=C%d*D%d*E%d*INDEX(%s,MATCH(F%d,%s,0))' % (r, r, r, MAS, r, BARS), '0.0')
    r += 1
    val(ws, r, 2, '%s %s - estribos E#4' % (v['tipo'], nombre), None)
    val(ws, r, 3, 1, '0'); val(ws, r, 4, v['n_est'], '0'); val(ws, r, 5, round(v['L_est'], 2), '0.00'); val(ws, r, 6, 4, '0')
    val(ws, r, 7, '=C%d*D%d*E%d*INDEX(%s,MATCH(F%d,%s,0))' % (r, r, r, MAS, r, BARS), '0.0')
    r += 1
    val(ws, r, 2, '%s %s - refuerzo de piel 2 #4' % (v['tipo'], nombre), None)
    val(ws, r, 3, 1, '0'); val(ws, r, 4, 2, '0'); val(ws, r, 5, round(v['Ldes'] - 2 * DSP.GANCHO_VA + 0.30, 2), '0.00'); val(ws, r, 6, 4, '0')
    val(ws, r, 7, '=C%d*D%d*E%d*INDEX(%s,MATCH(F%d,%s,0))' % (r, r, r, MAS, r, BARS), '0.0')
r += 1
val(ws, r, 2, 'Total', None, bold=True)
val(ws, r, 7, '=SUM(G6:G%d)' % (r - 1), '0.0', bold=True)
val(ws, r, 8, '=SUM(H6:H%d)' % (r - 1), '0.00', bold=True)
rtot = r
r += 1
val(ws, r, 2, 'Acero con 10 % de desperdicio y traslapos', None)
val(ws, r, 7, '=G%d*1.1' % rtot, '0.0')
racero = r
r += 2
titulo(ws, r, 'Presupuesto de referencia (anexo del proyecto, numeral 5)')
r += 1
val(ws, r, 2, "Concreto f'c = 21 MPa ($/m³)", None); val(ws, r, 6, 540000, '#,##0', entrada=True); val(ws, r, 7, '=F%d*H%d' % (r, rtot), '#,##0'); rp1 = r
r += 1
val(ws, r, 2, 'Acero de refuerzo ($/kg)', None); val(ws, r, 6, 4000, '#,##0', entrada=True); val(ws, r, 7, '=F%d*G%d' % (r, racero), '#,##0'); rp2 = r
r += 1
val(ws, r, 2, 'Total cimentación ($)', None, bold=True); val(ws, r, 7, '=G%d+G%d' % (rp1, rp2), '#,##0', bold=True)
ws.column_dimensions['B'].width = 44
for k in range(3, 9):
    ws.column_dimensions[CL(k)].width = 13

for s in wb.worksheets:
    s.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)
wb.calculation.fullCalcOnLoad = True
wb.save(OUT)
print('ok', OUT, [s.title for s in wb.worksheets])
