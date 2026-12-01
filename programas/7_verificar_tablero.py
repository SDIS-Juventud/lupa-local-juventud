"""Verifica que el tablero muestre las mismas cifras de la Encuesta Multipropósito que calculó el programa 4, y las
mismas de las proyecciones de población de la SDP, leídas aquí del archivo original.

Qué hace: lee resultados/estimaciones.csv por su cuenta, sin pasar por la lectura que hace
    5_crear_excel_cifras.py, y compara cada cifra de docs/data/datos.js (lo que de verdad se ve en el tablero):
    valor, personas y casos de la muestra de cada indicador, territorio y año, la pirámide por edad y sexo,
    embarazo en Bogotá y pobreza por UTIEM. También recalcula lo derivado (parte de los jóvenes de Bogotá y fuera de la fuerza de
    trabajo) y revisa que las partes sumen el todo.
Por qué existe: las cifras pasan del programa 4 al Excel y del Excel al tablero. Si alguien edita el Excel
    y cambia una cifra, este programa lo detecta. Las cifras de años que no son de la
    Multipropósito (por ejemplo un año nuevo de otra fuente) no se pueden comparar aquí y solo se cuentan.
Cómo se ejecuta: python programas/7_verificar_tablero.py, desde cualquier carpeta, después de
    6_excel_a_tablero.py. Termina con error si encuentra una diferencia. Con --datos se revisa otro datos.js,
    por ejemplo uno de prueba.
"""

import argparse
import json
import os
import re
import sys
from datetime import date

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)
from nombres_territorio import corregir_nombres  # noqa: E402  (solo corrige nombres de territorios)
from catalogo_indicadores import ANIO_ENCUESTA, CATALOGO, EDADES, EMBARAZO, J14, LOCALIDADES, SEXOS, TERRITORIOS  # noqa: E402
import fuentes_casas  # noqa: E402
import fuentes_educacion  # noqa: E402
import fuentes_salud  # noqa: E402

ANIOS_MULTI = (ANIO_ENCUESTA,)
argumentos = argparse.ArgumentParser(description="Compara el tablero con las cifras calculadas.")
argumentos.add_argument("--datos", default=os.path.join(RAIZ, "docs", "data", "datos.js"))

with open(argumentos.parse_args().datos, encoding="utf-8") as f:
    texto = f.read()
datos = json.loads(texto[texto.index("{"):texto.rindex("}") + 1])

crudo = pd.read_csv(os.path.join(RAIZ, "resultados", "estimaciones.csv"), encoding="utf-8", keep_default_na=False,
                    na_values=[""], dtype={"categoria": str})
for c in ("categoria", "grupo", "territorio"):
    crudo[c] = crudo[c].fillna("").map(lambda t: re.sub(r"\s+", " ", str(t)).strip())
crudo = corregir_nombres(crudo)

diferencias = []
revisadas = 0


def buscar(tema, tabla, indicador, categoria, grupo, territorio, anio):
    f = crudo[(crudo["tema"] == tema) & (crudo["tabla"] == tabla) & (crudo["indicador"] == indicador) &
              (crudo["categoria"] == categoria) & (crudo["grupo"] == grupo) & (crudo["territorio"] == territorio) &
              (crudo["anio"] == anio)]
    assert len(f) <= 1, f"Hay {len(f)} filas calculadas para {tema} | {tabla} | {indicador} | {territorio} | {anio}"
    if len(f) == 0 or pd.isna(f.iloc[0]["n_universo"]):
        return None  # la pregunta no existe ese año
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
    if conteo == "total":
        t = redondo(fila["total"], 0)
        return t, t
    return redondo(fila["valor"], 2 if medida == "media" else 1), redondo(fila["total"], 0)


def casos_esperados(fila, medida, conteo=None):
    """Casos de la muestra como los escribe el programa 5: los encuestados en esa situación, o todos los del grupo en
    los promedios y en el número de jóvenes en edad de trabajar. Sin cifra no hay casos."""
    if pd.isna(fila["valor"]):
        return None
    return redondo(fila["n_universo"] if medida == "media" or conteo == "universo" else fila["n_casos"], 0)


def igual(a, b):
    if a is None or b is None:
        return a is None and b is None
    return abs(a - b) < 1e-9


def comparar(etiqueta, visto, debe):
    global revisadas
    revisadas += 1
    if not igual(visto, debe):
        diferencias.append(f"{etiqueta}: el tablero muestra {visto} y el cálculo da {debe}")


