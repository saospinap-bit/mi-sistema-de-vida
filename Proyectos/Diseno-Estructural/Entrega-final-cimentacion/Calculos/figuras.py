# -*- coding: utf-8 -*-
"""Figuras del capitulo 7 de la memoria."""
import json
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from PIL import Image

import ezdxf
import cad
import vigas_amarre as VA

Image.MAX_IMAGE_PIXELS = None
os.makedirs('fig_mem', exist_ok=True)
for f in ('LiberationSans-Regular.ttf', 'LiberationSans-Bold.ttf'):
    font_manager.fontManager.addfont(os.path.join('fonts', f))
plt.rcParams['font.family'] = 'Liberation Sans'
plt.rcParams['font.size'] = 10
R = json.load(open('resultados.json'))


def render(dxf, png, dpi=260):
    doc = ezdxf.readfile(dxf)
    cad.exportar_pdf(doc, '/tmp/_tmp.pdf', png, dpi_png=dpi)
    return Image.open(png)


def recorte(im, x1, y1, x2, y2, out, ancho_px=2000):
    W, H = im.size
    f = W / 1000.0
    c = im.crop((int(x1 * f), int((707 - y2) * f), int(x2 * f), int((707 - y1) * f)))
    if c.size[0] > ancho_px:
        c = c.resize((ancho_px, int(c.size[1] * ancho_px / c.size[0])), Image.LANCZOS)
    c.save(out)


def planos():
    im = render('E-03 Planta de cimentacion.dxf', '/tmp/e03.png')
    recorte(im, 20, 300, 520, 660, 'fig_mem/planta_cimentacion.png', 2400)
    recorte(im, 100, 40, 520, 205, 'fig_mem/corte_tipico.png', 2200)
    im = render('E-10 Refuerzo de cimentacion.dxf', '/tmp/e10.png')
    recorte(im, 632, 455, 830, 680, 'fig_mem/zapata_Z4.png', 1400)
    recorte(im, 20, 235, 400, 410, 'fig_mem/elevacion_va.png', 2200)
    recorte(im, 380, 255, 580, 335, 'fig_mem/secciones_va.png', 1800)
    recorte(im, 40, 50, 240, 205, 'fig_mem/anclaje_va.png', 1400)


def presiones():
    filas = []
    for t, z in R['zapatas'].items():
        for f in z['filas']:
            filas.append((f['col'], t, f['q1'], f['qH']))
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    x = range(len(filas))
    ax.bar([i - 0.2 for i in x], [f[2] for f in filas], 0.4, color='0.35', label='Servicio, E = Fs/R (B.2.3)')
    ax.bar([i + 0.2 for i in x], [f[3] for f in filas], 0.4, color='0.75', label='Seudoestático, E = Fs (H.2.4.3)')
    ax.axhline(210, color='k', lw=1.0, ls='--')
    ax.axhline(420, color='k', lw=1.0, ls=':')
    ax.text(len(filas) - 0.4, 213, 'qadm = 210 kPa', ha='right', va='bottom', fontsize=8)
    ax.text(len(filas) - 0.4, 423, 'qadm · 3.0/1.5 = 420 kPa', ha='right', va='bottom', fontsize=8)
    ax.set_xticks(list(x))
    ax.set_xticklabels(['%s\n%s' % (f[0], f[1]) for f in filas], fontsize=7)
    ax.set_ylabel('Presión máxima (kPa)')
    ax.set_ylim(0, 470)
    ax.legend(fontsize=8, loc='upper left', ncol=2, frameon=False)
    ax.spines[['top', 'right']].set_visible(False)
    fig.tight_layout()
    fig.savefig('fig_mem/presiones.png', dpi=220)
    plt.close(fig)


def envolventes():
    cols = R['columnas']
    fig, axs = plt.subplots(2, 1, figsize=(7.2, 6.2))
    for ax, linea in zip(axs, ('Eje 4', 'Eje B')):
        tramos = [v for v in R['vigas'].values() if v['linea'] == linea]
        key = 'x' if linea[-1].isdigit() else 'y'
        for v in tramos:
            s0 = cols[v['i']][key]
            xs = [s0 + x for x in v['env']['xs']]
            ax.plot(xs, v['env']['Mmax'], color='k', lw=1.1)
            ax.plot(xs, v['env']['Mmin'], color='k', lw=1.1)
            ax.plot(xs, v['env']['AMmax'], color='0.55', lw=1.0, ls='--')
            ax.plot(xs, v['env']['AMmin'], color='0.55', lw=1.0, ls='--')
        for n in {v['i'] for v in tramos} | {v['j'] for v in tramos}:
            ax.axvline(cols[n][key], color='0.8', lw=0.8, zorder=0)
            ax.text(cols[n][key], ax.get_ylim()[1] if False else 0, '', fontsize=7)
        ax.axhline(0, color='0.4', lw=0.6)
        ax.invert_yaxis()
        ax.set_ylabel('M (kN·m)')
        ax.set_xlabel('%s (m)' % key)
        ax.set_title('Viga de amarre del eje %s' % linea.split()[1], fontsize=10, pad=16)
        ax.spines[['top', 'right']].set_visible(False)
        lo, hi = ax.get_ylim()
        for n in {v['i'] for v in tramos} | {v['j'] for v in tramos}:
            ax.text(cols[n][key], hi, n, ha='center', va='bottom', fontsize=7)
    axs[0].plot([], [], color='k', lw=1.1, label='Envolvente de las combinaciones de resistencia (B.2.4)')
    axs[0].plot([], [], color='0.55', lw=1.0, ls='--', label='Asentamiento de un apoyo (10 % de Pu)')
    fig.legend(fontsize=8, frameon=False, loc='lower center', ncol=2)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig('fig_mem/envolventes_va.png', dpi=220)
    plt.close(fig)


if __name__ == '__main__':
    planos()
    presiones()
    envolventes()
    print(sorted(os.listdir('fig_mem')))
