// Sección de pobreza, en el año escogido. Va después de Educación y mercado laboral, en azul petróleo.
Lupa.iniciar("pobreza", "Pobreza", function (main, loc, anio) {
  "use strict";
  var L = Lupa, el = L.el, D = L.D;

  // Nombres con la redacción de la apertura de Características, que dice sobre qué total se calcula la cifra.
  var NOMBRES = {
    pobreza_monetaria: "% de jóvenes en hogares en pobreza monetaria",
    pobreza_multidimensional: "% de jóvenes en hogares en pobreza multidimensional"
  };

  // Jóvenes y toda la población (de todas las edades) del territorio escogido: fuerte los jóvenes y claro toda la
  // población. Bogotá no va al lado; se ve escogiéndola. Las cifras no se repiten sueltas arriba
  // El número junto al título lleva a la definición en Fuentes y notas
  var comparar = function (titulo, nota, ancla, jovenes, total) {
    var fila = function (clave, nombre, clase) {
      return { nombre: nombre, v: L.numero(clave, loc), texto: L.valor(clave, loc), clase: clase };
    };
    var filas = [fila(jovenes, "Jóvenes de " + loc), fila(total, "Toda la población de " + loc, "localidad-total")];
    return el("article", { clase: "grafico" }, [
      el("h3", { clase: "tarjeta-titulo" }, [titulo, L.llamada(nota, ancla, "Cómo se mide la " + titulo.toLowerCase()), ", " + anio]),
      L.barras(filas)
    ]);
  };
  main.appendChild(L.bloque("Jóvenes en pobreza", null, [el("div", { clase: "rejilla-2" }, [
    comparar("Pobreza monetaria", "1", "pobreza-monetaria", "pobreza_monetaria", "pobreza_monetaria_total"),
    comparar("Pobreza multidimensional", "2", "pobreza-multidimensional", "pobreza_multidimensional", "pobreza_multidimensional_total")
  ])]));

  // UTIEM de la localidad. Es el único bloque con bajada, porque explica qué es una UTIEM.
  var utiem = el("article", { clase: "grafico" }, [el("h3", { clase: "tarjeta-titulo", texto: "Pobreza monetaria juvenil por UTIEM, " + anio })]);
  var conAnio = function (u) { return u.monetaria && Object.prototype.hasOwnProperty.call(u.monetaria, anio); };
  var todas = [];
  Object.keys(D.utiem).forEach(function (l) { D.utiem[l].forEach(function (u) { todas.push(u); }); });
  if (!todas.some(conAnio)) {
    utiem.appendChild(L.aviso("No hay datos por UTIEM de " + anio + ". La base de 2021 no trae UTIEM; escoja 2025 para verlas."));
  } else {
    var lista;
    if (loc === "Bogotá") {
      var vistas = {};
      lista = todas.filter(function (u) { if (vistas[u.nombre] || !conAnio(u)) return false; vistas[u.nombre] = 1; return true; });
      lista.sort(function (a, b) { return (b.monetaria[anio][0] || 0) - (a.monetaria[anio][0] || 0); });
      lista = lista.slice(0, 10);
      utiem.appendChild(el("p", { clase: "bloque-bajada", texto: "Las 10 UTIEM con la parte más alta de jóvenes en pobreza monetaria." }));
    } else {
      lista = (D.utiem[loc] || []).filter(conAnio);
      lista.sort(function (a, b) { return (b.monetaria[anio][0] || 0) - (a.monetaria[anio][0] || 0); });
    }
    var bog = L.numero("pobreza_monetaria", "Bogotá");
    utiem.appendChild(L.barras(lista.map(function (u) {
      var v = u.monetaria[anio][0], t = u.monetaria[anio][1], n = u.monetaria[anio][2];
      var nota = (t !== null ? L.miles(t) + " jóvenes en pobreza" : "") +
        (u.tambien && u.tambien.length && loc !== "Bogotá" ? (t !== null ? ". " : "") + "También tiene parte en " + u.tambien.join(" y ") : "");
      return { nombre: u.nombre, v: v, texto: v === null ? null : L.decimal(v, 1) + " %" + L.marcaCasos(n), ref: bog, nota: nota };
    })));
  }
  // La bajada dice el número que marca la línea. En 2021 no hay UTIEM, así que no habla de la línea
  var bajada = "Las UTIEM son grupos de UPZ." + (todas.some(conAnio) ?
    " La línea marca la pobreza monetaria de los jóvenes de Bogotá, " + L.valor("pobreza_monetaria", "Bogotá") + "." : "");
  main.appendChild(L.bloque(loc === "Bogotá" ? "Dentro de Bogotá" : "Dentro de la localidad", bajada, [utiem]));

  // Todas las localidades
  var rk = el("article", { clase: "grafico" });
  L.ranking(rk, [
    ["pobreza_monetaria", NOMBRES.pobreza_monetaria], ["pobreza_multidimensional", NOMBRES.pobreza_multidimensional]
  ], "pobreza_monetaria");
  main.appendChild(L.bloque("Comparación entre localidades", null, [rk]));
});
