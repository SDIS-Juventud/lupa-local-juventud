"""2026
Baja las bases de la Encuesta Multipropósito 2021 y 2025 a originales/, si todavía no están.
Las bases son las que publica la Secretaría Distrital de Planeación. Pesan mucho para el repositorio, así que están
guardadas en la versión «bases-sdp» (Releases de GitHub).
Necesita la herramienta gh de GitHub con la sesión iniciada (gh auth login).
"""

# Librerías:
import os
import subprocess

# Rutas:
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Archivos de cada año: la base y las variables adicionales.
ARCHIVOS = {"em2021": ["20230620em2021.dta.zip", "20230220_variables_adicionales_em2021_dta.zip"],
            "em2025": ["20261105base_em2025_dta_0.zip", "20261022_variables_adicionales_dta.zip"]}

for carpeta, nombres in ARCHIVOS.items():
    destino = os.path.join(RAIZ, "originales", carpeta)
    os.makedirs(destino, exist_ok=True)
    for nombre in nombres:
        if os.path.exists(os.path.join(destino, nombre)):
            print("Ya está:", nombre)
            continue
        print("Bajando", nombre, flush=True)
        subprocess.run(["gh", "release", "download", "bases-sdp", "--pattern", nombre, "--dir", destino],
                       cwd=RAIZ, check=True)
