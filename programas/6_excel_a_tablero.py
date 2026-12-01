"""Pasa las cifras del Excel al tablero Lupa local de juventud.

Qué hace: lee insumos/cifras-lupa.xlsx, revisa cada fila (nombres de indicador y territorio, año, números en
    rango, filas repetidas y que las partes sumen el todo, también en la pirámide por edad y sexo), calcula lo
    derivado y escribe docs/data/datos.js. También pasa las hojas de las proyecciones de población de la SDP
    (claves con _sdp) y arma el mapa de localidades a partir de originales/localidades.geojson. Los contornos para el
    mapa de calles de las Casas de Juventud van aparte, en docs/data/localidades.js.
Por qué existe: el tablero solo muestra lo que está en el Excel. Si alguien agrega un año, este
    programa revisa lo que se escribió antes de que llegue al tablero.
Cómo se ejecuta: python programas/6_excel_a_tablero.py, desde cualquier carpeta. Si encuentra un problema dice
    en qué hoja y fila está, y no cambia el tablero. Para probar con una copia del Excel sin tocar el tablero:
    python programas/6_excel_a_tablero.py --excel copia.xlsx --salida prueba/datos.js
Lo que calcula: la parte de los jóvenes de Bogotá en cada territorio (jóvenes del territorio sobre jóvenes de
    Bogotá), los jóvenes fuera de la fuerza de trabajo (en edad de trabajar menos fuerza de trabajo) y la pirámide
    en porcentaje (cada barra sobre el total de hombres y mujeres de la pirámide). También arma las cajas del
    diagrama del mercado laboral (función actividad_y_estudio).
Casos: cada cifra lleva los casos de la muestra (columna Casos del Excel), para que el tablero ponga * a las que
    salen de menos de 30. En las cajas del diagrama y en fuera de la fuerza de trabajo los casos salen por diferencia,
    igual que las cifras.
"""

import argparse
import json
import math
import os
import re
import sys
from datetime import date

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)
from catalogo_indicadores import (CATALOGO, CATALOGO_SALUD, CATALOGO_SDP, CATALOGO_SED, COLUMNAS_CASAS, EDADES,  # noqa: E402
                                  EMBARAZO, HOJA_CASAS, HOJA_SALUD, HOJA_SDP, HOJA_SED, HOJAS, LOCALIDADES, POR_NOMBRE,
                                  SEXOS, TERRITORIOS)

argumentos = argparse.ArgumentParser(description="Pasa las cifras del Excel al tablero.")
argumentos.add_argument("--excel", default=os.path.join(RAIZ, "insumos", "cifras-lupa.xlsx"))
argumentos.add_argument("--salida", default=os.path.join(RAIZ, "docs", "data", "datos.js"))
ARG = argumentos.parse_args()
EXCEL, SALIDA = ARG.excel, ARG.salida
GEOJSON = os.path.join(RAIZ, "originales", "localidades.geojson")
TOPE = {"porcentaje": 100, "media": 10, "personas": None, "puntaje": 500, "por_mil": 1000, "por_10mil": 10000,
        "por_100mil": 100000, "numero": None}
problemas = []


def problema(hoja, fila, texto):
    problemas.append(f"Hoja {hoja}, fila {fila}: {texto}")


def leer(hoja, columnas):
    try:
        d = pd.read_excel(EXCEL, sheet_name=hoja, dtype=object)
    except ValueError:
        problemas.append(f"Falta la hoja {hoja}")
        return pd.DataFrame(columns=columnas + ["_fila"])
    d["_fila"] = d.index + 2  # número de fila como se ve en Excel
    faltan = [c for c in columnas if c not in d.columns]
    if faltan:
        problemas.append(f"Hoja {hoja}: faltan las columnas {', '.join(faltan)}")
        return pd.DataFrame(columns=columnas + ["_fila"])
    d = d.dropna(how="all", subset=columnas)
    for c in d.columns:
        if d[c].dtype == object:
            d[c] = d[c].map(lambda x: re.sub(r"\s+", " ", x).strip() if isinstance(x, str) else x)
    return d


def vacio(x):
    return x is None or (isinstance(x, float) and math.isnan(x)) or (isinstance(x, str) and x == "")


