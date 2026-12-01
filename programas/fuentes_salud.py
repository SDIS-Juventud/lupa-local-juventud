"""2026
Baja y lee los archivos de SaluData (Observatorio de Salud de Bogotá) que usa la pestaña Salud: tasas de fecundidad,
defunciones, intentos de suicidio (SISVECOS), consumo abusivo de sustancias (VESPA) y discapacidad certificada. De
los archivos que traen una fila por persona o por caso solo devuelve conteos por localidad. Lo usan
5_crear_excel_cifras.py y 7_verificar_tablero.py. Los archivos se guardan en originales/saludata/ (fuera de git) y
solo se bajan si no están.
"""

import os
import re
import sys
import unicodedata
import urllib.request

import pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)
from catalogo_indicadores import LOCALIDADES  # noqa: E402

CARPETA = os.path.join(RAIZ, "originales", "saludata")
DATOS = "https://datosabiertos.bogota.gov.co/dataset/"
ARCHIVOS = {
    "fecundidad": DATOS + "49a0351e-3653-4d5c-ac95-93e9cddff589/resource/425d8522-cadd-4f0d-9bf1-6de3bee239f5/download/osb_saludsr_fecundidad_10-19.csv",
    "fecundidad_edad": DATOS + "ceb07363-64a0-4086-821a-4d536010d1f4/resource/e5b9ec81-1b75-4f8a-9dd6-d024f8fbc62b/download/tasa-de-fecundidad-por-areas.csv",
    "mortalidad": DATOS + "60772855-dc91-413d-bffa-ff08b054a29f/resource/b12e3b26-2b37-4e6b-b819-3c890ce6394c/download/osb_demografia-causasmortalidadin.csv",
    "intentos": DATOS + "2b8464e3-3aca-4dcd-91a1-93dd06ddabbb/resource/555a3bea-e358-4e77-be49-7b448774324b/download/osb_salud_mental_ideacion_e_intento.csv",
    "consumo": DATOS + "50b957e1-7ee6-4a69-8fb3-d79f2b6c9f73/resource/6ecd7219-78f8-4abb-9001-62f431d433fd/download/osb_saludmental_-consumoabusivo_spageneral.csv",
    "discapacidad": DATOS + "202c1e53-dad8-4307-b16c-d37ed8e510d5/resource/1a48e972-b838-4090-a3fb-48a48558484f/download/osb_demografia-discapacidad.csv",
}
ANIO = 2025  # último año completo en los archivos; 2026 llega solo hasta mitad de año
FUENTES = {
    "fecundidad": "SaluData, tasa específica de fecundidad 2025 preliminar",
    "mortalidad": "SaluData, defunciones DANE-RUAF-ND 2025 preliminar; proyecciones SDP-DANE",
    "intentos": "SaluData, SISVECOS 2025; proyecciones SDP-DANE",
    "consumo": "SaluData, VESPA 2025 preliminar",
    "discapacidad": "SaluData, población con discapacidad certificada, actualización del 25-nov-2026",
}


def abrir(nombre, encoding="utf-8-sig", sep=";"):
    url = ARCHIVOS[nombre]
    ruta = os.path.join(CARPETA, url.rsplit("/", 1)[1])
    if not os.path.exists(ruta):
        os.makedirs(CARPETA, exist_ok=True)
        pedido = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(pedido, timeout=600) as respuesta, open(ruta, "wb") as f:
            f.write(respuesta.read())
    return pd.read_csv(ruta, sep=sep, encoding=encoding, dtype=str)


def clave(texto):
    return re.sub(r"[^a-z]", "", unicodedata.normalize("NFD", str(texto)).encode("ascii", "ignore").decode().lower())


# cada archivo escribe distinto algunas localidades; Sumapaz, Bogotá y los casos sin localidad quedan por fuera
NOMBRES = {clave(n): n for n in LOCALIDADES.values()}
NOMBRES.update({"martires": "Los Mártires", "candelaria": "La Candelaria", "rafaeluribe": "Rafael Uribe Uribe"})


