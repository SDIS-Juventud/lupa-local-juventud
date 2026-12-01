"""2026
Calcula las cifras de 2021 y 2025 para Bogotá urbana, a partir de las bases del programa 3.
"""

# ---------------------------------------------------------------------------
# 1. Ajustes iniciales
# ---------------------------------------------------------------------------

# Librerías:
import os
import re

import numpy as np
import pandas as pd

# Rutas:
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SALIDA = os.path.join(RAIZ, "resultados", "estimaciones.csv")

# Localidades:
DOMINIOS = {1: "Usaquén", 2: "Chapinero", 3: "Santa Fe", 4: "San Cristóbal", 5: "Usme", 6: "Tunjuelito", 7: "Bosa",
            8: "Kennedy", 9: "Fontibón", 10: "Engativá", 11: "Suba", 12: "Barrios Unidos", 13: "Teusaquillo",
            14: "Los Mártires", 15: "Antonio Nariño", 16: "Puente Aranda", 17: "La Candelaria",
            18: "Rafael Uribe Uribe", 19: "Ciudad Bolívar"}
# Etapas, niveles educativos y respuestas de participación:
ETAPAS = {1: "14 a 17 años", 2: "18 a 22 años", 3: "23 a 28 años"}
NIVELES = {1: "Ninguno", 2: "Preescolar", 3: "Básica primaria", 4: "Básica secundaria", 5: "Media",
           6: "Técnico o tecnológico", 7: "Universitario", 8: "Posgrado"}
ACUERDOS = {1: "La gente se queja de los problemas de la ciudad, pero no participa en su solución",
            2: "Las opiniones de la ciudadanía son más escuchadas hoy que antes",
            3: "La única posibilidad de influir en las políticas es siendo amigo de un político",
            4: "Hay muchos espacios de participación, pero es difícil incidir en las decisiones"}
ESCALA = {1: "1. Totalmente en desacuerdo", 2: "2", 3: "3", 4: "4", 5: "5. Totalmente de acuerdo"}
RAZONES = {1: "Porque no los conoce", 2: "Porque no sabe cómo participar", 3: "Implican muchos trámites y procedimientos",
           4: "Por falta de tiempo", 5: "Por falta de condiciones de seguridad", 6: "Es difícil llegar o conectarse",
           7: "No le interesa o no le ve utilidad", 9: "Porque no le genera confianza", 10: "Otra razón"}
CULTURA_DEPORTE = {"cultura_alguna": "Hizo al menos una actividad cultural en los últimos 30 días",
                   "cultura_espectaculos": "Fue a teatro, danza o música en vivo en los últimos 30 días",
                   "cultura_museos": "Fue a exposiciones de arte o museos en los últimos 30 días",
                   "cultura_bibliotecas": "Fue a bibliotecas en los últimos 30 días",
                   "cultura_cine": "Fue a cine en los últimos 30 días",
                   "cultura_libros": "Leyó libros en los últimos 30 días",
                   "deporte_semanal": "Hizo deporte o actividad física al menos una vez por semana"}


# ---------------------------------------------------------------------------
# 2. Cómo se calcula cada cifra
# ---------------------------------------------------------------------------

class Encuesta:
    """Guarda la base de un año y calcula cada cifra ponderada con la variable factor."""

    def __init__(self, anio):
        self.anio = anio
        # Base de Bogotá urbana que deja el programa 3:
        self.d = pd.read_parquet(os.path.join(RAIZ, "intermedias", f"base_{anio}.parquet"))
        self.w = self.d["factor"].to_numpy(float)
        self.filas = []

    def estimar(self, y, universo, tema, tabla, indicador, categoria="", grupo="Total", territorio="Bogotá",
                medida="porcentaje"):
        """Calcula una cifra: y es la variable y universo es el grupo de personas sobre el que se calcula."""
        y = pd.Series(y, index=self.d.index, dtype=float)
        marca = np.asarray(universo, dtype=bool) & y.notna().to_numpy()
        valores = y.fillna(0).to_numpy()
        escala = 1.0 if medida == "media" else 100.0
        fila = {"tema": tema, "tabla": tabla, "indicador": indicador, "categoria": categoria, "grupo": grupo,
                "territorio": territorio, "anio": self.anio, "medida": medida, "n_universo": int(marca.sum()),
                "n_casos": int((marca & (valores != 0)).sum())}
        peso = self.w * marca
        universo_exp = peso.sum()
        total = (peso * valores).sum()
        fila.update(universo=universo_exp, valor=escala * total / universo_exp)
        if medida != "media":
            fila.update(total=total)
        self.filas.append(fila)


