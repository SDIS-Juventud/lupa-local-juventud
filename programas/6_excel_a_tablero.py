"""Pasa las cifras del Excel al tablero Lupa local de juventud.

Qué hace: lee insumos/cifras-lupa.xlsx, revisa cada fila (nombres de indicador y territorio, año, números en
    rango, filas repetidas y que las partes sumen el todo), calcula lo derivado y escribe docs/data/datos.js. También
    arma el mapa de localidades a partir de originales/localidades.geojson.
Por qué existe: el tablero solo muestra lo que está en el Excel. Si alguien agrega un año, este
    programa revisa lo que se escribió antes de que llegue al tablero.
Cómo se ejecuta: python programas/6_excel_a_tablero.py, desde cualquier carpeta. Si encuentra un problema dice
    en qué hoja y fila está, y no cambia el tablero. Para probar con una copia del Excel sin tocar el tablero:
    python programas/6_excel_a_tablero.py --excel copia.xlsx --salida prueba/datos.js
Lo que calcula: la parte de los jóvenes de Bogotá en cada territorio (jóvenes del territorio sobre jóvenes de
    Bogotá) y los jóvenes fuera de la fuerza de trabajo (en edad de trabajar menos fuerza de trabajo).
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
from catalogo_indicadores import CATALOGO, EMBARAZO, HOJAS, LOCALIDADES, POR_NOMBRE, TERRITORIOS  # noqa: E402

argumentos = argparse.ArgumentParser(description="Pasa las cifras del Excel al tablero.")
argumentos.add_argument("--excel", default=os.path.join(RAIZ, "insumos", "cifras-lupa.xlsx"))
argumentos.add_argument("--salida", default=os.path.join(RAIZ, "docs", "data", "datos.js"))
ARG = argumentos.parse_args()
EXCEL, SALIDA = ARG.excel, ARG.salida
GEOJSON = os.path.join(RAIZ, "originales", "localidades.geojson")
TOPE = {"porcentaje": 100, "media": 10, "personas": None}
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
    indicadores = {c["clave"]: {"nombre": c["nombre"], "medida": c["medida"], "v": {}, "t": {}} for c in CATALOGO}
    for hoja in HOJAS:
        d = leer(hoja, ["Indicador", "Territorio", "Año", "Valor", "Personas"])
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
            valor = como_numero(hoja, fila, "Valor", f["Valor"], entero=c["medida"] == "personas", tope=TOPE[c["medida"]])
            personas = como_numero(hoja, fila, "Personas", f["Personas"], entero=True)
            ind = indicadores[c["clave"]]
            ind["v"].setdefault(f["Territorio"], {})[anio] = valor
            ind["t"].setdefault(f["Territorio"], {})[anio] = personas if c["medida"] != "personas" else valor
    return indicadores


def derivar(ind):
    """Parte de los jóvenes de Bogotá y jóvenes fuera de la fuerza de trabajo."""
    jov = ind["jovenes"]["t"]
    parte = {}
    for terr in TERRITORIOS[1:]:
        for anio, p in jov.get(terr, {}).items():
            total = jov.get("Bogotá", {}).get(anio)
            if p is not None and total:
                parte.setdefault(terr, {})[anio] = round(100 * p / total, 1)
    ind["parte_bogota"] = {"nombre": "Parte de los jóvenes de Bogotá", "medida": "porcentaje", "v": parte, "t": {}}
    fuera = {}
    for terr, anios in ind["pet"]["v"].items():
        for anio, pet in anios.items():
            fuerza = ind["participacion_laboral"]["t"].get(terr, {}).get(anio)
            if pet is not None and fuerza is not None:
                fuera.setdefault(terr, {})[anio] = pet - fuerza
    ind["fuera"] = {"nombre": "Fuera de la fuerza de trabajo", "medida": "personas", "v": fuera, "t": fuera}


def revisar_sumas(ind):
    """Las partes deben sumar el todo. Si no, casi siempre es una cifra mal copiada."""
    grupos = [("Por edad", ["edad_14_17", "edad_18_22", "edad_23_28"], 100, 0.3),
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


def leer_embarazo():
    nombres = [n for n, _, _ in EMBARAZO]
    salida = {n: {"nombre": n, "v": {}, "t": {}} for n in nombres}
    d = leer("Embarazo Bogotá", ["Indicador", "Territorio", "Año", "Valor", "Personas"])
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
    return [salida[n] for n in nombres]


def leer_utiem():
    d = leer("UTIEM", ["UTIEM", "Localidad", "Año", "Indicador", "Valor", "Personas"])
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
        it[claves[f["Indicador"]]][anio] = [como_numero("UTIEM", fila, "Valor", f["Valor"], tope=100),
                                            como_numero("UTIEM", fila, "Personas", f["Personas"], entero=True)]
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


def mapas():
    """El mapa en SVG de las 19 localidades urbanas. Sumapaz no va, porque las cifras son de Bogotá urbana.
    El geojson trae los nombres mal codificados, por eso se une por el código de localidad."""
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
    return vistas


def main():
    indicadores = leer_indicadores()
    embarazo = leer_embarazo()
    utiem = leer_utiem()
    if not problemas:
        derivar(indicadores)
        revisar_sumas(indicadores)
    if problemas:
        print(f"El Excel tiene {len(problemas)} problema(s). El tablero no se cambió.")
        for p in problemas[:40]:
            print("  -", p)
        if len(problemas) > 40:
            print(f"  ... y {len(problemas) - 40} más")
        sys.exit(1)
    anios = sorted({a for i in indicadores.values() for t in i["v"].values() for a in t})
    datos = {"generado": date.today().isoformat(), "anios": anios, "territorios": TERRITORIOS,
             "indicadores": indicadores, "embarazo": embarazo, "utiem": utiem, "mapa": mapas()}
    os.makedirs(os.path.dirname(SALIDA), exist_ok=True)
    texto = json.dumps(datos, ensure_ascii=False, separators=(",", ":"))
    with open(SALIDA, "w", encoding="utf-8") as f:
        f.write("// Archivo generado por programas/6_excel_a_tablero.py a partir de insumos/cifras-lupa.xlsx. No se edita a mano.\n")
        f.write("window.LUPA = " + texto + ";\n")
    cifras = sum(1 for i in indicadores.values() for t in i["v"].values() for v in t.values())
    print(f"Tablero actualizado: {SALIDA} | años: {', '.join(map(str, anios))} | indicadores: {len(indicadores)} | "
          f"cifras: {cifras} | UTIEM: {sum(len(v) for v in utiem.values())} | tamaño: {len(texto) / 1024:.0f} KB")


if __name__ == "__main__":
    main()
