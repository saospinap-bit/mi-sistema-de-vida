# -*- coding: utf-8 -*-
"""Capitulo 7 de la memoria: diseno de la cimentacion (zapatas y vigas de amarre)."""
import json
import math

import cimentacion as Z
import despiece as DS
import vigas_amarre as VA
import wordlib as WL

R = json.load(open('resultados.json'))
P = R['parametros']
cim = Z.Cimentacion()
VAR = VA.disenar(R)
AN = VA.anclajes()
ZS = DS.zapatas()
VS = DS.vigas()
SEC = {'C1_70x70': 'C1 (0.70 × 0.70)', 'C2_85X85': 'C2 (0.85 × 0.85)', 'C3_100x100': 'C3 (1.00 × 1.00)'}


def f(x, n=2):
    return ('%.' + str(n) + 'f') % x


def miles(x, n=0):
    s = ('{:,.%df}' % n).format(x)
    return s.replace(',', ' ')


m = WL.Memoria('base.docx', tabla0=61, ilus0=47)

# ============================================================================ 7
m.titulo('Diseño de la cimentación', 1)
m.parrafo('La cimentación de la edificación es superficial: una zapata aislada cuadrada bajo cada una de las 19 columnas, '
          'unidas en las dos direcciones por vigas de amarre que siguen los ejes de los pórticos. El sistema se escogió '
          'porque el suelo de la zona Cerros tiene una capacidad admisible de 210 kPa, que permite repartir las cargas de '
          'las columnas en áreas razonables sin recurrir a pilotes, y porque la luz más larga entre columnas, 8.40 m, deja '
          'espacio suficiente entre zapatas vecinas aun para las de mayor tamaño.')
m.parrafo('El diseño sigue el Capítulo C.15 del Título C de la NSR-10 para las zapatas y la sección C.15.13 para las vigas '
          'de amarre, con las verificaciones geotécnicas del Título H. El procedimiento tiene dos partes que usan cargas '
          'distintas. El área de cada zapata se determina con las cargas de servicio y la capacidad admisible del suelo '
          '(C.15.2.2), porque la capacidad admisible ya incluye el factor de seguridad geotécnico. La altura y el refuerzo '
          'se determinan con las cargas mayoradas (C.15.2.1), igual que en cualquier otro elemento de concreto reforzado.')

# ---------------------------------------------------------------------------- 7.1
m.titulo('Criterios de diseño', 2)
m.titulo('Materiales y parámetros del suelo', 3)
m.parrafo("Las zapatas y las vigas de amarre se construyen con el mismo concreto de f'c = 21 MPa y el acero ASTM A706 "
          'Grado 60 del resto de la estructura. El recubrimiento libre es de 75 mm en las zapatas, que se funden contra el '
          'terreno, y de 50 mm en las vigas de amarre, que se funden sobre concreto de limpieza (C.7.7.1). La tabla resume '
          'los datos de entrada.')
filas = [["Resistencia del concreto f'c", '21.0 MPa', 'Entrega 1'],
         ['Fluencia del acero fy (ASTM A706 Gr 60)', '420 MPa', 'C.21.1.5.2'],
         ['Peso específico del concreto', '24.0 kN/m³', 'B.3.2'],
         ['Capacidad admisible del suelo, qadm', '210 kPa', 'Enunciado del proyecto'],
         ['Capacidad admisible con sismo seudoestático', '420 kPa', 'H.2.4.3, Tabla H.4.7-1'],
         ['Peso unitario del relleno compactado', '18.0 kN/m³', ''],
         ['Profundidad de desplante, Df (NE+0.00 al fondo)', '1.70 m', ''],
         ['Contrapiso del primer piso (losa e = 0.10 m + baldosa)', '3.20 kN/m²', 'B.3.4.1'],
         ['Carga viva sobre el contrapiso (oficinas)', '2.00 kN/m²', 'Tabla B.4.2.1-1'],
         ['Recubrimiento libre de las zapatas', '75 mm', 'C.7.7.1(a)'],
         ['Recubrimiento libre de las vigas de amarre', '50 mm', 'C.7.7.1(b)'],
         ['Altura de las zapatas, h', '0.80 m', 'Numeral 7.3'],
         ['Sección de las vigas de amarre, b × h', '0.50 × 0.80 m', 'Numeral 7.4']]
m.tabla('Datos de entrada para el diseño de la cimentación.', ['Parámetro', 'Valor', 'Referencia'], filas,
        [9.0, 3.2, 3.8], alinear='lcc')
m.parrafo('La capacidad admisible de 210 kPa corresponde a la condición de carga muerta más carga viva, con el factor de '
          'seguridad indirecto de 3.0 de la Tabla H.4.7-1. Para la condición con sismo seudoestático la misma tabla permite '
          'un factor de 1.5, de modo que la presión admisible en esa condición es')
m.ecuacion(r'q_{adm,s} = q_{adm}\,\dfrac{FS_{est}}{FS_{sis}} = 210 \cdot \dfrac{3.0}{1.5} = 420\ \text{kPa}')
m.parrafo('Según H.4.2.3, la capacidad admisible es el menor valor entre la resistencia del suelo dividida por el factor '
          'de seguridad y la presión que produce los asentamientos máximos permitidos; como el dato de 210 kPa del '
          'proyecto es la capacidad admisible, ya considera los dos criterios.')
m.parrafo('La profundidad de desplante de 1.70 m deja la cara superior de las zapatas a 0.90 m bajo el piso terminado, que '
          'es el espacio que ocupan el contrapiso de 0.10 m y las vigas de amarre de 0.80 m de altura, y apoya la '
          'cimentación en el suelo natural por debajo de la capa vegetal y de los rellenos superficiales.')

m.titulo('Cargas sobre la cimentación', 3)
m.parrafo('Las cargas que las columnas transmiten a la cimentación se tomaron del modelo tridimensional de la segunda '
          'entrega (capítulo 4), con las columnas empotradas en NE+0.00. Para cada una de las 19 columnas se obtuvieron la '
          'fuerza axial, los dos cortantes y los dos momentos en la base, separados por patrón de carga: carga muerta D '
          '(con el peso propio), carga viva L, carga viva de cubierta Lr, granizo G y las fuerzas sísmicas Fx y Fy, cada '
          'una con la excentricidad accidental positiva y negativa (Fx, Fxn, Fy, Fyn). Las fuerzas sísmicas son las del '
          'método de la fuerza horizontal equivalente, sin dividir por R.')
filas = []
for n, c in R['columnas'].items():
    r = c['reac']
    filas.append([n, SEC[c['sec']].split()[0], f(r['D'][2], 1), f(r['L'][2], 1), f(r['Lr'][2], 1), f(r['G'][2], 1),
                  f(r['Fx'][2], 1), f(r['Fy'][2], 1), f(r['Fx'][4], 1), f(r['Fy'][3], 1)])
