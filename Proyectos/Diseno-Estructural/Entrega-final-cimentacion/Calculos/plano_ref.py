# -*- coding: utf-8 -*-
"""Plano E-10: refuerzo de las zapatas y de las vigas de amarre."""
import json
import math

from ezdxf.enums import TextEntityAlignment as TA

import cad
from cad import Vista, cota, mtexto, texto, titulo_vista
import despiece as DS
import vigas_amarre as VA
from plano_cim import tabla

R = json.load(open('resultados.json'))
ZS = DS.zapatas()
VS = DS.vigas()
VAR = VA.disenar(R)
REC = 0.075
DB6 = 0.0191


def zapata(msp, x0, y0, t, esc=40):
    z = ZS[t]
    B, h, nb = z['B'], z['h'], z['nb']
    bc = min(R['columnas'][n]['bc'] for n in R['zapatas'][t]['cols'])
    bcM = max(R['columnas'][n]['bc'] for n in R['zapatas'][t]['cols'])
    # ---------------- planta
    v = Vista(msp, x0, y0, esc)
    v.rect(-B / 2, -B / 2, B / 2, B / 2)
    v.rect(-bcM / 2, -bcM / 2, bcM / 2, bcM / 2, 'CONCRETO_FINO')
    v.achurar([(-bcM / 2, -bcM / 2), (bcM / 2, -bcM / 2), (bcM / 2, bcM / 2), (-bcM / 2, bcM / 2)], 'ANSI31', 3.0)
    s = (B - 2 * REC - DB6) / (nb - 1)
    for i in range(nb):
        c = -B / 2 + REC + DB6 / 2 + i * s
        v.linea((c, -B / 2 + REC), (c, B / 2 - REC), 'REFUERZO')
        v.linea((-B / 2 + REC, c), (B / 2 - REC, c), 'REFUERZO')
    cota(msp, v.P(-B / 2, -B / 2), v.P(B / 2, -B / 2), -5, '%.2f' % B, 2.0)
    cota(msp, v.P(-B / 2, -B / 2), v.P(-B / 2, B / 2), -5, '%.2f' % B, 2.0, vertical=True)
    px, py = v.P(B / 2, B / 4)
    msp.add_line((px - 8, py), (px + 6, py + 6), dxfattribs={'layer': 'COTAS'})
    texto(msp, px + 7, py + 6.5, '%d #6 c/%.3f L=%.2f' % (nb, z['s'], z['L']), 1.9, 'TEXTO', TA.MIDDLE_LEFT)
    texto(msp, px + 7, py + 3.0, '(dirección X)', 1.7, 'TEXTO', TA.MIDDLE_LEFT)
    px, py = v.P(B / 4, B / 2)
    msp.add_line((px, py - 8), (px + 6, py + 6), dxfattribs={'layer': 'COTAS'})
    texto(msp, px + 7, py + 7.5, '%d #6 c/%.3f L=%.2f (dirección Y)' % (nb, z['s'], z['L']), 1.9, 'TEXTO', TA.MIDDLE_LEFT)
    titulo_vista(msp, x0, y0 + B / 2 * v.k + 17, 'ZAPATA %s' % t, 'PLANTA ESCALA 1:%d  -  CANTIDAD %d' % (esc, z['n_z']), 3.6)
    # ---------------- corte
    yc = y0 - 4.20 / 2 * v.k - 28
    w = Vista(msp, x0, yc, esc)
    w.rect(-B / 2, -h, B / 2, 0)
    w.rect(-B / 2 - 0.05, -h - 0.05, B / 2 + 0.05, -h, 'CONCRETO_FINO')
    w.poli([(-bcM / 2, 0), (-bcM / 2, 0.45)], 'CONCRETO', cerrar=False)
    w.poli([(bcM / 2, 0), (bcM / 2, 0.45)], 'CONCRETO', cerrar=False)
    ym = -h + REC + DB6 / 2
    w.poli([(-B / 2 + REC, ym + 0.25), (-B / 2 + REC, ym), (B / 2 - REC, ym), (B / 2 - REC, ym + 0.25)], 'REFUERZO', cerrar=False)
    for i in range(nb):
        w.circulo(-B / 2 + REC + DB6 / 2 + i * s, ym + DB6, 0.32)
    for xb in (-bcM / 2 + 0.07, bcM / 2 - 0.07):
        sg = 1 if xb < 0 else -1
        w.poli([(xb, 0.45), (xb, ym + 2 * DB6), (xb - sg * 0.35, ym + 2 * DB6)], 'REFUERZO', cerrar=False)
    cota(msp, w.P(B / 2, -h), w.P(B / 2, 0), 5, '%.2f' % h, 1.9, vertical=True)
    cota(msp, w.P(-B / 2 + REC, -h - 0.05), w.P(B / 2 - REC, -h - 0.05), -5, '%.2f' % (B - 2 * REC), 1.8)
    px, py = w.P(-B / 2 + REC, ym + 0.12)
    texto(msp, px - 1.2, py, '0.25', 1.6, 'COTAS', TA.MIDDLE_RIGHT)
    texto(msp, x0, yc - h * w.k - 12, 'CORTE ZAPATA %s  -  ESCALA 1:%d' % (t, esc), 2.2, 'TEXTO', TA.TOP_CENTER)