# 1. Indicadores de todas las secciones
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
            comparar(etiqueta + " (casos)", ind["n"].get(terr, {}).get(str(anio)), casos_esperados(fila, c["medida"], o["conteo"]))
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
        # Población en edad de trabajar menos los ocupados y los desocupados, cada uno redondeado como se muestra.
        f = fila_de("participacion_laboral", terr, anio)
        ocupados = redondo(fila_de("ocupacion", terr, anio)["total"], 0)
        desocupados = redondo(fila_de("desempleo", terr, anio)["total"], 0)
        comparar(f"Fuera de la fuerza de trabajo | {terr} | {anio}", I["fuera"]["v"].get(terr, {}).get(str(anio)),
                 redondo(f["universo"], 0) - ocupados - desocupados)

# 2b. Cajas del diagrama del mercado laboral, recalculadas desde el cálculo con las cifras redondeadas que se ven
A = datos.get("actividad", {})
for terr in TERRITORIOS:
    for anio in ANIOS_MULTI:
        a = A.get(terr, {}).get(str(anio))
        if a is None:
            diferencias.append(f"Actividad y estudio | {terr} | {anio}: falta en el tablero")
            continue
        c = {"pet": redondo(fila_de("pet", terr, anio)["universo"], 0),
             "ocupados": redondo(fila_de("ocupacion", terr, anio)["total"], 0),
             "informales": redondo(fila_de("informalidad", terr, anio)["total"], 0),
             "desocupados": redondo(fila_de("desempleo", terr, anio)["total"], 0)}
        for k in ("desocupados_estudian", "fuera_estudian"):
            c[k] = redondo(fila_de(k, terr, anio)["total"], 0)
        c["fuera"] = c["pet"] - c["ocupados"] - c["desocupados"]
        c["formales"] = c["ocupados"] - c["informales"]
        for grupo in ("desocupados", "fuera"):
            # Si todos estudian, el redondeo puede dejar 1 o 2 personas de más estudiando: el grupo queda todo
            # estudiando, igual que en el programa 6.
            if -2 <= c[grupo] - c[f"{grupo}_estudian"] < 0:
                c[f"{grupo}_estudian"] = c[grupo]
            c[f"{grupo}_no_estudian"] = c[grupo] - c[f"{grupo}_estudian"]
        c["noe"] = c["desocupados_no_estudian"] + c["fuera_no_estudian"]
        for k, v in c.items():
            comparar(f"Actividad y estudio | {terr} | {anio} | {k}", a.get(k), v)

# 3. Embarazo en Bogotá
for (nombre, indicador, grupo), e in zip(EMBARAZO, datos["embarazo"]):
    assert e["nombre"] == nombre
    for anio in ANIOS_MULTI:
        f = buscar("Embarazo", "Mujeres", indicador, "", grupo, "Bogotá", anio)
        v, t = esperado(f, "porcentaje")
        comparar(f"{nombre} | {anio} (valor)", e["v"].get(str(anio)), v)
        comparar(f"{nombre} | {anio} (personas)", e["t"].get(str(anio)), t)
        comparar(f"{nombre} | {anio} (casos)", e["n"].get(str(anio)), casos_esperados(f, "porcentaje"))

# 4. Pobreza por UTIEM (solo 2025)
utiem_calculo = crudo[(crudo["tema"] == "Pobreza") & (crudo["tabla"] == "Por UTIEM") & (crudo["grupo"] == J14) &
                    (crudo["anio"] == 2025)]
por_nombre = {(re.sub(r"^\d+\s+", "", r["territorio"]), r["indicador"]): r for _, r in utiem_calculo.iterrows()}
vistas = set()
for loc, lista in datos["utiem"].items():
    for u in lista:
        vistas.add(u["nombre"])
        for clave, indicador in (("monetaria", "Pobreza monetaria"), ("multidimensional", "Pobreza multidimensional")):
            v, t = esperado(por_nombre[(u["nombre"], indicador)], "porcentaje")
            fila = por_nombre[(u["nombre"], indicador)]
            visto = u[clave].get("2025", [None, None, None])
            comparar(f"UTIEM {u['nombre']} en {loc}, {indicador.lower()} (valor)", visto[0], v)
            comparar(f"UTIEM {u['nombre']} en {loc}, {indicador.lower()} (personas)", visto[1], t)
            comparar(f"UTIEM {u['nombre']} en {loc}, {indicador.lower()} (casos)", visto[2], casos_esperados(fila, "porcentaje"))
faltan_utiem = {n for n, _ in por_nombre} - vistas
if faltan_utiem:
    diferencias.append(f"UTIEM que no aparecen en ninguna localidad: {', '.join(sorted(faltan_utiem))}")