def como_numero(hoja, fila, columna, x, entero=False, tope=None):
    """Devuelve el número o None si está vacío; anota un problema si no es un número válido."""
    if vacio(x):
        return None
    if isinstance(x, str):
        problema(hoja, fila, f"{columna} está escrito como texto («{x}»). Escríbalo como número, sin puntos de miles.")
        return None
    x = float(x)
    if x < 0:
        problema(hoja, fila, f"{columna} es negativo ({x}).")
    if tope is not None and x > tope:
        problema(hoja, fila, f"{columna} es {x}, y para este indicador va de 0 a {tope}.")
    if entero:
        if abs(x - round(x)) > 1e-9:
            problema(hoja, fila, f"{columna} debe ser un número entero ({x}).")
        return int(round(x))
    return round(x, 2)


def como_anio(hoja, fila, x):
    if vacio(x) or isinstance(x, str) or not float(x).is_integer() or not 2000 <= float(x) <= 2100:
        problema(hoja, fila, f"el año «{x}» no es válido; va con cuatro cifras, por ejemplo 2029.")
        return None
    return int(x)


def leer_indicadores():
    indicadores = {c["clave"]: {"nombre": c["nombre"], "medida": c["medida"], "v": {}, "t": {}, "n": {}}
                   for c in CATALOGO + CATALOGO_SDP + CATALOGO_SED + CATALOGO_SALUD}
    for hoja in HOJAS + [HOJA_SDP, HOJA_SED, HOJA_SALUD]:
        d = leer(hoja, ["Indicador", "Territorio", "Año", "Valor", "Personas", "Casos"])
        vistos = {}
        for _, f in d.iterrows():
            fila = f["_fila"]
            c = POR_NOMBRE.get((hoja, f["Indicador"]))
            if c is None:
                problema(hoja, fila, f"el indicador «{f['Indicador']}» no está en la lista de esta hoja (hoja Indicadores).")
                continue
            if f["Territorio"] not in TERRITORIOS:
                problema(hoja, fila, f"el territorio «{f['Territorio']}» no está en la lista (hoja Territorios).")
                continue
            anio = como_anio(hoja, fila, f["Año"])
            if anio is None:
                continue
            llave = (c["clave"], f["Territorio"], anio)
            if llave in vistos:
                problema(hoja, fila, f"repite la cifra de la fila {vistos[llave]} ({f['Indicador']}, {f['Territorio']}, {anio}).")
                continue
            vistos[llave] = fila
            valor = como_numero(hoja, fila, "Valor", f["Valor"], entero=c["medida"] in ("personas", "numero"), tope=TOPE[c["medida"]])
            personas = como_numero(hoja, fila, "Personas", f["Personas"], entero=True)
            casos = como_numero(hoja, fila, "Casos", f["Casos"], entero=True)
            ind = indicadores[c["clave"]]
            ind["v"].setdefault(f["Territorio"], {})[anio] = valor
            ind["t"].setdefault(f["Territorio"], {})[anio] = personas if c["medida"] != "personas" else valor
            ind["n"].setdefault(f["Territorio"], {})[anio] = casos
    return indicadores


def derivar(ind):
    """Parte de los jóvenes de Bogotá y jóvenes fuera de la fuerza de trabajo."""
    for sufijo in ("", "_sdp"):
        jov = ind["jovenes" + sufijo]["t"]
        parte = {}
        for terr in TERRITORIOS[1:]:
            for anio, p in jov.get(terr, {}).items():
                total = jov.get("Bogotá", {}).get(anio)
                if p is not None and total:
                    parte.setdefault(terr, {})[anio] = round(100 * p / total, 1)
        # Los casos de la parte de Bogotá son los jóvenes encuestados del territorio
        ind["parte_bogota" + sufijo] = {"nombre": "Parte de los jóvenes de Bogotá", "medida": "porcentaje", "v": parte,
                                        "t": {}, "n": {t: dict(a) for t, a in ind["jovenes" + sufijo]["n"].items() if t in parte}}
    # Fuera de la fuerza de trabajo: la población en edad de trabajar menos los ocupados y los desocupados que se
    # muestran. Así las tres cifras de la página suman exactamente la población en edad de trabajar, sin la
    # diferencia de redondeo que deja restar la fuerza de trabajo.
    fuera, fuera_n = {}, {}
    for terr, anios in ind["pet"]["v"].items():
        for anio, pet in anios.items():
            ocupados = ind["ocupacion"]["t"].get(terr, {}).get(anio)
            desocupados = ind["desempleo"]["t"].get(terr, {}).get(anio)
            if None not in (pet, ocupados, desocupados):
                fuera.setdefault(terr, {})[anio] = pet - ocupados - desocupados
            casos = [ind[k]["n"].get(terr, {}).get(anio) for k in ("pet", "ocupacion", "desempleo")]
            if None not in casos:
                fuera_n.setdefault(terr, {})[anio] = casos[0] - casos[1] - casos[2]
    ind["fuera"] = {"nombre": "Fuera de la fuerza de trabajo", "medida": "personas", "v": fuera, "t": fuera, "n": fuera_n}


