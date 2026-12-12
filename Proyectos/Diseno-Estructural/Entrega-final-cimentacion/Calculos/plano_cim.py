# -*- coding: utf-8 -*-
"""Plano E-3 (version 02): planta de cimentacion, corte tipico, cuadros y notas."""
import json
import math

from ezdxf.enums import TextEntityAlignment as TA

import cad
from cad import Vista, cota, eje, mtexto, texto, titulo_vista
import vigas_amarre as VA

R = json.load(open('resultados.json'))
VAR = VA.disenar(R)
P = R['parametros']
X = {'A': 0.0, 'B': 6.35, 'C': 13.6, 'D': 22.0, "D'": 24.5, 'E': 27.0}
Y = {"4'": 0.0, '4': 3.0, '3': 9.75, '2': 17.0, "1'": 19.5, '1': 22.0}
TIPO = {}
for t, z in R['zapatas'].items():
    for n in z['cols']:
        TIPO[n] = (t, z['B'])
COLS = R['columnas']
SEC = {'C1_70x70': 'C1', 'C2_85X85': 'C2', 'C3_100x100': 'C3'}


def planta(msp, x0, y0, esc=75):
    v = Vista(msp, x0, y0, esc)
    k = v.k
    # ejes
    xmin, xmax, ymin, ymax = -2.9, 29.0, -1.2, 24.6
    for n, x in X.items():
        eje(msp, *v.P(x, ymin), *v.P(x, ymax), n, 'fin')
    for n, y in Y.items():
        eje(msp, *v.P(xmax, y), *v.P(xmin, y), n, 'ini')
    # cotas entre ejes
    xs = list(X.values())
    yt = v.P(0, ymax)[1] + 13
    for a, b in zip(xs[:-1], xs[1:]):
        cota(msp, (v.P(a, 0)[0], yt), (v.P(b, 0)[0], yt), 0, '%.2f' % (b - a), 2.0)
    cota(msp, (v.P(xs[0], 0)[0], yt + 7), (v.P(xs[-1], 0)[0], yt + 7), 0, '%.2f' % (xs[-1] - xs[0]), 2.0)
    ys = list(Y.values())
    xr = v.P(xmax, 0)[0] + 13
    for a, b in zip(ys[:-1], ys[1:]):
        cota(msp, (xr, v.P(0, a)[1]), (xr, v.P(0, b)[1]), 0, '%.2f' % (b - a), 2.0, vertical=True)
    cota(msp, (xr + 7, v.P(0, ys[0])[1]), (xr + 7, v.P(0, ys[-1])[1]), 0, '%.2f' % (ys[-1] - ys[0]), 2.0, vertical=True)
    # borde de placa del primer piso (referencia)
    v.poli([(0, 0), (27, 0), (27, 19.5), (24.5, 19.5), (24.5, 22), (0, 22)], 'OCULTO')
    # zapatas
    for n, c in COLS.items():
        t, B = TIPO[n]
        x, y = c['x'], c['y']
        v.rect(x - B / 2, y - B / 2, x + B / 2, y + B / 2, 'CONCRETO_FINO')
    # vigas de amarre (entre caras de columnas)
    hb = P['va_b'] / 2
    lineas = {}
    for kk, vv in VAR.items():
        a, b = COLS[vv['i']], COLS[vv['j']]
        ba, bb = a['bc'] / 2, b['bc'] / 2
        if abs(a['y'] - b['y']) < 1e-6:        # en X
            y = a['y']
            x1, x2 = a['x'] + ba, b['x'] - bb
            v.linea((x1, y - hb), (x2, y - hb)); v.linea((x1, y + hb), (x2, y + hb))
            lineas.setdefault(vv['linea'], []).append(('X', (x1 + x2) / 2, y, vv['tipo'], x2 - x1))
        else:
            x = a['x']
            y1, y2 = a['y'] + ba, b['y'] - bb
            v.linea((x - hb, y1), (x - hb, y2)); v.linea((x + hb, y1), (x + hb, y2))
            lineas.setdefault(vv['linea'], []).append(('Y', x, (y1 + y2) / 2, vv['tipo'], y2 - y1))
    # columnas
    for n, c in COLS.items():
        b = c['bc'] / 2
        pts = [(c['x'] - b, c['y'] - b), (c['x'] + b, c['y'] - b), (c['x'] + b, c['y'] + b), (c['x'] - b, c['y'] + b)]
        v.poli(pts, 'CONCRETO')
        v.achurar(pts, solido=True, color=8)
    # etiquetas de zapatas y columnas
    for n, c in COLS.items():
        t, B = TIPO[n]
        x, y = c['x'], c['y']
        px, py = v.P(x + B / 2 - 0.15, y - B / 2 + 0.18)
        texto(msp, px, py, t, 2.8, 'TITULOS', TA.BOTTOM_RIGHT)
        px, py = v.P(x - B / 2 + 0.15, y + B / 2 - 0.18)
        texto(msp, px, py, SEC[c['sec']], 2.0, 'TEXTO', TA.TOP_LEFT)
    # etiquetas de vigas: una por tramo largo
    for lin, items in lineas.items():
        for (d, xm, ym, tipo, L) in items:
            if L < 4.6:
                continue
            if d == 'X':
                px, py = v.P(xm, ym + P['va_b'] / 2 + 0.12)
                texto(msp, px, py, '%s (0.50x0.80)' % tipo, 1.9, 'TEXTO', TA.BOTTOM_CENTER)
            else:
                px, py = v.P(xm - P['va_b'] / 2 - 0.12, ym)
                texto(msp, px, py, '%s (0.50x0.80)' % tipo, 1.9, 'TEXTO', TA.BOTTOM_CENTER, rot=90)
    # ascensor y escalera
    px, py = v.P(25.75, 20.75)
    mtexto(msp, px, py, 'Estructura\nindependiente\ndel ascensor', 1.7, 30, att=5)
    px, py = v.P(24.5, 7.6)
    mtexto(msp, px, py, 'Arranque de la escalera\nsobre la VA-2 del eje 3', 1.6, 40, att=5)
    # corte
    for (xx, d) in ((v.P(13.6, 9.75)[0] - 6, -1), ):
        pass
    xa = v.P(-2.4, 9.75)
    xb = v.P(6.35 + 2.35, 9.75)
    msp.add_line((xa[0], xa[1]), (xa[0] + 7, xa[1]), dxfattribs={'layer': 'TITULOS'})
    texto(msp, xa[0], xa[1] + 1.5, 'A', 3.2, 'TITULOS', TA.BOTTOM_LEFT)
    titulo_vista(msp, v.P(13.5, 0)[0], v.P(0, ymax)[1] + 30, 'PLANTA DE CIMENTACIÓN', 'ESCALA 1:75   -   NIVEL DE FUNDACIÓN NE-1.70', 4.2)
    return v