# 5. Pirámide por edad simple y sexo
P = datos.get("piramide", {})
for terr in TERRITORIOS:
    for anio in ANIOS_MULTI:
        barras = P.get(terr, {}).get(str(anio))
        if barras is None:
            diferencias.append(f"Pirámide | {terr} | {anio}: falta en el tablero")
            continue
        for sexo in SEXOS:
            for k, edad in enumerate(EDADES):
                f = buscar("Características generales", "Edad simple y sexo", "Jóvenes", sexo, f"{edad} años", terr, anio)
                comparar(f"Pirámide | {terr} | {anio} | {sexo} {edad} años", barras[sexo][k], redondo(f["total"], 0))
                casos_vistos = datos.get("piramide_casos", {}).get(terr, {}).get(str(anio), {}).get(sexo, [None] * len(EDADES))
                comparar(f"Pirámide | {terr} | {anio} | {sexo} {edad} años (casos)", casos_vistos[k],
                         None if pd.isna(f["total"]) else redondo(f["n_casos"], 0))
        # Pirámide en porcentaje: cada barra sobre el total de hombres y mujeres, recalculado desde el cálculo.
        celdas = {(s, e): redondo(buscar("Características generales", "Edad simple y sexo", "Jóvenes", s, f"{e} años", terr,
                                         anio)["total"], 0) for s in SEXOS for e in EDADES}
        total = sum(celdas.values())
        en_pct = datos.get("piramide_porcentaje", {}).get(terr, {}).get(str(anio))
        if en_pct is None:
            diferencias.append(f"Pirámide en porcentaje | {terr} | {anio}: falta en el tablero")
            continue
        for sexo in SEXOS:
            for k, edad in enumerate(EDADES):
                comparar(f"Pirámide en porcentaje | {terr} | {anio} | {sexo} {edad} años", en_pct[sexo][k],
                         round(100 * celdas[sexo, edad] / total, 1))

# 6. Sumas: las partes deben dar el todo, con margen por redondeo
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
        # Ocupados, desocupados y fuera de la fuerza de trabajo van juntos en la página: deben sumar exacto.
        cuadra(f"edad de trabajar {terr} {anio}", val("ocupacion", terr, anio, "t") + val("desempleo", terr, anio, "t") +
               val("fuera", terr, anio), val("pet", terr, anio), 0)
        # Cada sexo de la pirámide debe sumar los jóvenes de ese sexo del cálculo (15 edades redondeadas).
        for sexo in SEXOS:
            tabla = "Sexo" if terr == "Bogotá" else "Sexo por localidad"
            total_sexo = buscar("Características generales", tabla, "Jóvenes", sexo, "Total", terr, anio)
            barras = P.get(terr, {}).get(str(anio))
            if barras is not None and None not in barras[sexo]:
                cuadra(f"pirámide {sexo.lower()} {terr} {anio}", sum(barras[sexo]), redondo(total_sexo["total"], 0), 8)
        # La pirámide en porcentaje suma 100, con margen por redondear 30 barras a un decimal.
        en_pct = datos.get("piramide_porcentaje", {}).get(terr, {}).get(str(anio))
        if en_pct is not None:
            cuadra(f"pirámide en porcentaje {terr} {anio}", sum(en_pct["Hombres"]) + sum(en_pct["Mujeres"]), 100, 1.5)
        # Diagrama del mercado laboral: las cajas suman exacto, y NOE da casi lo mismo que el número de jóvenes del
        # indicador «No estudia y no se encuentra ocupado» (que se calcula aparte y se redondea aparte).
        a = A.get(terr, {}).get(str(anio))
        if a is not None:
            cuadra(f"diagrama edad de trabajar {terr} {anio}", a["ocupados"] + a["desocupados"] + a["fuera"], a["pet"], 0)
            cuadra(f"diagrama ocupados {terr} {anio}", a["formales"] + a["informales"], a["ocupados"], 0)
            for grupo in ("desocupados", "fuera"):
                cuadra(f"diagrama {grupo} {terr} {anio}", a[f"{grupo}_estudian"] + a[f"{grupo}_no_estudian"], a[grupo], 0)
            cuadra(f"diagrama NOE {terr} {anio}", a["noe"], val("no_estudia_no_trabaja", terr, anio, "t"), 3)