sD = sum(c['reac']['D'][2] for c in R['columnas'].values())
sL = sum(c['reac']['L'][2] for c in R['columnas'].values())
sLr = sum(c['reac']['Lr'][2] for c in R['columnas'].values())
sG = sum(c['reac']['G'][2] for c in R['columnas'].values())
filas.append(['Suma', '', f(sD, 1), f(sL, 1), f(sLr, 1), f(sG, 1), '0.0', '0.0', '', ''])
m.tabla('Reacciones en la base de las columnas (kN y kN·m). Fx y Fy con excentricidad positiva, sin dividir por R.',
        ['Columna', 'Tipo', 'D', 'L', 'Lr', 'G', 'F3 (Fx)', 'F3 (Fy)', 'M2 (Fx)', 'M1 (Fy)'], filas,
        [1.5, 1.1, 1.6, 1.4, 1.5, 1.2, 1.6, 1.6, 1.8, 1.8], fs=8)
m.parrafo('La suma de las reacciones verticales de carga muerta es %s kN, que es la carga muerta total aplicada en el '
          'modelo de la segunda entrega (numeral 6.2.5), y la suma de las de Fx y Fy es nula, como corresponde a fuerzas '
          'horizontales. La suma de las reacciones horizontales de Fx es %s kN, igual al cortante en la base de la '
          'Tabla 14. Las reacciones completas de los ocho patrones están en la hoja Reacciones del libro de cálculo de la '
          'cimentación.' % (miles(sD, 1), miles(13501.2, 1)))
m.parrafo('Las reacciones verticales sísmicas son grandes en las columnas de los extremos de cada pórtico, del orden de '
          '±1 500 a 2 200 kN para la fuerza sísmica completa, porque el vuelco de la estructura se equilibra en buena '
          'parte con pares de fuerzas axiales en esas columnas. Ese efecto se reduce a la quinta parte en las combinaciones '
          'de diseño, donde E = Fs/R, pero es el que controla la presión sobre el suelo en la verificación seudoestática.')

m.titulo('Modelo de las vigas de amarre y tratamiento de los momentos de base', 3)
m.parrafo('El modelo de la estructura supone las columnas empotradas en la base, de modo que cada columna llega a la '
          'cimentación con un momento. Ese momento puede tomarlo la zapata, con una presión trapezoidal sobre el suelo, o '
          'las vigas de amarre, que lo convierten en fuerzas verticales sobre las zapatas vecinas. Se adoptó la segunda '
          'opción, que es la más usual cuando las zapatas están amarradas: la zapata recibe una carga centrada y trabaja '
          'con presión uniforme, y las vigas de amarre resisten la flexión que proviene de las columnas. Por eso las vigas '
          'de amarre se diseñan con los requisitos de DMO, como lo exige C.15.13.4 para vigas que resisten momentos de '
          'columnas.')
m.parrafo('Las vigas de amarre se analizaron como una parrilla plana de vigas continuas que siguen los ejes 1 a 4 en la '
          'dirección X y los ejes A a E en la dirección Y, apoyadas verticalmente en las zapatas y libres de girar en los '
          'nudos. Sobre cada nudo se aplicó el momento de la columna referido al eje de la viga de amarre, que está 0.50 m '
          'bajo el nivel NE+0.00 del modelo; por eso se suma el cortante de la base multiplicado por ese brazo:')
m.ecuacion(r'M_{eje} = M_{base} + V_{base}\cdot 0.50')
m.parrafo('Sobre las vigas actúan además su peso propio, 24 · 0.50 · 0.80 = 9.60 kN/m, y en el eje 3 entre d1 y d2 el '
          'arranque del primer tramo de la escalera, con las reacciones A de la Tabla 41 (19.64 kN/m de carga muerta y '
          '6.49 kN/m de carga viva en 1.20 m). La parrilla devuelve en cada zapata una fuerza vertical ΔP que se suma a la '
          'fuerza axial de la columna. En la tabla se presentan esos incrementos para la carga muerta y para el sismo en X; '
          'en este caso las columnas de borde reciben fuerzas que se suman a las del modelo, de modo que la parrilla '
          'redistribuye el momento entre las zapatas del mismo pórtico.')
filas = []
for n, c in R['columnas'].items():
    g = c['grid']
    filas.append([n, f(g['D'], 1), f(g['L'], 1), f(g['Fx'], 1), f(g['Fxn'], 1), f(g['Fy'], 1), f(g['Fyn'], 1)])
filas.append(['Suma', f(sum(c['grid']['D'] for c in R['columnas'].values()), 1), f(sum(c['grid']['L'] for c in R['columnas'].values()), 1),
              f(sum(c['grid']['Fx'] for c in R['columnas'].values()), 1), f(sum(c['grid']['Fxn'] for c in R['columnas'].values()), 1),
              f(sum(c['grid']['Fy'] for c in R['columnas'].values()), 1), f(sum(c['grid']['Fyn'] for c in R['columnas'].values()), 1)])
m.tabla('Fuerza vertical ΔP que la parrilla de vigas de amarre transmite a cada zapata (kN, hacia abajo positivo).',
        ['Columna', 'D', 'L', 'Fx', 'Fxn', 'Fy', 'Fyn'], filas, [2.0, 2.0, 1.8, 2.0, 2.0, 2.0, 2.0], fs=8)
m.parrafo('Las sumas sirven de control. En carga muerta la suma es el peso de las vigas de amarre más la escalera, y en '
          'las fuerzas sísmicas es nula, porque la parrilla solo convierte momentos en pares de fuerzas. Con la fuerza '
          'axial del modelo más ΔP se obtiene la carga P que cada columna entrega a su zapata en cada patrón.')

m.titulo('Combinaciones de carga', 3)
m.parrafo('Para el dimensionamiento se usaron las combinaciones de servicio del numeral B.2.3, con el efecto sísmico '
          'reducido E = Fs/R y afectado por 0.7, como lo indica B.2.3.2. Se incluyeron todas las combinaciones de signos y '
          'de excentricidad accidental, con el 100 % del sismo en una dirección y el 30 % en la otra (A.3.6.3):')
for e in (r'D', r'D + L', r'D + \left(L_r \text{ ó } G\right)', r'D + 0.75L + 0.75\left(L_r \text{ ó } G\right)',
          r'D + 0.7E', r'D + 0.75\left(0.7E\right) + 0.75L + 0.75\left(L_r \text{ ó } G\right)', r'0.6D + 0.7E'):
    m.ecuacion(e)
m.parrafo('El numeral H.2.4.3 indica que para la cimentación y el material térreo se emplea para las fuerzas sísmicas un '
          'factor R = 1.0, es decir, el sismo completo Fs. Por eso, como verificación adicional de la capacidad portante, '
          'se repitieron las combinaciones con sismo usando E = Fs, comparadas con la presión admisible seudoestática de '
          '420 kPa. Para el diseño estructural de las zapatas y de las vigas de amarre se usaron las combinaciones de '
          'resistencia del numeral B.2.4.2 de la segunda entrega (Tabla 49), con E = Fs/R. En total son %d combinaciones '
          'de servicio, %d seudoestáticas y %d de resistencia, listadas en la hoja Combinaciones del libro de cálculo.'
          % (len(Z.combos_servicio(0.2)), len([1 for l, c in Z.combos_servicio(1.0) if any(k.startswith('F') for k in c) and abs(c.get('D', 0) - 1) < 1e-9]),
             len(Z.combos_resistencia(0.2))))

