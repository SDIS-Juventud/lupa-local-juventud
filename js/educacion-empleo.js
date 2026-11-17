// Sección 2: educación y mercado laboral, en el año escogido. Educación va en verde y mercado laboral en morado,
// como en el tablero CIJ.
Lupa.iniciar("educacion", "Educación y mercado laboral", function (main, loc) {
  "use strict";
  var L = Lupa, el = L.el;

  // Educación
  var niveles = [
    { clave: "nivel_secundaria", nombre: "Hasta básica secundaria", color: "#5cc59c", textoOscuro: true },
    { clave: "nivel_media", nombre: "Media", color: "#1eaf76", textoOscuro: true },
    { clave: "nivel_tecnico", nombre: "Técnico o tecnológico", color: "#14734e" },
    { clave: "nivel_universitario", nombre: "Universitario o posgrado", color: "#0d4b33" }
  ];
  main.appendChild(L.bloque("Educación", "Estudia actualmente es de 14 a 28 años. El nivel educativo es el más alto alcanzado o el que cursa, de 18 a 28 años.", [
    el("div", { clase: "rejilla" }, [
      L.tarjeta("estudia", { titulo: "Estudia actualmente (14 a 28 años)" }),
      L.tarjeta("nivel_superior", { titulo: "Con educación superior (18 a 28 años)" })
    ]),
    el("article", { clase: "tarjeta", style: "margin-top:16px" }, [L.apilada(niveles)])
  ]));

  // Mercado laboral, de 15 a 28 años. Fuerza de trabajo, ocupados y desocupados son las personas de cada tasa.
  function caja(texto, n, raiz) {
    return el("div", { clase: "caja" + (raiz ? " raiz" : "") }, [el("h4", { texto: texto }), el("p", { texto: n === null ? "Sin dato" : L.miles(n) })]);
  }
  var arbol = el("div", { clase: "arbol" }, [
    caja("Jóvenes en edad de trabajar", L.numero("pet", loc), true),
    el("div", { clase: "nivel nivel-fuerza sub" }, [
      el("div", { clase: "rama" }, [
        caja("Fuerza de trabajo", L.personas("participacion_laboral", loc)),
        el("div", { clase: "nivel sub" }, [caja("Ocupados", L.personas("ocupacion", loc)), caja("Desocupados", L.personas("desempleo", loc))])
      ]),
      caja("Fuera de la fuerza de trabajo", L.numero("fuera", loc))
    ])
  ]);
  var tasas = el("div", { clase: "rejilla" }, [
    L.tarjeta("participacion_laboral", { personas: false }),
    L.tarjeta("ocupacion", { personas: false }),
    L.tarjeta("desempleo", { personas: false }),
    L.tarjeta("informalidad", { personas: false })
  ]);
  var laboral = L.bloque("Mercado laboral",
    "De 15 a 28 años. La fuerza de trabajo son los ocupados y los desocupados. Participación y ocupación se calculan sobre la población en edad de trabajar, desempleo sobre la fuerza de trabajo e informalidad sobre los ocupados.",
    [el("article", { clase: "tarjeta" }, [arbol]), el("div", { style: "height:16px" }), tasas]);
  laboral.style.setProperty("--acento-osc", "var(--morado)");
  main.appendChild(laboral);

  // No estudia y no se encuentra ocupado
  var nsnt = L.bloque("No estudia y no se encuentra ocupado",
    "De 15 a 28 años, porque en la encuesta la población en edad de trabajar empieza a los 15. Incluye a quienes buscan empleo.",
    [el("div", { clase: "rejilla" }, [L.tarjeta("no_estudia_no_trabaja", { grande: true })])]);
  nsnt.style.setProperty("--acento-osc", "var(--morado)");
  main.appendChild(nsnt);

  // En el orden de la página; los indicadores laborales van en morado, como en el resto de la página.
  var M = "#663a93";
  var rk = el("article", { clase: "tarjeta" });
  L.ranking(rk, [
    ["estudia", "Estudia actualmente"], ["nivel_superior", "Con educación superior"],
    ["participacion_laboral", "Tasa de participación", M], ["ocupacion", "Tasa de ocupación", M],
    ["desempleo", "Tasa de desempleo", M], ["informalidad", "Informalidad", M],
    ["no_estudia_no_trabaja", "No estudia y no se encuentra ocupado", M]
  ], "no_estudia_no_trabaja");
  main.appendChild(L.bloque("Comparación entre localidades", "Haga clic en una localidad para verla.", [rk]));
});