for anio in ANIOS_MULTI:
    locs = TERRITORIOS[1:]
    for sexo in SEXOS:
        cuadra(f"pirámide {sexo.lower()} por localidad {anio}", sum(sum(P[t][str(anio)][sexo]) for t in locs),
               sum(P["Bogotá"][str(anio)][sexo]), 150)
    cuadra(f"jóvenes por localidad {anio}", sum(val("jovenes", t, anio, "t") for t in locs), val("jovenes", "Bogotá", anio, "t"), 10)
    cuadra(f"parte de Bogotá {anio}", sum(val("parte_bogota", t, anio) for t in locs), 100, 0.5)
    cuadra(f"no estudia y no se encuentra ocupado por localidad {anio}",
           sum(val("no_estudia_no_trabaja", t, anio, "t") for t in locs), val("no_estudia_no_trabaja", "Bogotá", anio, "t"), 10)

# 7. Proyecciones de población de la SDP: cada localidad con cabecera y rural, Bogotá con las 20 localidades
sdp = pd.read_excel(os.path.join(RAIZ, "originales", "proyecciones-sdp",
                                 "202512_localidad_proyeccion_retroproyeccion_poblacion_2005_2035_ago25_0.xlsx"), header=5)
# las proyecciones traen varios años y la página muestra el del año en curso, que tiene que estar
ANIOS_SDP = sorted({int(a) for t in I["jovenes_sdp"]["v"].values() for a in t})
if date.today().year not in ANIOS_SDP:
    print(f"Ojo: las proyecciones del tablero no tienen {date.today().year}. Corra de nuevo los programas 5 a 7.")
sdp["territorio"] = pd.to_numeric(sdp["Código Localidad"]).map(LOCALIDADES)


def personas_sdp(terr, anio, columnas):
    filas = sdp[sdp["AÑO"] == anio]
    if terr != "Bogotá":
        filas = filas[filas["territorio"] == terr]
    return int(filas[columnas].to_numpy().sum())


def edades(desde, hasta, sexos=SEXOS):
    return [f"{s}_{e}" for s in sexos for e in range(desde, hasta + 1)]


P_SDP = datos.get("piramide_sdp", {})
for anio in ANIOS_SDP:
    jov_bogota = personas_sdp("Bogotá", anio, edades(14, 28))
    for terr in TERRITORIOS:
        jov = personas_sdp(terr, anio, edades(14, 28))
        esperadas = {"jovenes_sdp": (jov, personas_sdp(terr, anio, ["Total"])),
                     "mujeres_sdp": (personas_sdp(terr, anio, edades(14, 28, ["Mujeres"])), jov),
                     "edad_14_17_sdp": (personas_sdp(terr, anio, edades(14, 17)), jov),
                     "edad_18_22_sdp": (personas_sdp(terr, anio, edades(18, 22)), jov),
                     "edad_23_28_sdp": (personas_sdp(terr, anio, edades(23, 28)), jov)}
        for clave, (n, total) in esperadas.items():
            comparar(f"{clave} | {terr} | {anio} (valor)", val(clave, terr, anio), round(100 * n / total, 1))
            comparar(f"{clave} | {terr} | {anio} (personas)", val(clave, terr, anio, "t"), n)
        if terr != "Bogotá":
            comparar(f"parte_bogota_sdp | {terr} | {anio}", val("parte_bogota_sdp", terr, anio), round(100 * jov / jov_bogota, 1))
        barras = P_SDP.get(terr, {}).get(str(anio))
        if barras is None:
            diferencias.append(f"Pirámide de las proyecciones | {terr} | {anio}: falta en el tablero")
            continue
        en_pct = datos["piramide_sdp_porcentaje"][terr][str(anio)]
        for sexo in SEXOS:
            for k, edad in enumerate(EDADES):
                n = personas_sdp(terr, anio, [f"{sexo}_{edad}"])
                comparar(f"Pirámide de las proyecciones | {terr} | {anio} | {sexo} {edad} años", barras[sexo][k], n)
                comparar(f"Pirámide de las proyecciones en porcentaje | {terr} | {anio} | {sexo} {edad} años",
                         en_pct[sexo][k], round(100 * n / jov, 1))
        cuadra(f"etapas de las proyecciones {terr} {anio}",
               sum(val(k, terr, anio) for k in ("edad_14_17_sdp", "edad_18_22_sdp", "edad_23_28_sdp")), 100, 0.2)

# 8. Educación: tasas de media y Saber 11 de los boletines de la SED, leídas de nuevo de los PDF. Como la lectura es
# la misma del programa 5, además se revisa que aprobación, reprobación y deserción sumen 100 en cada sector
for clave, terr, anio, valor, personas, fuente in fuentes_educacion.leer():
    comparar(f"{clave} | {terr} | {anio}", val(clave, terr, anio), valor)
    if personas is not None:
        comparar(f"{clave} | {terr} | {anio} (evaluados)", val(clave, terr, anio, "t"), personas)
