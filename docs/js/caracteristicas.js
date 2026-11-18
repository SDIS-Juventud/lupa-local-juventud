// Sección 1: características de los jóvenes y pobreza, en el año escogido.
Lupa.iniciar("caracteristicas", "Características de los jóvenes", function (main, loc, anio) {
  "use strict";
  var L = Lupa, el = L.el, D = L.D;

  // Nombres de las cifras con la redacción de la Lupa anterior, que dice sobre qué total se calcula cada
  // porcentaje. Se usan arriba y en la comparación entre localidades, para que una cifra tenga un solo nombre.
  var donde = loc === "Bogotá" ? "Bogotá" : "la localidad";
  var NOMBRES = {
    jovenes: "% de población joven con respecto al total de la población de ",
    parte_bogota: "% de población joven con respecto al total de jóvenes de Bogotá",
    mujeres: "% de mujeres con respecto al total de jóvenes de ",
    edad_14_17: "% de jóvenes de 14 a 17 años con respecto al total de jóvenes de "
  };

  // Cuántos son y dónde está la localidad. Las cifras van en fila y sin caja, con el nombre completo de cada una,
  // como en la Lupa anterior.
  var ficha = el("div", { clase: "ficha" }, [
    L.tarjeta("jovenes", { titulo: "Jóvenes en " + donde + ", " + anio, principal: "personas", grande: true }),
    L.tarjeta("jovenes", { titulo: NOMBRES.jovenes + donde }),
    loc === "Bogotá" ? null : L.tarjeta("parte_bogota", { titulo: NOMBRES.parte_bogota }),
    L.tarjeta("mujeres", { titulo: NOMBRES.mujeres + donde })
  ]);
  var mapa = el("article", { clase: "grafico" }, [
    el("h3", { clase: "tarjeta-titulo", texto: loc === "Bogotá" ? "Localidades de Bogotá" : "Ubicación de la localidad: " + loc }),
    L.mapa(false)
  ]);
  main.appendChild(L.bloque("Cuántos son", null, [el("div", { clase: "apertura" }, [ficha, mapa])]));

  // Por edad, con las etapas de la Política Pública Distrital de Juventud
  var etapas = [
    { clave: "edad_14_17", nombre: "14 a 17 años", color: "#f79297", textoOscuro: true },
    { clave: "edad_18_22", nombre: "18 a 22 años", color: "#f4676e", textoOscuro: true },
    { clave: "edad_23_28", nombre: "23 a 28 años", color: "#c35258" }
  ];
  main.appendChild(L.bloque("Por edad", "Parte de los jóvenes en cada etapa.", [el("article", { clase: "grafico" }, [L.apilada(etapas)])]));

  // Pobreza
  main.appendChild(L.bloque("Pobreza", "Jóvenes en hogares en pobreza monetaria o multidimensional.", [el("div", { clase: "rejilla" }, [
    L.tarjeta("pobreza_monetaria"),
    L.tarjeta("pobreza_multidimensional")
  ])]));

  // UTIEM de la localidad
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
      var v = u.monetaria[anio][0], t = u.monetaria[anio][1];
      var nota = (t !== null ? L.miles(t) + " jóvenes en pobreza" : "") +
        (u.tambien && u.tambien.length && loc !== "Bogotá" ? (t !== null ? ". " : "") + "También tiene parte en " + u.tambien.join(" y ") : "");
      return { nombre: u.nombre, v: v, texto: v === null ? null : L.decimal(v, 1) + " %", ref: bog, nota: nota };
    })));
  }
  main.appendChild(L.bloque(loc === "Bogotá" ? "Dentro de Bogotá" : "Dentro de la localidad", "Las UTIEM son grupos de UPZ. La línea marca la cifra de Bogotá.", [utiem]));

  // Todas las localidades
  var rk = el("article", { clase: "grafico" });
  L.ranking(rk, [
    ["jovenes", NOMBRES.jovenes + "la localidad"], ["mujeres", NOMBRES.mujeres + "la localidad"],
    ["edad_14_17", NOMBRES.edad_14_17 + "la localidad"],
    ["pobreza_monetaria", "Pobreza monetaria"], ["pobreza_multidimensional", "Pobreza multidimensional"]
  ], "pobreza_monetaria");
  main.appendChild(L.bloque("Comparación entre localidades", "Haga clic en una localidad para verla.", [rk]));
});
