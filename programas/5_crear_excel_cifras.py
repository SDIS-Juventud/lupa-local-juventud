"""Crea el Excel de cifras de la Lupa con las cifras de la Encuesta Multipropósito 2021 y 2025 que calcula el programa 4.

Qué hace: escribe insumos/cifras-lupa.xlsx, con una hoja por sección del tablero y una fila por cifra
    (Indicador, Territorio, Año, Valor, Personas, Casos, Fuente, Nota). Agrega la hoja Léeme con las instrucciones,
    las hojas de la pirámide por edad y sexo, de Embarazo en Bogotá y de UTIEM, y las listas de indicadores y
    territorios que usan las listas desplegables.
Por qué existe: el tablero sale de ese Excel, para que cualquiera pueda agregar un año
    nuevo sin tocar código. Este programa solo arma la primera versión.
Cómo se ejecuta: python programas/5_crear_excel_cifras.py, desde cualquier carpeta. Si el Excel ya existe no lo
    toca, porque pudo haberse completado a mano; con --reemplazar guarda primero una copia en historico/.
Datos de personas: para saber en qué localidad está cada UTIEM lee de la base de 2025 del programa 3 solo la
    localidad y la UTIEM, y solo cuenta registros.
"""

import os
import re
import shutil
import sys
from datetime import date

import numpy as np
import pandas as pd
import xlsxwriter

sys.stdout.reconfigure(encoding="utf-8")
AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)
from nombres_territorio import corregir_nombres  # noqa: E402
from catalogo_indicadores import (CATALOGO, EDADES, EMBARAZO, HOJAS, J14, LOCALIDADES, SEXOS,  # noqa: E402
                                  TERRITORIOS, UNIDADES)

SALIDA = os.path.join(RAIZ, "insumos", "cifras-lupa.xlsx")
ESTIMACIONES = os.path.join(RAIZ, "resultados", "estimaciones.csv")
BASE_2025 = os.path.join(RAIZ, "intermedias", "base_2025.parquet")
FUENTE = {2021: "Encuesta Multipropósito 2021", 2025: "Encuesta Multipropósito 2025"}
SIN_DATO = "Sin dato en la encuesta"
COLUMNAS = ["Indicador", "Territorio", "Año", "Valor", "Personas", "Casos", "Fuente", "Nota"]


def cargar_estimaciones():
    """Lee las cifras del programa 4 y deja una fila por cifra, con los dos años en columnas."""
    d = pd.read_csv(ESTIMACIONES, encoding="utf-8", keep_default_na=False, na_values=[""], dtype={"categoria": str})
    for c in ("categoria", "grupo", "territorio"):
        d[c] = d[c].fillna("").map(lambda t: re.sub(r"\s+", " ", str(t)).strip())
    d = corregir_nombres(d)
    # Embarazo de 10 a 14 años no se muestra.
    reservado = (d["tema"] == "Embarazo") & (d["grupo"] == "10 a 14 años")
    d.loc[reservado, ["n_casos", "total", "valor"]] = np.nan
    llave = ["tema", "tabla", "indicador", "categoria", "grupo", "territorio", "medida"]
    ancho = d.pivot(index=llave, columns="anio", values=["valor", "total", "universo", "n_universo", "n_casos"])
    ancho.columns = [f"{c}_{a}" for c, a in ancho.columns]
    ancho = ancho.reset_index()
    # Los promedios van con dos decimales y los porcentajes con uno.
    decimales = np.where(ancho["medida"] == "media", 2, 1)
    for a in (2021, 2025):
        ancho[f"v{a}"] = [round(x, n) if pd.notna(x) else np.nan for x, n in zip(ancho[f"valor_{a}"], decimales)]
        ancho[f"t{a}"] = ancho[f"total_{a}"].round(0)
    return ancho


def numero(x, decimales):
    if pd.isna(x):
        return None
    return int(round(float(x))) if decimales == 0 else round(float(x), decimales)