def partir(grupo, estudian):
    """Parte un grupo en los que estudian y los que no. Si todos estudian, las dos cifras redondeadas por aparte
    pueden dar 1 o 2 personas más estudiando que el grupo; eso es redondeo y se deja en todo el grupo estudiando.
    Una diferencia mayor no se arregla: queda negativa y el programa avisa."""
    if -2 <= grupo - estudian < 0:
        return grupo, 0
    return estudian, grupo - estudian


def actividad_y_estudio(ind):
    """Cajas del diagrama del mercado laboral, en número de jóvenes de 15 a 28 años. Los formales y los que no
    estudian salen como diferencia de las cifras que se muestran, para que las cajas sumen exacto. NOE son los que
    no estudian y no se encuentran ocupados. Los de 14 años no van, porque la encuesta no les pregunta por trabajo."""
    def cifra(clave, terr, anio, campo="t"):
        return ind[clave][campo].get(terr, {}).get(anio)
    salida = {}
    for terr in TERRITORIOS:
        for anio in ind["pet"]["v"].get(terr, {}):
            base = {"pet": cifra("pet", terr, anio, "v"),
                    "ocupados": cifra("ocupacion", terr, anio), "informales": cifra("informalidad", terr, anio),
                    "desocupados": cifra("desempleo", terr, anio), "fuera": cifra("fuera", terr, anio, "v")}
            estudian = {k: cifra(k, terr, anio, "v") for k in ("desocupados_estudian", "fuera_estudian")}
            if None in list(base.values()) + list(estudian.values()):
                continue
            c = dict(base, **estudian)
            c["formales"] = c["ocupados"] - c["informales"]
            for grupo in ("desocupados", "fuera"):
                c[f"{grupo}_estudian"], c[f"{grupo}_no_estudian"] = partir(c[grupo], c[f"{grupo}_estudian"])
            c["noe"] = c["desocupados_no_estudian"] + c["fuera_no_estudian"]
            negativas = [k for k, x in c.items() if x < 0]
            # Casos de la muestra de cada caja, por diferencia como las cifras
            n = {"pet": cifra("pet", terr, anio, "n"), "ocupados": cifra("ocupacion", terr, anio, "n"),
                 "informales": cifra("informalidad", terr, anio, "n"), "desocupados": cifra("desempleo", terr, anio, "n"),
                 "fuera": cifra("fuera", terr, anio, "n"),
                 "desocupados_estudian": cifra("desocupados_estudian", terr, anio, "n"),
                 "fuera_estudian": cifra("fuera_estudian", terr, anio, "n")}
            if None in n.values():
                n = {}
            else:
                n["formales"] = n["ocupados"] - n["informales"]
                for grupo in ("desocupados", "fuera"):
                    n[f"{grupo}_estudian"] = min(n[f"{grupo}_estudian"], n[grupo])
                    n[f"{grupo}_no_estudian"] = n[grupo] - n[f"{grupo}_estudian"]
                n["noe"] = n["desocupados_no_estudian"] + n["fuera_no_estudian"]
            if negativas:
                problemas.append(f"Actividad y estudio, {terr}, {anio}: quedan cifras negativas ({', '.join(negativas)}). "
                                 "Revise que los que estudian no sean más que el grupo.")
            c["n"] = n
            salida.setdefault(terr, {})[anio] = c
    return salida