def corte(msp, x0, y0, esc=25):
    """Corte tipico A-A por la zapata del eje 3 (columna, viga de amarre, contrapiso)."""
    v = Vista(msp, x0, y0, esc)
    B, h, Df = 3.30, P['hz'], P['Df']
    bc = 0.85
    # suelo natural y excavacion
    v.linea((-B / 2 - 1.2, -Df - 0.05), (B / 2 + 2.7, -Df - 0.05), 'SUELO')
    v.achurar([(-B / 2 - 0.05, -Df - 0.05), (B / 2 + 0.05, -Df - 0.05), (B / 2 + 0.05, -Df), (-B / 2 - 0.05, -Df)], 'AR-SAND', 0.25)
    v.rect(-B / 2 - 0.05, -Df - 0.05, B / 2 + 0.05, -Df, 'CONCRETO_FINO')
    # zapata
    v.rect(-B / 2, -Df, B / 2, -Df + h)
    # columna desde la zapata hasta arriba
    v.poli([(-bc / 2, -Df + h), (-bc / 2, 0.75), (bc / 2, 0.75), (bc / 2, -Df + h)], 'CONCRETO', cerrar=False)
    msp.add_line(v.P(-bc / 2 - 0.08, 0.75), v.P(bc / 2 + 0.08, 0.75), dxfattribs={'layer': 'CONCRETO_FINO'})
    # viga de amarre a la derecha (corte longitudinal)
    yb, yt = -0.10 - P['va_h'], -0.10
    v.poli([(bc / 2, yb), (B / 2 + 2.6, yb), (B / 2 + 2.6, yt), (bc / 2, yt)], 'CONCRETO', cerrar=False)
    # contrapiso
    v.rect(-B / 2 - 1.1, -0.10, -bc / 2, 0.0, 'CONCRETO')
    v.rect(bc / 2, -0.10, B / 2 + 2.6, 0.0, 'CONCRETO_FINO')
    v.achurar([(-B / 2 - 1.1, -0.10), (-bc / 2, -0.10), (-bc / 2, 0.0), (-B / 2 - 1.1, 0.0)], 'AR-CONC', 0.4)
    # relleno compactado
    v.achurar([(-B / 2, -Df + h), (-bc / 2, -Df + h), (-bc / 2, -0.10), (-B / 2 - 1.1, -0.10), (-B / 2 - 1.1, -Df + h)], 'EARTH', 0.6)
    # refuerzo inferior: barras en las dos direcciones
    rec = 0.075
    db = 0.0191
    ymal = -Df + rec + db / 2
    v.poli([(-B / 2 + rec, ymal + 0.25), (-B / 2 + rec, ymal), (B / 2 - rec, ymal), (B / 2 - rec, ymal + 0.25)], 'REFUERZO', cerrar=False)
    nb = 17
    s = (B - 2 * rec - db) / (nb - 1)
    for i in range(nb):
        v.circulo(-B / 2 + rec + db / 2 + i * s, ymal + db, 0.33)
    # barras de columna con gancho de 90 sobre la malla
    for xb_ in (-bc / 2 + 0.06, bc / 2 - 0.06):
        sgn = 1 if xb_ < 0 else -1
        v.poli([(xb_, 0.75), (xb_, ymal + 2 * db), (xb_ - sgn * 0.40, ymal + 2 * db)], 'REFUERZO', cerrar=False)
    # estribos de columna dentro de la zapata
    for yy in (-Df + h - 0.10, -Df + h - 0.40):
        v.linea((-bc / 2 + 0.05, yy), (bc / 2 - 0.05, yy), 'ESTRIBOS')
    # refuerzo de la viga de amarre
    for yy in (yb + 0.05 + 0.0127 + 0.0127, yt - 0.05 - 0.0127 - 0.0127):
        v.poli([(B / 2 + 2.6, yy), (-bc / 2 + 0.10, yy), (-bc / 2 + 0.10, yy + (0.40 if yy < -0.5 else -0.40))], 'REFUERZO', cerrar=False)
    for i in range(10):
        xx = bc / 2 + 0.05 + i * 0.15
        v.linea((xx, yb + 0.05), (xx, yt - 0.05), 'ESTRIBOS')
    # cotas y niveles
    p1, p2 = v.P(-B / 2, -Df - 0.05), v.P(B / 2, -Df - 0.05)
    cota(msp, p1, p2, -8, '%.2f' % B, 2.0)
    cota(msp, v.P(-B / 2 - 1.1, -Df), v.P(-B / 2 - 1.1, -Df + h), -6, '%.2f' % h, 2.0, vertical=True)
    cota(msp, v.P(B / 2 + 2.6, yb), v.P(B / 2 + 2.6, yt), 6, '%.2f' % P['va_h'], 2.0, vertical=True)
    cota(msp, v.P(B / 2 + 2.6, -0.10), v.P(B / 2 + 2.6, 0.0), 14, '0.10', 1.8, vertical=True)
    for nv, yy in (('NE+0.00', 0.0), ('NE-0.10', -0.10), ('NE-0.90', -0.90), ('NE-1.70', -Df)):
        px, py = v.P(-B / 2 - 2.0, yy)
        msp.add_line((px, py), (px + 14, py), dxfattribs={'layer': 'COTAS'})
        msp.add_lwpolyline([(px + 3, py), (px + 4.5, py + 2.2), (px + 1.5, py + 2.2)], close=True, dxfattribs={'layer': 'COTAS'})
        texto(msp, px - 0.8, py + 0.3, nv, 1.9, 'COTAS', TA.BOTTOM_RIGHT)
    # rotulos de refuerzo
    px, py = v.P(0.2, ymal - 0.02)
    texto(msp, px, py - 5.5, 'Parrilla inferior #6 en las dos direcciones, ver cuadro de zapatas', 1.8, 'TEXTO', TA.TOP_CENTER)
    px, py = v.P(-bc / 2 - 0.45, ymal + 0.03)
    mtexto(msp, px - 2, py + 15, 'Barras de la columna con\ngancho de 90° apoyadas\nsobre la parrilla', 1.6, 34, att=6)
    px, py = v.P(B / 2 + 1.4, -0.50)
    mtexto(msp, px, py, 'Viga de amarre\n0.50 x 0.80', 1.8, 30, att=5)
    px, py = v.P(-B / 2 - 0.55, -0.6)
    mtexto(msp, px, py, 'Relleno compactado\n95 % Proctor modificado', 1.6, 32, att=5)
    px, py = v.P(-B / 2 - 0.6, 0.05)
    texto(msp, px, py + 2, 'Contrapiso e=0.10', 1.6, 'TEXTO', TA.BOTTOM_CENTER)
    px, py = v.P(B / 2 + 0.6, -Df - 0.03)
    texto(msp, px, py - 1.5, 'Concreto de limpieza e=0.05', 1.6, 'TEXTO', TA.TOP_LEFT)
    titulo_vista(msp, v.P(0.5, 0)[0], v.P(0, 0.75)[1] + 9, 'CORTE TÍPICO A-A DE CIMENTACIÓN', 'ESCALA 1:25', 3.6)


