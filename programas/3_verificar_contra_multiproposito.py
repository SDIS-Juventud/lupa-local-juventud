"""Verifica que el tablero muestre las mismas cifras de la Encuesta Multipropósito que calculó Stata.

Qué hace: lee los CSV de SDIS/Multipropósito/resultados/stata por su cuenta, sin pasar por el módulo que usó
    1_crear_excel_cifras.py, y compara cada cifra de data/datos.js (lo que de verdad se ve en el tablero):
    valor y personas de cada indicador, territorio y año, embarazo en Bogotá y pobreza por UTIEM. También
    recalcula lo derivado (parte de los jóvenes de Bogotá y fuera de la fuerza de trabajo) y revisa que las
    partes sumen el todo.
Por qué existe: las cifras pasan de Stata al Excel y del Excel al tablero. Si alguien edita el Excel
    y cambia una cifra de 2021 o 2025, este programa lo detecta. Las cifras de años que no son de la
    Multipropósito (por ejemplo un año nuevo de otra fuente) no se pueden comparar aquí y solo se cuentan.
Cómo se ejecuta: python programas/3_verificar_contra_multiproposito.py, desde cualquier carpeta, después de
    2_excel_a_tablero.py. Termina con error si encuentra una diferencia. Con --datos se revisa otro datos.js,
    por ejemplo uno de prueba.
"""

import argparse
import glob
import json
import os
import re
import sys

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
MULTI = os.path.join(os.path.dirname(RAIZ), "Multipropósito")
sys.path.insert(0, os.path.join(MULTI, "programas"))
sys.path.insert(0, AQUI)
from nombres_territorio import corregir_nombres  # noqa: E402  (solo corrige nombres de territorios)
from catalogo_indicadores import CATALOGO, EMBARAZO, J14, TERRITORIOS  # noqa: E402

ANIOS_MULTI = (2021, 2025)
argumentos = argparse.ArgumentParser(description="Compara el tablero con los resultados de Stata.")
argumentos.add_argument("--datos", default=os.path.join(RAIZ, "data", "datos.js"))

with open(argumentos.parse_args().datos, encoding="utf-8") as f:
    texto = f.read()
datos = json.loads(texto[texto.index("{"):texto.rindex("}") + 1])

rutas = sorted(glob.glob(os.path.join(MULTI, "resultados", "stata", "estimaciones_*.csv")))
assert rutas, "No se encontraron los resultados de Stata"
crudo = pd.concat([pd.read_csv(r, encoding="utf-8", keep_default_na=False, na_values=[""], dtype={"categoria": str})
                   for r in rutas], ignore_index=True)
for c in ("categoria", "grupo", "territorio"):
    crudo[c] = crudo[c].fillna("").map(lambda t: re.sub(r"\s+", " ", str(t)).strip())
crudo = corregir_nombres(crudo)

diferencias = []
revisadas = 0


def buscar(tema, tabla, indicador, categoria, grupo, territorio, anio):
    f = crudo[(crudo["tema"] == tema) & (crudo["tabla"] == tabla) & (crudo["indicador"] == indicador) &
              (crudo["categoria"] == categoria) & (crudo["grupo"] == grupo) & (crudo["territorio"] == territorio) &
              (crudo["anio"] == anio)]
    assert len(f) <= 1, f"Stata trae {len(f)} filas para {tema} | {tabla} | {indicador} | {territorio} | {anio}"
    if len(f) == 0 or pd.isna(f.iloc[0]["n_universo"]):
        return None  # la pregunta no existe ese año (participación y GAD-7 en 2021)
    return f.iloc[0]


def redondo(x, dec):
    if pd.isna(x):
        return None
    return int(round(float(x))) if dec == 0 else round(float(x), dec)