def revisar_sumas(ind):
    """Las partes deben sumar el todo. Si no, casi siempre es una cifra mal copiada."""
    grupos = [("Por edad", ["edad_14_17", "edad_18_22", "edad_23_28"], 100, 0.3),
              ("Por edad, proyecciones", ["edad_14_17_sdp", "edad_18_22_sdp", "edad_23_28_sdp"], 100, 0.3),
              ("Nivel educativo", ["nivel_secundaria", "nivel_media", "nivel_tecnico", "nivel_universitario"], 100, 0.3),
              ("Ansiedad (GAD-7)", ["gad_sin", "gad_leves", "gad_moderados", "gad_severos"], 100, 0.3),
              ("Razones para no participar", [c["clave"] for c in CATALOGO if c["clave"].startswith("razon_")], 100, 0.5)]
    for nombre, claves, total, margen in grupos:
        for terr in TERRITORIOS:
            anios = set().union(*[ind[k]["v"].get(terr, {}).keys() for k in claves])
            for anio in anios:
                partes = [ind[k]["v"].get(terr, {}).get(anio) for k in claves]
                if None in partes:
                    continue
                if abs(sum(partes) - total) > margen:
                    problemas.append(f"{nombre}, {terr}, {anio}: las partes suman {sum(partes):.1f} y deberían sumar {total}.")
    for terr in TERRITORIOS:
        for anio, fuerza in ind["participacion_laboral"]["t"].get(terr, {}).items():
            oc = ind["ocupacion"]["t"].get(terr, {}).get(anio)
            de = ind["desempleo"]["t"].get(terr, {}).get(anio)
            if None not in (fuerza, oc, de) and abs(oc + de - fuerza) > 2:
                problemas.append(f"Mercado laboral, {terr}, {anio}: ocupados más desocupados ({oc + de}) no dan la fuerza de trabajo ({fuerza}).")


def leer_piramide(hoja="Pirámide"):
    """Jóvenes por edad simple y sexo. Queda {territorio: {año: {"Hombres": [14 a 28 años], "Mujeres": [...]}}}, y lo
    mismo con los casos de la muestra de cada barra."""
    d = leer(hoja, ["Territorio", "Año", "Edad", "Sexo", "Personas", "Casos"])
    salida, casos, vistos = {}, {}, {}
    for _, f in d.iterrows():
        fila = f["_fila"]
        if f["Territorio"] not in TERRITORIOS:
            problema(hoja, fila, f"el territorio «{f['Territorio']}» no está en la lista (hoja Territorios).")
            continue
        if f["Sexo"] not in SEXOS:
            problema(hoja, fila, f"el sexo «{f['Sexo']}» no es Hombres ni Mujeres.")
            continue
        if vacio(f["Edad"]):
            problema(hoja, fila, "falta la edad.")
            continue
        anio = como_anio(hoja, fila, f["Año"])
        edad = como_numero(hoja, fila, "Edad", f["Edad"], entero=True)
        if anio is None or edad is None:
            continue
        if edad not in EDADES:
            problema(hoja, fila, f"la edad {edad} no está entre {EDADES[0]} y {EDADES[-1]} años.")
            continue
        llave = (f["Territorio"], anio, edad, f["Sexo"])
        if llave in vistos:
            problema(hoja, fila, f"repite la cifra de la fila {vistos[llave]} ({f['Territorio']}, {anio}, {edad} años, {f['Sexo']}).")
            continue
        vistos[llave] = fila
        barras = salida.setdefault(f["Territorio"], {}).setdefault(anio, {s: [None] * len(EDADES) for s in SEXOS})
        barras[f["Sexo"]][EDADES.index(edad)] = como_numero(hoja, fila, "Personas", f["Personas"], entero=True)
        n = casos.setdefault(f["Territorio"], {}).setdefault(anio, {s: [None] * len(EDADES) for s in SEXOS})
        n[f["Sexo"]][EDADES.index(edad)] = como_numero(hoja, fila, "Casos", f["Casos"], entero=True)
    # Cada territorio y año lleva todas las edades de los dos sexos; si falta una, la pirámide quedaría con un hueco.
    for terr, anios in salida.items():
        for anio in anios:
            n = sum(1 for k in vistos if k[0] == terr and k[1] == anio)
            if n != len(EDADES) * len(SEXOS):
                problemas.append(f"Hoja {hoja}: {terr} {anio} tiene {n} filas y deben ser {len(EDADES) * len(SEXOS)}, una por edad y sexo.")
    return salida, casos