def casos_de(f, anio, medida, conteo=None):
    """Casos de la muestra detrás de la cifra: las personas encuestadas en esa situación (jóvenes pobres, por
    ejemplo). En los promedios y en el número de jóvenes en edad de trabajar son todas las personas encuestadas
    del grupo. El tablero pone * a las cifras con menos de 30 casos."""
    columna = "n_universo" if medida == "media" or conteo == "universo" else "n_casos"
    return numero(f[f"{columna}_{anio}"], 0)


def filas_indicadores(d):
    """Una fila por indicador, territorio y año, en el orden del catálogo."""
    hojas = {h: [] for h in HOJAS}
    for c in CATALOGO:
        o = c["origen"]
        dec = 2 if c["medida"] == "media" else 1
        for donde, terrs in (("bogota", ["Bogotá"]), ("localidades", TERRITORIOS[1:])):
            tabla, indicador, categoria, grupo = o[donde]
            m = (d["tema"] == o["tema"]) & (d["tabla"] == tabla) & (d["indicador"] == indicador) & \
                (d["categoria"] == categoria) & (d["grupo"] == grupo)
            sub = d[m & d["territorio"].isin(terrs)]
            assert sorted(sub["territorio"]) == sorted(terrs), f"{c['clave']} {donde}: {len(sub)} filas"
            for terr in terrs:
                f = sub[sub["territorio"] == terr].iloc[0]
                for anio in (2021, 2025):
                    if pd.isna(f[f"n_universo_{anio}"]):
                        continue  # sin muestra: la pregunta no existe ese año (participación y GAD-7 en 2021)
                    if o["conteo"] == "universo":
                        valor, personas = numero(f[f"universo_{anio}"], 0), None
                    elif o["conteo"] == "total":
                        valor, personas = numero(f[f"t{anio}"], 0), None
                    else:
                        valor, personas = numero(f[f"v{anio}"], dec), numero(f[f"t{anio}"], 0)
                    nota = SIN_DATO if valor is None else ""
                    casos = None if valor is None else casos_de(f, anio, c["medida"], o["conteo"])
                    hojas[c["hoja"]].append([c["nombre"], terr, anio, valor, personas, casos, FUENTE[anio], nota])
    return hojas


def filas_embarazo(d):
    filas = []
    for nombre, indicador, grupo in EMBARAZO:
        f = d[(d["tema"] == "Embarazo") & (d["tabla"] == "Mujeres") & (d["indicador"] == indicador) &
              (d["grupo"] == grupo) & (d["territorio"] == "Bogotá")]
        assert len(f) == 1
        f = f.iloc[0]
        for anio in (2021, 2025):
            valor = numero(f[f"v{anio}"], 1)
            filas.append([nombre, "Bogotá", anio, valor, numero(f[f"t{anio}"], 0),
                          None if valor is None else casos_de(f, anio, "porcentaje"), FUENTE[anio], ""])
    return filas


def filas_piramide(d):
    """Jóvenes por edad simple y sexo, en Bogotá y en cada localidad, para la pirámide de Características."""
    p = d[(d["tema"] == "Características generales") & (d["tabla"] == "Edad simple y sexo")]
    assert len(p) == len(TERRITORIOS) * len(EDADES) * len(SEXOS), f"Pirámide: {len(p)} filas calculadas"
    filas = []
    for terr in TERRITORIOS:
        for anio in (2021, 2025):
            for edad in EDADES:
                for sexo in SEXOS:
                    f = p[(p["territorio"] == terr) & (p["grupo"] == f"{edad} años") & (p["categoria"] == sexo)].iloc[0]
                    personas = numero(f[f"t{anio}"], 0)
                    casos = None if personas is None else casos_de(f, anio, "porcentaje")
                    filas.append([terr, anio, edad, sexo, personas, casos, FUENTE[anio], SIN_DATO if personas is None else ""])
    return filas