# ---------------------------------------------------------------------------
# 3. Cifras por tema
# ---------------------------------------------------------------------------

def calcular_generales(e):
    # Características generales:
    d, tema = e.d, "Características generales"
    uno = pd.Series(1.0, index=d.index)
    todos = np.ones(len(d), dtype=bool)
    joven = d["joven"] == 1
    e.estimar(uno, todos, tema, "Población", "Población total")
    e.estimar(d["joven"], todos, tema, "Población", "Jóvenes de 14 a 28 años")
    for i, nombre in {1: "Hombres", 2: "Mujeres", 3: "Intersexuales"}.items():
        e.estimar((d["sexo"] == i).astype(float), joven, tema, "Sexo", "Jóvenes", categoria=nombre)
    for i, nombre in ETAPAS.items():
        e.estimar((d["etapa"] == i).astype(float), joven, tema, "Edad", "Jóvenes", categoria=nombre)
    for l, nombre in DOMINIOS.items():
        e.estimar(d["joven"], d["localidad"] == l, tema, "Localidad", "Jóvenes", territorio=nombre)
    # Sexo y etapa en cada localidad:
    for l, nombre in DOMINIOS.items():
        en = joven & (d["localidad"] == l)
        for i, sexo in {1: "Hombres", 2: "Mujeres"}.items():
            e.estimar((d["sexo"] == i).astype(float), en, tema, "Sexo por localidad", "Jóvenes", categoria=sexo, territorio=nombre)
        for i, etapa in ETAPAS.items():
            e.estimar((d["etapa"] == i).astype(float), en, tema, "Edad por localidad", "Jóvenes", categoria=etapa, territorio=nombre)
    # Edad simple y sexo, para la pirámide: en Bogotá y en cada localidad.
    lugares = {"Bogotá": joven}
    for l, nombre in DOMINIOS.items():
        lugares[nombre] = joven & (d["localidad"] == l)
    for lugar, en in lugares.items():
        for edad in range(14, 29):
            for i, sexo in {1: "Hombres", 2: "Mujeres"}.items():
                e.estimar(((d["edad"] == edad) & (d["sexo"] == i)).astype(float), en, tema, "Edad simple y sexo", "Jóvenes",
                          categoria=sexo, grupo=f"{edad} años", territorio=lugar)

    # Enfoque diferencial: autorreconocimiento étnico, discapacidad y orientación sexual, en Bogotá y en cada
    # localidad. Orientación sexual va de 18 a 28 años, porque se pregunta desde los 18.
    diferencial = {"etnico_indigena": "Se reconoce como indígena",
                   "etnico_negro": "Se reconoce como negro, mulato, afrodescendiente o afrocolombiano",
                   "etnico_otro": "Se reconoce como raizal, palenquero o Rrom",
                   "discapacidad": "Tiene discapacidad",
                   "orientacion_diversa": "Se reconoce como homosexual o bisexual"}
    for variable, indicador in diferencial.items():
        if variable == "orientacion_diversa":
            quienes, grupo = d["edad"].between(18, 28), "18 a 28 años"
        else:
            quienes, grupo = joven, "Jóvenes de 14 a 28 años"
        e.estimar(d[variable], quienes, "Enfoque diferencial", "Por grupo", indicador, grupo=grupo)
        for l, lugar in DOMINIOS.items():
            e.estimar(d[variable], quienes & (d["localidad"] == l), "Enfoque diferencial", "Por localidad", indicador,
                      grupo=grupo, territorio=lugar)

    # No estudia y no se encuentra ocupado: de 15 a 28 años.
    tema, nsnt, ind = "No estudia y no se encuentra ocupado", d["no_estudia_no_trabaja"], "No estudia y no se encuentra ocupado"
    de_15 = d["edad"].between(15, 28)
    e.estimar(nsnt, de_15, tema, "Por grupo", ind, grupo="15 a 28 años")
    e.estimar(nsnt, de_15 & (d["sexo"] == 1), tema, "Por grupo", ind, grupo="Hombres")
    e.estimar(nsnt, de_15 & (d["sexo"] == 2), tema, "Por grupo", ind, grupo="Mujeres")
    for i, nombre in zip(ETAPAS, ("15 a 17 años", "18 a 22 años", "23 a 28 años")):
        e.estimar(nsnt, de_15 & (d["etapa"] == i), tema, "Por grupo", ind, grupo=nombre)
    e.estimar(d["nsnt_busca"], de_15, tema, "Composición", "Busca empleo", grupo="15 a 28 años")
    e.estimar(d["nsnt_no_busca"], de_15, tema, "Composición", "No busca empleo", grupo="15 a 28 años")
    for l, nombre in DOMINIOS.items():
        e.estimar(nsnt, de_15 & (d["localidad"] == l), tema, "Por localidad", ind, grupo="15 a 28 años", territorio=nombre)

    # Mercado laboral: participación y ocupación sobre la población en edad de trabajar, desempleo sobre la
    # fuerza de trabajo, y formales e informales sobre los ocupados.
    tema = "Mercado laboral"
    grupos = {"Jóvenes de 15 a 28 años": de_15, "Resto de la población (29 años y más)": d["edad"] >= 29,
              "Total (15 años y más)": d["edad"] >= 15, "15 a 17 años": d["edad"].between(15, 17),
              "18 a 22 años": d["edad"].between(18, 22), "23 a 28 años": d["edad"].between(23, 28),
              "Hombres de 15 a 28 años": de_15 & (d["sexo"] == 1), "Mujeres de 15 a 28 años": de_15 & (d["sexo"] == 2)}
    for nombre, c in grupos.items():
        e.estimar(d["fuerza"], c & (d["pet"] == 1), tema, "Indicadores", "Tasa de participación", grupo=nombre)
        e.estimar(d["ocupado"], c & (d["pet"] == 1), tema, "Indicadores", "Tasa de ocupación", grupo=nombre)
        e.estimar(d["desocupado"], c & (d["fuerza"] == 1), tema, "Indicadores", "Tasa de desempleo", grupo=nombre)
        e.estimar(d["formal"], c & (d["ocupado"] == 1), tema, "Indicadores", "Ocupados formales", grupo=nombre)
        e.estimar(d["informal"], c & (d["ocupado"] == 1), tema, "Indicadores", "Ocupados informales", grupo=nombre)
    # Mercado laboral por localidad:
    for nombre in ("Jóvenes de 15 a 28 años", "Resto de la población (29 años y más)"):
        for l, lugar in DOMINIOS.items():
            en = grupos[nombre] & (d["localidad"] == l)
            e.estimar(d["fuerza"], en & (d["pet"] == 1), tema, "Por localidad", "Tasa de participación", grupo=nombre, territorio=lugar)
            e.estimar(d["ocupado"], en & (d["pet"] == 1), tema, "Por localidad", "Tasa de ocupación", grupo=nombre, territorio=lugar)
            e.estimar(d["desocupado"], en & (d["fuerza"] == 1), tema, "Por localidad", "Tasa de desempleo", grupo=nombre, territorio=lugar)
            e.estimar(d["informal"], en & (d["ocupado"] == 1), tema, "Por localidad", "Ocupados informales", grupo=nombre, territorio=lugar)

    # Actividad y estudio, para el diagrama del mercado laboral: cuántos jóvenes de 15 a 28 años estudian dentro de
    # cada grupo, en Bogotá y en cada localidad. Los que no estudian los calcula el programa 6 como diferencia, para
    # que las cajas del diagrama sumen exacto. Los de 14 años no van, porque la encuesta no les pregunta por trabajo.
    estudia = d["estudia"] == 1
    fuera = (d["pet"] == 1) & (d["ocupado"] == 0) & (d["desocupado"] == 0)
    actividad = {"Desocupados que estudian": (d["desocupado"] == 1) & estudia,
                 "Fuera de la fuerza de trabajo que estudian": fuera & estudia}
    lugares = {"Bogotá": None}
    for l, lugar in DOMINIOS.items():
        lugares[lugar] = l
    for indicador, y in actividad.items():
        for lugar, l in lugares.items():
            en = de_15 if l is None else de_15 & (d["localidad"] == l)
            e.estimar(y.astype(float), en, tema, "Actividad y estudio", indicador, grupo="Jóvenes de 15 a 28 años", territorio=lugar)

    # Nivel educativo y asistencia:
    tema = "Nivel educativo"
    grupos = {"Jóvenes de 14 a 28 años": joven, "14 a 17 años": d["etapa"] == 1, "18 a 22 años": d["etapa"] == 2,
              "23 a 28 años": d["etapa"] == 3}
    for nombre, c in grupos.items():
        for k, nivel in NIVELES.items():
            e.estimar((d["nivel"] == k).astype(float), c, tema, "Nivel", "Nivel educativo", categoria=nivel, grupo=nombre)
        e.estimar(d["estudia"], c, tema, "Asistencia", "Estudia actualmente", grupo=nombre)
    # Nivel educativo por localidad: en cuatro grupos y de 18 a 28 años, porque los menores de 18 todavía
    # no han podido llegar a la educación superior.
    resumen = {"Hasta básica secundaria": d["nivel"].between(1, 4), "Media": d["nivel"] == 5,
               "Técnico o tecnológico": d["nivel"] == 6, "Universitario o posgrado": d["nivel"].isin([7, 8]),
               "Educación superior": d["nivel"].between(6, 8)}
    de_18 = d["edad"].between(18, 28)
    for nivel, v in resumen.items():
        e.estimar(v.astype(float), de_18, tema, "Nivel resumido", "Nivel educativo", categoria=nivel, grupo="18 a 28 años")
    for l, lugar in DOMINIOS.items():
        en = d["localidad"] == l
        e.estimar(d["estudia"], joven & en, tema, "Por localidad", "Estudia actualmente", grupo="Jóvenes de 14 a 28 años", territorio=lugar)
        for nivel, v in resumen.items():
            e.estimar(v.astype(float), de_18 & en, tema, "Por localidad", "Nivel educativo", categoria=nivel, grupo="18 a 28 años",
                      territorio=lugar)