def revisar_piramide(piramide, ind, sufijo=""):
    """Las mujeres de la pirámide deben sumar las mujeres jóvenes de «% de mujeres», y hombres y mujeres juntos casi
    todos los jóvenes (la diferencia son las personas intersexuales, que son muy pocas)."""
    for terr, anios in piramide.items():
        for anio, barras in anios.items():
            if None in barras["Hombres"] + barras["Mujeres"]:
                continue
            mujeres = ind["mujeres" + sufijo]["t"].get(terr, {}).get(anio)
            jovenes = ind["jovenes" + sufijo]["t"].get(terr, {}).get(anio)
            suma_m, suma = sum(barras["Mujeres"]), sum(barras["Hombres"]) + sum(barras["Mujeres"])
            # Margen por redondeo: 15 edades redondeadas más el total redondeado.
            if mujeres is not None and abs(suma_m - mujeres) > 8:
                problemas.append(f"Pirámide, {terr}, {anio}: las mujeres suman {suma_m} y en «% de mujeres» son {mujeres}.")
            if jovenes is not None and not -16 <= jovenes - suma <= 0.01 * jovenes:
                problemas.append(f"Pirámide, {terr}, {anio}: hombres y mujeres suman {suma} y los jóvenes son {jovenes}.")


def porcentajes_piramide(piramide):
    """Parte de cada barra en el total de la pirámide (hombres y mujeres de 14 a 28 años), con un decimal, para
    verla en porcentaje. La pirámide en porcentaje suma 100."""
    salida = {}
    for terr, anios in piramide.items():
        for anio, barras in anios.items():
            valores = barras["Hombres"] + barras["Mujeres"]
            if None in valores or sum(valores) == 0:
                continue
            total = sum(valores)
            salida.setdefault(terr, {})[anio] = {s: [round(100 * v / total, 1) for v in barras[s]] for s in SEXOS}
    return salida


def leer_embarazo():
    nombres = [n for n, _, _ in EMBARAZO]
    salida = {n: {"nombre": n, "v": {}, "t": {}, "n": {}} for n in nombres}
    d = leer("Embarazo Bogotá", ["Indicador", "Territorio", "Año", "Valor", "Personas", "Casos"])
    for _, f in d.iterrows():
        fila = f["_fila"]
        if f["Indicador"] not in salida:
            problema("Embarazo Bogotá", fila, f"el indicador «{f['Indicador']}» no está en la lista.")
            continue
        if f["Territorio"] != "Bogotá":
            problema("Embarazo Bogotá", fila, "esta hoja es solo para Bogotá.")
            continue
        anio = como_anio("Embarazo Bogotá", fila, f["Año"])
        if anio is None:
            continue
        salida[f["Indicador"]]["v"][anio] = como_numero("Embarazo Bogotá", fila, "Valor", f["Valor"], tope=100)
        salida[f["Indicador"]]["t"][anio] = como_numero("Embarazo Bogotá", fila, "Personas", f["Personas"], entero=True)
        salida[f["Indicador"]]["n"][anio] = como_numero("Embarazo Bogotá", fila, "Casos", f["Casos"], entero=True)
    return [salida[n] for n in nombres]


def leer_utiem():
    d = leer("UTIEM", ["UTIEM", "Localidad", "Año", "Indicador", "Valor", "Personas", "Casos"])
    claves = {"Pobreza monetaria": "monetaria", "Pobreza multidimensional": "multidimensional"}
    items, en = {}, {}
    for _, f in d.iterrows():
        fila = f["_fila"]
        if f["Localidad"] not in TERRITORIOS[1:]:
            problema("UTIEM", fila, f"la localidad «{f['Localidad']}» no está en la lista.")
            continue
        if f["Indicador"] not in claves:
            problema("UTIEM", fila, f"el indicador «{f['Indicador']}» no es Pobreza monetaria ni Pobreza multidimensional.")
            continue
        anio = como_anio("UTIEM", fila, f["Año"])
        if anio is None:
            continue
        nombre = re.sub(r"^\d+\s+", "", str(f["UTIEM"]))
        it = items.setdefault((f["Localidad"], nombre), {"nombre": nombre, "monetaria": {}, "multidimensional": {}})
        # Valor, personas y casos de la muestra
        it[claves[f["Indicador"]]][anio] = [como_numero("UTIEM", fila, "Valor", f["Valor"], tope=100),
                                            como_numero("UTIEM", fila, "Personas", f["Personas"], entero=True),
                                            como_numero("UTIEM", fila, "Casos", f["Casos"], entero=True)]
        en.setdefault(nombre, set()).add(f["Localidad"])
    salida = {}
    for (loc, nombre), it in items.items():
        it["tambien"] = sorted(en[nombre] - {loc})
        salida.setdefault(loc, []).append(it)
    return salida


