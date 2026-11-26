"""Prepara el borde rasgado del encabezado de las secciones.

Qué hace: toma el borde rasgado de la banda de cierre de Distrito Joven (docs/img/cierre-distrito-joven.png),
    lo voltea para que el rasgado quede hacia abajo, lo lleva al gris del encabezado y lo guarda en
    docs/img/borde-encabezado.png.
Por qué existe: el encabezado de las secciones es una banda del mismo gris de la banda de cierre (#3a3a3a) y
    lleva el mismo borde rasgado. Sacarlo de la banda de cierre asegura que los dos bordes sean iguales.
Cómo se ejecuta: python programas/preparar_encabezado.py, desde cualquier carpeta. Solo hay que volver a correrlo
    si cambia la banda de cierre o el gris del encabezado. Ese gris también está en docs/css/estilos.css, en la
    variable --encabezado, y los dos deben ser el mismo.
"""

import os

import numpy as np
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
ENTRADA = os.path.join(RAIZ, "docs", "img", "cierre-distrito-joven.png")
SALIDA = os.path.join(RAIZ, "docs", "img", "borde-encabezado.png")

GRIS_CIERRE = 58      # el gris de la banda de cierre es #3a3a3a
GRIS_ENCABEZADO = 58  # el gris del encabezado es el mismo de la banda de cierre, #3a3a3a
CREMA = 245           # el papel rasgado del borde es crema, casi blanco

banda = np.asarray(Image.open(ENTRADA).convert("RGBA")).astype(float)
alfa = banda[:, :, 3]

# El borde rasgado va desde la primera fila con algo pintado hasta la primera fila pintada en todo el ancho.
primera = np.where((alfa > 10).any(axis=1))[0][0]
llena = np.where((alfa > 245).mean(axis=1) > 0.999)[0][0]
borde = banda[primera - 2: llena + 6]

# La banda de cierre trae unos pocos puntos morados sueltos en el borde. Se pasan al gris de la banda, para que no
# queden como manchas en el encabezado.
morados = (borde[:, :, 2] - borde[:, :, 0]) > 25
borde[morados, :3] = GRIS_CIERRE

# Cada punto es una mezcla de gris y crema. La parte gris se lleva al gris del encabezado y la crema se deja igual,
# para que el paso de un color al otro siga siendo suave. Con el mismo gris de la banda de cierre no cambia nada.
parte_crema = np.clip((borde[:, :, 0] - GRIS_CIERRE) / (CREMA - GRIS_CIERRE), 0, 1)
borde[:, :, :3] -= ((1 - parte_crema) * (GRIS_CIERRE - GRIS_ENCABEZADO))[:, :, None]

# Se voltea de arriba abajo: en la banda de cierre el rasgado mira hacia arriba y en el encabezado hacia abajo.
volteado = np.clip(borde[::-1], 0, 255).astype(np.uint8)
Image.fromarray(volteado, "RGBA").save(SALIDA, optimize=True)
print(f"Borde del encabezado: filas {primera - 2} a {llena + 6} de la banda de cierre | "
      f"{volteado.shape[1]}x{volteado.shape[0]} | {int(morados.sum())} puntos morados pasados a gris | "
      f"{os.path.getsize(SALIDA) / 1024:.0f} KB")
