"""2026
Arma la base de 2021 y 2025 de Bogotá urbana desde las bases originales.
"""

# ---------------------------------------------------------------------------
# 1. Ajustes iniciales
# ---------------------------------------------------------------------------

# Librerías:
import os
import zipfile

import numpy as np
import pandas as pd
import pyreadstat

# Rutas
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASES = os.path.join(RAIZ, "intermedias", "bases_descomprimidas")
INTERMEDIAS = os.path.join(RAIZ, "intermedias")

# Variables que se usan
DIFICULTADES = [f"npcfp21a{i}" for i in range(1, 9)]
# Tiempo libre en los últimos 30 días: teatro, danza o música en vivo; exposiciones de arte o museos; bibliotecas;
# cine; leer libros
CULTURA = {"npchp30c": "cultura_espectaculos", "npchp30d": "cultura_museos", "npchp30e": "cultura_bibliotecas",
           "npchp30f": "cultura_cine", "npchp30g": "cultura_libros"}
COMUNES = ["npcep4", "npcep5", "npcep17", "npcep27", "npchp2", "npchp4", "npchp6", "npcfp14c", "npcfp38", "npcfp40",
           "npcfp41", "nhclp6d", "nhclp6e", "npcjp9aa", "npcjp10", "npcjp11", "npcjp12", "npcjp13", "npcfp36"] + DIFICULTADES + list(CULTURA)
SOLO_2025 = ["npcjp12_1", "npcjp12_2", "npcjp12_3", "npcjp12_4", "npcjp13_1", "npcjp13a_1"]
ADICIONALES = ["N_PET", "N_ocupados", "N_desocupados", "N_informal", "N_pobre_monetario", "N_pobre_ipm"]


def a_numero(serie):
    """Pasa una pregunta de texto a número. En 2021 el faltante viene escrito como NA."""
    if pd.api.types.is_numeric_dtype(serie):
        return serie.astype(float)
    limpia = serie.astype(str).str.strip().replace({"NA": "", "None": "", "nan": ""})
    numero = pd.to_numeric(limpia, errors="coerce")
    return numero.astype(float)


def donde(condicion, valor):
    """Deja el valor donde se cumple la condición y faltante en el resto."""
    return pd.Series(np.where(condicion, valor.astype(float), np.nan), index=valor.index)


# ---------------------------------------------------------------------------
# 2. Lectura de las bases
# ---------------------------------------------------------------------------

def descomprimir(anio, adicionales):
    """Busca el zip en originales/em2021 o em2025 y lo descomprime. No importa la fecha que traiga el nombre:
    el zip de las variables adicionales es el que dice "adicionales" y el otro es la base."""
    carpeta = os.path.join(RAIZ, "originales", f"em{anio}")
    zips = [n for n in sorted(os.listdir(carpeta)) if n.endswith(".zip") and ("adicionales" in n.lower()) == adicionales]
    os.makedirs(BASES, exist_ok=True)
    with zipfile.ZipFile(os.path.join(carpeta, zips[-1])) as z:
        archivo = z.namelist()[0]
        if not os.path.exists(os.path.join(BASES, archivo)):
            z.extractall(BASES)
    return os.path.join(BASES, archivo)


def leer_y_unir(anio, columnas, columnas_adicionales):
    """Lee la base de Bogotá urbana y le pega las variables adicionales, persona por persona."""
    d, _ = pyreadstat.read_dta(descomprimir(anio, adicionales=False), usecols=columnas)
    # Bogotá urbana: municipio 11001 y clase 1. La zona rural no se incluye.
    d = d[(d["mpio"].astype(float) == 11001) & (d["clase"].astype(float) == 1)].copy()
    a, _ = pyreadstat.read_dta(descomprimir(anio, adicionales=True), usecols=columnas_adicionales)
    return d.merge(a, on="directorio_per", how="left")


