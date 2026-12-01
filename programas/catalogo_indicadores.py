"""Catálogo de indicadores del tablero Lupa local de juventud.

Qué es: la lista única de indicadores, con el nombre que se ve en el Excel y en el tablero, la hoja del Excel
    donde va, la unidad, a quiénes cubre y de dónde sale en los resultados de la Encuesta Multipropósito.
Por qué existe: los tres programas usan los mismos nombres. Si un nombre cambia aquí, cambia en el Excel
    nuevo, en la validación y en el tablero; así no quedan nombres distintos para la misma cifra.
Cómo se usa: lo importan 5_crear_excel_cifras.py, 6_excel_a_tablero.py y 7_verificar_tablero.py.
    No se ejecuta solo. Para agregar un indicador nuevo hay que agregarlo aquí y en el js/ de su sección.
"""

J14, J15 = "Jóvenes de 14 a 28 años", "Jóvenes de 15 a 28 años"
TOTAL = "Total de la población"
TOTAL10 = "Total de la población de 10 años y más"

# Una hoja del Excel por sección del tablero, en el orden de las pestañas.
HOJAS = ["Características", "Educación", "Mercado laboral", "Pobreza", "Salud", "Participación", "Cultura y Casas"]

LOCALIDADES = {1: "Usaquén", 2: "Chapinero", 3: "Santa Fe", 4: "San Cristóbal", 5: "Usme", 6: "Tunjuelito",
               7: "Bosa", 8: "Kennedy", 9: "Fontibón", 10: "Engativá", 11: "Suba", 12: "Barrios Unidos",
               13: "Teusaquillo", 14: "Los Mártires", 15: "Antonio Nariño", 16: "Puente Aranda",
               17: "La Candelaria", 18: "Rafael Uribe Uribe", 19: "Ciudad Bolívar"}
# Las cifras son de Bogotá urbana, como las fichas de localidad de la SDP y los anexos del DANE.
# Sumapaz y la zona rural de las demás localidades no están incluidas.
TERRITORIOS = ["Bogotá"] + sorted(LOCALIDADES.values())

# La Lupa muestra siempre lo más reciente de cada fuente; esta es la Multipropósito más reciente
ANIO_ENCUESTA = 2025

UNIDADES = {"porcentaje": "Porcentaje (0 a 100)", "media": "Promedio (0 a 10)", "personas": "Número de personas",
            "puntaje": "Puntaje (0 a 500)", "por_mil": "Por cada 1.000", "por_10mil": "Por cada 10.000",
            "por_100mil": "Por cada 100.000", "numero": "Número"}


def ind(clave, hoja, nombre, medida, quienes, tema, tabla_loc, tabla_bog, indicador, categoria="", grupo_loc=None,
        grupo_bog=None, indicador_bog=None, categoria_bog=None, conteo=None):
    """Una entrada del catálogo. conteo='universo' toma el universo de la cifra (población en edad de trabajar) y
    conteo='total' toma el número de personas que cumplen la condición (jóvenes informales que estudian)."""
    return {"clave": clave, "hoja": hoja, "nombre": nombre, "medida": medida, "quienes": quienes,
            "origen": {"tema": tema, "conteo": conteo,
                       "localidades": [tabla_loc, indicador, categoria, grupo_loc],
                       "bogota": [tabla_bog, indicador_bog or indicador,
                                  categoria if categoria_bog is None else categoria_bog, grupo_bog]}}