def por_localidad(d, columna, cuenta=None):
    """Suma por localidad; Bogotá es el total del archivo, con Sumapaz y los casos sin localidad"""
    n = pd.to_numeric(d[cuenta], errors="coerce").fillna(0) if cuenta else pd.Series(1, index=d.index)
    loc = d[columna].map(lambda t: NOMBRES.get(clave(t)))
    salida = {terr: int(n[loc == terr].sum()) for terr in LOCALIDADES.values()}
    salida["Bogotá"] = int(n.sum())
    return salida


def fecundidad(edades):
    """Tasa por cada 1.000 mujeres y nacimientos, tal como los publica SaluData, con su fila de Bogotá"""
    d = abrir("fecundidad", encoding="latin-1")
    d = d[d.iloc[:, 0].str[:4] == str(ANIO)]
    fila = {NOMBRES.get(clave(t), t): f for t, f in zip(d["LOCALIDAD_NOMBRE"], d.to_dict("records"))}
    return {terr: (float(fila[terr][f"Tasa{edades}"].replace(",", ".")), int(fila[terr][f"conteo_{edades.replace('-', '_')}"]))
            for terr in list(LOCALIDADES.values()) + ["Bogotá"]}


def fecundidad_quinquenio(grupo):
    """Tasa y nacimientos de un grupo de cinco años («20 a 24 años»), del archivo de tasas de fecundidad por edad.
    Para 10 a 19 años da lo mismo que el archivo de fecundidad adolescente"""
    d = abrir("fecundidad_edad", sep=",")
    d = d[(d["ANIO"].str[:4] == str(ANIO)) & (d["GRUPO_EDAD"] == grupo)]
    fila = {NOMBRES.get(clave(t), t): f for t, f in zip(d["Localidad"], d.to_dict("records"))}
    return {terr: (float(fila[terr]["Tasa"].replace(",", ".")), int(fila[terr]["Nacidos vivos"]))
            for terr in list(LOCALIDADES.values()) + ["Bogotá"]}


def muertes_15_29():
    d = abrir("mortalidad")
    d = d[(d["ANO"] == str(ANIO)) & d["GRUPO DE EDAD"].isin(["15 a 19", "20 a 24", "25 a 29"])]
    return por_localidad(d, "LOCALIDAD", "TOTAL MUERTES")


def intentos_12_28():
    # ciclovital: 12 a 17 adolescencia y 18 a 28 juventud
    d = abrir("intentos", encoding="latin-1")
    d = d[(d["ano_notificacion"] == str(ANIO)) & (d["clasificaciondelaconducta"] == "Intento de Suicidio") &
          d["ciclovital"].str.contains("Adolescencia|Juventud")]
    return por_localidad(d, "localidad_residencia")


def consumo_abusivo():
    d = abrir("consumo")
    d = d[(d["ANO"] == str(ANIO)) & d["CURSO_DE_VIDA"].isin(["Adolescencia", "Juventud"])]
    return por_localidad(d, "NOMBRELOCALIDADRESIDENCIA", "CASOS")


def discapacidad_14_28():
    """Personas certificadas desde 2020 que tenían de 14 a 28 años al certificarse, y el último año del archivo"""
    d = abrir("discapacidad")
    ultimo = int(d.iloc[:, 0].max())
    return por_localidad(d[pd.to_numeric(d["EDAD"], errors="coerce").between(14, 28)], "NOMBRE_LOCALIDAD"), ultimo


def leer():
    """Conteos y tasas por territorio de cada fuente"""
    discapacidad, anio_discapacidad = discapacidad_14_28()
    return {"fecundidad_15_19": fecundidad("15-19"), "fecundidad_10_14": fecundidad("10-14"),
            "fecundidad_20_24": fecundidad_quinquenio("20 a 24 años"), "fecundidad_25_29": fecundidad_quinquenio("25 a 29 años"),
            "muertes_15_29": muertes_15_29(), "intentos_12_28": intentos_12_28(), "consumo_abusivo": consumo_abusivo(),
            "discapacidad": discapacidad, "anio_discapacidad": anio_discapacidad}
