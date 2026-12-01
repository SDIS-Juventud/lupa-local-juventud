"""2026
Le pone a cada página del tablero la versión de los archivos que pide (estilos, código y datos), para que el
navegador no mezcle archivos viejos con nuevos después de publicar. GitHub Pages deja que el navegador guarde cada
archivo 10 minutos; con la versión en la dirección (js/salud.js?v=1a2b3c4d), cuando el archivo cambia, cambia la
dirección y el navegador lo vuelve a pedir. La versión sale del contenido del archivo, así que solo cambia si el
archivo cambió.
Cómo se corre, antes de cada commit que toque docs/: python programas/8_marcar_versiones.py
"""

import hashlib
import re
from pathlib import Path

DOCS = Path(__file__).resolve().parent.parent / "docs"

# archivos propios que piden las páginas (css/, js/ y data/); las fuentes de Google no se tocan
PEDIDO = re.compile(r'((?:src|href)=")((?:css|js|data)/[^"?]+)(?:\?v=[0-9a-f]+)?(")')


def con_version(m):
    version = hashlib.md5((DOCS / m.group(2)).read_bytes()).hexdigest()[:8]
    return m.group(1) + m.group(2) + "?v=" + version + m.group(3)


paginas = sorted(DOCS.glob("*.html"))
cambiadas = 0
for pagina in paginas:
    texto = pagina.read_bytes().decode("utf-8")
    nuevo = PEDIDO.sub(con_version, texto)
    if nuevo != texto:
        pagina.write_bytes(nuevo.encode("utf-8"))
        cambiadas += 1
print(f"Versiones al día: {cambiadas} de {len(paginas)} páginas cambiaron")