def tabla(msp, x0, y0, titulo, heads, filas, anchos, h_fila=6.0, h_txt=1.9):
    texto(msp, x0 + sum(anchos) / 2, y0 + 3, titulo, 3.0, 'TITULOS', TA.BOTTOM_CENTER)
    W = sum(anchos)
    n = len(filas) + 1
    y = y0
    msp.add_lwpolyline([(x0, y0), (x0 + W, y0), (x0 + W, y0 - n * h_fila), (x0, y0 - n * h_fila)], close=True,
                       dxfattribs={'layer': 'ROTULO'})
    for i in range(1, n):
        msp.add_line((x0, y0 - i * h_fila), (x0 + W, y0 - i * h_fila), dxfattribs={'layer': 'ROTULO'})
    xx = x0
    for a in anchos[:-1]:
        xx += a
        msp.add_line((xx, y0), (xx, y0 - n * h_fila), dxfattribs={'layer': 'ROTULO'})
    for i, row in enumerate([heads] + filas):
        xx = x0
        for a, t in zip(anchos, row):
            texto(msp, xx + a / 2, y0 - (i + 0.5) * h_fila, str(t), h_txt, 'TEXTO')
            xx += a
    return y0 - n * h_fila


def cuadros(msp, x0, y0):
    filas = []
    for t, z in R['zapatas'].items():
        e = z['env']
        ejes = ', '.join(z['cols'])
        filas.append([t, len(z['cols']), '%.2f x %.2f x %.2f' % (z['B'], z['B'], z['h']), '%d #6 c/%.3f' % (e['nb'], e['s']),
                      '%d #6 c/%.3f' % (e['nb'], e['s']), 'L=%.2f' % (z['B'] - 0.15 + 0.50)])
    y = tabla(msp, x0, y0, 'CUADRO DE ZAPATAS', ['Tipo', 'Cant.', 'B x B x h (m)', 'Refuerzo dir. X', 'Refuerzo dir. Y', 'Barra'],
              filas, [12, 10, 30, 30, 30, 16])
    y -= 3
    for t, z in R['zapatas'].items():
        texto(msp, x0, y, '%s: %s' % (t, ', '.join(z['cols'])), 1.8, 'TEXTO', TA.TOP_LEFT)
        y -= 3.4
    y -= 9
    filas = [['VA-1', 'Eje 4', '0.50 x 0.80', '7 #8', '7 #8', '2 #4', 'E#4'],
             ['VA-2', 'Ejes 2, 3, A, B, C, D, E', '0.50 x 0.80', '6 #8', '6 #8', '2 #4', 'E#4'],
             ['VA-3', 'Eje 1', '0.50 x 0.80', '4 #8', '4 #8', '2 #4', 'E#4']]
    y = tabla(msp, x0, y, 'CUADRO DE VIGAS DE AMARRE', ['Tipo', 'Ubicación', 'b x h (m)', 'Superior', 'Inferior', 'Piel', 'Estribo'],
              filas, [12, 38, 20, 16, 16, 12, 14])
    y -= 3
    nota = ('Estribos cerrados E#4 con ganchos sísmicos de 135°: el primero a 0.05 m de la cara de la columna, '
            'c/0.15 en 1.60 m (2h) desde cada cara y c/0.25 en el centro de la luz; c/0.20 en el centro de los tramos '
            'D-E del eje 3 y 1-2 de los ejes B, C y D.')
    mtexto(msp, x0, y, nota, 1.8, 128)
    return y - 14