def preparar_2021():
    columnas = ["directorio_per", "mpio", "clase", "cod_localidad", "cod_upz_grupo", "nombre_upz_grupo", "fex_c"] + COMUNES
    d = leer_y_unir(2021, columnas, ["directorio_per"] + ADICIONALES)
    for c in COMUNES + ["cod_localidad"]:
        d[c] = a_numero(d[c])
    # Mismos nombres en los dos años:
    d = d.rename(columns={"cod_localidad": "localidad", "fex_c": "factor",
                          "cod_upz_grupo": "upz", "nombre_upz_grupo": "nombre_upz"})
    d["upz"] = d["upz"].astype(str).str.strip()
    return definir_variables(d)


def preparar_2025():
    columnas = ["directorio_per", "mpio", "clase", "localidad", "cod_upl", "codigo_id_utiem", "nombre_utiem",
                "fex_cal"] + COMUNES + SOLO_2025
    d = leer_y_unir(2025, columnas, ["directorio_per", "N_gad7"] + ADICIONALES)
    for c in COMUNES + SOLO_2025:
        d[c] = a_numero(d[c])
    # Localidad: se usa el código, porque los nombres vienen dañados en la base.
    d["localidad"] = pd.to_numeric(d["localidad"].str.slice(0, 2))
    # Mismos nombres en los dos años:
    d = d.rename(columns={"fex_cal": "factor", "cod_upl": "upl", "codigo_id_utiem": "utiem"})
    return definir_variables(d)


# ---------------------------
# 3. Definición de variables
# --------------------------