C, E, ML, PO, S, P, CU = HOJAS
CATALOGO = [
    # Características de los jóvenes
    ind("jovenes", C, "Jóvenes en la población", "porcentaje", "Personas de 14 a 28 años, sobre toda la población",
        "Características generales", "Localidad", "Población", "Jóvenes", "", "Total", "Total",
        indicador_bog="Jóvenes de 14 a 28 años"),
    ind("mujeres", C, "Mujeres jóvenes", "porcentaje", "Sobre los jóvenes de 14 a 28 años", "Características generales",
        "Sexo por localidad", "Sexo", "Jóvenes", "Mujeres", "Total", "Total"),
    ind("edad_14_17", C, "Jóvenes de 14 a 17 años", "porcentaje", "Sobre los jóvenes de 14 a 28 años",
        "Características generales", "Edad por localidad", "Edad", "Jóvenes", "14 a 17 años", "Total", "Total"),
    ind("edad_18_22", C, "Jóvenes de 18 a 22 años", "porcentaje", "Sobre los jóvenes de 14 a 28 años",
        "Características generales", "Edad por localidad", "Edad", "Jóvenes", "18 a 22 años", "Total", "Total"),
    ind("edad_23_28", C, "Jóvenes de 23 a 28 años", "porcentaje", "Sobre los jóvenes de 14 a 28 años",
        "Características generales", "Edad por localidad", "Edad", "Jóvenes", "23 a 28 años", "Total", "Total"),
    # Enfoque diferencial. Raizal, palenquero y Rrom van juntos porque son muy pocos en la muestra.
    ind("etnico_indigena", C, "Se reconoce como indígena", "porcentaje", "Jóvenes de 14 a 28 años", "Enfoque diferencial",
        "Por localidad", "Por grupo", "Se reconoce como indígena", "", J14, J14),
    ind("etnico_negro", C, "Se reconoce como negro, mulato, afrodescendiente o afrocolombiano", "porcentaje",
        "Jóvenes de 14 a 28 años", "Enfoque diferencial", "Por localidad", "Por grupo",
        "Se reconoce como negro, mulato, afrodescendiente o afrocolombiano", "", J14, J14),
    ind("etnico_otro", C, "Se reconoce como raizal, palenquero o Rrom", "porcentaje", "Jóvenes de 14 a 28 años",
        "Enfoque diferencial", "Por localidad", "Por grupo", "Se reconoce como raizal, palenquero o Rrom", "", J14, J14),
    ind("discapacidad", C, "Tiene discapacidad", "porcentaje",
        "Jóvenes de 14 a 28 años que no pueden hacer o hacen con mucha dificultad al menos una de ocho actividades diarias",
        "Enfoque diferencial", "Por localidad", "Por grupo", "Tiene discapacidad", "", J14, J14),
    ind("orientacion_diversa", C, "Se reconoce como homosexual o bisexual", "porcentaje",
        "Jóvenes de 18 a 28 años; la pregunta se hace desde los 18", "Enfoque diferencial", "Por localidad", "Por grupo",
        "Se reconoce como homosexual o bisexual", "", "18 a 28 años", "18 a 28 años"),

    # Pobreza
    ind("pobreza_monetaria", PO, "Pobreza monetaria", "porcentaje", "Jóvenes de 14 a 28 años en hogares pobres",
        "Pobreza", "Por localidad", "Por grupo", "Pobreza monetaria", "", J14, J14),
    ind("pobreza_multidimensional", PO, "Pobreza multidimensional", "porcentaje", "Jóvenes de 14 a 28 años en hogares pobres",
        "Pobreza", "Por localidad", "Por grupo", "Pobreza multidimensional", "", J14, J14),
    # Toda la población, de todas las edades, para comparar con los jóvenes
    ind("pobreza_monetaria_total", PO, "Pobreza monetaria, toda la población", "porcentaje",
        "Personas de todas las edades en hogares pobres", "Pobreza", "Por localidad", "Por grupo", "Pobreza monetaria", "",
        TOTAL, TOTAL),
    ind("pobreza_multidimensional_total", PO, "Pobreza multidimensional, toda la población", "porcentaje",
        "Personas de todas las edades en hogares pobres", "Pobreza", "Por localidad", "Por grupo", "Pobreza multidimensional", "",
        TOTAL, TOTAL),

    # Educación
    ind("estudia", E, "Estudia actualmente", "porcentaje", "Jóvenes de 14 a 28 años", "Nivel educativo", "Por localidad",
        "Asistencia", "Estudia actualmente", "", J14, J14),
    ind("nivel_secundaria", E, "Nivel educativo: hasta básica secundaria", "porcentaje", "Jóvenes de 18 a 28 años",
        "Nivel educativo", "Por localidad", "Nivel resumido", "Nivel educativo", "Hasta básica secundaria", "18 a 28 años", "18 a 28 años"),
    ind("nivel_media", E, "Nivel educativo: media", "porcentaje", "Jóvenes de 18 a 28 años",
        "Nivel educativo", "Por localidad", "Nivel resumido", "Nivel educativo", "Media", "18 a 28 años", "18 a 28 años"),
    ind("nivel_tecnico", E, "Nivel educativo: técnico o tecnológico", "porcentaje", "Jóvenes de 18 a 28 años",
        "Nivel educativo", "Por localidad", "Nivel resumido", "Nivel educativo", "Técnico o tecnológico", "18 a 28 años", "18 a 28 años"),
    ind("nivel_universitario", E, "Nivel educativo: universitario o posgrado", "porcentaje", "Jóvenes de 18 a 28 años",
        "Nivel educativo", "Por localidad", "Nivel resumido", "Nivel educativo", "Universitario o posgrado", "18 a 28 años", "18 a 28 años"),
    ind("nivel_superior", E, "Cursan o cursaron educación superior", "porcentaje",
        "Jóvenes de 18 a 28 años que estudian hoy técnico, tecnológico, universidad o posgrado, o que llegaron a ese nivel aunque no lo hayan terminado",
        "Nivel educativo", "Por localidad", "Nivel resumido", "Nivel educativo", "Educación superior", "18 a 28 años", "18 a 28 años"),
    # Mercado laboral
    ind("pet", ML, "Jóvenes en edad de trabajar", "personas", "Jóvenes de 15 a 28 años", "Mercado laboral", "Por localidad",
        "Indicadores", "Tasa de participación", "", J15, J15, conteo="universo"),
    ind("participacion_laboral", ML, "Tasa de participación", "porcentaje",
        "Sobre los jóvenes en edad de trabajar; Personas es la fuerza de trabajo", "Mercado laboral", "Por localidad",
        "Indicadores", "Tasa de participación", "", J15, J15),
    ind("ocupacion", ML, "Tasa de ocupación", "porcentaje", "Sobre los jóvenes en edad de trabajar; Personas son los ocupados",
        "Mercado laboral", "Por localidad", "Indicadores", "Tasa de ocupación", "", J15, J15),
    ind("desempleo", ML, "Tasa de desempleo", "porcentaje", "Sobre la fuerza de trabajo; Personas son los desocupados",
        "Mercado laboral", "Por localidad", "Indicadores", "Tasa de desempleo", "", J15, J15),
    ind("informalidad", ML, "Informalidad", "porcentaje", "Sobre los ocupados de 15 a 28 años", "Mercado laboral",
        "Por localidad", "Indicadores", "Ocupados informales", "", J15, J15),
    ind("no_estudia_no_trabaja", ML, "No estudia y no se encuentra ocupado", "porcentaje", "Jóvenes de 15 a 28 años, incluye a quienes buscan empleo",
        "No estudia y no se encuentra ocupado", "Por localidad", "Por grupo", "No estudia y no se encuentra ocupado", "", "15 a 28 años", "15 a 28 años"),
    # Actividad y estudio, para el diagrama del mercado laboral. Son números de personas (conteo="total"). Los que no
    # estudian no van en el Excel: el programa 6 los calcula como diferencia, para que las cajas sumen exacto.
    ind("desocupados_estudian", ML, "Desocupados que estudian", "personas", "Jóvenes de 15 a 28 años desocupados que estudian",
        "Mercado laboral", "Actividad y estudio", "Actividad y estudio", "Desocupados que estudian", "", J15, J15, conteo="total"),
    ind("fuera_estudian", ML, "Fuera de la fuerza de trabajo que estudian", "personas",
        "Jóvenes de 15 a 28 años fuera de la fuerza de trabajo que estudian", "Mercado laboral", "Actividad y estudio",
        "Actividad y estudio", "Fuera de la fuerza de trabajo que estudian", "", J15, J15, conteo="total"),
    # Salud
    ind("diagnostico", S, "Diagnóstico de enfermedad mental o del comportamiento", "porcentaje",
        "Jóvenes de 15 a 28 años con diagnóstico que hoy les causa malestar o exige tratamiento", "Salud mental",
        "Por localidad", "Diagnóstico", "Le han diagnosticado una enfermedad mental o del comportamiento", "", J15, J15),
    ind("satisfaccion", S, "Satisfacción con la vida", "media", "Jóvenes de 15 a 28 años", "Salud mental", "Por localidad",
        "Escalas", "Satisfacción con la vida (0 a 10)", "", J15, J15),
    ind("felicidad", S, "Qué tan feliz se sintió ayer", "media", "Jóvenes de 15 a 28 años", "Salud mental", "Por localidad",
        "Escalas", "Qué tan feliz se sintió ayer (0 a 10)", "", J15, J15),
    ind("preocupacion", S, "Qué tan preocupado se sintió ayer", "media", "Jóvenes de 15 a 28 años", "Salud mental",
        "Por localidad", "Escalas", "Qué tan preocupado se sintió ayer (0 a 10)", "", J15, J15),
] + [
    ind(clave, S, f"Ansiedad (GAD-7): {cat.lower()}", "porcentaje", "Jóvenes de 15 a 28 años", "Salud mental",
        "GAD-7 por localidad", "GAD-7", "Síntomas de ansiedad (GAD-7)", cat, J15, J15)
    for clave, cat in (("gad_sin", "Sin síntomas"), ("gad_leves", "Síntomas leves"), ("gad_moderados", "Síntomas moderados"),
                       ("gad_severos", "Síntomas severos"), ("gad_moderados_severos", "Moderados o severos"))
] + [
    ind("hogar_spa", S, "Hogar donde el consumo de SPA es un problema", "porcentaje", "Jóvenes de 14 a 28 años; pregunta del hogar",
        "SPA", "Hogar por localidad", "Hogar", "Vive en un hogar que declara como problema el consumo de SPA", "", J14, J14),
    ind("hogar_alcohol", S, "Hogar donde el consumo de alcohol es un problema", "porcentaje", "Jóvenes de 14 a 28 años; pregunta del hogar",
        "SPA", "Hogar por localidad", "Hogar", "Vive en un hogar que declara como problema el consumo de alcohol", "", J14, J14),
    ind("cigarrillo", S, "Fumó cigarrillo en los últimos 30 días", "porcentaje", "Jóvenes de 14 a 28 años", "SPA",
        "Cigarrillo por localidad", "Cigarrillo", "Fumó cigarrillo en los últimos 30 días", "", J14, J14),
    ind("cigarrillo_diario", S, "Fumó todos los días", "porcentaje", "Jóvenes de 14 a 28 años", "SPA",
        "Cigarrillo por localidad", "Cigarrillo", "Fumó todos los días", "", J14, J14),

    # Participación
    ind("ha_participado", P, "Ha participado en espacios promovidos por la administración", "porcentaje", "Jóvenes de 14 a 28 años",
        "Participación", "NPCJP13_1 por localidad", "NPCJP13_1", "Ha participado en espacios promovidos por la administración", "", J14, J14),
    # Toda la población a la que se le hace la pregunta, para comparar con los jóvenes
    ind("ha_participado_total", P, "Ha participado en espacios promovidos por la administración, toda la población", "porcentaje",
        "Personas de 10 años y más; la pregunta se hace desde los 10 años", "Participación", "NPCJP13_1 por localidad", "NPCJP13_1",
        "Ha participado en espacios promovidos por la administración", "", TOTAL10, TOTAL10),
] + [
    ind(f"opinion_{codigo[-1]}", P, f"De acuerdo: {texto[0].lower()}{texto[1:]}", "porcentaje",
        "Jóvenes de 14 a 28 años que responden 4 o 5 en una escala de 1 a 5", "Participación", f"{codigo} por localidad",
        codigo, texto, "De acuerdo (4 y 5)", J14, J14)
    for codigo, texto in (("NPCJP12_1", "La gente se queja de los problemas de la ciudad, pero no participa en su solución"),
                          ("NPCJP12_2", "Las opiniones de la ciudadanía son más escuchadas hoy que antes"),
                          ("NPCJP12_3", "La única posibilidad de influir en las políticas es siendo amigo de un político"),
                          ("NPCJP12_4", "Hay muchos espacios de participación, pero es difícil incidir en las decisiones"))
] + [
    ind(f"razon_{k}", P, f"No participa: {cat[0].lower()}{cat[1:]}", "porcentaje",
        "Jóvenes de 14 a 28 años que no han participado; razón principal", "Participación", "NPCJP13A_1 por localidad",
        "NPCJP13A_1", "Razón principal para no participar", cat, J14, J14)
    for k, cat in enumerate(("Porque no los conoce", "Por falta de tiempo", "No le interesa o no le ve utilidad",
                             "Porque no sabe cómo participar", "Implican muchos trámites y procedimientos", "Otra razón",
                             "Porque no le genera confianza", "Por falta de condiciones de seguridad",
                             "Es difícil llegar o conectarse"), start=1)
] + [
    # Cultura y deporte: tiempo libre en los últimos 30 días y frecuencia de deporte o actividad física
    ind(clave, CU, texto, "porcentaje", quienes, "Cultura y deporte", "Por localidad", "Cultura y deporte", texto, "", J14, J14)
    for clave, texto, quienes in (
        ("cultura_alguna", "Hizo al menos una actividad cultural en los últimos 30 días",
         "Jóvenes de 14 a 28 años que fueron a teatro, danza o música en vivo, a exposiciones de arte o museos, a bibliotecas o a cine, o leyeron libros"),
        ("cultura_espectaculos", "Fue a teatro, danza o música en vivo en los últimos 30 días", J14),
        ("cultura_museos", "Fue a exposiciones de arte o museos en los últimos 30 días", J14),
        ("cultura_bibliotecas", "Fue a bibliotecas en los últimos 30 días", J14),
        ("cultura_cine", "Fue a cine en los últimos 30 días", J14),
        ("cultura_libros", "Leyó libros en los últimos 30 días", J14),
        ("deporte_semanal", "Hizo deporte o actividad física al menos una vez por semana",
         "Jóvenes de 14 a 28 años que practicaron deporte o hicieron actividad física 30 minutos o más, una vez por semana o más"))
]