def esperado(fila, medida, conteo=None):
    """Valor y personas como deben verse: redondeados. Las cifras son agregados y se muestran todas."""
    if conteo == "universo":
        u = redondo(fila["universo"], 0)
        return u, u
    return redondo(fila["valor"], 2 if medida == "media" else 1), redondo(fila["total"], 0)


def igual(a, b):
    if a is None or b is None:
        return a is None and b is None
    return abs(a - b) < 1e-9


def comparar(etiqueta, visto, debe):
    global revisadas
    revisadas += 1
    if not igual(visto, debe):
        diferencias.append(f"{etiqueta}: el tablero muestra {visto} y en Stata es {debe}")


# 1. Indicadores de las cuatro secciones
I = datos["indicadores"]  # noqa: E741
otras_fuentes = 0
for c in CATALOGO:
    o = c["origen"]
    ind = I[c["clave"]]
    for terr in TERRITORIOS:
        tabla, indicador, categoria, grupo = o["bogota"] if terr == "Bogotá" else o["localidades"]
        for anio in ANIOS_MULTI:
            fila = buscar(o["tema"], tabla, indicador, categoria, grupo, terr, anio)
            v_tab = ind["v"].get(terr, {}).get(str(anio), "falta")
            t_tab = ind["t"].get(terr, {}).get(str(anio), "falta")
            etiqueta = f"{c['nombre']} | {terr} | {anio}"
            if fila is None:
                if v_tab != "falta":
                    diferencias.append(f"{etiqueta}: el tablero tiene cifra y la Multipropósito no tiene esa pregunta")
                continue
            if v_tab == "falta":
                diferencias.append(f"{etiqueta}: falta en el tablero")
                continue
            v, t = esperado(fila, c["medida"], o["conteo"])
            comparar(etiqueta + " (valor)", v_tab, v)
            if c["medida"] != "media":
                comparar(etiqueta + " (personas)", t_tab, t)
    otras_fuentes += sum(1 for terr in ind["v"].values() for a in terr if int(a) not in ANIOS_MULTI)

# 2. Lo que calcula el tablero: parte de los jóvenes de Bogotá y fuera de la fuerza de trabajo
def fila_de(clave, terr, anio):
    o = next(c["origen"] for c in CATALOGO if c["clave"] == clave)
    return buscar(o["tema"], *(o["bogota"] if terr == "Bogotá" else o["localidades"]), terr, anio)


jov = {(t, a): redondo(fila_de("jovenes", t, a)["total"], 0) for t in TERRITORIOS for a in ANIOS_MULTI}
for terr in TERRITORIOS[1:]:
    for anio in ANIOS_MULTI:
        comparar(f"Parte de los jóvenes de Bogotá | {terr} | {anio}",
                 I["parte_bogota"]["v"].get(terr, {}).get(str(anio)), round(100 * jov[terr, anio] / jov["Bogotá", anio], 1))
for terr in TERRITORIOS:
    for anio in ANIOS_MULTI:
        f = fila_de("participacion_laboral", terr, anio)
        comparar(f"Fuera de la fuerza de trabajo | {terr} | {anio}", I["fuera"]["v"].get(terr, {}).get(str(anio)),
                 redondo(f["universo"], 0) - redondo(f["total"], 0))

# 3. Embarazo en Bogotá
for (nombre, indicador, grupo), e in zip(EMBARAZO, datos["embarazo"]):
    assert e["nombre"] == nombre
    for anio in ANIOS_MULTI:
        f = buscar("Embarazo", "Mujeres", indicador, "", grupo, "Bogotá", anio)
        v, t = esperado(f, "porcentaje")
        comparar(f"{nombre} | {anio} (valor)", e["v"].get(str(anio)), v)
        comparar(f"{nombre} | {anio} (personas)", e["t"].get(str(anio)), t)

# 4. Pobreza por UTIEM (solo 2025)
utiem_stata = crudo[(crudo["tema"] == "Pobreza") & (crudo["tabla"] == "Por UTIEM") & (crudo["grupo"] == J14) &
                    (crudo["anio"] == 2025)]