def definir_variables(d):
    # Edad y sexo: copia de las preguntas npcep4 y npcep5, que también se conservan.
    d = d.copy()
    d["edad"] = d["npcep4"]
    d["sexo"] = d["npcep5"]

    # Joven: de 14 a 28 años.
    d["joven"] = d["edad"].between(14, 28).astype(float)

    # Etapa: 1 de 14 a 17 años, 2 de 18 a 22 y 3 de 23 a 28.
    d["etapa"] = np.select([d["edad"].between(14, 17), d["edad"].between(18, 22), d["edad"].between(23, 28)],
                           [1.0, 2.0, 3.0], default=np.nan)

    # Población en edad de trabajar: 15 años y más.
    d["pet"] = (d["N_PET"] == 1).astype(float)

    # Ocupado:
    d["ocupado"] = (d["N_ocupados"] == 1).astype(float)

    # Desocupado:
    d["desocupado"] = (d["N_desocupados"] == 1).astype(float)

    # Fuerza de trabajo: ocupados más desocupados.
    d["fuerza"] = ((d["ocupado"] == 1) | (d["desocupado"] == 1)).astype(float)

    # Informal y formal: solo para los ocupados.
    d["informal"] = donde(d["ocupado"] == 1, d["N_informal"] == 1)
    d["formal"] = donde(d["ocupado"] == 1, d["N_informal"] == 0)

    # Estudia:
    d["estudia"] = donde(d["npchp2"].notna(), d["npchp2"] == 1)

    # No estudia y no se encuentra ocupado: desde los 15 años, que es la edad desde la que se pregunta por trabajo
    desde_15 = d["edad"] >= 15
    nsnt = (d["npchp2"] == 2) & (d["ocupado"] == 0)
    d["no_estudia_no_trabaja"] = donde(desde_15, nsnt)

    # No estudia y no se encuentra ocupado, según si busca empleo o no:
    d["nsnt_busca"] = donde(desde_15, nsnt & (d["desocupado"] == 1))
    d["nsnt_no_busca"] = donde(desde_15, nsnt & (d["desocupado"] == 0))

    # Nivel educativo: de 1 (ninguno) a 8 (posgrado). Quien no estudia responde npchp4 y quien estudia responde
    # npchp6. Si una persona tiene las dos respuestas, se deja el nivel más alto.
    n4, n6 = d["npchp4"], d["npchp6"]
    d["nivel"] = np.select(
        [n4.between(10, 15) | n6.isin([8, 9, 10]), n4.isin([8, 9]) | (n6 == 7), n4.isin([6, 7]) | n6.isin([5, 6]),
         (n4 == 5) | (n6 == 4), (n4 == 4) | (n6 == 3), (n4 == 3) | (n6 == 2), (n4 == 2) | (n6 == 1), n4 == 1],
        [8.0, 7.0, 6.0, 5.0, 4.0, 3.0, 2.0, 1.0], default=np.nan)

    # Pobreza monetaria:
    d["pobre_monetario"] = d["N_pobre_monetario"].astype(float)

    # Pobreza multidimensional:
    d["pobre_ipm"] = d["N_pobre_ipm"].astype(float)

    # Diagnóstico de enfermedad mental o del comportamiento:
    d["diagnostico_mental"] = donde(d["npcfp14c"].notna(), d["npcfp14c"] == 1)

    # Hogar que declara como problema el consumo de SPA:
    d["hogar_spa"] = donde(d["nhclp6d"].notna(), d["nhclp6d"] == 1)

    # Hogar que declara como problema el consumo de alcohol:
    d["hogar_alcohol"] = donde(d["nhclp6e"].notna(), d["nhclp6e"] == 1)

    # Fumó cigarrillo en los últimos 30 días:
    d["fuma"] = donde(d["npcfp38"].notna(), d["npcfp38"].isin([1, 2]))

    # Fumó todos los días:
    d["fuma_diario"] = donde(d["npcfp38"].notna(), d["npcfp38"] == 2)

    # Embarazo: solo mujeres. En 2025 hay dos registros de hombres con respuesta y no se cuentan.
    mujer_responde = (d["sexo"] == 2) & d["npcfp40"].notna()
    d["embarazo_alguna"] = donde(mujer_responde, d["npcfp40"] == 1)
    d["embarazo_actual"] = donde(mujer_responde, d["npcfp41"] == 1)

    # Autorreconocimiento étnico (npcep17): 1 indígena y 5 negro, mulato, afrodescendiente o afrocolombiano.
    # Rrom (2), raizal (3) y palenquero (4) van juntos, porque son muy pocos en la muestra.
    etnia = d["npcep17"]
    d["etnico_indigena"] = donde(etnia.notna(), etnia == 1)
    d["etnico_negro"] = donde(etnia.notna(), etnia == 5)
    d["etnico_otro"] = donde(etnia.notna(), etnia.isin([2, 3, 4]))

    # Discapacidad: no puede hacerlo (1) o lo hace con mucha dificultad (2) en al menos una de las ocho actividades
    # de la vida diaria por las que pregunta la encuesta.
    dificultad = d[DIFICULTADES]
    d["discapacidad"] = donde(dificultad.notna().any(axis=1), dificultad.isin([1, 2]).any(axis=1))

    # Orientación sexual: se pregunta desde los 18 años. Homosexual (2) o bisexual (3).
    d["orientacion_diversa"] = donde(d["npcep27"].notna(), d["npcep27"].isin([2, 3]))

    # Actividades culturales en el tiempo libre (1 sí, 2 no). Alguna: sí en al menos una de las cinco
    for v, nombre in CULTURA.items():
        d[nombre] = donde(d[v].notna(), d[v] == 1)
    cultura = d[list(CULTURA)]
    d["cultura_alguna"] = donde(cultura.notna().any(axis=1), (cultura == 1).any(axis=1))

    # Deporte o actividad física de 30 minutos o más al menos una vez por semana: 3 o más veces (1) o 1 a 2 veces (2)
    d["deporte_semanal"] = donde(d["npcfp36"].notna(), d["npcfp36"].isin([1, 2]))
    return d


# ---------------------------------------------------------------------------
# 4. Ajustes finales
# ---------------------------------------------------------------------------

def guardar(d, anio):
    """Guarda la base del año, con las preguntas originales y las variables definidas a partir de ellas."""
    d.to_parquet(os.path.join(INTERMEDIAS, f"base_{anio}.parquet"), index=False)


if __name__ == "__main__":
    # Base de 2021:
    base_2021 = preparar_2021()
    guardar(base_2021, 2021)
    # Base de 2025:
    base_2025 = preparar_2025()
    guardar(base_2025, 2025)