# Pirámide de Características: jóvenes por edad simple y sexo. Las personas intersexuales no van en la pirámide
# porque son muy pocas en la muestra; sí están en el total de jóvenes y en las etapas.
EDADES = list(range(14, 29))
SEXOS = ["Hombres", "Mujeres"]

# Embarazo: solo Bogotá, porque por localidad hay muy pocos casos en la muestra.
EMBARAZO = [("Ha estado embarazada, 15 a 19 años", "Ha estado embarazada", "15 a 19 años"),
            ("Ha estado embarazada, 14 a 17 años", "Ha estado embarazada", "14 a 17 años"),
            ("Está embarazada actualmente, 15 a 19 años", "Está embarazada actualmente", "15 a 19 años")]

# Población de Características con las proyecciones de la SDP, que es lo que muestra el tablero
# mismas cifras con _sdp en la clave; van con la zona rural y Bogotá incluye Sumapaz
HOJA_SDP = "Características (proyecciones)"
CATALOGO_SDP = [{"clave": c["clave"] + "_sdp", "hoja": HOJA_SDP, "nombre": c["nombre"], "medida": c["medida"],
                 "quienes": c["quienes"]}
                for c in CATALOGO if c["clave"] in ("jovenes", "mujeres", "edad_14_17", "edad_18_22", "edad_23_28")]

