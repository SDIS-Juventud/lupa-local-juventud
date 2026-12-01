"""2026
Corre en orden todos los programas de la Lupa, desde las bases originales hasta el tablero.
Cómo se corre: python programas/1_programa_maestro.py
"""

# Librerías:
import subprocess
import sys
from pathlib import Path

# Carpeta donde está este programa (se calcula sola, no hay que escribir ninguna ruta)
AQUI = Path(__file__).resolve().parent

# Programas, en orden: baja las bases si faltan, arma la base, calcula las cifras, las pasa al Excel (si el Excel
# ya existe no lo toca), pasa el Excel al tablero, revisa que el tablero muestre lo calculado y marca la versión de
# los archivos en las páginas.
pasos = ["2_bajar_bases.py", "3_preparar_base.py", "4_calcular_estimaciones.py", "5_crear_excel_cifras.py",
         "6_excel_a_tablero.py", "7_verificar_tablero.py", "8_marcar_versiones.py"]

for paso in pasos:
    print("Corriendo", paso, flush=True)
    subprocess.run([sys.executable, str(AQUI / paso)], check=True)
