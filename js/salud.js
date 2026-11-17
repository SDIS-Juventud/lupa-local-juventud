// Sección 3: salud integral y autocuidado, en el año escogido.
Lupa.iniciar("salud", "Salud integral y autocuidado", function (main, loc, anio) {
  "use strict";
  var L = Lupa, el = L.el, D = L.D;

  // Salud mental, de 15 a 28 años
  var mental = el("div", { clase: "rejilla" }, [
    L.tarjeta("diagnostico"),
    L.tarjeta("satisfaccion", { titulo: "Satisfacción con la vida, de 0 a 10" }),
    L.tarjeta("felicidad", { titulo: "Qué tan feliz se sintió ayer, de 0 a 10" }),
    L.tarjeta("preocupacion", { titulo: "Qué tan preocupado se sintió ayer, de 0 a 10" })
  ]);
  // Semáforo de la guía de identidad: lo bueno a la izquierda en azul, lo neutral en gris y lo malo en coral.
  var ansiedad = [
    { clave: "gad_sin", nombre: "Sin síntomas", color: "#1e7895" },
    { clave: "gad_leves", nombre: "Leves", color: "#bbb4ae", textoOscuro: true },
    { clave: "gad_moderados", nombre: "Moderados", color: "#e86269" },
    { clave: "gad_severos", nombre: "Severos", color: "#c35258" }
  ];
  main.appendChild(L.bloque("Salud mental",
    "De 15 a 28 años. El diagnóstico cuenta a quien tiene una enfermedad mental o del comportamiento diagnosticada que hoy le causa malestar o le exige medicamentos o tratamiento.",
    [mental, el("article", { clase: "tarjeta", style: "margin-top:16px" }, [
      el("h3", { clase: "tarjeta-titulo", texto: "Síntomas de ansiedad (escala GAD-7)" }), L.apilada(ansiedad)
    ])]));

  // Consumo de sustancias
  main.appendChild(L.bloque("Consumo de sustancias",
    "De 14 a 28 años. Las preguntas de SPA y alcohol son del hogar y no dicen quién consume; la encuesta no mide el consumo individual de SPA.",
    [el("div", { clase: "rejilla" }, [
      L.tarjeta("cigarrillo"), L.tarjeta("cigarrillo_diario"),
      L.tarjeta("hogar_spa", { titulo: "Vive en un hogar donde el consumo de SPA es un problema" }),
      L.tarjeta("hogar_alcohol", { titulo: "Vive en un hogar donde el consumo de alcohol es un problema" })
    ])]));

  // Embarazo: solo Bogotá
  var emb = el("div", { clase: "rejilla" });
  D.embarazo.forEach(function (e) {
    var v = e.v[anio], t = e.t[anio];
    var hijos = [el("h3", { clase: "tarjeta-titulo", texto: e.nombre })];
    if (v === undefined) {
      hijos.push(el("p", { clase: "tarjeta-cifra sin-dato", texto: "Sin dato de " + anio }));
    } else {
      hijos.push(el("p", { clase: "tarjeta-cifra" + (v === null ? " sin-dato" : ""), texto: v === null ? "Sin dato" : L.decimal(v, 1) + " %" }));
      if (t !== null && t !== undefined) hijos.push(el("p", { clase: "tarjeta-detalle", texto: L.miles(t) + " mujeres" }));
    }
    emb.appendChild(el("article", { clase: "tarjeta" }, hijos));
  });
  main.appendChild(L.bloque("Embarazo adolescente en Bogotá",
    "Solo para Bogotá, porque por localidad hay muy pocos casos en la muestra. Sobre el total de mujeres de cada edad.", [emb]));

  var rk = el("article", { clase: "tarjeta" });
  L.ranking(rk, [
    ["diagnostico", "Diagnóstico de enfermedad mental"], ["satisfaccion", "Satisfacción con la vida (0 a 10)"],
    ["gad_moderados_severos", "Ansiedad moderada o severa"],
    ["cigarrillo", "Fumó cigarrillo en los últimos 30 días"], ["cigarrillo_diario", "Fumó todos los días"],
    ["hogar_spa", "Hogar con problema de consumo de SPA"], ["hogar_alcohol", "Hogar con problema de consumo de alcohol"]
  ], "cigarrillo");
  main.appendChild(L.bloque("Comparación entre localidades", "Haga clic en una localidad para verla.", [rk]));
});