# ---------------------------------------------------------------------------- 7.2
m.titulo('Dimensionamiento de las zapatas', 2)
m.parrafo('Las zapatas son cuadradas y concéntricas con su columna. La carga que la zapata transmite al suelo es la de la '
          'columna más la de la parrilla, más el peso propio de la zapata, el tramo de columna bajo NE+0.00, el relleno sobre '
          'la zapata y el contrapiso con su carga viva. La presión es uniforme porque los momentos los toman las vigas de '
          'amarre:')
m.ecuacion(r'q = \dfrac{P + \Delta P + W_z + W_c + W_r + W_{cp}}{B^2} \le q_{adm}')
m.parrafo('En esta expresión $W_z$ es el peso de la zapata, $W_c$ el de la columna entre la zapata y NE+0.00, $W_r$ el del relleno '
          'entre la zapata y el contrapiso y $W_{cp}$ el del contrapiso sobre el área de la zapata. Las cargas de cada '
          'combinación se suman con sus coeficientes; los pesos de la cimentación se afectan por el coeficiente de la carga '
          'muerta. El lado B se aumentó de 0.05 m en 0.05 m hasta que la presión máxima de las combinaciones de servicio no '
          'superara 210 kPa, la seudoestática no superara 420 kPa y la presión mínima no fuera negativa.')
m.parrafo('Con el lado requerido de cada columna se agruparon las zapatas en cuatro tipos, para simplificar la construcción '
          'y el despiece. A cada tipo se le asignó el lado de la columna más exigente del grupo.')
filas = []
for t, z in R['zapatas'].items():
    for fl in z['filas']:
        filas.append([fl['col'], SEC[fl['sec']].split()[0], t, f(fl['Breq']), f(z['B']), f(fl['q1'], 1), f(fl['qmin'], 1),
                      f(fl['qH'], 1), 'Sí' if (fl['q1'] <= 210 and fl['qH'] <= 420 and fl['qmin'] >= 0) else 'No'])
m.tabla('Dimensionamiento de las zapatas y presiones sobre el terreno (kPa).',
        ['Columna', 'Col.', 'Tipo', 'B req. (m)', 'B adopt. (m)', 'q máx serv.', 'q mín serv.', 'q máx seudoest.', 'Cumple'],
        filas, [1.6, 1.1, 1.1, 1.7, 1.8, 1.8, 1.8, 2.0, 1.4], fs=8)
m.figura('fig_mem/presiones.png', 15.5, 'Presión máxima sobre el terreno en cada zapata.')
FL = {t: z['filas'] for t, z in R['zapatas'].items()}
q_c = [x['q1'] for t in ('Z3', 'Z4') for x in FL[t]]
q_b = [x['q1'] for t in ('Z1', 'Z2') for x in FL[t]]
qH_b = [x['qH'] for t in ('Z1', 'Z2') for x in FL[t]]
qH_1 = [x['qH'] for x in FL['Z1'] if x['col'] in ('A-1', 'B-1', 'C-1', 'D-1')]
m.parrafo('En las zapatas centrales, tipos Z3 y Z4, el dimensionamiento lo controla la combinación de servicio con la carga '
          'viva y el sismo, y la presión queda entre %.0f y %.0f kPa. En las zapatas de esquina y de borde, tipos Z1 y Z2, la '
          'fuerza axial gravitacional es menor y la presión de servicio queda entre %.0f y %.0f kPa, pero la verificación '
          'seudoestática con el sismo completo da presiones de %.0f a %.0f kPa, porque en esas columnas se concentran las '
          'fuerzas axiales del vuelco; las zapatas A-1, B-1, C-1 y D-1 quedan entre %.0f y %.0f kPa frente al límite de '
          '420 kPa. En ninguna zapata la presión mínima es negativa, así que no hay levantamiento.'
          % (min(q_c), max(q_c), min(q_b), max(q_b), min(qH_b), max(qH_b), min(qH_1), max(qH_1)))

m.titulo('Ejemplo de cálculo: zapata de la columna C-3', 3)
fl = [x for x in R['zapatas']['Z4']['filas'] if x['col'] == 'C-3'][0]
n = 'C-3'
cc = cim.cols[n]['casos']
Pp = {p: cc[p][2] + cim.gridR[p][n] for p in Z.PAT}
B, h = 4.20, 0.80
Wz, Wped, Ws, Wcp, Lcp = cim.pesos(n, B, h)
cS = dict([x for x in Z.combos_servicio(0.2) if x[0] == fl['q1c']][0][1])
m.parrafo('La columna C-3 (1.00 × 1.00 m) es la de mayor carga gravitacional. Sus cargas por patrón, sumando la reacción del '
          'modelo y la de la parrilla, son $P_D = %s$ kN, $P_L = %s$ kN, $P_{Lr} = %s$ kN, $P_{Fx} = %s$ kN y $P_{Fy} = %s$ kN. Con B = 4.20 m '
          'y h = 0.80 m los pesos de la cimentación son:' % (f(Pp['D'], 1), f(Pp['L'], 1), f(Pp['Lr'], 1), f(Pp['Fx'], 1), f(Pp['Fy'], 1)))
m.ecuacion(r'W_z = 24 \cdot 4.20^2 \cdot 0.80 = %s\ \text{kN}' % f(Wz, 1))
m.ecuacion(r'W_c = 24 \cdot 1.00^2 \cdot \left(1.70 - 0.80\right) = %s\ \text{kN}' % f(Wped, 1))
m.ecuacion(r'W_r = 18 \cdot \left(4.20^2 - 1.00^2\right)\cdot\left(1.70 - 0.80 - 0.10\right) = %s\ \text{kN}' % f(Ws, 1))
m.ecuacion(r'W_{cp} = 3.20 \cdot \left(4.20^2 - 1.00^2\right) = %s\ \text{kN} \qquad L_{cp} = 2.00 \cdot \left(4.20^2 - 1.00^2\right) = %s\ \text{kN}' % (f(Wcp, 1), f(Lcp, 1)))
m.parrafo('La combinación de servicio que produce la mayor presión es D + 0.75L + 0.75Lr + 0.75(0.7Ex) + 0.75(0.7·0.3Ey), '
          'con la excentricidad positiva; con E = Fs/R los coeficientes de Fx y Fy quedan en 0.75 · 0.7 / 5 = 0.105 y '
          '0.0315:')
Ptot = cim.presion_servicio(n, B, h, cS)[1]
m.ecuacion(r'P_s = %s + 0.75\cdot\left(%s + %s\right) + 0.75\cdot %s + 0.105\cdot %s + 0.0315\cdot %s + %s = %s\ \text{kN}'
           % (f(Pp['D'], 1), f(Pp['L'], 1), f(Lcp, 1), f(Pp['Lr'], 1), f(Pp['Fx'], 1), f(Pp['Fy'], 1),
              f(Wz + Wped + Ws + Wcp, 1), f(Ptot, 1)))