def calcular_pobreza(e):
    # Pobreza monetaria y multidimensional: por grupo, por localidad y por UPZ (2021) o UTIEM y UPL (2025).
    d, joven = e.d, e.d["joven"] == 1
    todos = np.ones(len(d), dtype=bool)
    gj = "Jóvenes de 14 a 28 años"
    for variable, ind in {"pobre_monetario": "Pobreza monetaria", "pobre_ipm": "Pobreza multidimensional"}.items():
        y = d[variable]
        e.estimar(y, joven, "Pobreza", "Por grupo", ind, grupo=gj)
        e.estimar(y, d["joven"] == 0, "Pobreza", "Por grupo", ind, grupo="Resto de la población")
        e.estimar(y, todos, "Pobreza", "Por grupo", ind, grupo="Total de la población")
        e.estimar(y, joven & (d["sexo"] == 1), "Pobreza", "Por grupo", ind, grupo="Hombres")
        e.estimar(y, joven & (d["sexo"] == 2), "Pobreza", "Por grupo", ind, grupo="Mujeres")
        for i, nombre in ETAPAS.items():
            e.estimar(y, d["etapa"] == i, "Pobreza", "Por grupo", ind, grupo=nombre)
        for l, nombre in DOMINIOS.items():
            e.estimar(y, joven & (d["localidad"] == l), "Pobreza", "Por localidad", ind, grupo=gj, territorio=nombre)
            # Toda la población de la localidad, de todas las edades, para comparar con los jóvenes
            e.estimar(y, d["localidad"] == l, "Pobreza", "Por localidad", ind, grupo="Total de la población", territorio=nombre)
        if e.anio == 2021:
            for codigo, nombre in d[["upz", "nombre_upz"]].drop_duplicates().sort_values("upz").itertuples(index=False):
                e.estimar(y, joven & (d["upz"] == codigo), "Pobreza", "Por UPZ", ind, grupo=gj, territorio=f"{codigo} {nombre}")
        else:
            utiem = d.loc[d["utiem"] != "N/A", ["utiem", "nombre_utiem"]].drop_duplicates().sort_values("utiem")
            for codigo, nombre in utiem.itertuples(index=False):
                e.estimar(y, joven & (d["utiem"] == codigo), "Pobreza", "Por UTIEM", ind, grupo=gj, territorio=f"{codigo} {nombre}")
            for codigo in sorted(d["upl"].unique()):
                e.estimar(y, joven & (d["upl"] == codigo), "Pobreza", "Por UPL", ind, grupo=gj, territorio=codigo)