def elevacion(msp, x0, y0, esc=40):
    """Elevacion tipica de un tramo de viga de amarre entre dos columnas."""
    v = Vista(msp, x0, y0, esc)
    L, bc, H = 7.25, 1.00, 0.80
    yb, yt = 0.0, H
    v.rect(-bc / 2, 0.0, bc / 2, H + 0.40, 'CONCRETO')
    v.rect(L - bc / 2, 0.0, L + bc / 2, H + 0.40, 'CONCRETO')
    v.linea((bc / 2, yb), (L - bc / 2, yb)); v.linea((bc / 2, yt), (L - bc / 2, yt))
    for xx in (0, L):
        v.poli([(xx - 2.0, 0.0), (xx - 2.0, -0.80), (xx + 2.0, -0.80), (xx + 2.0, 0.0)], 'CONCRETO_FINO', cerrar=False)
    v.linea((-2.0, 0.0), (-bc / 2, 0.0), 'CONCRETO_FINO')
    v.linea((L + bc / 2, 0.0), (L + 2.0, 0.0), 'CONCRETO_FINO')
    rec = 0.05 + 0.0127 + 0.0127
    for yy in (yb + rec, yt - rec):
        v.linea((-bc / 2 + 0.05, yy), (L + bc / 2 - 0.05, yy), 'REFUERZO')
    # traslapo en el tercio central (barras superiores e inferiores alternadas)
    xm = L / 2
    v.linea((xm - 1.175, yt - rec - 0.035), (xm + 1.175, yt - rec - 0.035), 'REFUERZO')
    v.linea((xm - 0.90, yb + rec + 0.035), (xm + 0.90, yb + rec + 0.035), 'REFUERZO')
    # estribos
    xs = []
    x = bc / 2 + 0.05
    while x <= bc / 2 + 1.60 + 1e-9:
        xs.append(x); x += 0.15
    x = L - bc / 2 - 0.05
    while x >= L - bc / 2 - 1.60 - 1e-9:
        xs.append(x); x -= 0.15
    x = bc / 2 + 0.05 + 0.15 * 10 + 0.25
    while x < L - bc / 2 - 1.60:
        xs.append(x); x += 0.25
    for xx in xs:
        v.linea((xx, yb + 0.05), (xx, yt - 0.05), 'ESTRIBOS')
    k = v.k
    cota(msp, v.P(0, yt), v.P(L, yt), 8 + 0.40 * k, '%s' % 'L ENTRE EJES', 2.0)
    yd = -0.80
    cota(msp, v.P(bc / 2, yd), v.P(bc / 2 + 1.60, yd), -6, '2h = 1.60', 1.9)
    cota(msp, v.P(L - bc / 2 - 1.60, yd), v.P(L - bc / 2, yd), -6, '2h = 1.60', 1.9)
    cota(msp, v.P(bc / 2 + 1.60, yd), v.P(L - bc / 2 - 1.60, yd), -6, 'ZONA CENTRAL', 1.9)
    cota(msp, v.P(L + bc / 2, yb), v.P(L + bc / 2, yt), 6, '0.80', 1.9, vertical=True)
    px, py = v.P(bc / 2 + 0.80, yd)
    texto(msp, px, py - 12, 'E#4 c/0.15 (el primero a 0.05)', 1.9, 'TEXTO', TA.TOP_CENTER)
    px, py = v.P(L - bc / 2 - 0.80, yd)
    texto(msp, px, py - 12, 'E#4 c/0.15 (el primero a 0.05)', 1.9, 'TEXTO', TA.TOP_CENTER)
    px, py = v.P(L / 2, yd)
    texto(msp, px, py - 12, 'E#4 c/0.25 (c/0.20 donde lo indica el cuadro)', 1.9, 'TEXTO', TA.TOP_CENTER)
    px, py = v.P(L / 2, yt)
    texto(msp, px, py + 4, 'Traslapo superior 2.35 m', 1.8, 'TEXTO', TA.BOTTOM_CENTER)
    px, py = v.P(L / 2, yb - 0.30)
    texto(msp, px, py, 'Traslapo inferior 1.80 m', 1.8, 'TEXTO', TA.MIDDLE_CENTER)
    px, py = v.P(-bc / 2, H + 0.20)
    texto(msp, px - 2, py, 'Columna', 1.8, 'TEXTO', TA.MIDDLE_RIGHT)
    px, py = v.P(-1.25, -0.40)
    texto(msp, px, py, 'Zapata', 1.8, 'TEXTO', TA.MIDDLE_CENTER)
    titulo_vista(msp, v.P(L / 2, 0)[0], v.P(0, H + 0.40)[1] + 26, 'ELEVACIÓN TÍPICA DE VIGA DE AMARRE', 'ESCALA 1:40', 3.6)
    mtexto(msp, v.P(-1.6, 0)[0], v.P(0, -0.80)[1] - 24,
           'Refuerzo superior e inferior continuo según el tipo (ver secciones). Los traslapos se ubican fuera de las zonas '
           'de 2h, se alternan entre barras vecinas y no se hacen dentro de los nudos (C.21.3.4.5).', 1.8, 120)