por_nombre = {(re.sub(r"^\d+\s+", "", r["territorio"]), r["indicador"]): r for _, r in utiem_stata.iterrows()}
vistas = set()
for loc, lista in datos["utiem"].items():
    for u in lista:
        vistas.add(u["nombre"])
        for clave, indicador in (("monetaria", "Pobreza monetaria"), ("multidimensional", "Pobreza multidimensional")):
            v, t = esperado(por_nombre[(u["nombre"], indicador)], "porcentaje")
            visto = u[clave].get("2025", [None, None])
            comparar(f"UTIEM {u['nombre']} en {loc}, {indicador.lower()} (valor)", visto[0], v)
            comparar(f"UTIEM {u['nombre']} en {loc}, {indicador.lower()} (personas)", visto[1], t)
faltan_utiem = {n for n, _ in por_nombre} - vistas
if faltan_utiem:
    diferencias.append(f"UTIEM que no aparecen en ninguna localidad: {', '.join(sorted(faltan_utiem))}")

# 5. Sumas: las partes deben dar el todo, con margen por redondeo
sumas = 0


def cuadra(nombre, partes, total, margen):
    global sumas
    sumas += 1
    if abs(partes - total) > margen:
        diferencias.append(f"Suma {nombre}: da {partes:.1f} y debería dar {total}")


def val(clave, terr, anio, campo="v"):
    return I[clave][campo].get(terr, {}).get(str(anio))


for terr in TERRITORIOS:
    for anio in ANIOS_MULTI:
        for nombre, claves, margen in (("etapas", ["edad_14_17", "edad_18_22", "edad_23_28"], 0.2),
                                       ("nivel educativo", ["nivel_secundaria", "nivel_media", "nivel_tecnico",
                                                            "nivel_universitario"], 0.2),
                                       ("ansiedad", ["gad_sin", "gad_leves", "gad_moderados", "gad_severos"], 0.2),
                                       ("razones para no participar",
                                        [c["clave"] for c in CATALOGO if c["clave"].startswith("razon_")], 0.5)):
            partes = [val(k, terr, anio) for k in claves]
            if None not in partes:
                cuadra(f"{nombre} {terr} {anio}", sum(partes), 100, margen)
        fuerza = val("participacion_laboral", terr, anio, "t")
        cuadra(f"fuerza de trabajo {terr} {anio}", val("ocupacion", terr, anio, "t") + val("desempleo", terr, anio, "t"),
               fuerza, 1)
        cuadra(f"edad de trabajar {terr} {anio}", fuerza + val("fuera", terr, anio), val("pet", terr, anio), 0)
for anio in ANIOS_MULTI:
    locs = TERRITORIOS[1:]
    cuadra(f"jóvenes por localidad {anio}", sum(val("jovenes", t, anio, "t") for t in locs), val("jovenes", "Bogotá", anio, "t"), 10)
    cuadra(f"parte de Bogotá {anio}", sum(val("parte_bogota", t, anio) for t in locs), 100, 0.5)
    cuadra(f"no estudia y no se encuentra ocupado por localidad {anio}",
           sum(val("no_estudia_no_trabaja", t, anio, "t") for t in locs), val("no_estudia_no_trabaja", "Bogotá", anio, "t"), 10)

print(f"Cifras comparadas con Stata: {revisadas} | sumas revisadas: {sumas} | diferencias: {len(diferencias)}")
if otras_fuentes:
    print(f"Cifras de años que no son de la Multipropósito (no se comparan aquí): {otras_fuentes}")
for d in diferencias[:40]:
    print("  -", d)
if len(diferencias) > 40:
    print(f"  ... y {len(diferencias) - 40} más")
if diferencias:
    sys.exit("Hay diferencias: revisar el Excel antes de mostrar el tablero.")
print("El tablero coincide con los resultados de Stata.")
