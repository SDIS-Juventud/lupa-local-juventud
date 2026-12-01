"""2026
Lee el directorio de Casas de Juventud que lleva el gestor de conocimiento de la SDIS: una fila por Casa, con su
localidad, dirección, barrio y coordenadas. Lo usan 5_crear_excel_cifras.py y 7_verificar_tablero.py. El archivo es
una copia del Excel del gestor (datos/directorio_casas_juventud.xlsx) en originales/casas-juventud/; cuando el gestor
lo actualice, se vuelve a copiar.
"""

import os
import sys

import pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)
from catalogo_indicadores import LOCALIDADES  # noqa: E402

ARCHIVO = os.path.join(RAIZ, "originales", "casas-juventud", "directorio_casas_juventud.xlsx")
# el directorio no dice su fecha de corte, así que va la fecha en que se copió del gestor; cambiarla al copiarlo de nuevo
CONSULTA = "diciembre de 2026"
FUENTE = f"SDIS, directorio de Casas de Juventud del gestor de conocimiento, consultado en {CONSULTA}"


def leer():
    d = pd.read_excel(ARCHIVO, dtype=object)
    casas = []
    for f in d.to_dict("records"):
        casa = {"nombre": str(f["Casa de Juventud"]).strip(), "localidad": str(f["Localidad"]).strip(),
                "direccion": str(f["Dirección"]).strip(), "barrio": str(f["Barrio"]).strip(),
                "lat": float(f["Latitud"]), "lon": float(f["Longitud"])}
        assert casa["localidad"] in LOCALIDADES.values(), f"Localidad desconocida en el directorio: {casa['localidad']}"
        casas.append(casa)
    return casas