def seccion(msp, x0, y0, tipo, n, esc=20):
    v = Vista(msp, x0, y0, esc)
    b, h = 0.50, 0.80
    v.rect(-b / 2, 0, b / 2, h)
    rc = 0.05
    v.rect(-b / 2 + rc, rc, b / 2 - rc, h - rc, 'ESTRIBOS')
    px, py = v.P(-b / 2 + rc, h - rc)
    msp.add_line((px, py), (px + 3.5, py - 3.5), dxfattribs={'layer': 'ESTRIBOS'})
    dl = 0.0254
    y_inf = rc + 0.0127 + dl / 2
    y_sup = h - rc - 0.0127 - dl / 2
    xs = [(-b / 2 + rc + 0.0127 + dl / 2) + i * ((b - 2 * rc - 2 * 0.0127 - dl) / (n - 1)) for i in range(n)]
    for x in xs:
        v.circulo(x, y_inf, 0.65)
        v.circulo(x, y_sup, 0.65)
    for yy in (h / 2,):
        v.circulo(-b / 2 + rc + 0.0127 + 0.0064, yy, 0.35)
        v.circulo(b / 2 - rc - 0.0127 - 0.0064, yy, 0.35)
    cota(msp, v.P(-b / 2, 0), v.P(b / 2, 0), -5, '0.50', 1.9)
    cota(msp, v.P(-b / 2, 0), v.P(-b / 2, h), -5, '0.80', 1.9, vertical=True)
    px, py = v.P(b / 2, y_sup)
    texto(msp, px + 3, py, '%d #8' % n, 2.0, 'TEXTO', TA.MIDDLE_LEFT)
    px, py = v.P(b / 2, y_inf)
    texto(msp, px + 3, py, '%d #8' % n, 2.0, 'TEXTO', TA.MIDDLE_LEFT)
    px, py = v.P(b / 2, h / 2)
    texto(msp, px + 3, py + 2, '2 #4 (piel)', 1.8, 'TEXTO', TA.MIDDLE_LEFT)
    texto(msp, px + 3, py - 2, 'E#4', 1.8, 'TEXTO', TA.MIDDLE_LEFT)
    texto(msp, x0, y0 - 12, 'SECCIÓN %s' % tipo, 2.8, 'TITULOS', TA.TOP_CENTER)
    texto(msp, x0, y0 - 16, 'ESCALA 1:%d' % esc, 1.7, 'TEXTO', TA.TOP_CENTER)


def anclaje(msp, x0, y0, esc=25):
    v = Vista(msp, x0, y0, esc)
    bc, H = 0.70, 0.80
    v.rect(-1.5, -0.80, 1.5, 0.0)                     # zapata (corte parcial)
    v.poli([(-bc / 2, 0), (-bc / 2, 1.40)], cerrar=False)
    v.poli([(bc / 2, 0), (bc / 2, 0.0)], cerrar=False)
    v.poli([(bc / 2, 0.0), (bc / 2, 0.0)], cerrar=False)
    v.poli([(bc / 2, 0.0), (2.6, 0.0)], 'CONCRETO_FINO', cerrar=False)
    v.poli([(bc / 2, H), (2.6, H)], cerrar=False)
    v.poli([(bc / 2, H), (bc / 2, 1.40)], cerrar=False)
    v.linea((bc / 2, 0.0), (bc / 2, 0.0))
    rec = 0.05 + 0.0127 + 0.0127
    xh = -bc / 2 + 0.05 + 0.0127 + 0.03
    for yy, sg in ((rec, 1), (H - rec, -1)):
        v.poli([(2.6, yy), (xh, yy), (xh, yy + sg * 0.30)], 'REFUERZO', cerrar=False)
    for xx in (-bc / 2 + 0.06, bc / 2 - 0.06):
        sg = 1 if xx < 0 else -1
        v.poli([(xx, 1.40), (xx, -0.80 + 0.075 + 2 * 0.0191), (xx - sg * 0.35, -0.80 + 0.075 + 2 * 0.0191)], 'REFUERZO', cerrar=False)
    cota(msp, v.P(xh, H + 0.05), v.P(bc / 2, H + 0.05), 8, 'ldh ≥ 0.56', 1.8)
    px, py = v.P(1.6, H / 2)
    mtexto(msp, px, py, 'Barras de la viga de amarre\ncon gancho de 90° dentro\nde la columna extrema', 1.7, 40, att=5)
    titulo_vista(msp, v.P(0.6, 0)[0], v.P(0, 1.40)[1] + 10, 'DETALLE DE ANCLAJE EN COLUMNA EXTREMA', 'ESCALA 1:25', 3.0)


