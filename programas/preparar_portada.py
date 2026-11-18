"""Prepara la portada de la Lupa, el banner que diseñó Comunicaciones.

Qué hace: toma originales/portada-lupa-comunicaciones.png, le quita las columnas blancas de los bordes
    (vienen de la captura) y la guarda en docs/img/portada-lupa.jpg, más liviana para la web.
Por qué existe: se usa la portada de Comunicaciones tal cual, porque es sencilla y es del
    equipo que la diseñó. El banner no se modifica; solo se recorta el borde blanco de la captura.
Cómo se ejecuta: python programas/preparar_portada.py, desde cualquier carpeta. Si Comunicaciones manda
    el archivo original, se reemplaza el de originales/ con el mismo nombre y se vuelve a correr.
"""

import os

from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
ENTRADA = os.path.join(RAIZ, "originales", "portada-lupa-comunicaciones.png")
SALIDA = os.path.join(RAIZ, "docs", "img", "portada-lupa.jpg")

im = Image.open(ENTRADA).convert("RGB")
ancho, alto = im.size


def columna_blanca(x):
    return all(min(im.getpixel((x, y))) > 245 for y in range(alto))


izquierda = 0
while columna_blanca(izquierda):
    izquierda += 1
derecha = ancho
while columna_blanca(derecha - 1):
    derecha -= 1
recorte = im.crop((izquierda, 0, derecha, alto))
recorte.save(SALIDA, quality=90, optimize=True, progressive=True)
print(f"Portada: {ancho}x{alto} -> {recorte.width}x{recorte.height} | quitadas {izquierda} y {ancho - derecha} columnas "
      f"| {os.path.getsize(SALIDA) / 1024:.0f} KB")