m.ecuacion(r'q = \dfrac{%s}{4.20^2} = %s\ \text{kPa} \le 210\ \text{kPa}' % (f(Ptot, 1), f(fl['q1'], 1)))
cH = dict([x for x in Z.combos_servicio(1.0) if x[0] == fl['qHc']][0][1])
PH = cim.presion_servicio(n, B, h, cH)[1]
m.parrafo('En la verificación seudoestática la misma combinación con E = Fs da coeficientes de 0.525 para Fx y 0.1575 '
          'para Fy, una carga de %s kN y una presión de %s kPa, menor que 420 kPa. La presión mínima, %s kPa, la produce '
          '0.6D − 0.7Ex − 0.21Ey con la excentricidad positiva; es positiva, así que toda la base queda en contacto con el '
          'suelo. Si se dimensionara solo con D + L la presión sería (%s + %s + %s)/4.20² = %s kPa, de modo que el sismo '
          'reducido añade cerca de %s kPa en esta zapata central.'
          % (f(PH, 1), f(fl['qH'], 1), f(fl['qmin'], 1), f(Pp['D'] + Pp['L'], 1), f(Wz + Wped + Ws + Wcp, 1), f(Lcp, 1),
             f((Pp['D'] + Pp['L'] + Wz + Wped + Ws + Wcp + Lcp) / B ** 2, 1),
             f(fl['q1'] - (Pp['D'] + Pp['L'] + Wz + Wped + Ws + Wcp + Lcp) / B ** 2 + 0, 0)))

m.titulo('Deslizamiento', 3)
m.parrafo('La fuerza horizontal en la base la toman la fricción entre las zapatas y el suelo y el empuje pasivo del suelo '
          'contra las zapatas y las vigas de amarre, que están enterradas. Se verificó de manera conservadora solo con la '
          'fricción y con la combinación más desfavorable, 0.6D + 0.7E, tomando el sismo completo como lo pide H.2.4.3. Con '
          'un coeficiente de fricción concreto-suelo de 0.45:')
Wf = sum(cim.pesos(nn, R['zapatas'][[t for t, z in R['zapatas'].items() if nn in z['cols']][0]]['B'], 0.8)[k]
         for nn in R['columnas'] for k in range(4))
Nmin = 0.6 * (sD + sum(cim.gridR['D'].values()) + Wf)
m.ecuacion(r'FS = \dfrac{\mu\, N}{0.7\, V_s} = \dfrac{0.45 \cdot 0.6 \cdot %s}{0.7 \cdot 13\,501} = \dfrac{%s}{%s} = %s \ge 1.10'
           % (miles(Nmin / 0.6, 0), miles(0.45 * Nmin, 0), miles(0.7 * 13501.24, 0), f(0.45 * Nmin / (0.7 * 13501.24))))
m.parrafo('El factor de seguridad mínimo de 1.10 es el de la Tabla H.2.4-1 para la condición con sismo de diseño '
          'seudoestático. Como el empuje pasivo no se tuvo en cuenta, el margen real es mayor.')

# ---------------------------------------------------------------------------- 7.3
m.titulo('Diseño estructural de las zapatas', 2)
m.parrafo('El diseño estructural se hizo con la carga mayorada máxima de las columnas de cada tipo, $P_u$, que en todos los '
          'casos resultó de la combinación U2: 1.2D + 1.6L + 0.5Lr, más el aporte de la parrilla de vigas de amarre. En el '
          'diseño no se incluyen los pesos de la zapata y del relleno, porque actúan directamente sobre el suelo y no '
          'producen cortante ni flexión en la zapata (CR15.2). La presión mayorada es')
m.ecuacion(r'q_u = \dfrac{P_u}{B^2}')
m.parrafo('Para cubrir todas las columnas del tipo con un solo diseño, cada tipo se calculó con la mayor $P_u$ del grupo y con '
          'la columna más pequeña del grupo, que da el voladizo y el perímetro crítico más desfavorables. La altura se fijó '
          'en h = 0.80 m para todos los tipos; las verificaciones siguientes muestran que es suficiente para el cortante, '
          'la flexión y el anclaje de las barras de las columnas.')
m.titulo('Altura efectiva', 3)
m.parrafo('El refuerzo es una parrilla de barras No. 6 en las dos direcciones. La capa inferior tiene altura efectiva $d_1$ y '
          'la superior $d_2$; las verificaciones de cortante en dos direcciones usan el promedio y las de una dirección y '
          'flexión, conservadoramente, la capa superior:')
m.ecuacion(r'd_1 = h - r - \dfrac{d_b}{2} = 800 - 75 - \dfrac{19.1}{2} = 715.5\ \text{mm}')
m.ecuacion(r'd_2 = h - r - 1.5\, d_b = 800 - 75 - 1.5\cdot 19.1 = 696.4\ \text{mm} \qquad d = \dfrac{d_1 + d_2}{2} = 705.9\ \text{mm}')
m.parrafo('La altura sobre el refuerzo inferior es $h - r - d_b = 705.9$ mm, mayor que el mínimo de 150 mm de C.15.7.')

e = R['zapatas']['Z4']['env']
z4 = R['zapatas']['Z4']
m.titulo('Cortante en dos direcciones (punzonamiento)', 3)
m.parrafo('La sección crítica está a d/2 de la cara de la columna (C.11.11.1.2) y su perímetro es $b_o = 4\\left(b + d\\right)$. La fuerza '
          'que debe resistir es la carga de la columna menos la presión del suelo sobre el área encerrada por esa sección. '
          'La resistencia del concreto es la menor de las tres expresiones de C.11.11.2.1; para columnas cuadradas β = 1 y '
          'para columnas interiores $\\alpha_s = 40$:')
m.ecuacion(r'V_c = \min\left[0.17\left(1 + \dfrac{2}{\beta}\right);\ 0.083\left(\dfrac{\alpha_s d}{b_o} + 2\right);\ 0.33\right]\lambda\sqrt{f^{\prime}_c}\, b_o\, d')
m.parrafo('Con $\\beta = 1$ la primera expresión vale 0.51 y la segunda es mayor que 0.33 para todas las zapatas, así que controla '
          'la tercera. Para el tipo Z4, con $P_u = %s$ kN (columna %s), b = %s m y B = 4.20 m:' % (f(z4['Pu_env'], 1), z4['crit'], f(z4['bc_env'])))
m.ecuacion(r'q_u = \dfrac{%s}{4.20^2} = %s\ \text{kPa} \qquad b_o = 4\left(%s + 0.706\right) = %s\ \text{m}' % (f(z4['Pu_env'], 1), f(e['qu'], 1), f(z4['bc_env']), f(e['bo'], 3)))
m.ecuacion(r'V_u = %s - %s\cdot\left(%s + 0.706\right)^2 = %s\ \text{kN}' % (f(z4['Pu_env'], 1), f(e['qu'], 1), f(z4['bc_env']), f(e['Vu_p'], 1)))
m.ecuacion(r'\phi V_c = 0.75 \cdot 0.33 \cdot \sqrt{21} \cdot %s \cdot 0.706 \cdot 1000 = %s\ \text{kN} > V_u' % (f(e['bo'], 3), f(e['phiVc_p'], 1)))
m.titulo('Cortante en una dirección', 3)
m.parrafo('La sección crítica está a una distancia d de la cara de la columna (C.11.1.3.1) y abarca todo el ancho de la '
          'zapata:')