# Colegios de la localidad, de los boletines de la SED; las lee fuentes_educacion.py
# son cifras de los colegios que quedan en la localidad, no de los jóvenes que viven en ella
# en las tasas la SED llama no oficiales a los privados; en Saber 11 los oficiales son solo los distritales
HOJA_SED = "Educación (SED)"
_MEDIA = "Estudiantes de educación media de los colegios {} que quedan en la localidad, jornada diurna"
CATALOGO_SED = [{"clave": f"{tasa}_media_{sector}", "hoja": HOJA_SED, "medida": "porcentaje",
                 "nombre": f"Tasa de {nombre} en media, colegios {texto}", "quienes": _MEDIA.format(texto)}
                for sector, texto in (("oficial", "oficiales"), ("no_oficial", "privados"))
                for tasa, nombre in (("aprobacion", "aprobación"), ("reprobacion", "reprobación"), ("desercion", "deserción"))] + [
    {"clave": "saber11_oficial", "hoja": HOJA_SED, "medida": "puntaje", "nombre": "Puntaje global en Saber 11, colegios distritales",
     "quienes": "Evaluados de los colegios distritales que quedan en la localidad; Personas es el número de evaluados"},
    {"clave": "saber11_privado", "hoja": HOJA_SED, "medida": "puntaje", "nombre": "Puntaje global en Saber 11, colegios privados",
     "quienes": "Evaluados de los colegios privados que quedan en la localidad; Personas es el número de evaluados"},
]

