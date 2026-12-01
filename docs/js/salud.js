// Sección 5: salud integral y autocuidado, con lo más reciente de cada fuente. Salud mental y consumo salen de la
// Encuesta Multipropósito; intentos de suicidio, consumo notificado, fecundidad, mortalidad y discapacidad, de
// SaluData. Cada bloque dice su fuente.
Lupa.iniciar("salud", "Salud integral y autocuidado", function (main, loc, anio) {
  "use strict";
  var L = Lupa, el = L.el;
  var ENCUESTA = "SDP, Encuesta Multipropósito " + anio + ".";
  var anioD = L.anioDe("discapacidad_certificada");

  // Nombres que dicen de quién es cada cifra, como en las demás secciones. Se usan arriba y en la comparación
  // entre localidades, para que una cifra tenga un solo nombre.
  var NOMBRES = {
    diagnostico: "% de jóvenes de 15 a 28 años con diagnóstico de enfermedad mental o del comportamiento",
    gad_moderados_severos: "% de jóvenes de 15 a 28 años con síntomas de ansiedad moderados o severos (escala GAD-7)",
    satisfaccion: "Satisfacción con la vida de los jóvenes de 15 a 28 años (de 0 a 10)",
    felicidad: "Qué tan felices se sintieron ayer los jóvenes de 15 a 28 años (de 0 a 10)",
    preocupacion: "Qué tan preocupados se sintieron ayer los jóvenes de 15 a 28 años (de 0 a 10)",
    intentos_suicidio: "Intentos de suicidio notificados por cada 10.000 personas de 12 a 28 años",
    cigarrillo: "% de jóvenes que fumaron cigarrillo en los últimos 30 días",
    cigarrillo_diario: "% de jóvenes que fumaron cigarrillo todos los días",
    hogar_spa: "% de jóvenes que viven en un hogar donde el consumo de sustancias psicoactivas es un problema",
    hogar_alcohol: "% de jóvenes que viven en un hogar donde el consumo de alcohol es un problema",
    fecundidad_15_19: "Nacimientos por cada 1.000 mujeres de 15 a 19 años",
    fecundidad_10_14: "Nacimientos por cada 1.000 mujeres de 10 a 14 años",
    mortalidad_15_29: "Muertes por cada 100.000 personas de 15 a 29 años"
  };
  function datos(claves) {
    return el("div", { clase: "datos datos-doble" }, claves.map(function (k) { return L.dato(k, { titulo: NOMBRES[k] }); }));
  }
  function nota(texto) { return el("p", { clase: "nota-bloque", texto: texto }); }

  // Primero los porcentajes y después las escalas de 0 a 10
  var MENTAL = ["diagnostico", "gad_moderados_severos", "satisfaccion", "felicidad", "preocupacion"];
  main.appendChild(L.bloque("Salud mental", null, [datos(MENTAL), L.fuente(ENCUESTA)]));

  main.appendChild(L.bloque("Intentos de suicidio", null, [
    el("div", { clase: "datos datos-doble" }, [
      L.dato("intentos_suicidio", { titulo: NOMBRES.intentos_suicidio }),
      L.dato("intentos_suicidio", { titulo: "Intentos de suicidio notificados de personas de 12 a 28 años", principal: "personas" })
    ]),
    nota("Son intentos notificados, así que dependen también de cuánto se notifica en cada localidad."),
    L.fuente("SDS, SaluData (SISVECOS), " + L.anioDe("intentos_suicidio") + ", y proyecciones SDP-DANE.")
  ]));

  var CONSUMO = ["cigarrillo", "cigarrillo_diario", "hogar_spa", "hogar_alcohol"];
  main.appendChild(L.bloque("Consumo de sustancias", null, [datos(CONSUMO), L.fuente(ENCUESTA)]));

  // Casos notificados, no cuántos consumen; por eso no va en la comparación entre localidades
  main.appendChild(L.bloque("Consumo abusivo notificado", null, [
    el("div", { clase: "datos datos-doble" }, [L.dato("consumo_abusivo", { titulo: "Casos notificados de consumo abusivo de sustancias en adolescentes y jóvenes" })]),
    nota("Son casos de quienes llegan a un servicio y se notifican, no el número de jóvenes que consumen."),
    L.fuente("SDS, SaluData (VESPA), " + L.anioDe("consumo_abusivo") + " preliminar.")
  ]));

  main.appendChild(L.bloque("Fecundidad adolescente", null, [
    datos(["fecundidad_15_19", "fecundidad_10_14"]),
    L.fuente("SDS, SaluData, tasa específica de fecundidad " + L.anioDe("fecundidad_15_19") + " preliminar.")
  ]));

  main.appendChild(L.bloque("Mortalidad de jóvenes", null, [
    el("div", { clase: "datos datos-doble" }, [
      L.dato("mortalidad_15_29", { titulo: NOMBRES.mortalidad_15_29 }),
      L.dato("mortalidad_15_29", { titulo: "Muertes de personas de 15 a 29 años", principal: "personas" })
    ]),
    L.fuente("SDS, SaluData (defunciones DANE-RUAF-ND), " + L.anioDe("mortalidad_15_29") + " preliminar, y proyecciones SDP-DANE.")
  ]));

  // Registro acumulado: cuenta a quienes se certificaron desde 2020 y tenían de 14 a 28 años al certificarse
  main.appendChild(L.bloque("Discapacidad certificada", null, [
    el("div", { clase: "datos datos-doble" }, [L.dato("discapacidad_certificada", { titulo: "Personas que tenían de 14 a 28 años " +
      "cuando se certificaron con discapacidad, de 2020 a " + anioD })]),
    L.fuente("SDS, SaluData, registro de certificación de discapacidad, 2020 a " + anioD + ".")
  ]));

  // En el orden de la página; el título del ranking dice el año de la cifra escogida
  var rk = el("article", { clase: "grafico" });
  L.ranking(rk, MENTAL.concat(["intentos_suicidio"], CONSUMO, ["fecundidad_15_19", "fecundidad_10_14", "mortalidad_15_29"])
    .map(function (k) { return [k, NOMBRES[k]]; }), "diagnostico");
  main.appendChild(L.bloque("Comparación entre localidades", null, [rk]));
});