m.ecuacion(r'V_u = q_u\, B\left(\dfrac{B - b}{2} - d_2\right) = %s\cdot 4.20\cdot\left(\dfrac{4.20 - %s}{2} - 0.696\right) = %s\ \text{kN}' % (f(e['qu'], 1), f(z4['bc_env']), f(e['Vu_1'], 1)))
m.ecuacion(r'\phi V_c = 0.75\cdot 0.17\,\lambda\sqrt{f^{\prime}_c}\, B\, d_2 = 0.75\cdot 0.17\cdot\sqrt{21}\cdot 4.20\cdot 0.696\cdot 1000 = %s\ \text{kN} > V_u' % f(e['phiVc_1'], 1))
m.titulo('Flexión', 3)
m.parrafo('El momento se calcula en la cara de la columna (C.15.4.2) como el de la presión del suelo sobre el voladizo '
          '$l_v = \\left(B - b\\right)/2$ en todo el ancho B:')
m.ecuacion(r'M_u = q_u\, B\, \dfrac{l_v^2}{2} = %s\cdot 4.20\cdot\dfrac{%s^2}{2} = %s\ \text{kN·m}' % (f(e['qu'], 1), f(e['lv'], 3), f(e['Mu'], 1)))
Rn = e['Mu'] / (0.9 * 4.20 * e['d2'] ** 2) / 1000
rho = 0.85 * 21 / 420 * (1 - math.sqrt(1 - 2 * Rn / (0.85 * 21)))
m.ecuacion(r'R_n = \dfrac{M_u}{\phi B d_2^2} = %s\ \text{MPa} \qquad \rho = \dfrac{0.85 f^{\prime}_c}{f_y}\left[1 - \sqrt{1 - \dfrac{2R_n}{0.85 f^{\prime}_c}}\right] = %s' % (f(Rn, 3), f(rho, 5)))
m.ecuacion(r'A_{s} = \rho\, B\, d_2 = %s\ \text{mm}^2 \qquad A_{s,min} = 0.0018\, B\, h = 0.0018\cdot 4200\cdot 800 = %s\ \text{mm}^2' % (miles(rho * 4.2 * e['d2'] * 1e6), miles(e['As_min'] * 1e6)))
m.parrafo('Controla el refuerzo mínimo de retracción y temperatura, que para zapatas de espesor uniforme exige C.10.5.4 '
          'con la cuantía de C.7.12.2.1, con una separación máxima de 3h ni 450 mm. Con barras No. 6 (284 mm²) se '
          'requieren %d barras, que en el ancho disponible $B - 2r - d_b$ quedan a %s m:' % (e['nb'], f(e['s'], 3)))
a = e['nb'] * 284 * 420 / (0.85 * 21 * 4200)
m.ecuacion(r'A_{s,col} = %d\cdot 284 = %s\ \text{mm}^2 \qquad a = \dfrac{A_s f_y}{0.85 f^{\prime}_c B} = %s\ \text{mm}' % (e['nb'], miles(e['nb'] * 284), f(a, 1)))
m.ecuacion(r'\phi M_n = 0.90\cdot %s\cdot 420\cdot\left(696.4 - \dfrac{%s}{2}\right)\cdot 10^{-6} = %s\ \text{kN·m} > M_u' % (miles(e['nb'] * 284), f(a, 1), f(e['phiMn'], 1)))
m.parrafo('Como las zapatas son cuadradas, el mismo refuerzo se coloca en las dos direcciones y se distribuye '
          'uniformemente en todo el ancho (C.15.4.3).')
m.titulo('Desarrollo del refuerzo y transmisión de la carga de la columna', 3)
m.parrafo('Las barras No. 6 deben desarrollarse a partir de la cara de la columna, que es la sección crítica (C.15.6.3). '
          'Con el factor de tamaño $\\psi_s = 0.8$ de las barras No. 6 y el término $\\left(c_b + K_{tr}\\right)/d_b$ limitado a 2.5 (C.12.2.3):')
m.ecuacion(r'\ell_d = \dfrac{f_y\,\psi_t\,\psi_e\,\psi_s}{1.1\,\lambda\sqrt{f^{\prime}_c}\cdot 2.5}\, d_b = \dfrac{420\cdot 1.0\cdot 1.0\cdot 0.8}{1.1\cdot 1.0\cdot\sqrt{21}\cdot 2.5}\cdot 19.1 = 509\ \text{mm}')
m.parrafo('La longitud disponible, $l_v - r$, es de 1.00 m en las zapatas Z1 y de 1.60 m en las Z4, así que las barras se '
          'desarrollan sin ganchos; aun así se terminan con gancho de 90° de 0.25 m, como es usual, para anclar la '
          'parrilla en los bordes.')
m.parrafo('La carga de la columna se transmite por aplastamiento del concreto. La zapata es más ancha que la columna en '
          'todos los lados, así que la resistencia se puede multiplicar por $\\sqrt{A_2/A_1}$, con un máximo de 2 (C.10.14.1); en '
          'todos los tipos ese factor es 2:')
m.ecuacion(r'\phi B_n = 0.65\cdot 0.85\, f^{\prime}_c\, A_1\cdot 2 = 0.65\cdot 0.85\cdot 21\cdot 0.85^2\cdot 2\cdot 1000 = %s\ \text{kN} > P_u = %s\ \text{kN}' % (miles(e['phiBn_z'], 0), miles(z4['Pu_env'], 1)))
m.parrafo('Aunque el aplastamiento no requiere refuerzo, las barras longitudinales de las columnas se prolongan dentro de '
          'la zapata hasta la parrilla inferior, porque la columna transmite momentos y fuerzas sísmicas (C.15.8.1.3 y '
          'C.21.12.2.1). El área mínima a través de la interfaz es $0.005A_g$ (C.15.8.2.1), 3 613 mm² para la columna C2 y '
          '5 000 mm² para la C3, que las barras de las columnas superan. Para la barra No. 9 de las columnas, la longitud de '
          'anclaje con gancho es')
m.ecuacion(r'\ell_{dh} = \dfrac{0.24\,\psi_e\, f_y}{\lambda\sqrt{f^{\prime}_c}}\, d_b = \dfrac{0.24\cdot 420}{\sqrt{21}}\cdot 28.7 = 631\ \text{mm}')
m.parrafo('que cabe en la altura disponible sobre las dos capas de la parrilla, $h - r - 2d_b = 687$ mm. Las barras terminan en gancho de 90° apoyado sobre la '
          'parrilla, con el extremo libre hacia el centro de la zapata (C.21.12.2.2).')
filas = []
for t, z in R['zapatas'].items():
    ee = z['env']
    filas.append([t, '%s × %s × %s' % (f(z['B']), f(z['B']), f(z['h'])), len(z['cols']), f(z['Pu_env'], 0), f(ee['qu'], 1),
                  f(ee['Vu_p'] / ee['phiVc_p']), f(ee['Vu_1'] / ee['phiVc_1']), f(ee['Mu'], 0), f(ee['Mu'] / ee['phiMn']),
                  '%d #6 c/%s' % (ee['nb'], f(ee['s'], 3))])