# Salud con los archivos de SaluData; los lee fuentes_salud.py. Las tasas van sobre las proyecciones del mismo año
HOJA_SALUD = "Salud (SaluData)"
CATALOGO_SALUD = [
    {"clave": "fecundidad_15_19", "hoja": HOJA_SALUD, "medida": "por_mil", "nombre": "Tasa de fecundidad de 15 a 19 años",
     "quienes": "Nacidos vivos de madres de 15 a 19 años por cada 1.000 mujeres de esa edad, como la publica SaluData; Personas son los nacidos vivos"},
    {"clave": "fecundidad_10_14", "hoja": HOJA_SALUD, "medida": "por_mil", "nombre": "Tasa de fecundidad de 10 a 14 años",
     "quienes": "Nacidos vivos de madres de 10 a 14 años por cada 1.000 mujeres de esa edad, como la publica SaluData; Personas son los nacidos vivos"},
    {"clave": "fecundidad_20_24", "hoja": HOJA_SALUD, "medida": "por_mil", "nombre": "Tasa de fecundidad de 20 a 24 años",
     "quienes": "Nacidos vivos de madres de 20 a 24 años por cada 1.000 mujeres de esa edad, como la publica SaluData; Personas son los nacidos vivos"},
    {"clave": "fecundidad_25_29", "hoja": HOJA_SALUD, "medida": "por_mil", "nombre": "Tasa de fecundidad de 25 a 29 años",
     "quienes": "Nacidos vivos de madres de 25 a 29 años por cada 1.000 mujeres de esa edad, como la publica SaluData; Personas son los nacidos vivos"},
    {"clave": "mortalidad_15_29", "hoja": HOJA_SALUD, "medida": "por_100mil", "nombre": "Tasa de mortalidad de 15 a 29 años",
     "quienes": "Muertes de residentes de 15 a 29 años por cada 100.000 personas de esa edad; Personas son las muertes"},
    {"clave": "intentos_suicidio", "hoja": HOJA_SALUD, "medida": "por_10mil", "nombre": "Intentos de suicidio notificados de 12 a 28 años",
     "quienes": "Intentos notificados a SISVECOS de residentes de 12 a 28 años por cada 10.000 personas de esa edad; Personas son los intentos"},
    {"clave": "consumo_abusivo", "hoja": HOJA_SALUD, "medida": "por_10mil", "nombre": "Consumo abusivo notificado de 12 a 28 años",
     "quienes": "Casos de adolescentes y jóvenes (12 a 28 años) notificados a VESPA por cada 10.000 personas de esa edad; Personas son los casos; no es el número de jóvenes que consumen"},
    {"clave": "discapacidad_certificada", "hoja": HOJA_SALUD, "medida": "numero", "nombre": "Jóvenes con discapacidad certificada",
     "quienes": "Personas certificadas desde 2020 que tenían de 14 a 28 años al certificarse"},
]

# Casas de Juventud del directorio del gestor de conocimiento; las lee fuentes_casas.py. No son cifras: una fila por Casa
HOJA_CASAS = "Casas de Juventud"
COLUMNAS_CASAS = ["Casa", "Localidad", "Dirección", "Barrio", "Latitud", "Longitud", "Fuente"]

TODOS = CATALOGO + CATALOGO_SDP + CATALOGO_SED + CATALOGO_SALUD
POR_NOMBRE = {(i["hoja"], i["nombre"]): i for i in TODOS}
POR_CLAVE = {i["clave"]: i for i in TODOS}
assert len(POR_NOMBRE) == len(TODOS) == len(POR_CLAVE), "Hay nombres o claves repetidos en el catálogo"
