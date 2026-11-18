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

  main.appendChild(L.bloque("Espacios de participación", "Jóvenes de 14 a 28 años. Las preguntas se hacen desde los 10 años.", [
    el("div", { clase: "rejilla" }, [L.tarjeta("ha_participado", { grande: true })])
  ]));

  // Cada frase va sin el prefijo del indicador («De acuerdo: », «No participa: ») y con mayúscula inicial.
  function items(claves, quitar) {
    return claves.map(function (k) {
      var frase = D.indicadores[k].nombre.replace(quitar, "");
      return { nombre: frase.charAt(0).toUpperCase() + frase.slice(1), v: L.numero(k, loc), texto: L.valor(k, loc),
               ref: loc === "Bogotá" ? null : L.numero(k, "Bogotá") };
    });
  }
  function lineaBogota() {
    return loc === "Bogotá" ? null : el("div", { clase: "leyenda-referencia" }, [el("span", { clase: "linea" }), document.createTextNode("Bogotá")]);
  }

  main.appendChild(L.bloque("Qué opinan", "Parte de los jóvenes que está de acuerdo con cada frase (4 y 5 en una escala de 1 a 5).", [
    el("article", { clase: "grafico" }, [L.barras(items(["opinion_1", "opinion_2", "opinion_3", "opinion_4"], /^De acuerdo: /)), lineaBogota()])
  ]));

  // De mayor a menor en la localidad escogida, con "Otra razón" al final y las que no tienen dato después.
  var razones = Object.keys(D.indicadores).filter(function (k) { return k.indexOf("razon_") === 0; });
  razones.sort(function (a, b) {
    var otraA = /otra razón/i.test(D.indicadores[a].nombre), otraB = /otra razón/i.test(D.indicadores[b].nombre);
    if (otraA !== otraB) return otraA ? 1 : -1;
    var va = L.numero(a, loc), vb = L.numero(b, loc);
    return (vb === null ? -1 : vb) - (va === null ? -1 : va);
  });
  main.appendChild(L.bloque("Por qué no participan", "Razón principal para no participar, entre quienes no han participado, de la más a la menos mencionada.", [
    el("article", { clase: "grafico" }, [L.barras(items(razones, /^No participa: /)), lineaBogota()])
  ]));

  var rk = el("article", { clase: "grafico" });
  L.ranking(rk, [
    ["ha_participado", "Ha participado en espacios de la administración"],
    ["opinion_1", "De acuerdo: la gente se queja pero no participa"],
    ["opinion_2", "De acuerdo: la ciudadanía es más escuchada"],
    ["opinion_3", "De acuerdo: solo se influye siendo amigo de un político"],
    ["opinion_4", "De acuerdo: hay espacios pero es difícil incidir"]
  ]);
  main.appendChild(L.bloque("Comparación entre localidades", "Haga clic en una localidad para verla.", [rk]));
});
