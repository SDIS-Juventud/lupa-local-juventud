// Fuentes y notas, como la hoja Detalle de la Lupa anterior.
Lupa.iniciar("fuentes", "Fuentes y notas", function (main) {
  "use strict";
  var el = Lupa.el;
  function p(t) { return el("p", { texto: t }); }
  function h(t) { return el("h2", { texto: t }); }
  main.appendChild(el("div", { clase: "texto-fuentes" }, [
    h("Fuente"),
    p("Elaboración propia con los microdatos de la Encuesta Multipropósito 2021 y 2025, que publica la Secretaría Distrital de Planeación. Datos expandidos con proyecciones de población con base en el Censo Nacional de Población y Vivienda (CNPV) 2018. Las cifras son estimaciones de una encuesta por muestreo."),
    p("Este tablero no considera los coeficientes de variación. «Sin dato» indica que la encuesta no tiene esa cifra para ese año."),
    h("Quiénes son jóvenes"),
    p("Joven es toda persona de 14 a 28 años (Ley 1622 de 2013 y Ley 1885 de 2018). Las etapas son las de la Política Pública Distrital de Juventud: 14 a 17, 18 a 22 y 23 a 28 años."),
    p("Algunos indicadores usan otro rango. Mercado laboral y no estudia y no se encuentra ocupado van de 15 a 28 años, porque en la encuesta la población en edad de trabajar empieza a los 15. Salud mental va de 15 a 28 años, porque las escalas de bienestar se preguntan desde esa edad. Nivel educativo va de 18 a 28 años, para que el resultado no dependa de cuántos adolescentes hay en cada localidad."),
    h("Territorios"),
    p("Todas las cifras son para Bogotá urbana; la zona rural (Sumapaz y áreas rurales de otras localidades) no está incluida. Son las 19 localidades urbanas, el mismo corte de las fichas de localidad de la Secretaría Distrital de Planeación y de los anexos del DANE. Dentro de cada localidad, la base de 2025 trae UTIEM, que son grupos de UPZ; algunas UTIEM tienen parte en dos localidades y aparecen en las dos."),
    h("Años"),
    p("El tablero muestra un año a la vez. Hoy tiene la Encuesta Multipropósito 2021 y 2025; algunas preguntas, como las de participación y la escala de ansiedad, existen solo desde 2025."),
    p("Al comparar años hay que tener en cuenta tres cosas. La encuesta de 2025 usa proyecciones de población actualizadas, así que el cambio en número de personas también recoge esa actualización. El capítulo de fuerza de trabajo se actualizó en 2025. Y la recolección de 2021 fue durante la recuperación de la pandemia."),
    h("Cómo se actualiza"),
    p("Todas las cifras están en el archivo de Excel insumos/cifras-lupa.xlsx, con una hoja por sección y una fila por cifra. Para agregar un año se agregan filas en ese archivo y se corre el programa que lo revisa y actualiza el tablero; la hoja Léeme del Excel explica los pasos."),
    h("Indicadores"),
    p("Pobreza monetaria y multidimensional: jóvenes que viven en hogares en pobreza, con las variables que trae la encuesta."),
    p("Diagnóstico de enfermedad mental: quien tiene una enfermedad mental o del comportamiento diagnosticada que hoy le causa malestar o le exige medicamentos o tratamiento."),
    p("SPA y alcohol: el hogar declara el consumo como un problema; la pregunta no dice quién consume."),
    p("Participación: preguntas nuevas en 2025, que se hacen desde los 10 años."),
    h("Elaborado por"),
    p("Equipo de Analítica, Subdirección para la Juventud, Secretaría Distrital de Integración Social. Noviembre de 2026.")
  ]));
});