def notas(msp, x0, y0, ancho=130):
    t = ('NOTAS GENERALES\n'
         '1. Cotas en metros y niveles referidos al NE+0.00 (piso acabado del primer nivel).\n'
         "2. Concreto de zapatas y vigas de amarre f'c = 21.0 MPa. Concreto de limpieza e = 0.05 m.\n"
         '3. Acero de refuerzo ASTM A706 Grado 60, fy = 420 MPa (NTC 2289).\n'
         '4. Recubrimiento libre: zapatas 75 mm; vigas de amarre 50 mm.\n'
         '5. Nivel de fundación NE-1.70 sobre suelo de la zona Cerros, capacidad admisible 210 kPa. '
         'Antes de vaciar el concreto de limpieza se retira el material suelto del fondo de la excavación.\n'
         '6. Relleno sobre las zapatas en capas de 0.20 m compactadas al 95 % del Proctor modificado.\n'
         '7. Las barras de las columnas se prolongan hasta la parrilla inferior de la zapata y terminan en '
         'gancho de 90° orientado hacia el centro de la zapata (ver despiece de columnas).\n'
         '8. El refuerzo longitudinal de las vigas de amarre es continuo y se ancla con gancho de 90° en las '
         'columnas de los extremos de cada eje. Traslapos clase B: barras inferiores 1.80 m, barras superiores '
         '2.35 m, fuera de los nudos y alternados; no se traslapa más del 50 % de las barras en una misma sección.\n'
         '9. Ganchos de la parrilla de las zapatas: 90° con extensión de 0.25 m.')
    y = y0
    for par in t.split('\n'):
        mtexto(msp, x0, y, par, 1.9, ancho)
        nlin = max(1, math.ceil(len(par) * 1.9 * 0.50 / ancho))
        y -= nlin * 1.9 * 1.65 + 0.6
    return y


