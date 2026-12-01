// Sección 5: salud integral y autocuidado, con lo más reciente de cada fuente. Salud mental y consumo salen de la
// Encuesta Multipropósito; intentos de suicidio, consumo notificado, fecundidad, mortalidad y discapacidad, de
// SaluData. Cada bloque dice su fuente y lleva el número de su nota en Fuentes y notas. Los porcentajes de la
// encuesta van en barras de 0 a 100 con la línea de Bogotá, como en Participación; las tasas y los conteos, como
// cifra suelta.
// Satisfacción con la vida, felicidad, preocupación y cigarrillo en los últimos 30 días siguen en el Excel, pero no
// van en la página porque casi no cambian entre localidades
Lupa.iniciar("salud", "Salud integral y autocuidado", function (main, loc, anio) {
  "use strict";
  var L = Lupa, el = L.el;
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
    fecundidad_10_14: "Nacimientos por cada 1.000 mujeres de 10 a 14 años",
    fecundidad_15_19: "Nacimientos por cada 1.000 mujeres de 15 a 19 años",
    mortalidad_15_29: "Muertes por cada 100.000 personas de 15 a 29 años"
  };
  var MENTAL = ["diagnostico", "gad_moderados_severos"];
  var CONSUMO = ["cigarrillo_diario", "hogar_spa", "hogar_alcohol"];
  var FECUNDIDAD = ["fecundidad_10_14", "fecundidad_15_19"];

  // Título del bloque con el número de su nota en Fuentes y notas
  function titulo(texto, numero, ancla) { return [texto, L.llamada(numero, ancla, "Nota sobre " + texto.toLowerCase())]; }
  // De mayor a menor en la localidad escogida, como en Participación
  function mayorAMenor(filas) {
    return filas.slice().sort(function (a, b) {
      var va = L.numero(a[0], loc), vb = L.numero(b[0], loc);
      return (vb === null ? -1 : vb) - (va === null ? -1 : va);
    });
  }
  // Barras de la localidad, de 0 a 100, con la línea de Bogotá y su cifra al pasar por la fila
  function grafico(texto, filas) {
    var items = mayorAMenor(filas).map(function (f) {
      var conBogota = loc !== "Bogotá";
      return { nombre: f[1], v: L.numero(f[0], loc), texto: L.valor(f[0], loc), ref: conBogota ? L.numero(f[0], "Bogotá") : null,
               refTexto: conBogota ? "Jóvenes de Bogotá: " + (L.valor(f[0], "Bogotá") || "sin dato") : null };
    });
    return el("div", { clase: "rejilla-2" }, [el("article", { clase: "grafico" }, [el("h3", { clase: "tarjeta-titulo", texto: texto }), L.barras(items)])]);
  }
  function lineaBogota() {
    return loc === "Bogotá" ? null : el("div", { clase: "leyenda-referencia" }, [el("span", { clase: "linea" }), "Jóvenes de Bogotá"]);
  }
  function nota(texto) { return el("p", { clase: "nota-bloque", texto: texto }); }
  function datos(hijos) { return el("div", { clase: "datos datos-doble" }, hijos); }

  main.appendChild(L.bloque(titulo("Salud mental", "1", "salud-mental"), null, [
    grafico("Jóvenes de 15 a 28 años de " + loc + ", " + anio, [
      ["diagnostico", "Con diagnóstico de enfermedad mental o del comportamiento"],
      ["gad_moderados_severos", "Con síntomas de ansiedad moderados o severos (escala GAD-7)"]
    ]),
    lineaBogota(),
    L.fuente(ENCUESTA)
  ]));

  main.appendChild(L.bloque(titulo("Intentos de suicidio", "2", "intentos-suicidio"), null, [
    datos([
      L.dato("intentos_suicidio", { titulo: NOMBRES.intentos_suicidio }),
      L.dato("intentos_suicidio", { titulo: "Intentos de suicidio notificados de personas de 12 a 28 años", principal: "personas" })
    ]),
    nota("Son intentos notificados, así que dependen también de cuánto se notifica en cada localidad."),
    L.fuente("SDS, SaluData (SISVECOS), " + L.anioDe("intentos_suicidio") + ", y proyecciones SDP-DANE.")
  ]));

  main.appendChild(L.bloque(titulo("Consumo de sustancias", "3", "consumo-sustancias"), null, [
    grafico("Jóvenes de 14 a 28 años de " + loc + ", " + anio, [
      ["cigarrillo_diario", "Fumaron cigarrillo todos los días"],
      ["hogar_spa", "Viven en un hogar donde el consumo de sustancias psicoactivas es un problema"],
      ["hogar_alcohol", "Viven en un hogar donde el consumo de alcohol es un problema"]
    ]),
    lineaBogota(),
    L.fuente(ENCUESTA)
  ]));

  // Casos notificados, no cuántos consumen; por eso no va en la comparación entre localidades
  main.appendChild(L.bloque(titulo("Consumo abusivo notificado", "4", "consumo-abusivo"), null, [
    datos([L.dato("consumo_abusivo", { titulo: "Casos notificados de consumo abusivo de sustancias en adolescentes y jóvenes" })]),
    nota("Son casos de quienes llegan a un servicio y se notifican, no el número de jóvenes que consumen."),
    L.fuente("SDS, SaluData (VESPA), " + L.anioDe("consumo_abusivo") + " preliminar.")
  ]));

  main.appendChild(L.bloque(titulo("Fecundidad adolescente", "5", "fecundidad"), null, [
    datos(FECUNDIDAD.map(function (k) { return L.dato(k, { titulo: NOMBRES[k] }); })),
    L.fuente("SDS, SaluData, tasa específica de fecundidad " + anioF + " preliminar.")
  ]));

  main.appendChild(L.bloque(titulo("Mortalidad de jóvenes", "6", "mortalidad"), null, [
    datos([
      L.dato("mortalidad_15_29", { titulo: NOMBRES.mortalidad_15_29 }),
      L.dato("mortalidad_15_29", { titulo: "Muertes de personas de 15 a 29 años", principal: "personas" })
    ]),
    L.fuente("SDS, SaluData (defunciones DANE-RUAF-ND), " + L.anioDe("mortalidad_15_29") + " preliminar, y proyecciones SDP-DANE.")
  ]));

  // Registro acumulado: cuenta a quienes se certificaron desde 2020 y tenían de 14 a 28 años al certificarse
  main.appendChild(L.bloque(titulo("Discapacidad certificada", "7", "discapacidad"), null, [
    datos([L.dato("discapacidad_certificada", { titulo: "Personas que tenían de 14 a 28 años " +
      "cuando se certificaron con discapacidad, de 2020 a " + anioD })]),
    L.fuente("SDS, SaluData, registro de certificación de discapacidad, 2020 a " + anioD + ".")
  ]));

  // En el orden de la página; el título del ranking dice el año de la cifra escogida
  var rk = el("article", { clase: "grafico" });
  L.ranking(rk, MENTAL.concat(["intentos_suicidio"], CONSUMO, FECUNDIDAD, ["mortalidad_15_29"])
    .map(function (k) { return [k, NOMBRES[k]]; }), "diagnostico");
  main.appendChild(L.bloque("Comparación entre localidades", null, [rk]));
});