def filas_utiem(d):
    """UTIEM de 2025 con su localidad. Las que tienen muestra en dos localidades van una vez en cada una."""
    base = pd.read_parquet(BASE_2025, columns=["localidad", "utiem", "clase"])
    # Solo la zona urbana, que es la que tiene UTIEM y la que usan todas las cifras.
    base = base[(base["clase"] == 1) & base["utiem"].astype(str).str.isdigit()]
    cruce = base.groupby(["utiem", "localidad"]).size().reset_index(name="registros")
    cruce = cruce.sort_values(["utiem", "registros"], ascending=[True, False])
    localidades_de = {int(u): [LOCALIDADES[int(l)] for l in g["localidad"]] for u, g in cruce.groupby("utiem")}
    filas = []
    for ind in ("Pobreza monetaria", "Pobreza multidimensional"):
        u = d[(d["tema"] == "Pobreza") & (d["tabla"] == "Por UTIEM") & (d["indicador"] == ind) & (d["grupo"] == J14)]
        assert len(u) == 70
        for _, f in u.iterrows():
            codigo = int(f["territorio"][:3])
            for loc in localidades_de[codigo]:
                valor = numero(f["v2025"], 1)
                filas.append([f["territorio"], loc, 2025, ind, valor, numero(f["t2025"], 0),
                              None if valor is None else casos_de(f, 2025, "porcentaje"), FUENTE[2025],
                              SIN_DATO if valor is None else ""])
    filas.sort(key=lambda x: (x[1], x[3], x[0]))
    return filas


LEEME = [
    ("Cifras del tablero Lupa local de juventud", "titulo"),
    ("Este archivo tiene todas las cifras que muestra el tablero. El tablero no calcula nada: lo que esté aquí es lo que se ve.", ""),
    ("Todas las cifras son para Bogotá urbana; la zona rural (Sumapaz y áreas rurales de otras localidades) no está incluida. Es el mismo corte de las fichas de localidad de la Secretaría Distrital de Planeación y de los anexos del DANE.", ""),
    ("", ""),
    ("Cómo está organizado", "subtitulo"),
    ("Hay una hoja por sección del tablero (Características, Educación y empleo, Pobreza, Salud y Participación), más Pirámide, Embarazo en Bogotá y UTIEM.", ""),
    ("La hoja Pirámide tiene el número de jóvenes por edad simple (14 a 28 años) y sexo, en Bogotá y en cada localidad. Cada territorio lleva 30 filas por año, una por edad y sexo.", ""),
    ("Cada fila es una cifra: un indicador, en un territorio, en un año.", ""),
    ("Valor es el porcentaje (de 0 a 100), el promedio (de 0 a 10) o el número de personas, según la unidad del indicador (hoja Indicadores).", ""),
    ("Personas es el número de jóvenes en esa situación. En las tasas de mercado laboral es la fuerza de trabajo, los ocupados o los desocupados. En los indicadores de toda la población son personas de todas las edades, salvo en participación, que son de 10 años y más.", ""),
    ("Casos es el número de personas de la muestra detrás de la cifra: las encuestadas en esa situación (en los promedios, todas las que respondieron). Si es menor de 30, el tablero pone * junto a la cifra y la nota «Menos de 30 casos muestrales». Si Casos queda vacío, la cifra va sin *.", ""),
    ("Si Valor queda vacío, el tablero muestra «Sin dato».", ""),
    ("", ""),
    ("Cómo agregar un año", "subtitulo"),
    ("1. Copie las filas de un año que ya esté, péguelas al final de la misma hoja y cambie Año, Valor, Personas, Casos y Fuente.", ""),
    ("2. Use los nombres de Indicador y Territorio tal como salen en la lista desplegable. Un nombre distinto no se reconoce.", ""),
    ("3. Escriba los números sin puntos de miles. Los decimales con coma, como los muestra Excel.", ""),
    ("4. Guarde y corra: python programas/6_excel_a_tablero.py. El programa revisa el archivo, avisa en qué fila hay un problema y actualiza el tablero.", ""),
    ("", ""),
    ("Lo que el tablero calcula solo", "subtitulo"),
    ("La parte de los jóvenes de Bogotá que vive en cada localidad (jóvenes de la localidad sobre jóvenes de Bogotá), los jóvenes fuera de la fuerza de trabajo (en edad de trabajar menos fuerza de trabajo) y la pirámide en porcentaje (cada barra sobre el total de hombres y mujeres de la pirámide). No hace falta escribirlos.", ""),
    ("", ""),
    (f"Primera versión creada el {date.today().strftime('%d-%m-%Y')} con las cifras de la Encuesta Multipropósito 2021 y 2025.", "nota"),
]


