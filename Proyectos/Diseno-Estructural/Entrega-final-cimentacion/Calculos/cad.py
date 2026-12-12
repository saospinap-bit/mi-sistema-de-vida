# -*- coding: utf-8 -*-
"""Utilidades de dibujo DXF (ezdxf) para los planos de cimentacion, en mm de papel."""
import math

import ezdxf
from ezdxf.enums import TextEntityAlignment as TA

HOJA_W, HOJA_H = 1000.0, 707.0          # mm, mismo formato de los planos del grupo
RB_W = 165.0                            # ancho de la columna del rotulo

LAYERS = {
    'MARCO': dict(color=7, lw=70),
    'ROTULO': dict(color=7, lw=25),
    'CONCRETO': dict(color=7, lw=35),
    'CONCRETO_FINO': dict(color=7, lw=18),
    'OCULTO': dict(color=8, lw=18, lt='DASHED'),
    'EJES': dict(color=8, lw=13, lt='CENTER'),
    'REFUERZO': dict(color=1, lw=50),
    'ESTRIBOS': dict(color=1, lw=25),
    'COTAS': dict(color=7, lw=13),
    'TEXTO': dict(color=7, lw=18),
    'TITULOS': dict(color=7, lw=35),
    'ACHURADO': dict(color=8, lw=9),
    'SUELO': dict(color=8, lw=13),
}


def nuevo():
    doc = ezdxf.new('R2018', setup=True)
    doc.units = ezdxf.units.MM
    st = doc.styles.get('Standard')
    st.dxf.font = 'arial.ttf'
    if 'ARIAL' not in doc.styles:
        doc.styles.add('ARIAL', font='arial.ttf')
    for n, p in LAYERS.items():
        ly = doc.layers.add(n, color=p['color'])
        ly.dxf.lineweight = p['lw']
        if 'lt' in p:
            ly.dxf.linetype = p['lt']
    doc.header['$LTSCALE'] = 0.6
    doc.header['$PSLTSCALE'] = 0
    return doc


class Vista:
    """Transforma coordenadas reales (m) a papel (mm) con escala 1:esc y origen (x0, y0)."""

    def __init__(self, msp, x0, y0, esc):
        self.msp, self.x0, self.y0, self.esc = msp, x0, y0, esc
        self.k = 1000.0 / esc

    def P(self, x, y):
        return (self.x0 + x * self.k, self.y0 + y * self.k)

    def linea(self, a, b, layer='CONCRETO'):
        return self.msp.add_line(self.P(*a), self.P(*b), dxfattribs={'layer': layer})

    def poli(self, pts, layer='CONCRETO', cerrar=True):
        return self.msp.add_lwpolyline([self.P(*p) for p in pts], close=cerrar, dxfattribs={'layer': layer})

    def rect(self, x1, y1, x2, y2, layer='CONCRETO'):
        return self.poli([(x1, y1), (x2, y1), (x2, y2), (x1, y2)], layer)

    def circulo(self, x, y, r_mm, layer='REFUERZO', relleno=True):
        c = self.P(x, y)
        e = self.msp.add_circle(c, r_mm, dxfattribs={'layer': layer})
        if relleno:
            h = self.msp.add_hatch(color=1, dxfattribs={'layer': layer})
            h.paths.add_edge_path().add_arc(c, r_mm, 0, 360)
        return e

    def achurar(self, pts, patron='ANSI31', escala=8.0, layer='ACHURADO', solido=False, color=8):
        h = self.msp.add_hatch(color=color, dxfattribs={'layer': layer})
        if solido:
            h.set_solid_fill(color=color)
        else:
            h.set_pattern_fill(patron, scale=escala)
        h.paths.add_polyline_path([self.P(*p) for p in pts], is_closed=True)
        return h


def texto(msp, x, y, t, h=2.5, layer='TEXTO', al=TA.MIDDLE_CENTER, rot=0.0, estilo='ARIAL'):
    e = msp.add_text(t, height=h, rotation=rot, dxfattribs={'layer': layer, 'style': estilo})
    e.set_placement((x, y), align=al)
    return e


def mtexto(msp, x, y, t, h=2.5, ancho=100, layer='TEXTO', att=1):
    e = msp.add_mtext(t, dxfattribs={'layer': layer, 'char_height': h, 'width': ancho, 'style': 'ARIAL'})
    e.set_location((x, y), attachment_point=att)
    return e


