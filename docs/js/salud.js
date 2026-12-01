// Sección 5: salud integral y autocuidado, con lo más reciente de cada fuente. Salud mental y consumo salen de la
// Encuesta Multipropósito; intentos de suicidio, consumo notificado, fecundidad, mortalidad y discapacidad, de
// SaluData. Cada bloque dice su fuente. Las cifras de la encuesta y la fecundidad van en barras con la línea de
// Bogotá; las tasas con otro denominador y los conteos, como cifra suelta.
// Satisfacción con la vida, felicidad, preocupación y cigarrillo en los últimos 30 días siguen en el Excel, pero no
// van en la página porque casi no cambian entre localidades
Lupa.iniciar("salud", "Salud integral y autocuidado", function (main, loc, anio) {
  "use strict";
  var L = Lupa, el = L.el, D = L.D;
  var ENCUESTA = "SDP, Encuesta Multipropósito " + anio + ".";
  var anioD = L.anioDe("discapacidad_certificada");
  var anioF = L.anioDe("fecundidad_15_19");

  // Nombres que dicen de quién es cada cifra, como en las demás secciones. Se usan en las cifras sueltas y en la
  // comparación entre localidades, para que una cifra tenga un solo nombre.
  var NOMBRES = {
    diagnostico: "% de jóvenes de 15 a 28 años con diagnóstico de enfermedad mental o del comportamiento",
    gad_moderados_severos: "% de jóvenes de 15 a 28 años con síntomas de ansiedad moderados o severos (escala GAD-7)",
    intentos_suicidio: "Intentos de suicidio notificados por cada 10.000 personas de 12 a 28 años",
    cigarrillo_diario: "% de jóvenes que fumaron cigarrillo todos los días",
    hogar_spa: "% de jóvenes que viven en un hogar donde el consumo de sustancias psicoactivas es un problema",
    hogar_alcohol: "% de jóvenes que viven en un hogar donde el consumo de alcohol es un problema",
    fecundidad_15_19: "Nacimientos por cada 1.000 mujeres de 15 a 19 años",
    fecundidad_10_14: "Nacimientos por cada 1.000 mujeres de 10 a 14 años",
    mortalidad_15_29: "Muertes por cada 100.000 personas de 15 a 29 años"
  };
  var MENTAL = ["diagnostico", "gad_moderados_severos"];
  var CONSUMO = ["cigarrillo_diario", "hogar_spa", "hogar_alcohol"];
  var FECUNDIDAD = ["fecundidad_10_14", "fecundidad_15_19"];

  // Tope de la escala: la cifra más alta de todas las localidades, redondeada de 5 en 5 hacia arriba, para que la
  // escala no cambie al escoger otra localidad
  function tope(claves) {
    var max = 0;
    claves.forEach(function (k) { D.territorios.forEach(function (t) { max = Math.max(max, L.numero(k, t) || 0); }); });
    return Math.ceil(max / 5) * 5;
  }
  // Barras de la localidad con la línea de Bogotá y, debajo, la escala, porque no van de 0 a 100
  function grafico(titulo, filas, hasta, extremo) {
    var items = filas.map(function (f) {
      return { nombre: f[1], v: L.numero(f[0], loc), texto: L.valor(f[0], loc), ref: loc === "Bogotá" ? null : L.numero(f[0], "Bogotá") };
    });
    return el("article", { clase: "grafico" }, [
      el("h3", { clase: "tarjeta-titulo", texto: titulo }),
      L.barras(items, hasta),
      el("div", { clase: "barras-escala" }, [el("span", { texto: "0" }), el("span", { texto: extremo })])
    ]);
  }
  // De mayor a menor en la localidad escogida, como en Participación
  function mayorAMenor(filas) {
    return filas.slice().sort(function (a, b) {
      var va = L.numero(a[0], loc), vb = L.numero(b[0], loc);
      return (vb === null ? -1 : vb) - (va === null ? -1 : va);
    });
  }
  function lineaBogota(texto) {
    return loc === "Bogotá" ? null : el("div", { clase: "leyenda-referencia" }, [el("span", { clase: "linea" }), texto]);
  }
  function nota(texto) { return el("p", { clase: "nota-bloque", texto: texto }); }
  // Una misma escala para los porcentajes de la encuesta, para que los dos gráficos se puedan comparar
  var topePct = tope(MENTAL.concat(CONSUMO));

  main.appendChild(L.bloque("Salud mental", null, [
    el("div", { clase: "rejilla-2" }, [grafico("Jóvenes de 15 a 28 años de " + loc + ", " + anio, mayorAMenor([
      ["diagnostico", "Con diagnóstico de enfermedad mental o del comportamiento"],
      ["gad_moderados_severos", "Con síntomas de ansiedad moderados o severos (escala GAD-7)"]
    ]), topePct, topePct + " %")]),
    lineaBogota("Jóvenes de Bogotá"),
    L.fuente(ENCUESTA)
  ]));

  main.appendChild(L.bloque("Intentos de suicidio", null, [
    el("div", { clase: "datos datos-doble" }, [
      L.dato("intentos_suicidio", { titulo: NOMBRES.intentos_suicidio }),
      L.dato("intentos_suicidio", { titulo: "Intentos de suicidio notificados de personas de 12 a 28 años", principal: "personas" })
    ]),
    nota("Son intentos notificados, así que dependen también de cuánto se notifica en cada localidad."),
    L.fuente("SDS, SaluData (SISVECOS), " + L.anioDe("intentos_suicidio") + ", y proyecciones SDP-DANE.")
  ]));

  main.appendChild(L.bloque("Consumo de sustancias", null, [
    el("div", { clase: "rejilla-2" }, [grafico("Jóvenes de 14 a 28 años de " + loc + ", " + anio, mayorAMenor([
      ["cigarrillo_diario", "Fumaron cigarrillo todos los días"],
      ["hogar_spa", "Viven en un hogar donde el consumo de sustancias psicoactivas es un problema"],
      ["hogar_alcohol", "Viven en un hogar donde el consumo de alcohol es un problema"]
    ]), topePct, topePct + " %")]),
    lineaBogota("Jóvenes de Bogotá"),
    L.fuente(ENCUESTA)
  ]));

  // Casos notificados, no cuántos consumen; por eso no va en la comparación entre localidades
  main.appendChild(L.bloque("Consumo abusivo notificado", null, [
    el("div", { clase: "datos datos-doble" }, [L.dato("consumo_abusivo", { titulo: "Casos notificados de consumo abusivo de sustancias en adolescentes y jóvenes" })]),
    nota("Son casos de quienes llegan a un servicio y se notifican, no el número de jóvenes que consumen."),
    L.fuente("SDS, SaluData (VESPA), " + L.anioDe("consumo_abusivo") + " preliminar.")
  ]));

  var topeF = tope(FECUNDIDAD);
  main.appendChild(L.bloque("Fecundidad adolescente", null, [
    el("div", { clase: "rejilla-2" }, [grafico("Nacimientos por cada 1.000 mujeres de " + loc + ", " + anioF + " preliminar", [
      ["fecundidad_10_14", "De 10 a 14 años"],
      ["fecundidad_15_19", "De 15 a 19 años"]
    ], topeF, L.miles(topeF))]),
    lineaBogota("Mujeres de Bogotá"),
    L.fuente("SDS, SaluData, tasa específica de fecundidad " + anioF + " preliminar.")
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
  L.ranking(rk, MENTAL.concat(["intentos_suicidio"], CONSUMO, FECUNDIDAD, ["mortalidad_15_29"])
    .map(function (k) { return [k, NOMBRES[k]]; }), "diagnostico");
  main.appendChild(L.bloque("Comparación entre localidades", null, [rk]));
});