def simplificar(puntos, tolerancia):
    """Douglas-Peucker: quita puntos que casi no cambian la forma, para que el mapa pese poco."""
    if len(puntos) < 3:
        return puntos
    (x1, y1), (x2, y2) = puntos[0], puntos[-1]
    dx, dy = x2 - x1, y2 - y1
    largo = math.hypot(dx, dy)
    if largo == 0:
        # Un contorno cerrado empieza y termina en el mismo punto: se mide la distancia a ese punto.
        distancias = [math.hypot(x - x1, y - y1) for x, y in puntos[1:-1]]
    else:
        distancias = [abs(dy * x - dx * y + x2 * y1 - y2 * x1) / largo for x, y in puntos[1:-1]]
    i = max(range(len(distancias)), key=distancias.__getitem__)
    if distancias[i] > tolerancia:
        return simplificar(puntos[:i + 2], tolerancia)[:-1] + simplificar(puntos[i + 1:], tolerancia)
    return [puntos[0], puntos[-1]]


def leer_casas():
    """Casas de Juventud de la hoja del mismo nombre: localidad, dirección, barrio y coordenadas"""
    d = leer(HOJA_CASAS, COLUMNAS_CASAS)
    casas = []
    for _, f in d.iterrows():
        fila = f["_fila"]
        if f["Localidad"] not in LOCALIDADES.values():
            problema(HOJA_CASAS, fila, f"«{f['Localidad']}» no es una de las 19 localidades urbanas.")
            continue
        try:
            lat, lon = float(f["Latitud"]), float(f["Longitud"])
        except (TypeError, ValueError):
            problema(HOJA_CASAS, fila, "Latitud y Longitud van como números, por ejemplo 4.6097 y -74.0817.")
            continue
        if not (4.2 < lat < 4.9 and -74.3 < lon < -73.9):
            problema(HOJA_CASAS, fila, f"las coordenadas ({lat}, {lon}) no son de Bogotá.")
            continue
        casas.append({"nombre": f["Casa"], "localidad": f["Localidad"], "direccion": "" if vacio(f["Dirección"]) else f["Dirección"],
                      "barrio": "" if vacio(f["Barrio"]) else f["Barrio"], "lat": lat, "lon": lon})
    fuente = sorted({f for f in d["Fuente"] if not vacio(f)})
    return casas, fuente[0] if fuente else ""


def dentro(lon, lat, anillos):
    """Si el punto cae dentro del polígono: cuenta cuántos bordes cruza una línea hacia la derecha (impar es dentro)"""
    adentro = False
    for anillo in anillos:
        for (x1, y1), (x2, y2) in zip(anillo, anillo[1:] + anillo[:1]):
            if (y1 > lat) != (y2 > lat) and lon < x1 + (lat - y1) * (x2 - x1) / (y2 - y1):
                adentro = not adentro
    return adentro


def mapas(casas):
    """El mapa en SVG de las 19 localidades urbanas y sus contornos en latitud y longitud para el mapa de calles de
    las Casas de Juventud. Sumapaz no va, porque las cifras son de Bogotá urbana. El geojson trae los nombres mal
    codificados, por eso se une por el código de localidad. La Casa que cae fuera de su localidad va en la lista
    pero no en el mapa."""
    with open(GEOJSON, encoding="utf-8") as f:
        geo = json.load(f)
    anillos = {LOCALIDADES[int(ft["properties"]["codigo"])]: ft["geometry"]["coordinates"] for ft in geo["features"]
               if int(ft["properties"]["codigo"]) in LOCALIDADES}
    assert sorted(anillos) == sorted(LOCALIDADES.values())
    coseno = math.cos(math.radians(4.6))
    vistas = {}
    for vista, incluidas in (("bogota", list(anillos)),):
        xs = [lon * coseno for n in incluidas for anillo in anillos[n] for lon, lat in anillo]
        ys = [-lat for n in incluidas for anillo in anillos[n] for lon, lat in anillo]
        # Los mínimos se calculan una sola vez. Antes se recalculaban para cada punto y el mapa tardaba más de
        # tres minutos; el resultado es el mismo.
        x0, y0 = min(xs), min(ys)
        escala = 400 / (max(ys) - y0)
        caminos = {}
        for n in incluidas:
            partes = []
            for anillo in anillos[n]:
                pts = [(round((lon * coseno - x0) * escala, 1), round((-lat - y0) * escala, 1)) for lon, lat in anillo]
                pts = simplificar(pts, 0.6)
                if len(pts) >= 4:
                    partes.append("M" + "L".join(f"{x:g},{y:g}" for x, y in pts) + "Z")
            caminos[n] = "".join(partes)
        vistas[vista] = {"ancho": round((max(xs) - min(xs)) * escala), "alto": 400, "caminos": caminos}
    # mapa de calles: [lat, lon] como los pide Leaflet, simplificado a unos 6 metros para que pese ~100 KB y no 2 MB
    contornos = {n: [[[round(lat, 5), round(lon, 5)] for lon, lat in simplificar(anillo, 0.00005)] for anillo in anillos[n]]
                 for n in sorted(anillos)}
    for c in casas:
        if not dentro(c["lon"], c["lat"], anillos[c["localidad"]]):
            c["lat"] = c["lon"] = None
            print(f"Ojo: las coordenadas de la Casa de Juventud {c['nombre']} caen fuera de {c['localidad']}. "
                  "Va en la lista pero no en el mapa hasta que se corrijan en el directorio.")
    return vistas, contornos


