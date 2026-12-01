// Fuentes y notas. Primero qué es la Lupa y de dónde salen sus cifras; después, una parte por sección con lo que
// tiene y sus notas. Cada nota lleva el número que acompaña su título en la sección, empieza con el nombre de la
// cifra y termina con su fuente. Los años salen de los datos, porque el tablero muestra lo más reciente de cada fuente
Lupa.iniciar("fuentes", "Fuentes y notas", function (main) {
  "use strict";
  var L = Lupa, el = L.el;
  var anioEncuesta = L.D.anio_encuesta, anioProyecciones = L.anioDe("jovenes_sdp");
  var anioMedia = L.anioDe("aprobacion_media_oficial"), anioSaber = L.anioDe("saber11_oficial");
  var anioSalud = L.anioDe("fecundidad_15_19"), anioDisc = L.anioDe("discapacidad_certificada");
  var ENCUESTA = "SDP, Encuesta Multipropósito " + anioEncuesta + ".";
  var PROYECCIONES = "SDP-DANE, proyecciones de población para " + anioProyecciones + ".";

  function p(t) { return el("p", { texto: t }); }
  function h(t) { return el("h2", { texto: t }); }
  // Título de la parte de una sección; el pie de cada sección enlaza aquí
  function seccion(id) {
    var s = L.SECCIONES.filter(function (x) { return x.id === id; })[0];
    return el("h3", { id: id }, [el("a", { href: s.archivo, "data-con-localidad": "", texto: s.nombre })]);
  }
  function fuente(nombre, t) { return el("p", {}, [el("strong", { texto: nombre + ". " }), t]); }
  // Nota con número: destino del número que acompaña un título en su sección
  function nota(id, numero, nombre, t, origen) {
    return el("p", { id: id, clase: "nota-numerada" }, [el("sup", { texto: numero }), " ", el("strong", { texto: nombre + ". " }),
      t + " Fuente: " + origen]);
  }
  // Localidades con más de una Casa de Juventud, contadas en el directorio
  var porLocalidad = {};
  (L.D.casas || []).forEach(function (c) { porLocalidad[c.localidad] = (porLocalidad[c.localidad] || 0) + 1; });
  var varias = Object.keys(porLocalidad).filter(function (l) { return porLocalidad[l] > 1; })
    .map(function (l) { return l + " tiene " + porLocalidad[l] + ". "; }).join("");
  function version(nombre, fecha) { return el("p", {}, [el("strong", { texto: nombre }), document.createTextNode(fecha)]); }

  main.appendChild(el("div", { clase: "texto-fuentes" }, [
    h("Qué es la Lupa"),
    p("La Lupa local de juventud mira de cerca a los jóvenes de 14 a 28 años de cada localidad de Bogotá. Reúne las cifras que existen por localidad en la Encuesta Multipropósito, las proyecciones de población, los boletines de la Secretaría de Educación del Distrito y los registros de salud de SaluData, y el directorio de Casas de Juventud de la Secretaría Distrital de Integración Social. Cada bloque dice de qué fuente y de qué año son sus cifras, y al final de cada sección la comparación entre localidades pone a la localidad junto a las demás y a Bogotá."),

    h("De dónde salen las cifras"),
    fuente("Encuesta Multipropósito " + anioEncuesta + ", de la Secretaría Distrital de Planeación",
      "Da el enfoque diferencial en Características, Educación (salvo los colegios), Mercado laboral, Pobreza, la salud mental y el consumo de sustancias en Salud, Participación, y la cultura y el deporte en Cultura y Casas de Juventud. Son estimaciones propias con los microdatos, expandidos con proyecciones de población con base en el Censo Nacional de Población y Vivienda (CNPV) 2018. Las cifras son estimaciones de una encuesta por muestreo, y este tablero no considera los coeficientes de variación. Las cifras con * salen de menos de 30 casos muestrales, es decir, de menos de 30 personas encuestadas en esa situación. «Sin dato» indica que la encuesta no tiene esa cifra."),
    fuente("Proyecciones de población de la Secretaría Distrital de Planeación y el DANE",
      "Número de personas por localidad, sexo y edad simple, en la actualización de agosto de 2025, con base en el CNPV 2018. La Lupa usa las del año en curso, " + anioProyecciones + ". Dan la población en Características y el número de personas con el que se calculan las tasas de intentos de suicidio, consumo abusivo y mortalidad en Salud. No salen de una muestra, así que no llevan *."),
    fuente("Secretaría de Educación del Distrito",
      "Boletines «Caracterización del sector educativo 2024», uno de Bogotá y uno por cada localidad. Dan las tasas de aprobación, reprobación y deserción en educación media, de " + anioMedia + ", y el puntaje global en Saber 11, de " + anioSaber + ", de los colegios que quedan en cada localidad."),
    fuente("SaluData, el Observatorio de Salud de Bogotá de la Secretaría Distrital de Salud",
      "Datos abiertos con los registros de salud de la ciudad. Dan los intentos de suicidio notificados (SISVECOS), el consumo abusivo notificado (VESPA), los nacimientos y las defunciones (estadísticas vitales DANE-RUAF-ND) y la certificación de discapacidad. Son de " + anioSalud + ", y los nacimientos, las defunciones y el consumo notificado son preliminares. La discapacidad es el registro acumulado de 2020 a " + anioDisc + "."),
    fuente("Directorio de Casas de Juventud de la Secretaría Distrital de Integración Social",
      "Es el directorio que lleva el gestor de conocimiento de la Subdirección para la Juventud, con el nombre, la localidad, la dirección, el barrio y la ubicación de cada Casa. Da las Casas de Juventud de cada localidad y su mapa en Cultura y Casas de Juventud. Las calles de ese mapa son de OpenStreetMap."),

    h("Quiénes son jóvenes"),
    p("Joven es toda persona de 14 a 28 años (Ley 1622 de 2013 y Ley 1885 de 2018). Las etapas son las de la Política Pública Distrital de Juventud: 14 a 17, 18 a 22 y 23 a 28 años."),
    p("Algunas cifras usan otro rango, porque la pregunta se hace desde otra edad o porque la fuente publica otros grupos de edad. Mercado laboral va de 15 a 28 años, nivel educativo y orientación sexual de 18 a 28, y salud mental de 15 a 28. En los registros de SaluData, los intentos de suicidio van de 12 a 28 años, la mortalidad de 15 a 29 y la fecundidad por grupos de cinco años, de 10 a 29."),

    h("Territorios"),
    p("La Lupa muestra las 19 localidades urbanas y Bogotá. La encuesta cubre la Bogotá urbana, con el mismo corte de las fichas de localidad de la Secretaría Distrital de Planeación y de los anexos del DANE; la zona rural (Sumapaz y las áreas rurales de otras localidades) no está incluida. Las proyecciones de población y los registros de SaluData sí incluyen la zona rural, así que en ellos Bogotá incluye Sumapaz. En SaluData, Bogotá incluye también los casos sin localidad de residencia conocida, que no aparecen en ninguna localidad. Las cifras de los colegios son de los colegios que quedan en la localidad, no de los jóvenes que viven en ella."),
    p("Dentro de cada localidad, la encuesta de 2025 trae UTIEM, que son grupos de UPZ. Algunas UTIEM tienen parte en dos localidades y aparecen en las dos."),

    h("Años"),
    p("El tablero muestra siempre el dato más reciente de cada fuente, así que en una misma página puede haber cifras de años distintos. Cada bloque dice el año de su fuente."),

    h("Qué tiene cada sección"),
    seccion("caracteristicas"),
    p("La población (cuántos son, edad y sexo, grupos de edad y la comparación entre localidades) sale de las proyecciones de población. El enfoque diferencial sale de la encuesta, porque las proyecciones no lo traen."),
    nota("poblacion", "1", "Población", "Número de jóvenes de 14 a 28 años en " + anioProyecciones + ", por sexo y edad simple. A diferencia de la encuesta, las proyecciones incluyen la zona rural, y Bogotá incluye Sumapaz. La pirámide muestra cuántos jóvenes hay de cada edad.", PROYECCIONES),
    nota("enfoque-diferencial", "2", "Enfoque diferencial", "En autorreconocimiento étnico, la persona se reconoce, de acuerdo con su cultura, pueblo o rasgos físicos, como indígena; como negra, mulata, afrodescendiente o afrocolombiana; o como raizal, palenquera o Rrom. Estos tres últimos van juntos porque son muy pocos en la muestra. La orientación sexual se pregunta desde los 18 años, así que esa cifra es de 18 a 28 años, y cuenta a quienes se reconocen como homosexuales o bisexuales.", ENCUESTA),

    seccion("educacion"),
    p("Cuántos estudian y el nivel educativo salen de la encuesta. Los colegios de la localidad salen de los boletines de la Secretaría de Educación del Distrito."),
    nota("nivel-educativo", "1", "Nivel educativo", "Es el que la persona cursa hoy o el más alto al que llegó, lo haya terminado o no. Va de 18 a 28 años, para que el resultado no dependa de cuántos adolescentes hay en cada localidad. Quien cursa o cursó educación superior está hoy en un técnico, un tecnológico, la universidad o un posgrado, o llegó a alguno de esos niveles aunque no tenga el título. La encuesta no permite saber quién terminó un técnico o un tecnológico, así que no hay una cifra de educación superior completa.", ENCUESTA),
    nota("colegios", "2", "Colegios de la localidad", "Tasas de aprobación, reprobación y deserción en educación media de los colegios oficiales y privados que quedan en la localidad, en " + anioMedia + ", y puntaje global en Saber 11 de sus estudiantes, en " + anioSaber + ". El puntaje global va de 0 a 500. En las tasas, los colegios oficiales incluyen los distritales, los de administración del servicio y los de matrícula contratada; en Saber 11 la SED publica solo los distritales, sin los de administración del servicio. Cada tasa es el número de alumnos que aprobaron, reprobaron o desertaron sobre el total de matriculados (aprobados, reprobados y desertores), y solo incluye la jornada diurna. Son cifras de los colegios de la localidad, no de los jóvenes que viven en ella.", "Secretaría de Educación del Distrito, boletines «Caracterización del sector educativo 2024»."),

    seccion("laboral"),
    p("Todas las cifras salen de la encuesta y son de jóvenes de 15 a 28 años, porque la encuesta pregunta por trabajo desde esa edad."),
    nota("mercado-laboral", "1", "Actividad de los jóvenes", "La fuerza de trabajo son los ocupados y los desocupados. La tasa de participación y la de ocupación se calculan sobre la población en edad de trabajar, el desempleo sobre la fuerza de trabajo y la informalidad sobre los ocupados. Los jóvenes que no estudian y no se encuentran ocupados (NOE) son los de 15 a 28 años que no estudian y no están ocupados, e incluyen a quienes buscan empleo. Los jóvenes de 14 años no van en el diagrama, aunque sí están en el total de jóvenes de la Lupa.", ENCUESTA),

    seccion("pobreza"),
    p("Todas las cifras salen de la encuesta, con las variables de pobreza que la Secretaría Distrital de Planeación publica con ella. Son de jóvenes que viven en hogares en pobreza. Para comparar, la sección muestra también la cifra de toda la población de la localidad o de Bogotá, de todas las edades, y la pobreza monetaria de cada UTIEM de la localidad."),
    nota("pobreza-monetaria", "1", "Pobreza monetaria", "Una persona está en pobreza monetaria cuando el ingreso por persona de su hogar está por debajo de la línea de pobreza, que es el ingreso mínimo para cubrir las necesidades básicas. Mide si el ingreso alcanza.", ENCUESTA),
    nota("pobreza-multidimensional", "2", "Pobreza multidimensional", "Una persona está en pobreza multidimensional cuando su hogar tiene carencias en varias condiciones de vida a la vez. El índice revisa 15 indicadores en cinco dimensiones: condiciones educativas del hogar, condiciones de la niñez y la juventud, salud, trabajo, y acceso a servicios públicos y condiciones de la vivienda. El hogar es pobre si sus carencias ponderadas suman 33\u00a0% o más. No mide el ingreso.", ENCUESTA),

    seccion("salud"),
    p("La salud mental y el consumo de sustancias salen de la encuesta. El consumo abusivo notificado, la fecundidad, la mortalidad, los intentos de suicidio y la discapacidad certificada salen de los registros de SaluData; las tasas de intentos, consumo abusivo y mortalidad se calculan con las proyecciones de población."),
    nota("salud-mental", "1", "Salud mental", "Cifras de jóvenes de 15 a 28 años. El diagnóstico cuenta a quien tiene una enfermedad mental o del comportamiento diagnosticada que hoy le causa malestar o le exige medicamentos o tratamiento. La ansiedad sale de la escala GAD-7, que la encuesta trae en 2025 y que clasifica los síntomas en ninguno, leves, moderados o severos; la cifra cuenta a quienes tienen síntomas moderados o severos.", ENCUESTA),
    nota("consumo-sustancias", "2", "Consumo de sustancias", "Cifras de jóvenes de 14 a 28 años. «Fumaron cigarrillo todos los días» cuenta a quienes dicen que en los últimos 30 días fumaron todos los días. En sustancias psicoactivas y alcohol, el hogar declara el consumo como un problema; la pregunta no dice quién consume.", ENCUESTA),
    nota("consumo-abusivo", "3", "Consumo abusivo notificado", "Casos de residentes de 12 a 28 años notificados por consumo abusivo o problemático de sustancias al subsistema VESPA de la Secretaría Distrital de Salud, por cada 10.000 personas de esa edad según las proyecciones de población SDP-DANE del mismo año. El archivo no trae la edad sino el curso de vida; adolescencia y juventud van de 12 a 28 años, las mismas edades que SaluData usa en los intentos de suicidio. Cuenta a quienes llegan a un servicio y se notifican, no cuántos jóvenes consumen, así que depende también de cuánto se notifica en cada localidad. Bogotá incluye los casos sin localidad de residencia.", "SDS, SaluData (VESPA), " + L.anioDe("consumo_abusivo") + " preliminar, y proyecciones SDP-DANE."),
    nota("fecundidad", "4", "Fecundidad", "Nacidos vivos de madres de 10 a 14, 15 a 19, 20 a 24 y 25 a 29 años por cada 1.000 mujeres de esa edad que viven en la localidad. Es la tasa específica de fecundidad que publica SaluData, la de 10 a 19 años en su archivo de fecundidad adolescente y la de 20 a 29 en el de tasas de fecundidad por edad, que dan las mismas cifras, con los nacimientos de las estadísticas vitales (DANE-RUAF-ND). SaluData la calcula con proyecciones de población anteriores a las de agosto de 2025 que usa el resto de la Lupa, así que el número de mujeres no es el de Características.", "SDS, SaluData, tasa específica de fecundidad " + anioSalud + " preliminar."),
    nota("mortalidad", "5", "Mortalidad de jóvenes", "Muertes de residentes de 15 a 29 años por cada 100.000 personas de esa edad según las proyecciones de población SDP-DANE del mismo año. SaluData publica la edad en grupos de cinco años, por eso va de 15 a 29 y no de 14 a 28. Bogotá incluye las muertes de Sumapaz y de residentes sin localidad conocida, que no aparecen en ninguna localidad.", "SDS, SaluData (defunciones DANE-RUAF-ND), " + L.anioDe("mortalidad_15_29") + " preliminar, y proyecciones SDP-DANE."),
    nota("intentos-suicidio", "6", "Intentos de suicidio", "Intentos notificados al subsistema de vigilancia de la conducta suicida (SISVECOS) de la Secretaría Distrital de Salud, de residentes de 12 a 28 años, por cada 10.000 personas de esa edad según las proyecciones de población SDP-DANE del mismo año. SaluData publica la edad por curso de vida (12 a 17 y 18 a 28 años), por eso empieza a los 12. Son notificaciones, así que dependen también de cuánto se notifica en cada localidad.", "SDS, SaluData (SISVECOS), " + L.anioDe("intentos_suicidio") + ", y proyecciones SDP-DANE."),
    nota("discapacidad", "7", "Discapacidad certificada", "Personas que se certificaron con discapacidad desde 2020, cuando empezó la certificación, y que tenían de 14 a 28 años al certificarse. Es un registro acumulado y no una tasa, así que no va en la lista de la comparación entre localidades; tiene su propio gráfico, debajo de ella. Bogotá incluye a las personas de Sumapaz y a las trasladadas o sin localidad conocida, que no aparecen en ninguna localidad. Los datos son preliminares y SaluData los actualiza permanentemente; el archivo que usa la Lupa es del 25 de noviembre de 2026.", "SDS, SaluData, registro de certificación de discapacidad, 2020 a " + anioDisc + "."),

    seccion("participacion"),
    p("Todas las cifras salen de la encuesta. Son preguntas nuevas en 2025, que se hacen desde los 10 años; las cifras de jóvenes son de 14 a 28 años."),
    nota("ha-participado", "1", "Ha participado en espacios promovidos por la administración", "La pregunta de la encuesta es: «¿Ha participado en espacios promovidos por la Alcaldía, el gobierno nacional o por la Región Metropolitana Bogotá - Cundinamarca, tales como mesas técnicas, Ágora Metropolitana, audiencias ciudadanas, encuentros ciudadanos, presupuestos participativos, rendición de cuentas, audiencias públicas, veedurías, entre otros?». Para comparar, el gráfico muestra también a toda la población de la localidad o de Bogotá que responde la pregunta, que son las personas de 10 años y más.", ENCUESTA),
    nota("de-acuerdo", "2", "De acuerdo con cada frase", "La pregunta de la encuesta es: «En una escala del 1 al 5, donde 1 representa “totalmente en desacuerdo” y 5 “totalmente de acuerdo”, ¿cuánto está de acuerdo o en desacuerdo con cada una de las siguientes afirmaciones?». Las afirmaciones completas son: «La gente se queja con frecuencia de los problemas de la ciudad, pero no participa en su solución», «Las opiniones de los(as) ciudadanos(as) son más escuchadas hoy que antes», «La única posibilidad de influir en las políticas distritales o municipales es siendo amigo de un político» y «Si bien hay muchos espacios de participación, es difícil incidir en las decisiones de la administración Distrital y Municipal». Estar de acuerdo es responder 4 o 5.", ENCUESTA),
    nota("razon-no-participa", "3", "Razón principal para no participar", "La pregunta de la encuesta es: «¿Cuál es la razón principal por la que no ha participado en alguno de estos espacios?». La cifra se calcula entre quienes no han participado.", ENCUESTA),

    seccion("cultura"),
    p("La cultura y el deporte salen de la encuesta, y las Casas de Juventud, del directorio de la Secretaría Distrital de Integración Social."),
    nota("actividades-culturales", "1", "Actividades culturales", "La pregunta de la encuesta es: «En su tiempo libre, ¿cuáles de las siguientes actividades realizó en los últimos 30 días?». La Lupa toma cinco de esas actividades: asistir a espectáculos de teatro, danza o música en vivo; asistir a exposiciones de arte o museos; asistir a bibliotecas; ir a cine, y leer libros. Hizo al menos una actividad cultural quien respondió que sí a una o más de las cinco. La encuesta no pregunta si la persona practica una actividad artística, como sí lo hace la Encuesta Bienal de Culturas, pero esa encuesta tiene muy pocos jóvenes por localidad para dar cifras de cada una.", ENCUESTA),
    nota("deporte", "2", "Deporte o actividad física", "La pregunta de la encuesta es: «En los últimos 30 días, ¿cuántas veces por semana practicó deporte, hizo ejercicio o realizó actividad física por 30 minutos continuos o más?». La cifra cuenta a quienes respondieron 3 o más veces por semana o 1 a 2 veces por semana; no cuenta a quienes lo hicieron menos de una vez a la semana o no lo hicieron.", ENCUESTA),
    nota("casas-juventud", "3", "Casas de Juventud", "Son los espacios de la Secretaría Distrital de Integración Social para los jóvenes de cada localidad. " + varias + "La de Puente Aranda funciona en una sede provisional, en el Centro de Desarrollo Comunitario La Asunción. Las Casas de Juventud son distintas de los centros Forjar, que no están en esta lista.", L.D.casas_fuente + "."),

    h("Elaborado por"),
    p("Equipo de Analítica, Subdirección para la Juventud, Secretaría Distrital de Integración Social."),
    h("Versiones"),
    version("Versión 1: ", "octubre de 2024."),
    version("Versión 2: ", "abril de 2025."),
    version("Versión 3 (actual): ", "noviembre de 2026.")
  ]));
  // La página se arma con código, así que el salto a una nota o a una sección (#…) se hace después de armarla
  if (window.location.hash) {
    var destino = document.getElementById(decodeURIComponent(window.location.hash.slice(1)));
    if (destino) destino.scrollIntoView();
  }
});