def cota(msp, p1, p2, dist, txt, h=2.0, vertical=False):
    """Cota lineal en papel: p1, p2 puntos (mm); dist desplazamiento de la linea de cota (mm)."""
    (x1, y1), (x2, y2) = p1, p2
    if not vertical:
        yl = y1 + dist
        msp.add_line((x1, y1), (x1, yl + (1.2 if dist > 0 else -1.2)), dxfattribs={'layer': 'COTAS'})
        msp.add_line((x2, y2), (x2, yl + (1.2 if dist > 0 else -1.2)), dxfattribs={'layer': 'COTAS'})
        msp.add_line((x1, yl), (x2, yl), dxfattribs={'layer': 'COTAS'})
        for x in (x1, x2):
            msp.add_line((x - 0.9, yl - 0.9), (x + 0.9, yl + 0.9), dxfattribs={'layer': 'COTAS'})
        texto(msp, (x1 + x2) / 2, yl + 0.6, txt, h, 'COTAS', TA.BOTTOM_CENTER)
    else:
        xl = x1 + dist
        msp.add_line((x1, y1), (xl + (1.2 if dist > 0 else -1.2), y1), dxfattribs={'layer': 'COTAS'})
        msp.add_line((x2, y2), (xl + (1.2 if dist > 0 else -1.2), y2), dxfattribs={'layer': 'COTAS'})
        msp.add_line((xl, y1), (xl, y2), dxfattribs={'layer': 'COTAS'})
        for y in (y1, y2):
            msp.add_line((xl - 0.9, y - 0.9), (xl + 0.9, y + 0.9), dxfattribs={'layer': 'COTAS'})
        texto(msp, xl - 0.6, (y1 + y2) / 2, txt, h, 'COTAS', TA.BOTTOM_CENTER, rot=90)


def eje(msp, x1, y1, x2, y2, nombre, lado='ini', r=4.5):
    msp.add_line((x1, y1), (x2, y2), dxfattribs={'layer': 'EJES'})
    if lado in ('ini', 'ambos'):
        _burbuja(msp, x1, y1, x2, y2, nombre, r)
    if lado in ('fin', 'ambos'):
        _burbuja(msp, x2, y2, x1, y1, nombre, r)


def _burbuja(msp, x, y, xo, yo, nombre, r):
    L = math.hypot(x - xo, y - yo)
    ux, uy = (x - xo) / L, (y - yo) / L
    c = (x + ux * r, y + uy * r)
    msp.add_circle(c, r, dxfattribs={'layer': 'TEXTO'})
    texto(msp, c[0], c[1], nombre, r * 0.95, 'TEXTO')


def titulo_vista(msp, x, y, t, esc_txt, h=4.0):
    texto(msp, x, y, t, h, 'TITULOS', TA.BOTTOM_CENTER)
    w = len(t) * h * 0.62
    msp.add_line((x - w / 2, y - 1.0), (x + w / 2, y - 1.0), dxfattribs={'layer': 'TITULOS'})
    texto(msp, x, y - 2.6, esc_txt, h * 0.55, 'TEXTO', TA.TOP_CENTER)


