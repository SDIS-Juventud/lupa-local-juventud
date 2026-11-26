// Sección 4: participación, en el año escogido. Las preguntas existen desde 2025.
Lupa.iniciar("participacion", "Participación", function (main, loc, anio) {
  "use strict";
  var L = Lupa, el = L.el, D = L.D;

  if (!L.existeEnAnio("ha_participado")) {
    main.appendChild(L.bloque("Espacios de participación", null, [
      L.aviso("Las preguntas de participación son nuevas en la Encuesta Multipropósito 2025. Escoja " +
        L.aniosDe("ha_participado").join(" o ") + " para verlas.")
    ]));
    return;
  }

  // Como en Pobreza: jóvenes frente a toda la población del territorio escogido, fuerte y claro en el color de la
  // sección. Toda la población es la de 10 años y más, porque la pregunta se hace desde esa edad
  var fila = function (clave, nombre, clase) {
    return { nombre: nombre, v: L.numero(clave, loc), texto: L.valor(clave, loc), clase: clase };
  };
  var participo = el("article", { clase: "grafico" }, [
    el("h3", { clase: "tarjeta-titulo" }, ["Ha participado en espacios promovidos por la administración",
                                            L.llamada("3", "ha-participado", "La pregunta de la encuesta"), ", " + anio]),
    L.barras([fila("ha_participado", "Jóvenes de " + loc),
              fila("ha_participado_total", "Toda la población de " + loc + " (10 años y más)", "localidad-total")])
  ]);
  main.appendChild(L.bloque("Espacios de participación", null, [el("div", { clase: "rejilla-2" }, [participo])]));

  // Cada frase va sin el prefijo del indicador («De acuerdo: », «No participa: ») y con mayúscula inicial.
  function items(claves, quitar) {
    return claves.map(function (k) {
      var frase = D.indicadores[k].nombre.replace(quitar, "");
      return { nombre: frase.charAt(0).toUpperCase() + frase.slice(1), v: L.numero(k, loc), texto: L.valor(k, loc),
               ref: loc === "Bogotá" ? null : L.numero(k, "Bogotá") };
    });
  }
  function lineaBogota() {
    return loc === "Bogotá" ? null : el("div", { clase: "leyenda-referencia" }, [el("span", { clase: "linea" }), "Jóvenes de Bogotá"]);
  }

  // De mayor a menor en la localidad escogida, igual que las razones
  var mayorAMenor = function (a, b) {
    var va = L.numero(a, loc), vb = L.numero(b, loc);
    return (vb === null ? -1 : vb) - (va === null ? -1 : va);
  };
  var opiniones = ["opinion_1", "opinion_2", "opinion_3", "opinion_4"].sort(mayorAMenor);
  main.appendChild(L.bloque("Qué opinan", null, [
    el("article", { clase: "grafico" }, [
      el("h3", { clase: "tarjeta-titulo" }, ["Jóvenes de " + loc + " de acuerdo", L.llamada("4", "de-acuerdo", "La pregunta de la encuesta"),
                                              " con cada frase, " + anio]),
      L.barras(items(opiniones, /^De acuerdo: /)), lineaBogota()])
  ]));

  // De mayor a menor en la localidad escogida, con "Otra razón" al final y las que no tienen dato después.
  var razones = Object.keys(D.indicadores).filter(function (k) { return k.indexOf("razon_") === 0; });
  razones.sort(function (a, b) {
    var otraA = /otra razón/i.test(D.indicadores[a].nombre), otraB = /otra razón/i.test(D.indicadores[b].nombre);
    if (otraA !== otraB) return otraA ? 1 : -1;
    return mayorAMenor(a, b);
  });
  main.appendChild(L.bloque("Por qué no participan", null, [
    el("article", { clase: "grafico" }, [
      el("h3", { clase: "tarjeta-titulo" }, ["Razón principal", L.llamada("5", "razon-no-participa", "La pregunta de la encuesta"),
                                              " de los jóvenes de " + loc + " para no participar, " + anio]),
      L.barras(items(razones, /^No participa: /)), lineaBogota()])
  ]));

  // Los nombres dicen que las cifras son de jóvenes, como en las demás secciones
  var rk = el("article", { clase: "grafico" });
  L.ranking(rk, [
    ["ha_participado", "% de jóvenes que han participado en espacios promovidos por la administración"],
    ["opinion_1", "% de jóvenes de acuerdo con que la gente se queja pero no participa"],
    ["opinion_2", "% de jóvenes de acuerdo con que la ciudadanía es más escuchada hoy que antes"],
    ["opinion_3", "% de jóvenes de acuerdo con que solo se influye siendo amigo de un político"],
    ["opinion_4", "% de jóvenes de acuerdo con que hay espacios, pero es difícil incidir"]
  ]);
  main.appendChild(L.bloque("Comparación entre localidades", null, [rk]));
});
