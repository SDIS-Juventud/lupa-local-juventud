// Sección 5: salud integral y autocuidado, con el recorrido de las otras secciones. Primero la localidad, con lo que
// responden los jóvenes en la Encuesta Multipropósito y lo que registran los servicios de salud (SaluData), y al final
// todo lo que compara localidades. Satisfacción con la vida, felicidad, preocupación y cigarrillo en los últimos 30
// días siguen en el Excel, pero no van en la página porque casi no cambian entre localidades
Lupa.iniciar("salud", "Salud integral y autocuidado", function (main, loc, anio) {
  "use strict";
  var L = Lupa, el = L.el;
  var anioS = L.anioDe("mortalidad_15_29");
  var anioD = L.anioDe("discapacidad_certificada");

  // Nombres que dicen de quién es cada cifra; se usan en las cifras sueltas y en la comparación entre localidades
  var NOMBRES = {
    diagnostico: "% de jóvenes de 15 a 28 años con diagnóstico de enfermedad mental o del comportamiento",
    gad_moderados_severos: "% de jóvenes de 15 a 28 años con síntomas de ansiedad moderados o severos (escala GAD-7)",
    cigarrillo_diario: "% de jóvenes que fumaron cigarrillo todos los días",
    hogar_spa: "% de jóvenes que viven en un hogar donde el consumo de sustancias psicoactivas es un problema",
    hogar_alcohol: "% de jóvenes que viven en un hogar donde el consumo de alcohol es un problema",
    consumo_abusivo: "Casos notificados de consumo abusivo de sustancias por cada 10.000 adolescentes y jóvenes de 12 a 28 años",
    fecundidad_10_14: "Nacimientos por cada 1.000 mujeres de 10 a 14 años",
    fecundidad_15_19: "Nacimientos por cada 1.000 mujeres de 15 a 19 años",
    fecundidad_20_24: "Nacimientos por cada 1.000 mujeres de 20 a 24 años",
    fecundidad_25_29: "Nacimientos por cada 1.000 mujeres de 25 a 29 años",
    mortalidad_15_29: "Muertes por cada 100.000 jóvenes de 15 a 29 años",
    intentos_suicidio: "Intentos de suicidio notificados por cada 10.000 adolescentes y jóvenes de 12 a 28 años"
  };
  var MENTAL = ["diagnostico", "gad_moderados_severos"];
  var CONSUMO = ["cigarrillo_diario", "hogar_spa", "hogar_alcohol"];
  var FECUNDIDAD = ["fecundidad_10_14", "fecundidad_15_19", "fecundidad_20_24", "fecundidad_25_29"];
  var EDADES_F = { fecundidad_10_14: "10 a 14 años", fecundidad_15_19: "15 a 19 años", fecundidad_20_24: "20 a 24 años",
                   fecundidad_25_29: "25 a 29 años" };

  // De mayor a menor en la localidad escogida, como en Participación
  function mayorAMenor(filas) {
    return filas.slice().sort(function (a, b) {
      var va = L.numero(a[0], loc), vb = L.numero(b[0], loc);
      return (vb === null ? -1 : vb) - (va === null ? -1 : va);
    });
  }
  // Barras de la localidad, de 0 a 100, con la línea de Bogotá y su cifra al pasar por la fila
  function grafico(titulo, filas) {
    var items = mayorAMenor(filas).map(function (f) {
      var conBogota = loc !== "Bogotá";
      return { nombre: f[1], v: L.numero(f[0], loc), texto: L.valor(f[0], loc), ref: conBogota ? L.numero(f[0], "Bogotá") : null,
               refTexto: conBogota ? "Jóvenes de Bogotá: " + (L.valor(f[0], "Bogotá") || "sin dato") : null };
    });
    return el("article", { clase: "grafico" }, [el("h3", { clase: "tarjeta-titulo" }, titulo), L.barras(items)]);
  }
  function nota(texto) { return el("p", { clase: "nota-bloque", texto: texto }); }
  // La tasa en grande, que es lo que se compara entre localidades, y debajo, en letra normal, los casos de la
  // localidad, para seguir cuántos son
  function tasa(clave, casos, numero, ancla, tema) {
    var n = L.personas(clave, loc);
    return L.dato(clave, { titulo: NOMBRES[clave], llamada: L.llamada(numero, ancla, "Nota sobre " + tema),
                           detalle: n === null ? null : L.miles(n) + " " + casos + " " + loc + "." });
  }
  // Muertes que cuenta Bogotá y que no están en ninguna localidad (Sumapaz y residentes sin localidad conocida)
  var fueraM = (L.personas("mortalidad_15_29", "Bogotá") || 0) - L.D.territorios.reduce(function (s, t) {
    return t === "Bogotá" ? s : s + (L.personas("mortalidad_15_29", t) || 0); }, 0);

  main.appendChild(L.bloque("Lo que responden los jóvenes en la encuesta", null, [
    el("div", { clase: "rejilla-2" }, [
      grafico(["Salud mental", L.llamada("1", "salud-mental", "Nota sobre salud mental"), ", jóvenes de 15 a 28 años de " + loc + ", " + anio], [
        ["diagnostico", "Con diagnóstico de enfermedad mental o del comportamiento"],
        ["gad_moderados_severos", "Con síntomas de ansiedad moderados o severos (escala GAD-7)"]
      ]),
      grafico(["Consumo de sustancias", L.llamada("2", "consumo-sustancias", "Nota sobre consumo de sustancias"), ", jóvenes de 14 a 28 años de " + loc + ", " + anio], [
        ["cigarrillo_diario", "Fumaron cigarrillo todos los días"],
        ["hogar_spa", "Viven en un hogar donde el consumo de sustancias psicoactivas es un problema"],
        ["hogar_alcohol", "Viven en un hogar donde el consumo de alcohol es un problema"]
      ])
    ]),
    loc === "Bogotá" ? null : el("div", { clase: "leyenda-referencia" }, [el("span", { clase: "linea" }), "Jóvenes de Bogotá"]),
    L.fuente("SDP, Encuesta Multipropósito " + anio + ".")
  ]));

  // Las cuatro tasas juntas, con una sola nota y una sola fuente; el orden es el de salud.html
  main.appendChild(L.bloque("Lo que registran los servicios de salud",
    "Casos de " + anioS + " convertidos en tasas, para poder comparar localidades de distinto tamaño. Debajo de cada tasa van los casos de " + loc + ".", [
    el("div", { clase: "datos datos-doble" }, [
      tasa("consumo_abusivo", "casos notificados en", "3", "consumo-abusivo", "consumo abusivo notificado"),
      tasa("fecundidad_15_19", "nacimientos de madres de 15 a 19 años en", "4", "fecundidad", "fecundidad"),
      tasa("mortalidad_15_29", "muertes en", "5", "mortalidad", "mortalidad de jóvenes"),
      tasa("intentos_suicidio", "intentos notificados en", "6", "intentos-suicidio", "intentos de suicidio")
    ]),
    nota("El consumo abusivo y los intentos de suicidio son casos que llegan a un servicio y se notifican, no el número de " +
      "jóvenes que consumen o que lo intentan, así que dependen también de cuánto se notifica en cada localidad. Las cifras de " +
      anioS + " son preliminares, salvo los intentos de suicidio. El total de Bogotá incluye " + L.miles(fueraM) + " muertes que " +
      "no aparecen en ninguna localidad, porque son de Sumapaz o de residentes sin localidad conocida."),
    L.fuente("SDS, SaluData (VESPA, nacimientos, defunciones DANE-RUAF-ND y SISVECOS), " + anioS + ", y proyecciones SDP-DANE.")
  ]));

  // Todo lo que compara localidades va al final. La fecundidad entra a la lista con sus cuatro grupos de edad y, al
  // escogerla, debajo sale el número de nacimientos de la localidad
  var rk = el("article", { clase: "grafico" });
  L.ranking(rk, MENTAL.concat(CONSUMO, ["consumo_abusivo"], FECUNDIDAD, ["mortalidad_15_29", "intentos_suicidio"])
    .map(function (k) { return [k, NOMBRES[k]]; }), "diagnostico", {
    detalle: function (k) {
      var n = EDADES_F[k] ? L.personas(k, loc) : null;
      return n === null ? null : L.miles(n) + " nacimientos de madres de " + EDADES_F[k] + " en " + loc + ".";
    }
  });

  // Discapacidad certificada: registro acumulado y sin tasa, así que lleva su propio gráfico, sin Bogotá, con la parte
  // de Bogotá que es de la localidad y la nota de que es un conteo
  var rkD = el("article", { clase: "grafico grafico-aparte" });
  L.ranking(rkD, [["discapacidad_certificada", "Jóvenes certificados con discapacidad"]], "discapacidad_certificada", {
    sinBogota: true,
    titulo: ["Jóvenes certificados con discapacidad por localidad, 2020 a " + anioD,
             L.llamada("7", "discapacidad", "Nota sobre discapacidad certificada")]
  });
  var nD = L.numero("discapacidad_certificada", loc), totalD = L.numero("discapacidad_certificada", "Bogotá");
  var fraseD = loc === "Bogotá" || nD === null ?
    "En Bogotá se certificaron con discapacidad " + L.miles(totalD) + " jóvenes de 2020 a " + anioD + ", que tenían de 14 a 28 años al certificarse." :
    "De los " + L.miles(totalD) + " jóvenes certificados con discapacidad en Bogotá de 2020 a " + anioD + ", que tenían de 14 a 28 años " +
      "al certificarse, " + L.miles(nD) + " son de " + loc + ", el " + L.decimal(100 * nD / totalD, 1) + " %.";
  var fueraD = totalD - L.D.territorios.reduce(function (s, t) { return t === "Bogotá" ? s : s + (L.numero("discapacidad_certificada", t) || 0); }, 0);
  main.appendChild(L.bloque("Comparación entre localidades", null, [
    rk,
    rkD,
    el("p", { clase: "frase-conteo", texto: fraseD }),
    nota("Jóvenes de 14 a 28 años son las personas que tenían esa edad cuando se certificaron, entre 2020 y " + anioD + ". El total de " +
      "Bogotá incluye " + L.miles(fueraD) + " personas que no aparecen en ninguna localidad del gráfico, porque son de Sumapaz, " +
      "fueron trasladadas o no tienen localidad conocida. Es un conteo y no una tasa, así que depende también de cuántas " +
      "personas viven en cada localidad. Los datos son preliminares y SaluData los actualiza permanentemente."),
    L.fuente("SDS, SaluData, registro de certificación de discapacidad, 2020 a " + anioD + ".")
  ]));
});