def marco_y_rotulo(msp, contiene, plano_n, de_n, escala='INDICADA', archivo='', fecha='DICIEMBRE 2026',
                   version=(('01', '10', '26', 'Primera entrega'), ('02', '12', '26', 'Entrega final'))):
    W, H = HOJA_W, HOJA_H
    m = 8.0
    msp.add_lwpolyline([(0, 0), (W, 0), (W, H), (0, H)], close=True, dxfattribs={'layer': 'ROTULO'})
    msp.add_lwpolyline([(m, m), (W - m, m), (W - m, H - m), (m, H - m)], close=True, dxfattribs={'layer': 'MARCO'})
    x0 = W - m - RB_W
    msp.add_line((x0, m), (x0, H - m), dxfattribs={'layer': 'MARCO'})
    xi, xf = x0 + 4, W - m - 4
    cx = (xi + xf) / 2

    def caja(y1, y2, etiqueta=None):
        msp.add_lwpolyline([(xi, y1), (xf, y1), (xf, y2), (xi, y2)], close=True, dxfattribs={'layer': 'ROTULO'})
        if etiqueta:
            texto(msp, xi + 1.5, y2 - 1.5, etiqueta, 1.8, 'TEXTO', TA.TOP_LEFT)

    y = H - m - 4
    # logo (texto)
    caja(y - 90, y)
    texto(msp, cx, y - 34, 'UNIVERSIDAD', 4.0, 'TEXTO')
    texto(msp, cx, y - 43, 'NACIONAL', 7.5, 'TITULOS')
    texto(msp, cx, y - 52, 'DE COLOMBIA', 4.0, 'TEXTO')
    texto(msp, cx, y - 64, 'Facultad de Ingeniería', 2.6, 'TEXTO')
    texto(msp, cx, y - 69, 'Departamento de Ingeniería Civil y Agrícola', 2.2, 'TEXTO')
    y -= 92
    caja(y - 100, y, 'Proyecto:')
    texto(msp, cx, y - 44, 'EDIFICIO OFICINAS UNIVERSIDAD', 3.4, 'TEXTO')
    texto(msp, cx, y - 50, 'NACIONAL GRUPO 2', 3.4, 'TEXTO')
    texto(msp, cx, y - 60, 'Bogotá D.C. - Zona Cerros', 2.4, 'TEXTO')
    y -= 102
    caja(y - 72, y, 'Diseñó:')
    nota = ('Nota: Por medio de la presente, manifiesto que los planos estructurales han sido elaborados de '
            'conformidad con los requisitos establecidos en el Reglamento Colombiano de Construcción Sismo '
            'Resistente NSR-10 y demás disposiciones técnicas aplicables. Asimismo, dejo constancia de que el '
            'diseño estructural contenido en estos planos es de mi exclusiva responsabilidad profesional.')
    mtexto(msp, xi + 4, y - 6, nota, 1.7, xf - xi - 8)
    msp.add_line((xi + 15, y - 56), (xf - 15, y - 56), dxfattribs={'layer': 'ROTULO'})
    texto(msp, cx, y - 59.5, 'SANTIAGO OSPINA PORRAS', 2.0, 'TEXTO')
    texto(msp, cx, y - 63.5, 'DISEÑO ESTRUCTURAL - GRUPO 2', 1.8, 'TEXTO')
    y -= 74
    caja(y - 62, y, 'Vo.Bo. Ing. Geotecnista:')
    msp.add_line((xi + 15, y - 48), (xf - 15, y - 48), dxfattribs={'layer': 'ROTULO'})
    texto(msp, cx, y - 52, 'CAPACIDAD ADMISIBLE: 210 kPa', 1.8, 'TEXTO')
    y -= 64
    caja(y - 22, y, 'Dibujó:')
    texto(msp, cx, y - 13, 'SOP', 3.0, 'TEXTO')
    y -= 24
    caja(y - 80, y, 'Contiene:')
    mtexto(msp, cx, y - 14, contiene, 2.6, xf - xi - 10, att=2)
    y -= 82
    msp.add_lwpolyline([(xi, y - 16), (cx + 22, y - 16), (cx + 22, y), (xi, y)], close=True, dxfattribs={'layer': 'ROTULO'})
    msp.add_lwpolyline([(cx + 22, y - 16), (xf, y - 16), (xf, y), (cx + 22, y)], close=True, dxfattribs={'layer': 'ROTULO'})
    texto(msp, xi + 1.5, y - 1.5, 'Archivo:', 1.8, 'TEXTO', TA.TOP_LEFT)
    texto(msp, cx + 23.5, y - 1.5, 'Fecha:', 1.8, 'TEXTO', TA.TOP_LEFT)
    texto(msp, (xi + cx + 22) / 2, y - 10, archivo, 1.8, 'TEXTO')
    texto(msp, (cx + 22 + xf) / 2, y - 10, fecha, 1.9, 'TEXTO')
    y -= 18
    caja(y - 46, y)
    texto(msp, cx, y - 3.5, 'VERSIÓN', 2.0, 'TEXTO')
    cols = [xi, xi + 10, xi + 20, xi + 30, xf]
    filas = [y - 6, y - 11] + [y - 11 - 6.8 * k for k in range(1, 6)]
    for yy in filas:
        msp.add_line((xi, yy), (xf, yy), dxfattribs={'layer': 'ROTULO'})
    for xx in cols[1:-1]:
        msp.add_line((xx, y - 6), (xx, filas[-1]), dxfattribs={'layer': 'ROTULO'})
    for t, a, b in (('#', cols[0], cols[1]), ('Mes', cols[1], cols[2]), ('Año', cols[2], cols[3]), ('Comentario', cols[3], cols[4])):
        texto(msp, (a + b) / 2, y - 8.5, t, 1.8, 'TEXTO')
    for k, v in enumerate(version):
        yy = filas[1 + k] - 3.4
        for t, a, b in zip(v, cols[:-1], cols[1:]):
            texto(msp, (a + b) / 2, yy, t, 1.8, 'TEXTO')
    y -= 48
    caja(y - 22, y, 'Escala:')
    texto(msp, cx, y - 13, escala, 2.6, 'TEXTO')
    y -= 24
    yb = y - 58
    msp.add_lwpolyline([(xi, yb), (cx - 10, yb), (cx - 10, y), (xi, y)], close=True, dxfattribs={'layer': 'ROTULO'})
    msp.add_lwpolyline([(cx - 10, yb), (xf, yb), (xf, y), (cx - 10, y)], close=True, dxfattribs={'layer': 'ROTULO'})
    ym = (y + yb) / 2
    msp.add_line((xi, ym), (cx - 10, ym), dxfattribs={'layer': 'ROTULO'})
    texto(msp, xi + 1.5, y - 1.5, 'Plano:', 1.8, 'TEXTO', TA.TOP_LEFT)
    texto(msp, xi + 1.5, ym - 1.5, 'De:', 1.8, 'TEXTO', TA.TOP_LEFT)
    texto(msp, cx - 8.5, y - 1.5, 'N°:', 1.8, 'TEXTO', TA.TOP_LEFT)
    texto(msp, (xi + cx - 10) / 2, (y + ym) / 2 - 1, 'E', 6.0, 'TEXTO')
    texto(msp, (xi + cx - 10) / 2, (ym + yb) / 2 - 1, str(de_n), 5.0, 'TEXTO')
    texto(msp, (cx - 10 + xf) / 2, (y + yb) / 2, str(plano_n), 16.0, 'TITULOS')
    msp.add_lwpolyline([(xi, m + 4), (xf, m + 4), (xf, yb - 2), (xi, yb - 2)], close=True, dxfattribs={'layer': 'ROTULO'})
    return x0


