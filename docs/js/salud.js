// Sección 3: salud integral y autocuidado, en su año más reciente.
Lupa.iniciar("salud", "Salud integral y autocuidado", function (main, loc, anio) {
  "use strict";
  var L = Lupa, el = L.el, D = L.D;

  // Nombres que dicen de quién es cada cifra, como en las demás secciones. Se usan arriba y en la comparación
  // entre localidades, para que una cifra tenga un solo nombre.
  var NOMBRES = {
    diagnostico: "% de jóvenes de 15 a 28 años con diagnóstico de enfermedad mental o del comportamiento",
    satisfaccion: "Satisfacción con la vida de los jóvenes de 15 a 28 años, de 0 a 10",
    felicidad: "Qué tan felices se sintieron ayer los jóvenes de 15 a 28 años, de 0 a 10",
    preocupacion: "Qué tan preocupados se sintieron ayer los jóvenes de 15 a 28 años, de 0 a 10",
    gad_moderados_severos: "% de jóvenes de 15 a 28 años con ansiedad moderada o severa",
    cigarrillo: "% de jóvenes que fumaron cigarrillo en los últimos 30 días",
    cigarrillo_diario: "% de jóvenes que fumaron todos los días",
    hogar_spa: "% de jóvenes que viven en un hogar donde el consumo de SPA es un problema",
    hogar_alcohol: "% de jóvenes que viven en un hogar donde el consumo de alcohol es un problema"
  };

  // Salud mental, de 15 a 28 años
  var mental = el("div", { clase: "ficha ficha-doble" }, [
    L.tarjeta("diagnostico", { titulo: NOMBRES.diagnostico }),
    L.tarjeta("satisfaccion", { titulo: NOMBRES.satisfaccion }),
    L.tarjeta("felicidad", { titulo: NOMBRES.felicidad }),
    L.tarjeta("preocupacion", { titulo: NOMBRES.preocupacion })
  ]);
  // Semáforo de la guía de identidad: lo bueno a la izquierda en azul, lo neutral en gris y lo malo en coral.
  var ansiedad = [
    { clave: "gad_sin", nombre: "Sin síntomas", color: "#1e7895" },
    { clave: "gad_leves", nombre: "Leves", color: "#bbb4ae", textoOscuro: true },
    { clave: "gad_moderados", nombre: "Moderados", color: "#e86269" },
    { clave: "gad_severos", nombre: "Severos", color: "#c35258" }
  ];
  main.appendChild(L.bloque("Salud mental", null, [mental, el("article", { clase: "grafico" }, [
      el("h3", { clase: "tarjeta-titulo", texto: "Síntomas de ansiedad de los jóvenes de 15 a 28 años (escala GAD-7)" }), L.apilada(ansiedad)
    ])]));

  // Consumo de sustancias
  main.appendChild(L.bloque("Consumo de sustancias", null, [el("div", { clase: "ficha ficha-doble" }, [
      L.tarjeta("cigarrillo", { titulo: NOMBRES.cigarrillo }), L.tarjeta("cigarrillo_diario", { titulo: NOMBRES.cigarrillo_diario }),
      L.tarjeta("hogar_spa", { titulo: NOMBRES.hogar_spa }),
      L.tarjeta("hogar_alcohol", { titulo: NOMBRES.hogar_alcohol })
    ])]));

  // Embarazo: solo Bogotá
  var emb = el("div", { clase: "ficha ficha-doble" });
  D.embarazo.forEach(function (e) {
    var v = e.v[anio];
    var hijos = [el("h3", { clase: "tarjeta-titulo", texto: e.nombre })];
    if (v === undefined) {
      hijos.push(el("p", { clase: "tarjeta-cifra sin-dato", texto: "Sin dato de " + anio }));
    } else {
      hijos.push(el("p", { clase: "tarjeta-cifra" + (v === null ? " sin-dato" : ""), texto: v === null ? "Sin dato" : L.decimal(v, 1) + " %" + L.marcaCasos(e.n ? e.n[anio] : null) }));
    }
    emb.appendChild(el("article", { clase: "tarjeta" }, hijos));
  });
  main.appendChild(L.bloque("Embarazo adolescente en Bogotá", null, [emb]));

  var rk = el("article", { clase: "grafico" });
  L.ranking(rk, [
    ["diagnostico", NOMBRES.diagnostico], ["satisfaccion", NOMBRES.satisfaccion],
    ["gad_moderados_severos", NOMBRES.gad_moderados_severos],
    ["cigarrillo", NOMBRES.cigarrillo], ["cigarrillo_diario", NOMBRES.cigarrillo_diario],
    ["hogar_spa", NOMBRES.hogar_spa], ["hogar_alcohol", NOMBRES.hogar_alcohol]
  ], "cigarrillo");
  main.appendChild(L.bloque("Comparación entre localidades", null, [rk]));
});