m.tabla('Resumen del diseño estructural de las zapatas.',
        ['Tipo', 'B × B × h (m)', 'Cant.', 'Pu (kN)', 'qu (kPa)', 'Vu/φVc dos dir.', 'Vu/φVc una dir.', 'Mu (kN·m)', 'Mu/φMn', 'Refuerzo en cada dirección'],
        filas, [1.1, 2.9, 1.1, 1.2, 1.2, 1.6, 1.6, 1.3, 1.3, 2.5], fs=8)
RC = [z['env']['Vu_p'] / z['env']['phiVc_p'] for z in R['zapatas'].values()] + [z['env']['Vu_1'] / z['env']['phiVc_1'] for z in R['zapatas'].values()]
RF = [z['env']['Mu'] / z['env']['phiMn'] for z in R['zapatas'].values()]
m.parrafo('Las relaciones de demanda a capacidad están entre %s y %s en cortante y entre %s y %s en flexión. La '
          'altura de 0.80 m la fijan el anclaje de las barras de las columnas y la rigidez de la zapata '
          'frente a la presión uniforme supuesta; con una altura menor, de 0.70 m, el cortante seguiría cumpliendo, pero '
          'el gancho de las barras No. 9 no cabría. La planta con la ubicación de los tipos está en el plano E-03 y el '
          'refuerzo, en el plano E-10.' % (f(min(RC)), f(max(RC)), f(min(RF)), f(max(RF))))
m.figura('fig_mem/zapata_Z4.png', 10.0, 'Planta y corte del refuerzo de la zapata Z4 (plano E-10).')

# ---------------------------------------------------------------------------- 7.4
m.titulo('Vigas de amarre', 2)
m.titulo('Dimensiones', 3)
m.parrafo('Las vigas de amarre unen todas las zapatas en las dos direcciones, siguiendo los ejes de los pórticos. Según '
          'C.15.13.3.1, en estructuras DMO la mayor dimensión de la sección debe ser al menos la luz dividida por 30; con la '
          'luz más larga, de 8.40 m, se requieren 0.28 m. La altura de 0.80 m que se adoptó supera ese mínimo y la altura de '
          'las vigas aéreas de 0.50 m, de modo que las vigas de amarre son más rígidas que las del piso, que es la '
          'condición que las hace eficaces para tomar los momentos de las columnas y para controlar los asentamientos '
          'diferenciales. El ancho de 0.50 m es el de las vigas de carga y deja espacio para las barras No. 8.')
m.titulo('Fuerzas de diseño', 3)
m.parrafo('Las vigas de amarre se diseñaron para tres efectos.')
m.vineta('Flexión y cortante por los momentos de las columnas y las cargas gravitacionales, con la envolvente de las '
         'combinaciones de resistencia de la parrilla del numeral 7.1.3.')
m.vineta('Fuerza axial de amarre sísmico. El numeral A.3.6.4.2, al que remite C.15.13.1(a), exige que las vigas de amarre '
         'resistan en tracción o compresión una fuerza no menor que $0.25A_a$ veces la carga de la columna con mayor carga '
         'entre las que conectan.')
m.vineta('Control de asentamientos diferenciales. Siguiendo el criterio del curso, se analizó la parrilla retirando el '
         'apoyo vertical de una zapata a la vez y aplicando en ese punto el 10 % de la carga mayorada de la columna, '
         '1.2D + 1.6L; la viga debe transmitir esa carga a las zapatas vecinas.')
m.parrafo('Para la fuerza de amarre, con la mayor carga mayorada de las columnas conectadas, por ejemplo en el tramo D-3 a '
          'E-3, donde $P_u = %s$ kN en la columna D-3:' % miles(VAR['Eje 3 D-3 E-3']['Pu'], 0))
m.ecuacion(r'T_u = 0.25\, A_a\, P_u = 0.25\cdot 0.15\cdot %s = %s\ \text{kN}' % (miles(VAR['Eje 3 D-3 E-3']['Pu'], 1), f(VAR['Eje 3 D-3 E-3']['Tu'], 1)))
m.parrafo('Esa fuerza se toma con refuerzo adicional, repartido por partes iguales en las caras superior e inferior, '
          'que se suma al de flexión: $T_u/\\left(2\\phi f_y\\right) = %s$ mm² por cara.' % f(VAR['Eje 3 D-3 E-3']['AsT'], 0))
m.figura('fig_mem/envolventes_va.png', 15.5, 'Envolventes de momento de las vigas de amarre de los ejes 4 y B.')
BORDE = ('Eje 1', 'Eje 4', 'Eje A', 'Eje E')
mx_int = [max(v['Msup'], v['Minf']) for v in VAR.values() if v['linea'] not in BORDE]
e4A = max(max(v['MsupA'], v['MinfA']) for v in R['vigas'].values() if v['linea'] == 'Eje 4')
e4E = max(max(v['MsupE'], v['MinfE']) for v in R['vigas'].values() if v['linea'] == 'Eje 4')
m.parrafo('La ilustración muestra las envolventes de dos ejes. En los ejes interiores (2, 3, B, C y D) los momentos de las '
          'combinaciones sísmicas y los del asentamiento de un apoyo son del mismo orden, con máximos de %s a %s kN·m por '
          'tramo. En los ejes de borde (1, 4, A y E) las columnas transmiten menos momento y controla el asentamiento; en el '
          'eje 4, que recibe las columnas del voladizo, llega a %s kN·m, más del doble del sísmico, %s kN·m. La tabla presenta las '
          'demandas de todos los tramos.' % (f(math.floor(min(mx_int) / 10) * 10, 0), f(math.ceil(max(mx_int) / 10) * 10, 0), f(e4A, 0), f(e4E, 0)))
filas = []
for k, v in VAR.items():
    rv = R['vigas'][k]
    filas.append(['%s %s–%s' % (v['linea'].replace('Eje ', ''), v['i'], v['j']), v['tipo'], f(v['L']), f(rv['MsupE'], 0), f(rv['MsupA'], 0),
                  f(rv['MinfE'], 0), f(rv['MinfA'], 0), f(v['Tu'], 0), f(rv['VuE'], 0), f(rv['Vu2E'], 0), f(rv['VuA'], 0)])
m.tabla('Demandas de las vigas de amarre (kN·m y kN). E: combinaciones de resistencia; A: asentamiento de un apoyo.',
        ['Eje y tramo', 'Tipo', 'L (m)', 'Mu sup. E', 'Mu sup. A', 'Mu inf. E', 'Mu inf. A', 'Tu', 'Vu E', 'Vu 2E', 'Vu A'],
        filas, [2.2, 1.2, 1.1, 1.5, 1.5, 1.5, 1.5, 1.1, 1.3, 1.3, 1.3], fs=7)

m.titulo('Diseño a flexión', 3)
v = VAR['Eje 3 D-3 E-3']
m.parrafo('Con recubrimiento de 50 mm, estribos No. 4 y barras No. 8, la altura efectiva es d = 800 − 50 − 12.7 − 25.4/2 '
          '= 724.6 mm. El refuerzo mínimo de C.10.5.1 y C.21.3.4.3 es')