_FONTS_OK = False


def preparar_fuentes():
    """Registra Liberation Sans (metricas de Arial) para el render de los textos."""
    global _FONTS_OK
    if _FONTS_OK:
        return
    import os
    from ezdxf.fonts import fonts
    carpeta = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts')
    import pathlib
    fonts.font_manager.scan_folder(pathlib.Path(carpeta))
    try:
        fonts.font_manager.add_synonyms({'arial.ttf': 'LiberationSans-Regular.ttf',
                                         'arialbd.ttf': 'LiberationSans-Bold.ttf'}, reverse=False)
    except Exception:
        pass
    _FONTS_OK = True


def exportar_pdf(doc, pdf_path, png_path=None, dpi_png=110):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    preparar_fuentes()
    from ezdxf.addons.drawing import Frontend, RenderContext
    from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
    from ezdxf.addons.drawing.config import Configuration, LineweightPolicy, ColorPolicy, BackgroundPolicy
    msp = doc.modelspace()
    fig = plt.figure(figsize=(HOJA_W / 25.4, HOJA_H / 25.4))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, HOJA_W)
    ax.set_ylim(0, HOJA_H)
    ax.set_aspect('equal')
    ax.axis('off')
    ctx = RenderContext(doc)
    cfg = Configuration(lineweight_policy=LineweightPolicy.ABSOLUTE, color_policy=ColorPolicy.BLACK,
                        background_policy=BackgroundPolicy.WHITE, lineweight_scaling=1.0)
    out = MatplotlibBackend(ax, adjust_figure=False)
    Frontend(ctx, out, config=cfg).draw_layout(msp, finalize=True)
    ax.set_xlim(0, HOJA_W)
    ax.set_ylim(0, HOJA_H)
    fig.savefig(pdf_path, dpi=300)
    if png_path:
        fig.savefig(png_path, dpi=dpi_png)
    plt.close(fig)