anio_media = max(int(a) for a in I["aprobacion_media_oficial"]["v"]["Bogotá"])
for terr in TERRITORIOS:
    for sector in ("oficial", "no_oficial"):
        tasas = [val(f"{t}_media_{sector}", terr, anio_media) for t in ("aprobacion", "reprobacion", "desercion")]
        if None not in tasas:
            cuadra(f"tasas de media {sector} {terr} {anio_media}", sum(tasas), 100, 0.2)

# 9. Salud con SaluData: conteos leídos de nuevo de los archivos y tasas con las proyecciones leídas aquí. Bogotá es
# el total de cada archivo, así que no puede ser menor que la suma de las localidades
conteos, anio_salud = fuentes_salud.leer(), fuentes_salud.ANIO
for clave in ("fecundidad_15_19", "fecundidad_10_14", "fecundidad_20_24", "fecundidad_25_29"):
    for terr in TERRITORIOS:
        tasa, n = conteos[clave][terr]
        comparar(f"{clave} | {terr} | {anio_salud}", val(clave, terr, anio_salud), tasa)
        comparar(f"{clave} | {terr} | {anio_salud} (nacimientos)", val(clave, terr, anio_salud, "t"), n)
    cuadra(f"nacimientos {clave}: Bogotá contra localidades", conteos[clave]["Bogotá"][1],
           sum(n for t, (_, n) in conteos[clave].items() if t != "Bogotá"), 20)
TASAS = {"mortalidad_15_29": ("muertes_15_29", 100000, edades(15, 29)),
         "intentos_suicidio": ("intentos_12_28", 10000, edades(12, 28)),
         "consumo_abusivo": ("consumo_abusivo", 10000, edades(12, 28))}
for clave, (conteo, por, columnas) in TASAS.items():
    for terr in TERRITORIOS:
        n = conteos[conteo][terr]
        comparar(f"{clave} | {terr} | {anio_salud}", val(clave, terr, anio_salud), round(por * n / personas_sdp(terr, anio_salud, columnas), 1))
        comparar(f"{clave} | {terr} | {anio_salud} (personas)", val(clave, terr, anio_salud, "t"), n)
for terr in TERRITORIOS:
    comparar(f"discapacidad_certificada | {terr}", val("discapacidad_certificada", terr, conteos["anio_discapacidad"]),
             conteos["discapacidad"][terr])
for conteo in ("muertes_15_29", "intentos_12_28", "consumo_abusivo", "discapacidad"):
    v = conteos[conteo]
    sumas += 1
    if v["Bogotá"] < sum(n for t, n in v.items() if t != "Bogotá"):
        diferencias.append(f"Suma {conteo}: las localidades suman más que Bogotá")

# 10. Casas de Juventud: las del tablero contra el directorio, por localidad, por nombre y por coordenadas
directorio = fuentes_casas.leer()
for terr in LOCALIDADES.values():
    comparar(f"Casas de Juventud | {terr}", sum(c["localidad"] == terr for c in datos["casas"]),
             sum(c["localidad"] == terr for c in directorio))
if sorted(c["nombre"] for c in datos["casas"]) != sorted(c["nombre"] for c in directorio):
    diferencias.append("Casas de Juventud: los nombres del tablero no son los del directorio")
sin_punto = [c["nombre"] for c in datos["casas"] if c["lat"] is None]
# el punto de cada Casa en el mapa de calles debe ser el del directorio, sin redondear
del_directorio = {c["nombre"]: (c["lat"], c["lon"]) for c in directorio}
for c in datos["casas"]:
    if c["lat"] is not None and (c["lat"], c["lon"]) != del_directorio.get(c["nombre"]):
        diferencias.append(f"Casas de Juventud: las coordenadas de {c['nombre']} no son las del directorio")
if sin_punto:
    print(f"Casas de Juventud sin punto en el mapa (coordenadas fuera de su localidad): {', '.join(sin_punto)}")

print(f"Cifras comparadas con el cálculo: {revisadas} | sumas revisadas: {sumas} | diferencias: {len(diferencias)}")
if otras_fuentes:
    print(f"Cifras de años que no son de la Multipropósito (no se comparan aquí): {otras_fuentes}")
for d in diferencias[:40]:
    print("  -", d)
if len(diferencias) > 40:
    print(f"  ... y {len(diferencias) - 40} más")
if diferencias:
    sys.exit("Hay diferencias: revisar el Excel antes de mostrar el tablero.")
print("El tablero coincide con las cifras calculadas.")