def escribir(hojas, piramide, embarazo, utiem):
    libro = xlsxwriter.Workbook(SALIDA)
    libro.set_properties({"title": "Cifras Lupa local de juventud", "author": ""})
    base = {"font_name": "Figtree", "font_size": 10, "valign": "top"}
    f_tit = libro.add_format({**base, "bold": True, "font_size": 14})
    f_sub = libro.add_format({**base, "bold": True, "font_size": 11})
    f_nota = libro.add_format({**base, "font_color": "#83766c"})
    f_texto = libro.add_format({**base, "text_wrap": True})
    f_enc = libro.add_format({**base, "bold": True, "bg_color": "#f4f2ee", "bottom": 1, "bottom_color": "#d9d3cb"})
    f_celda = libro.add_format(base)

    lee = libro.add_worksheet("Léeme")
    lee.hide_gridlines(2)
    lee.set_column(0, 0, 140)
    for i, (t, tipo) in enumerate(LEEME):
        lee.write(i, 0, t, {"titulo": f_tit, "subtitulo": f_sub, "nota": f_nota}.get(tipo, f_texto))

    # Filas de la hoja Indicadores, que alimentan las listas desplegables. Se calculan antes de crear las hojas
    # de cifras, para saber el rango de cada lista; la hoja se escribe al final, después de las de cifras.
    filas_lista, rangos = [], {}
    for h in HOJAS + ["Embarazo Bogotá"]:
        inicio = len(filas_lista) + 2
        if h == "Embarazo Bogotá":
            entradas = [(n, "porcentaje", "Mujeres de cada edad", "") for n, _, _ in EMBARAZO]
        else:
            entradas = [(c["nombre"], c["medida"], c["quienes"], c["clave"]) for c in CATALOGO if c["hoja"] == h]
        for nombre, medida, quienes, clave in entradas:
            filas_lista.append([h, nombre, UNIDADES[medida], quienes, clave])
        rangos[h] = f"=Indicadores!$B${inicio}:$B${len(filas_lista) + 1}"
    rango_terr = f"=Territorios!$A$2:$A${len(TERRITORIOS) + 1}"

    def hoja_cifras(nombre, filas, columnas, lista_ind, anchos):
        hs = libro.add_worksheet(nombre)
        hs.write_row(0, 0, columnas, f_enc)
        for i, f in enumerate(filas, start=1):
            for j, v in enumerate(f):
                if v is None or v == "":
                    hs.write_blank(i, j, None, f_celda)
                else:
                    hs.write(i, j, v, f_celda)
        for j, a in enumerate(anchos):
            hs.set_column(j, j, a)
        hs.freeze_panes(1, 0)
        hs.autofilter(0, 0, max(len(filas), 1), len(columnas) - 1)
        # Validaciones hasta la fila 20.000, para que también apliquen a las filas que se agreguen.
        col = {c: j for j, c in enumerate(columnas)}
        if lista_ind:
            hs.data_validation(1, col[columnas[0]], 20000, col[columnas[0]], {"validate": "list", "source": lista_ind})
        if "Territorio" in col:
            hs.data_validation(1, col["Territorio"], 20000, col["Territorio"], {"validate": "list", "source": rango_terr})
        if "Localidad" in col:
            hs.data_validation(1, col["Localidad"], 20000, col["Localidad"], {"validate": "list", "source": rango_terr})
        hs.data_validation(1, col["Año"], 20000, col["Año"], {"validate": "integer", "criteria": "between",
                                                              "minimum": 2000, "maximum": 2100,
                                                              "error_message": "El año va con cuatro cifras, por ejemplo 2029."})
        if "Valor" in col:
            hs.data_validation(1, col["Valor"], 20000, col["Valor"], {"validate": "decimal", "criteria": ">=", "value": 0,
                                                                      "error_message": "El valor es un número mayor o igual a cero, sin puntos de miles."})
        if "Edad" in col:
            hs.data_validation(1, col["Edad"], 20000, col["Edad"], {"validate": "integer", "criteria": "between",
                                                                    "minimum": EDADES[0], "maximum": EDADES[-1],
                                                                    "error_message": "La edad va de 14 a 28 años."})
        if "Sexo" in col:
            hs.data_validation(1, col["Sexo"], 20000, col["Sexo"], {"validate": "list", "source": SEXOS})
        hs.data_validation(1, col["Personas"], 20000, col["Personas"], {"validate": "integer", "criteria": ">=", "value": 0,
                                                                        "error_message": "Personas es un número entero, sin puntos de miles."})
        hs.data_validation(1, col["Casos"], 20000, col["Casos"], {"validate": "integer", "criteria": ">=", "value": 0,
                                                                  "error_message": "Casos es un número entero, sin puntos de miles."})

    for h in HOJAS:
        hoja_cifras(h, hojas[h], COLUMNAS, rangos[h], [62, 26, 8, 10, 12, 8, 30, 30])
    hoja_cifras("Pirámide", piramide, ["Territorio", "Año", "Edad", "Sexo", "Personas", "Casos", "Fuente", "Nota"], None,
                [26, 8, 8, 12, 12, 8, 30, 30])
    hoja_cifras("Embarazo Bogotá", embarazo, COLUMNAS, rangos["Embarazo Bogotá"], [44, 12, 8, 10, 12, 8, 30, 30])
    hoja_cifras("UTIEM", utiem, ["UTIEM", "Localidad", "Año", "Indicador", "Valor", "Personas", "Casos", "Fuente", "Nota"],
                '"Pobreza monetaria,Pobreza multidimensional"', [60, 22, 8, 24, 10, 12, 8, 30, 30])
    # Las listas quedan al final, después de las hojas de cifras.
    listas = libro.add_worksheet("Indicadores")
    listas.write_row(0, 0, ["Hoja", "Indicador", "Unidad", "A quiénes cubre", "Clave (no cambiar)"], f_enc)
    for i, f in enumerate(filas_lista, start=1):
        listas.write_row(i, 0, f, f_celda)
    for j, a in enumerate([18, 70, 22, 70, 24]):
        listas.set_column(j, j, a)
    listas.freeze_panes(1, 0)
    terr = libro.add_worksheet("Territorios")
    terr.write(0, 0, "Territorio", f_enc)
    for i, t in enumerate(TERRITORIOS, start=1):
        terr.write(i, 0, t, f_celda)
    terr.set_column(0, 0, 30)
    libro.close()