def parametros(msp, x0, y0):
    t = ('PARÁMETROS DE DISEÑO\n'
         '1. Ciudad: Bogotá D.C.\n2. Grupo de uso: I (oficinas), coeficiente de importancia 1.00\n'
         '3. Capacidad de disipación de energía: DMO, R = 5.0\n4. Zona de amenaza sísmica: intermedia\n'
         '5. Perfil de suelo: Cerros (Decreto 523 de 2010)\n6. Aa = 0.15  Av = 0.20  Fa = 1.35  Fv = 1.30')
    mtexto(msp, x0, y0, t, 1.9, 80)


def dibujar(path_dxf, path_pdf, path_png=None):
    doc = cad.nuevo()
    msp = doc.modelspace()
    cad.marco_y_rotulo(msp, 'Planta de cimentación,\ncorte típico de cimentación\ny cuadros de zapatas y\nvigas de amarre',
                       3, 10, archivo='E-03 CIMENTACION.dwg')
    planta(msp, 72, 278, 75)
    corte(msp, 205, 150, 25)
    y = cuadros(msp, 545, 640)
    notas(msp, 545, y - 2, 130)
    parametros(msp, 545, 118)
    doc.saveas(path_dxf)
    cad.exportar_pdf(doc, path_pdf, path_png)


if __name__ == '__main__':
    dibujar('E-03 Planta de cimentacion.dxf', 'E-03 Planta de cimentacion.pdf', 'E-03_preview.png')
    print('ok')
