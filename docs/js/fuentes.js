// Fuentes y notas, como la hoja Detalle de la Lupa anterior.
Lupa.iniciar("fuentes", "Fuentes y notas", function (main) {
  "use strict";
  var el = Lupa.el;
  // El tablero muestra lo más reciente de cada fuente; los años salen de los datos
  var anioEncuesta = Lupa.D.anio_encuesta, anioProyecciones = Lupa.anioDe("jovenes_sdp");
  function p(t) { return el("p", { texto: t }); }
  function h(t) { return el("h2", { texto: t }); }
  // Nota con número: es el destino del número que acompaña un título en otra sección (por ejemplo, Pobreza)
  function nota(id, numero, t) { return el("p", { id: id, clase: "nota-numerada" }, [el("sup", { texto: numero }), " " + t]); }
  // Versión con el nombre en negrita, como en la Lupa anterior
  function version(nombre, fecha) { return el("p", {}, [el("strong", { texto: nombre }), document.createTextNode(fecha)]); }
  main.appendChild(el("div", { clase: "texto-fuentes" }, [
    h("Fuente"),
    p("Elaboración propia con los microdatos de la Encuesta Multipropósito " + anioEncuesta + ", que publica la Secretaría Distrital de Planeación. Datos expandidos con proyecciones de población con base en el Censo Nacional de Población y Vivienda (CNPV) 2018. Las cifras son estimaciones de una encuesta por muestreo."),
    p("Este tablero no considera los coeficientes de variación. Las cifras con * salen de menos de 30 casos muestrales, es decir, de menos de 30 personas encuestadas en esa situación. «Sin dato» indica que la encuesta no tiene esa cifra."),
    p("En Características, la población (cuántos son, edad y sexo, grupos de edad y comparación entre localidades) sale de las proyecciones de población de la Secretaría Distrital de Planeación y el DANE (actualización de agosto de 2025, con base en el CNPV 2018), con el número de personas por localidad, sexo y edad simple. A diferencia del resto del tablero, incluyen la zona rural, y Bogotá incluye Sumapaz. Son las proyecciones para " + anioProyecciones + ", el año en curso. Estas cifras no salen de una muestra, así que no llevan *. El enfoque diferencial sí sale de la encuesta."),
    h("Quiénes son jóvenes"),
    p("Joven es toda persona de 14 a 28 años (Ley 1622 de 2013 y Ley 1885 de 2018). Las etapas son las de la Política Pública Distrital de Juventud: 14 a 17, 18 a 22 y 23 a 28 años."),
    p("Algunos indicadores usan otro rango. Mercado laboral y no estudia y no se encuentra ocupado van de 15 a 28 años, porque en la encuesta la población en edad de trabajar empieza a los 15. Salud mental va de 15 a 28 años, porque las escalas de bienestar se preguntan desde esa edad. Nivel educativo va de 18 a 28 años, para que el resultado no dependa de cuántos adolescentes hay en cada localidad."),
    h("Territorios"),
    p("Las cifras de la Encuesta Multipropósito son para Bogotá urbana; la zona rural (Sumapaz y áreas rurales de otras localidades) no está incluida. Son las 19 localidades urbanas, el mismo corte de las fichas de localidad de la Secretaría Distrital de Planeación y de los anexos del DANE. Dentro de cada localidad, la base de 2025 trae UTIEM, que son grupos de UPZ; algunas UTIEM tienen parte en dos localidades y aparecen en las dos."),
    h("Años"),
    p("El tablero muestra siempre el dato más reciente de cada fuente, así que en una misma página puede haber cifras de años distintos. La nota al final de cada página dice el año de cada fuente y, donde una página junta fuentes distintas, cada bloque dice la suya. Hoy son la Encuesta Multipropósito " + anioEncuesta + ", las proyecciones de población para " + anioProyecciones + " y los boletines de la Secretaría de Educación del Distrito, con educación media de " + Lupa.anioDe("aprobacion_media_oficial") + " y Saber 11 de " + Lupa.anioDe("saber11_oficial") + "."),
    h("Cómo se actualiza"),
    p("Todas las cifras están en el archivo de Excel insumos/cifras-lupa.xlsx, con una hoja por sección y una fila por cifra. El tablero muestra el año más reciente de cada indicador. Para actualizar se cambian las filas por las del dato nuevo y se corre el programa que revisa el archivo y actualiza el tablero; la hoja Léeme del Excel explica los pasos."),
    h("Indicadores"),
    p("Pirámide por edad y sexo: número de jóvenes de cada edad, de 14 a 28 años, según las proyecciones de población."),
    p("Autorreconocimiento étnico: de acuerdo con su cultura, pueblo o rasgos físicos, la persona se reconoce como indígena; como negra, mulata, afrodescendiente o afrocolombiana; o como raizal, palenquera o Rrom. Estos tres últimos van juntos porque son muy pocos en la muestra."),
    p("Discapacidad: la persona no puede hacer, o hace con mucha dificultad, al menos una de las ocho actividades de la vida diaria por las que pregunta la encuesta."),
    p("Orientación sexual: la encuesta la pregunta desde los 18 años, así que la cifra es de 18 a 28 años. Cuenta a quienes se reconocen como homosexuales o bisexuales."),
    p("Pobreza: las cifras son de jóvenes que viven en hogares en pobreza, con las variables de pobreza que la Secretaría Distrital de Planeación publica con la encuesta. Para comparar, la sección Pobreza muestra también la cifra de toda la población de la localidad o de Bogotá, de todas las edades."),
    nota("pobreza-monetaria", "1", "Pobreza monetaria: una persona está en pobreza monetaria cuando el ingreso por persona de su hogar está por debajo de la línea de pobreza, que es el ingreso mínimo para cubrir las necesidades básicas. Mide si el ingreso alcanza."),
    nota("pobreza-multidimensional", "2", "Pobreza multidimensional: una persona está en pobreza multidimensional cuando su hogar tiene carencias en varias condiciones de vida a la vez. El índice revisa 15 indicadores en cinco dimensiones: condiciones educativas del hogar, condiciones de la niñez y la juventud, salud, trabajo, y acceso a servicios públicos y condiciones de la vivienda. El hogar es pobre si sus carencias ponderadas suman 33 % o más. No mide el ingreso."),
    p("Nivel educativo: es el que la persona cursa hoy o el más alto al que llegó, lo haya terminado o no. Quien cursa o cursó educación superior está hoy en un técnico, un tecnológico, la universidad o un posgrado, o llegó a alguno de esos niveles aunque no tenga el título. La encuesta no permite saber quién terminó un técnico o un tecnológico, así que no hay una cifra de educación superior completa."),
    p("Colegios de la localidad: tasas de aprobación, reprobación y deserción en educación media de los colegios oficiales y privados que quedan en la localidad, en " + Lupa.anioDe("aprobacion_media_oficial") + ", y puntaje global en Saber 11 de sus estudiantes, en " + Lupa.anioDe("saber11_oficial") + ". Salen de los boletines «Caracterización del sector educativo 2024» de la Secretaría de Educación del Distrito. El puntaje global va de 0 a 500. En las tasas, los colegios oficiales incluyen los distritales, los de administración del servicio y los de matrícula contratada; en Saber 11 la SED publica solo los distritales, sin los de administración del servicio. Cada tasa es el número de alumnos que aprobaron, reprobaron o desertaron sobre el total de matriculados (aprobados, reprobados y desertores), y solo incluye la jornada diurna. Son cifras de los colegios de la localidad, no de los jóvenes que viven en ella."),
    p("Mercado laboral: la fuerza de trabajo son los ocupados y los desocupados. La tasa de participación y la de ocupación se calculan sobre la población en edad de trabajar, el desempleo sobre la fuerza de trabajo y la informalidad sobre los ocupados."),
    p("No estudia y no se encuentra ocupado (NOE): jóvenes de 15 a 28 años que no estudian y no están ocupados. Incluye a quienes buscan empleo."),
    p("Diagrama del mercado laboral: empieza en los 15 años, porque la encuesta pregunta por trabajo desde esa edad. Los jóvenes de 14 años no van en el diagrama, aunque sí están en el total de jóvenes de la Lupa."),
    p("Diagnóstico de enfermedad mental: quien tiene una enfermedad mental o del comportamiento diagnosticada que hoy le causa malestar o le exige medicamentos o tratamiento."),
    p("SPA y alcohol: el hogar declara el consumo como un problema; la pregunta no dice quién consume."),
    p("Embarazo adolescente: solo para Bogotá, porque por localidad hay muy pocos casos en la muestra. Se calcula sobre el total de mujeres de cada edad."),
    p("Participación: preguntas nuevas en 2025, que se hacen desde los 10 años. Las cifras de jóvenes son de 14 a 28 años."),
    nota("ha-participado", "3", "Ha participado en espacios promovidos por la administración. La pregunta de la encuesta es: «¿Ha participado en espacios promovidos por la Alcaldía, el gobierno nacional o por la Región Metropolitana Bogotá - Cundinamarca, tales como mesas técnicas, Ágora Metropolitana, audiencias ciudadanas, encuentros ciudadanos, presupuestos participativos, rendición de cuentas, audiencias públicas, veedurías, entre otros?». Para comparar, el gráfico muestra también a toda la población de la localidad o de Bogotá que responde la pregunta, que son las personas de 10 años y más."),
    nota("de-acuerdo", "4", "De acuerdo con cada frase. La pregunta de la encuesta es: «En una escala del 1 al 5, donde 1 representa “totalmente en desacuerdo” y 5 “totalmente de acuerdo”, ¿cuánto está de acuerdo o en desacuerdo con cada una de las siguientes afirmaciones?». Las afirmaciones completas son: «La gente se queja con frecuencia de los problemas de la ciudad, pero no participa en su solución», «Las opiniones de los(as) ciudadanos(as) son más escuchadas hoy que antes», «La única posibilidad de influir en las políticas distritales o municipales es siendo amigo de un político» y «Si bien hay muchos espacios de participación, es difícil incidir en las decisiones de la administración Distrital y Municipal». Estar de acuerdo es responder 4 o 5."),
    nota("razon-no-participa", "5", "Razón principal para no participar. La pregunta de la encuesta es: «¿Cuál es la razón principal por la que no ha participado en alguno de estos espacios?». La cifra se calcula entre quienes no han participado."),
    h("Elaborado por"),
    p("Equipo de Analítica, Subdirección para la Juventud, Secretaría Distrital de Integración Social."),
    h("Versiones"),
    version("Versión 1: ", "octubre de 2024."),
    version("Versión 2: ", "abril de 2025."),
    version("Versión 3 (actual): ", "noviembre de 2026.")
  ]));
  // La página se arma con código, así que el salto a una nota (#…) se hace después de armarla
  if (window.location.hash) {
    var destino = document.getElementById(decodeURIComponent(window.location.hash.slice(1)));
    if (destino) destino.scrollIntoView();
  }
});