def calcular_participacion_salud(e):
    d, joven = e.d, e.d["joven"] == 1

    def respuesta(variable, codigos):
        """Vale 1 si la respuesta está en los códigos, 0 si no, y queda faltante si no hay respuesta."""
        return d[variable].where(d[variable].isna(), d[variable].isin(codigos).astype(float))

    # Participación: solo 2025.
    if e.anio == 2025:
        tema = "Participación"
        grupos = {"Jóvenes de 14 a 28 años": joven,
                  "Resto de la población (10 a 13 años y 29 y más)": (d["joven"] == 0) & (d["edad"] >= 10)}
        for nombre, c in grupos.items():
            for k, afirmacion in ACUERDOS.items():
                v = f"npcjp12_{k}"
                for i, cat in ESCALA.items():
                    e.estimar(respuesta(v, [i]), c, tema, f"NPCJP12_{k}", afirmacion, categoria=cat, grupo=nombre)
                e.estimar(respuesta(v, [4, 5]), c, tema, f"NPCJP12_{k}", afirmacion, categoria="De acuerdo (4 y 5)", grupo=nombre)
            e.estimar(respuesta("npcjp13_1", [1]), c, tema, "NPCJP13_1",
                      "Ha participado en espacios promovidos por la administración", grupo=nombre)
            for r, razon in RAZONES.items():
                e.estimar(respuesta("npcjp13a_1", [r]), c & (d["npcjp13_1"] == 2), tema, "NPCJP13A_1",
                          "Razón principal para no participar", categoria=razon, grupo=nombre)
        # Participación por localidad:
        for nombre, c in grupos.items():
            for l, lugar in DOMINIOS.items():
                en = c & (d["localidad"] == l)
                for k, afirmacion in ACUERDOS.items():
                    e.estimar(respuesta(f"npcjp12_{k}", [4, 5]), en, tema, f"NPCJP12_{k} por localidad", afirmacion,
                              categoria="De acuerdo (4 y 5)", grupo=nombre, territorio=lugar)
                e.estimar(respuesta("npcjp13_1", [1]), en, tema, "NPCJP13_1 por localidad",
                          "Ha participado en espacios promovidos por la administración", grupo=nombre, territorio=lugar)
                for r, razon in RAZONES.items():
                    e.estimar(respuesta("npcjp13a_1", [r]), en & (d["npcjp13_1"] == 2), tema, "NPCJP13A_1 por localidad",
                              "Razón principal para no participar", categoria=razon, grupo=nombre, territorio=lugar)
        # Toda la población a la que se le hace la pregunta (10 años y más), para comparar con los jóvenes
        diez, total10 = d["edad"] >= 10, "Total de la población de 10 años y más"
        participo = "Ha participado en espacios promovidos por la administración"
        e.estimar(respuesta("npcjp13_1", [1]), diez, tema, "NPCJP13_1", participo, grupo=total10)
        for l, lugar in DOMINIOS.items():
            e.estimar(respuesta("npcjp13_1", [1]), diez & (d["localidad"] == l), tema, "NPCJP13_1 por localidad", participo,
                      grupo=total10, territorio=lugar)

    # Salud mental: de 15 años en adelante. La escala GAD-7 solo está en 2025.
    tema = "Salud mental"
    grupos = {"Jóvenes de 15 a 28 años": d["edad"].between(15, 28), "Resto de la población (29 años y más)": d["edad"] >= 29,
              "15 a 17 años": d["edad"].between(15, 17), "18 a 22 años": d["edad"].between(18, 22),
              "23 a 28 años": d["edad"].between(23, 28)}
    escalas = {"npcjp9aa": "Satisfacción con la vida (0 a 10)", "npcjp10": "Qué tan feliz se sintió ayer (0 a 10)",
               "npcjp11": "Qué tan preocupado se sintió ayer (0 a 10)", "npcjp12": "Qué tan enojado se sintió ayer (0 a 10)",
               "npcjp13": "Escalera de vida (0 a 10)"}
    for nombre, c in grupos.items():
        e.estimar(d["diagnostico_mental"], c, tema, "Diagnóstico",
                  "Le han diagnosticado una enfermedad mental o del comportamiento", grupo=nombre)
        for v, texto in escalas.items():
            e.estimar(d[v], c, tema, "Escalas", texto, grupo=nombre, medida="media")
        if e.anio == 2025:
            ind = "Síntomas de ansiedad (GAD-7)"
            for i, cat in enumerate(["Sin síntomas", "Síntomas leves", "Síntomas moderados", "Síntomas severos"]):
                e.estimar(respuesta("N_gad7", [i]), c, tema, "GAD-7", ind, categoria=cat, grupo=nombre)
            e.estimar(respuesta("N_gad7", [2, 3]), c, tema, "GAD-7", ind, categoria="Moderados o severos", grupo=nombre)
    # Salud mental por localidad:
    gj15 = "Jóvenes de 15 a 28 años"
    for l, lugar in DOMINIOS.items():
        en = d["edad"].between(15, 28) & (d["localidad"] == l)
        e.estimar(d["diagnostico_mental"], en, tema, "Por localidad",
                  "Le han diagnosticado una enfermedad mental o del comportamiento", grupo=gj15, territorio=lugar)
        for v, texto in escalas.items():
            e.estimar(d[v], en, tema, "Por localidad", texto, grupo=gj15, territorio=lugar, medida="media")
        if e.anio == 2025:
            ind = "Síntomas de ansiedad (GAD-7)"
            for i, cat in enumerate(["Sin síntomas", "Síntomas leves", "Síntomas moderados", "Síntomas severos"]):
                e.estimar(respuesta("N_gad7", [i]), en, tema, "GAD-7 por localidad", ind, categoria=cat, grupo=gj15, territorio=lugar)
            e.estimar(respuesta("N_gad7", [2, 3]), en, tema, "GAD-7 por localidad", ind, categoria="Moderados o severos",
                      grupo=gj15, territorio=lugar)

    # Consumo de SPA y alcohol en el hogar, y cigarrillo (desde los 10 años):
    tema = "SPA"
    grupos = {"Jóvenes de 14 a 28 años": joven, "Resto de la población": d["joven"] == 0, "14 a 17 años": d["etapa"] == 1,
              "18 a 22 años": d["etapa"] == 2, "23 a 28 años": d["etapa"] == 3}
    for nombre, c in grupos.items():
        e.estimar(d["hogar_spa"], c, tema, "Hogar", "Vive en un hogar que declara como problema el consumo de SPA", grupo=nombre)
        e.estimar(d["hogar_alcohol"], c, tema, "Hogar", "Vive en un hogar que declara como problema el consumo de alcohol", grupo=nombre)
        nombre_cig = "Resto de la población (10 a 13 años y 29 y más)" if nombre == "Resto de la población" else nombre
        desde_10 = c & (d["edad"] >= 10)
        e.estimar(d["fuma"], desde_10, tema, "Cigarrillo", "Fumó cigarrillo en los últimos 30 días", grupo=nombre_cig)
        e.estimar(d["fuma_diario"], desde_10, tema, "Cigarrillo", "Fumó todos los días", grupo=nombre_cig)
    # SPA, alcohol y cigarrillo por localidad:
    gj = "Jóvenes de 14 a 28 años"
    for l, lugar in DOMINIOS.items():
        en = joven & (d["localidad"] == l)
        e.estimar(d["hogar_spa"], en, tema, "Hogar por localidad", "Vive en un hogar que declara como problema el consumo de SPA",
                  grupo=gj, territorio=lugar)
        e.estimar(d["hogar_alcohol"], en, tema, "Hogar por localidad", "Vive en un hogar que declara como problema el consumo de alcohol",
                  grupo=gj, territorio=lugar)
        desde_10 = en & (d["edad"] >= 10)
        e.estimar(d["fuma"], desde_10, tema, "Cigarrillo por localidad", "Fumó cigarrillo en los últimos 30 días", grupo=gj, territorio=lugar)
        e.estimar(d["fuma_diario"], desde_10, tema, "Cigarrillo por localidad", "Fumó todos los días", grupo=gj, territorio=lugar)

    # Embarazo: mujeres, por grupos de edad.
    tema = "Embarazo"
    for (a, b) in [(10, 14), (14, 17), (15, 19), (18, 22), (23, 28), (14, 28)]:
        c = d["edad"].between(a, b)
        e.estimar(d["embarazo_alguna"], c, tema, "Mujeres", "Ha estado embarazada", grupo=f"{a} a {b} años")
        e.estimar(d["embarazo_actual"], c, tema, "Mujeres", "Está embarazada actualmente", grupo=f"{a} a {b} años")