def cuadro_despiece(msp, x0, y0):
    filas = []
    tot = 0.0
    for t, z in ZS.items():
        filas.append([t, '#6', z['n_tot'], '%.2f' % z['L'], '%.1f' % (z['n_tot'] * z['L']), '%.1f' % z['kg']])
        tot += z['kg']
    for k, v in VS.items():
        filas.append(['%s (%s) long.' % (v['tipo'], k), '#8', 2 * v['n'], '%.2f / %.2f' % (v['Linf'], v['Lsup']),
                      '%.1f' % (v['n'] * (v['Linf'] + v['Lsup'])), '%.1f' % v['long_kg']])
        filas.append(['%s (%s) estr. y piel' % (v['tipo'], k), '#4', v['n_est'], '%.2f' % v['L_est'],
                      '%.1f' % (v['n_est'] * v['L_est']), '%.1f' % (v['est_kg'] + v['piel_kg'])])
        tot += v['long_kg'] + v['est_kg'] + v['piel_kg']
    filas.append(['TOTAL', '', '', '', '', '%.0f' % tot])
    filas.append(['TOTAL + 10 % desperdicio y traslapos', '', '', '', '', '%.0f' % (tot * 1.1)])
    return tabla(msp, x0, y0, 'CUADRO DE DESPIECE DE ACERO', ['Elemento', 'Barra', 'Cant.', 'L (m)', 'L total (m)', 'Peso (kg)'],
                 filas, [56, 12, 12, 24, 20, 18], 4.6, 1.75)


def cuadro_estribos(msp, x0, y0):
    filas = []
    for k, v in VAR.items():
        e = [x for x in VS[v['linea']]['est'] if x['tramo'] == '%s-%s' % (v['i'], v['j'])][0]
        filas.append(['%s %s-%s' % (v['linea'].replace('Eje ', ''), v['i'], v['j']), v['tipo'], '%.2f' % v['ln'],
                      'c/%.2f' % v['s1'], 'c/%.2f' % v['s2'], e['n']])
    return tabla(msp, x0, y0, 'CUADRO DE ESTRIBOS E#4 POR TRAMO', ['Eje y tramo', 'Tipo', 'ln (m)', 'Zona 2h', 'Centro', 'Cant.'],
                 filas, [26, 14, 14, 16, 16, 12], 4.4, 1.75)


def dibujar(path_dxf, path_pdf, path_png=None):
    doc = cad.nuevo()
    msp = doc.modelspace()
    cad.marco_y_rotulo(msp, 'Refuerzo de las zapatas\ny de las vigas de amarre,\ndetalles de anclaje y\ncuadros de despiece',
                       10, 10, archivo='E-10 REFUERZO CIMENTACION.dwg',
                       version=(('01', '12', '26', 'Entrega final'),))
    xs = [100, 300, 500, 708]
    for x, t in zip(xs, ZS):
        zapata(msp, x, 590, t, 40)
    elevacion(msp, 95, 300, 40)
    for x, (t, n) in zip((410, 470, 530), (('VA-1', 7), ('VA-2', 6), ('VA-3', 4))):
        seccion(msp, x, 288, t, n, 20)
    anclaje(msp, 110, 120, 25)
    y = cuadro_despiece(msp, 255, 205)
    cuadro_estribos(msp, 610, 345)
    doc.saveas(path_dxf)
    cad.exportar_pdf(doc, path_pdf, path_png)


if __name__ == '__main__':
    dibujar('E-10 Refuerzo de cimentacion.dxf', 'E-10 Refuerzo de cimentacion.pdf', '/tmp/hi10.png')
    print('ok')