m.ecuacion(r'A_{s,min} = \max\left(\dfrac{0.25\sqrt{f^{\prime}_c}}{f_y};\ \dfrac{1.4}{f_y}\right) b_w\, d = \dfrac{1.4}{420}\cdot 500\cdot 724.6 = 1\,208\ \text{mm}^2')
m.parrafo('Para el tramo D-3 a E-3 del eje 3, el momento de diseño inferior es el del caso de asentamiento, %s kN·m. Con '
          'el procedimiento usual de sección rectangular y sumando el acero de la fuerza de amarre:' % f(v['Minf'], 1))
As_f = round(v['As_i']) - round(v['AsT'])
m.ecuacion(r'A_{s,inf} = %s + %s = %s\ \text{mm}^2' % (miles(As_f, 0), f(v['AsT'], 0), miles(v['As_i'], 0)))
m.parrafo('Se colocan 6 barras No. 8 (3 060 mm²) arriba y abajo, continuas en toda la longitud de la viga. La cuantía es '
          '3 060/(500 · 724.6) = 0.0084, menor que el máximo de 0.025 de C.21.3.4.3, y')
m.ecuacion(r'a = \dfrac{3\,060\cdot 420}{0.85\cdot 21\cdot 500} = 144\ \text{mm} \qquad \phi M_n = 0.90\cdot 3\,060\cdot 420\left(724.6 - \dfrac{144}{2}\right)\cdot 10^{-6} = 754.8\ \text{kN·m}')
m.parrafo('El refuerzo es simétrico, así que la resistencia a momento positivo en la cara de las columnas es igual a la '
          'negativa y se cumple con holgura C.21.3.4.4. Las vigas se agruparon en tres tipos según la demanda: VA-1 en el '
          'eje 4, con 7 barras No. 8 arriba y abajo ($\\phi M_n = 864.5$ kN·m); VA-2 en los ejes 2, 3, A, B, C, D y E, con 6 '
          'barras No. 8; y VA-3 en el eje 1, que tiene las columnas menos cargadas, con 4 barras No. 8 ($\\phi M_n = 521.7$ kN·m). '
          'Además, por su altura de 0.80 m, llevan dos barras No. 4 de piel a media altura.')

m.titulo('Diseño a cortante', 3)
m.parrafo('Como las vigas de amarre resisten momentos de columnas, su cortante de diseño sigue C.21.3.3: el menor entre (a) '
          'el cortante asociado al desarrollo de los momentos nominales en los dos extremos más el de las cargas '
          'gravitacionales mayoradas, y (b) el de las combinaciones con el sismo duplicado. A ese valor se le comparó el del '
          'caso de asentamiento y se tomó el mayor. Para el tramo D-3 a E-3, con luz libre de %s m:' % f(v['ln'], 3))
m.ecuacion(r'V_a = \dfrac{M_{n,i} + M_{n,j}}{\ell_n} + V_g = \dfrac{2\cdot 838.7}{%s} + %s = %s\ \text{kN}' % (f(v['ln'], 3), f(v['Vg'], 1), f(v['Va'], 1)))
m.parrafo('donde $V_g$ incluye el peso propio mayorado y el arranque de la escalera. El cortante con el sismo duplicado es '
          '%s kN y el del asentamiento, %s kN, así que $V_u = %s$ kN. Como la viga está en tracción por la fuerza de amarre, '
          'la resistencia del concreto se reduce con C.11.2.2.3:' % (f(v['Vb'], 1), f(v['VuA'], 1), f(v['Vu'], 1)))
m.ecuacion(r'V_c = 0.17\left(1 + \dfrac{0.29\, N_u}{A_g}\right)\lambda\sqrt{f^{\prime}_c}\, b_w\, d = 0.17\left(1 - \dfrac{0.29\cdot %s}{400\,000}\right)\sqrt{21}\cdot 500\cdot 724.6 = %s\ \text{kN}' % (miles(v['Tu'] * 1000, 0), f(v['Vc'], 1)))
m.ecuacion(r'V_s = \dfrac{V_u}{\phi} - V_c = \dfrac{%s}{0.75} - %s = %s\ \text{kN} \qquad s = \dfrac{A_v f_{yt}\, d}{V_s} = \dfrac{2\cdot 129\cdot 420\cdot 724.6}{%s} = %s\ \text{mm}' % (f(v['Vu'], 1), f(v['Vc'], 1), f(v['Vs'], 1), miles(v['Vs'] * 1000, 0), f(v['s_req'] * 1000, 0)))
m.parrafo('En los extremos, en una longitud de 2h = 1.60 m desde la cara de cada columna, los estribos cerrados deben '
          'cumplir C.21.3.4.6:')
m.ecuacion(r's \le \min\left(\dfrac{d}{4};\ 8d_b;\ 24d_{be};\ 300\right) = \min\left(181;\ 203;\ 305;\ 300\right) = 181\ \text{mm}')
m.parrafo('Se adoptaron estribos '
          'No. 4 c/0.15 m, con el primero a 0.05 m de la cara. En el resto de la luz la separación máxima es d/2 y la mitad '
          'de la menor dimensión de la sección, 250 mm (C.21.3.4.8 y C.15.13.4): se adoptó c/0.25 m, salvo en los tramos '
          'donde el cálculo pide menos, como el D-3 a E-3 de este ejemplo, que lleva c/0.20 m. En todos los tramos $V_s$ es '
          'menor que $0.66\\sqrt{f^{\\prime}_c}\\,b_w d = 1\\,095$ kN (C.11.4.7.9).')
filas = []
for k, vv in VAR.items():
    filas.append(['%s %s–%s' % (vv['linea'].replace('Eje ', ''), vv['i'], vv['j']), vv['tipo'], '%d #8' % vv['n'], f(vv['phiMn'], 1),
                  f(max(vv['Msup'], vv['Minf']), 1), f(vv['Vu'], 1), f(vv['Vs'], 1), 'c/%s' % f(vv['s1']), 'c/%s' % f(vv['s2'])])
m.tabla('Resumen del diseño de las vigas de amarre (0.50 × 0.80 m).',
        ['Eje y tramo', 'Tipo', 'Refuerzo sup. = inf.', 'φMn (kN·m)', 'Mu máx (kN·m)', 'Vu (kN)', 'Vs (kN)', 'E#4 zona 2h', 'E#4 centro'],
        filas, [2.2, 1.2, 1.9, 1.6, 1.8, 1.5, 1.5, 1.6, 1.6], fs=7)
m.titulo('Anclaje y traslapos', 3)
m.parrafo('El refuerzo longitudinal es continuo y debe poder desarrollar fy en las columnas de los extremos de cada eje '
          '(C.15.13.2). Allí las barras terminan en gancho de 90° dentro de la columna, con una longitud de desarrollo de')