def main():
    if os.path.exists(SALIDA):
        if "--reemplazar" not in sys.argv:
            print("El Excel ya existe y no se tocó:", SALIDA)
            print("Si de verdad se quiere rehacer desde las cifras del programa 4, correr con --reemplazar (guarda una copia antes).")
            return
        n = 1
        while os.path.exists(os.path.join(RAIZ, "historico", f"cifras-lupa_v{n}.xlsx")):
            n += 1
        shutil.copy2(SALIDA, os.path.join(RAIZ, "historico", f"cifras-lupa_v{n}.xlsx"))
        print(f"Copia guardada: historico/cifras-lupa_v{n}.xlsx")
    d = cargar_estimaciones()
    hojas, piramide, embarazo, utiem = filas_indicadores(d), filas_piramide(d), filas_embarazo(d), filas_utiem(d)
    os.makedirs(os.path.dirname(SALIDA), exist_ok=True)
    escribir(hojas, piramide, embarazo, utiem)
    print("Excel creado:", SALIDA)
    for h in HOJAS:
        print(f"  {h}: {len(hojas[h])} filas")
    print(f"  Pirámide: {len(piramide)} filas | Embarazo Bogotá: {len(embarazo)} filas | UTIEM: {len(utiem)} filas")


if __name__ == "__main__":
    main()