def main():
    indicadores = leer_indicadores()
    piramide, piramide_casos = leer_piramide()
    piramide_sdp, _ = leer_piramide("Pirámide (proyecciones)")
    embarazo = leer_embarazo()
    utiem = leer_utiem()
    casas, fuente_casas = leer_casas()
    actividad = {}
    if not problemas:
        derivar(indicadores)
        revisar_sumas(indicadores)
        revisar_piramide(piramide, indicadores)
        revisar_piramide(piramide_sdp, indicadores, "_sdp")
        actividad = actividad_y_estudio(indicadores)
    if problemas:
        print(f"El Excel tiene {len(problemas)} problema(s). El tablero no se cambió.")
        for p in problemas[:40]:
            print("  -", p)
        if len(problemas) > 40:
            print(f"  ... y {len(problemas) - 40} más")
        sys.exit(1)
    anios = sorted({a for i in indicadores.values() for t in i["v"].values() for a in t})
    # año de la encuesta que muestra el tablero: el más reciente de los indicadores de la Multipropósito
    anio_encuesta = max(a for c in CATALOGO for t in indicadores[c["clave"]]["v"].values() for a in t)
    mapa, contornos = mapas(casas)
    datos = {"generado": date.today().isoformat(), "anios": anios, "anio_encuesta": anio_encuesta, "territorios": TERRITORIOS,
             "indicadores": indicadores, "piramide": piramide, "piramide_porcentaje": porcentajes_piramide(piramide),
             "piramide_casos": piramide_casos,
             "piramide_sdp": piramide_sdp, "piramide_sdp_porcentaje": porcentajes_piramide(piramide_sdp),
             "actividad": actividad, "embarazo": embarazo, "utiem": utiem, "mapa": mapa, "casas": casas,
             "casas_fuente": fuente_casas}
    os.makedirs(os.path.dirname(SALIDA), exist_ok=True)
    texto = json.dumps(datos, ensure_ascii=False, separators=(",", ":"))
    with open(SALIDA, "w", encoding="utf-8") as f:
        f.write("// Archivo generado por programas/6_excel_a_tablero.py a partir de insumos/cifras-lupa.xlsx. No se edita a mano.\n")
        f.write("window.LUPA = " + texto + ";\n")
    # va aparte porque solo lo usa Cultura y Casas; así las demás páginas no cargan los contornos
    with open(os.path.join(os.path.dirname(SALIDA), "localidades.js"), "w", encoding="utf-8") as f:
        f.write("// Archivo generado por programas/6_excel_a_tablero.py a partir de originales/localidades.geojson. No se edita a mano.\n")
        f.write("window.LUPA_LOCALIDADES = " + json.dumps(contornos, ensure_ascii=False, separators=(",", ":")) + ";\n")
    cifras = sum(1 for i in indicadores.values() for t in i["v"].values() for v in t.values())
    print(f"Tablero actualizado: {SALIDA} | años: {', '.join(map(str, anios))} | indicadores: {len(indicadores)} | "
          f"cifras: {cifras} | UTIEM: {sum(len(v) for v in utiem.values())} | tamaño: {len(texto) / 1024:.0f} KB")


if __name__ == "__main__":
    main()