m.ecuacion(r'\ell_{dh} = \dfrac{0.24\cdot 420}{\sqrt{21}}\cdot 25.4 = 559\ \text{mm}')
m.parrafo('que cabe en las columnas de 0.70 m o mayores. Como las líneas de vigas miden entre 14 y 27 m, las barras de 12 m '
          'se empalman por traslapo clase B (C.12.15.1), con $\\ell_d = %s$ m para las barras inferiores y %s m para las superiores '
          '($\\psi_t = 1.3$). Los traslapos son de %s m abajo y %s m arriba, se ubican en la zona central de la luz, fuera de los '
          'nudos (C.21.3.4.5) y de las zonas de 2h, y se alternan para no empalmar más de la mitad de las barras en una misma '
          'sección.' % (f(AN['ld_inf']), f(AN['ld_sup']), f(math.ceil(AN['lt_inf'] * 20) / 20), f(math.ceil(AN['lt_sup'] * 20) / 20)))
m.figura('fig_mem/elevacion_va.png', 15.5, 'Elevación típica de una viga de amarre (plano E-10).')
m.figura('fig_mem/secciones_va.png', 12.0, 'Secciones de las vigas de amarre tipo (plano E-10).')

# ---------------------------------------------------------------------------- 7.5
m.titulo('Cantidades de obra de la cimentación', 2)
m.parrafo('Las cantidades se obtuvieron del despiece del plano E-10: las barras de la parrilla de las zapatas miden '
          'B − 2r más dos ganchos de 0.25 m, y las de las vigas de amarre, la longitud de cada eje más los anclajes en las '
          'columnas extremas y los traslapos. A la masa del acero se le sumó un 10 % por desperdicio. Los precios son los '
          'del numeral 5 del anexo del proyecto.')
tot_z = sum(z['kg'] for z in ZS.values())
tot_v = sum(v['long_kg'] + v['est_kg'] + v['piel_kg'] for v in VS.values())
conc_z = sum(z['conc'] for z in ZS.values())
conc_v = sum(v['conc'] for v in VS.values())
acero = (tot_z + tot_v) * 1.1
filas = [['Zapatas (19 unidades)', f(conc_z, 2), miles(tot_z, 0)],
         ['Vigas de amarre (167.3 m de luz libre)', f(conc_v, 2), miles(tot_v, 0)],
         ['Total', f(conc_z + conc_v, 2), miles(tot_z + tot_v, 0)],
         ['Acero con 10 % de desperdicio', '', miles(acero, 0)],
         ["Costo: concreto de 21 MPa a $540 000/m³ y acero a $4 000/kg", '$ ' + miles((conc_z + conc_v) * 540000, 0), '$ ' + miles(acero * 4000, 0)],
         ['Costo total de la cimentación', '$ ' + miles((conc_z + conc_v) * 540000 + acero * 4000, 0), '']]
m.tabla('Cantidades de concreto y acero de la cimentación.', ['Elemento', 'Concreto (m³)', 'Acero (kg)'], filas, [9.0, 3.2, 3.2], alinear='lcc')
m.parrafo('El concreto de limpieza (e = 0.05 m) y el contrapiso no se incluyeron porque no son elementos estructurales de la '
          'cimentación. El despiece completo por tipo de zapata y por eje de vigas de amarre está en el cuadro del plano E-10 '
          'y en la hoja Cantidades del libro de cálculo.')

# ---------------------------------------------------------------------------- 7.6
m.titulo('Planos de la cimentación', 2)
m.parrafo('La cimentación se presenta en dos planos. El plano E-03, que reemplaza la planta de cimentación de la primera '
          'entrega, contiene la planta con la ubicación de las zapatas tipo y las vigas de amarre, el corte típico, los '
          'cuadros de zapatas y de vigas de amarre y las notas generales. El plano E-10 contiene el refuerzo de las cuatro '
          'zapatas tipo en planta y en corte, la elevación típica de las vigas de amarre, sus secciones, el detalle de anclaje '
          'en las columnas extremas y los cuadros de estribos y de despiece. La planta de cimentación anterior tenía vigas de '
          '0.50 × 0.60 m sobre el eje 4 ubicado a 2.00 m del borde; en el plano nuevo el eje 4 está a 3.00 m, como en el '
          'modelo corregido de la segunda entrega, y las vigas son de 0.50 × 0.80 m.')
m.figura('fig_mem/planta_cimentacion.png', 15.5, 'Planta de cimentación con la ubicación de las zapatas tipo y las vigas de amarre (plano E-03).')
m.figura('fig_mem/corte_tipico.png', 15.5, 'Corte típico de la cimentación por el eje 3 (plano E-03).')

# ---------------------------------------------------------------------------- 7.7
m.titulo('Herramienta de cálculo', 2)
m.parrafo('El diseño se hizo con el libro de cálculo «Diseño cimentación grupo 2», que tiene fórmulas en todas sus celdas y '
          'se actualiza si cambian los datos de entrada, que están marcados en azul. La tabla describe sus hojas.')
filas = [['Datos', 'Materiales, suelo, niveles, parámetros sísmicos, sección de las vigas de amarre y tabla de barras.'],
         ['Reacciones', 'Reacciones de las columnas por patrón, fuerzas de la parrilla y carga total P = F3 + ΔP.'],
         ['Combinaciones', 'Coeficientes de las combinaciones de servicio, seudoestáticas y de resistencia, con E y con 2E.'],
         ['Presiones', 'Presión sobre el suelo y carga mayorada de cada zapata en cada combinación.'],
         ['Zapatas', 'Tipos y dimensiones, pesos de la cimentación, presiones máximas y mínimas, verificación de deslizamiento.'],
         ['Diseño zapatas', 'Punzonamiento, cortante en una dirección, flexión, refuerzo, desarrollo, aplastamiento y anclaje.'],
         ['Vigas de amarre', 'Flexión con la fuerza de amarre, cortante por C.21.3.3, separación de estribos y anclajes.'],
         ['Cantidades', 'Despiece, volúmenes de concreto, masa de acero y presupuesto.']]
m.tabla('Contenido del libro de cálculo de la cimentación.', ['Hoja', 'Contenido'], filas, [3.2, 12.3], alinear='cl')
m.parrafo('Los resultados del libro se compararon celda por celda con un cálculo independiente: las presiones coinciden con '
          'diferencias menores de 0.02 kPa y las áreas de acero, con diferencias menores de 1 mm², que son las del redondeo de '
          'los datos de entrada.')

m.titulo('Referencias', 1)
for ref in ('Asociación Colombiana de Ingeniería Sísmica. (2010). Reglamento Colombiano de Construcción Sismo Resistente '
            'NSR-10, Títulos A, B, C, H y K. Ministerio de Ambiente, Vivienda y Desarrollo Territorial.',
            'Alcaldía Mayor de Bogotá. (2010). Decreto 523 de 2010, por el cual se adopta la Microzonificación Sísmica de '
            'Bogotá D.C.',
            'Ladino, S. D. (2026). Zapatas y Vigas de amarre. Notas de clase, Diseño Estructural, Universidad Nacional de '
            'Colombia.'):
    m.vineta(ref)

m.guardar('Capitulo 7 Cimentacion - Grupo 2.docx')
print('ok  tablas %d-%d  ilustraciones %d-%d' % (61, m.ntab, 47, m.nilu))
