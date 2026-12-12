# Entrega final – Diseño de la cimentación (Grupo 2)

Capítulo 7 de la memoria: zapatas aisladas y vigas de amarre del edificio de oficinas de 5 pisos (Bogotá, zona Cerros, NSR-10).

## Archivos

| Archivo | Contenido |
|---|---|
| `Capitulo 7 Cimentacion - Grupo 2.docx` | Capítulo 7 en el formato de la memoria (Tablas 61–69, Ilustraciones 47–53). Va después del capítulo 6 y reemplaza "7. Referencias" de la segunda entrega, que pasa a ser el 8. |
| `Capitulo 7 Cimentacion - Grupo 2.pdf` | El mismo capítulo en PDF (18 páginas). |
| `Diseño cimentación grupo 2.xlsx` | Libro de cálculo con fórmulas vivas (8 hojas). Los datos de entrada están en azul. |
| `Planos/E-03 Planta de cimentacion.*` | Planta de cimentación, corte típico, cuadros de zapatas y vigas de amarre (rev. 02 del plano de la primera entrega). |
| `Planos/E-10 Refuerzo de cimentacion.*` | Refuerzo de las zapatas Z1–Z4, elevación y secciones de las vigas de amarre, anclajes, estribos y despiece. |
| `Calculos/` | Scripts de Python con los que se generó todo (modelo, parrilla, diseño, Excel, planos y Word) y los resultados en JSON. |

Los planos van en DWG (AutoCAD 2000), DXF y PDF. El DWG se escribió con LibreDWG; si AutoCAD pide recuperar el archivo, el DXF es el original y abre directamente.

## Resultados principales

| Tipo | Lado (m) | h (m) | Columnas | Refuerzo en cada dirección |
|---|---|---|---|---|
| Z1 | 3.00 | 0.80 | A-1, B-1, C-1, D-1, E-2 | 16 #6 c/0.189 |
| Z2 | 3.30 | 0.80 | A-2, A-3, E-3, A-4, E-4 | 17 #6 c/0.196 |
| Z3 | 4.00 | 0.80 | B-2, D-2, B-3, B-4, D-4 | 21 #6 c/0.192 |
| Z4 | 4.20 | 0.80 | C-2, C-3, D-3, C-4 | 22 #6 c/0.192 |

- Vigas de amarre de 0.50 × 0.80 m: VA-1 (eje 4) 7 #8 arriba y abajo, VA-2 (ejes 2, 3, A, B, C, D, E) 6 #8, VA-3 (eje 1) 4 #8. Todas llevan 2 #4 de piel y estribos E#4: c/0.15 en 2h = 1.60 m (el primero a 0.05 m) y c/0.25 en el centro (c/0.20 en el tramo D-E del eje 3 y en los tramos 1-2 de los ejes B, C y D).
- Desplante Df = 1.70 m; q ≤ 210 kPa en servicio (B.2.3, E = Fs/R) y q ≤ 420 kPa en la verificación seudoestática (H.2.4.3, E = Fs).
- Concreto 266.93 m³, acero 21 919 kg (incluye 10 % de desperdicio), costo $231 816 591.

## Supuestos

- Las reacciones salen de un modelo reconstruido de la segunda entrega: el .sdb es de SAP v26 y no se pudo leer. Se partió del .$2k de la primera entrega y se aplicaron los cambios descritos en la memoria de la segunda. La carga muerta total coincide (29 052 kN).
- Peso unitario del relleno 18 kN/m³; coeficiente de fricción concreto-suelo 0.45.
- El rótulo de los planos dice "de 10" (los de la segunda entrega llegaban a E8 "de 8").

## Para regenerar

Orden: `diseno_final.py` → `excel_cim.py` → `plano_cim.py` → `plano_ref.py` → `figuras.py` → `memoria_cim.py`. Las rutas de los scripts apuntan a la carpeta de trabajo donde se corrieron, así que hay que ajustarlas para correrlos en otro equipo.

En Word, después de pegar el capítulo en la memoria completa, actualiza los campos (Ctrl+E y luego F9) para que la tabla de contenido y las listas de tablas e ilustraciones queden al día.