def calcular_cultura(e):
    # Cultura y deporte: jóvenes de 14 a 28 años, en Bogotá y en cada localidad
    d, joven, tema, gj = e.d, e.d["joven"] == 1, "Cultura y deporte", "Jóvenes de 14 a 28 años"
    for v, texto in CULTURA_DEPORTE.items():
        e.estimar(d[v], joven, tema, "Cultura y deporte", texto, grupo=gj)
        for l, lugar in DOMINIOS.items():
            e.estimar(d[v], joven & (d["localidad"] == l), tema, "Por localidad", texto, grupo=gj, territorio=lugar)


# ---------------------------------------------------------------------------
# 4. Ajustes finales
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    # Calcula los dos años y guarda todas las cifras en un solo archivo:
    filas = []
    for anio in (2021, 2025):
        encuesta = Encuesta(anio)
        calcular_generales(encuesta)
        calcular_pobreza(encuesta)
        calcular_participacion_salud(encuesta)
        calcular_cultura(encuesta)
        filas += encuesta.filas
    salida = pd.DataFrame(filas)
    salida["territorio"] = salida["territorio"].map(lambda t: re.sub(r"\s+", " ", str(t)).strip())
    os.makedirs(os.path.dirname(SALIDA), exist_ok=True)
    salida.to_csv(SALIDA, index=False, encoding="utf-8")
