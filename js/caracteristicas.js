// Sección 1: características de los jóvenes y pobreza, en el año escogido.
Lupa.iniciar("caracteristicas", "Características de los jóvenes", function (main, loc, anio) {
  "use strict";
  var L = Lupa, el = L.el, D = L.D;

  // Cuántos son y dónde está la localidad
  var tarjetas = el("div", { clase: "rejilla" }, [
    L.tarjeta("jovenes", { titulo: "Jóvenes de 14 a 28 años", principal: "personas", grande: true }),
    L.tarjeta("jovenes", { titulo: "Parte de la población que es joven", personas: false }),
    loc === "Bogotá" ? null : L.tarjeta("parte_bogota", { titulo: "Parte de los jóvenes de Bogotá", personas: false, sinBogota: true }),
    L.tarjeta("mujeres", { titulo: "Mujeres jóvenes", unidad: "mujeres" })
  ]);
  var mapa = el("article", { clase: "tarjeta" }, [el("h3", { clase: "tarjeta-titulo", texto: "Ubicación" }), L.mapa()]);
  main.appendChild(L.bloque("Cuántos son", null, [el("div", { clase: "rejilla-2" }, [tarjetas, mapa])]));

  // Por edad, con las etapas de la Política Pública Distrital de Juventud
  var etapas = [
    { clave: "edad_14_17", nombre: "14 a 17 años", color: "#f79297", textoOscuro: true },
    { clave: "edad_18_22", nombre: "18 a 22 años", color: "#f4676e", textoOscuro: true },
    { clave: "edad_23_28", nombre: "23 a 28 años", color: "#c35258" }
  ];
  main.appendChild(L.bloque("Por edad", "Parte de los jóvenes en cada etapa.", [el("article", { clase: "tarjeta" }, [L.apilada(etapas)])]));

  // Pobreza
  main.appendChild(L.bloque("Pobreza", "Jóvenes en hogares en pobreza monetaria o multidimensional.", [el("div", { clase: "rejilla" }, [
    L.tarjeta("pobreza_monetaria", { unidad: "jóvenes en pobreza" }),
    L.tarjeta("pobreza_multidimensional", { unidad: "jóvenes en pobreza" })
  ])]));

  // UTIEM de la localidad
  var utiem = el("article", { clase: "tarjeta" }, [el("h3", { clase: "tarjeta-titulo", texto: "Pobreza monetaria juvenil por UTIEM, " + anio })]);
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
      var v = u.monetaria[anio][0], t = u.monetaria[anio][1];
      var nota = (t !== null ? L.miles(t) + " jóvenes en pobreza" : "") +
        (u.tambien && u.tambien.length && loc !== "Bogotá" ? (t !== null ? ". " : "") + "También tiene parte en " + u.tambien.join(" y ") : "");
      return { nombre: u.nombre, v: v, texto: v === null ? null : L.decimal(v, 1) + " %", ref: bog, nota: nota };
    })));
  }
  main.appendChild(L.bloque("Dentro de la localidad", "Las UTIEM son grupos de UPZ. La línea marca la cifra de Bogotá.", [utiem]));

  // Todas las localidades
  var rk = el("article", { clase: "tarjeta" });
  L.ranking(rk, [
    ["jovenes", "Parte de la población que es joven"], ["mujeres", "Mujeres jóvenes"],
    ["edad_14_17", "Parte de los jóvenes de 14 a 17 años"],
    ["pobreza_monetaria", "Pobreza monetaria"], ["pobreza_multidimensional", "Pobreza multidimensional"]
  ], "pobreza_monetaria");
  main.appendChild(L.bloque("Comparación entre localidades", "Haga clic en una localidad para verla.", [rk]));
});
