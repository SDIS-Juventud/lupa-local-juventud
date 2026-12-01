// Sección 3: mercado laboral, en su año más reciente, en morado como en el tablero CIJ. Sigue el estilo de
// Características: cifras sueltas y sin caja, cada una con su nombre.
Lupa.iniciar("laboral", "Mercado laboral", function (main, loc, anio) {
  "use strict";
  var L = Lupa, el = L.el;

  // Nombres con la redacción de la Lupa anterior, que dice sobre quiénes se calcula cada cifra. Se usan en las
  // cifras y en la comparación entre localidades, para que una cifra tenga un solo nombre.
  var NOMBRES = {
    participacion_laboral: "Tasa de participación",
    ocupacion: "Tasa de ocupación",
    desempleo: "Tasa de desempleo",
    informalidad: "% de jóvenes ocupados en la informalidad",
    no_estudia_no_trabaja: "% de jóvenes de 15 a 28 años que no estudian y no se encuentran ocupados"
  };

  // Un diagrama con todos los jóvenes según su actividad y si estudian, y al lado las tasas. Las cajas salen de
  // D.actividad, que arma el programa 6 para que sumen exacto.
  var tasas = el("div", { clase: "datos datos-tasas" }, [
    L.dato("participacion_laboral", { titulo: NOMBRES.participacion_laboral }),
    L.dato("ocupacion", { titulo: NOMBRES.ocupacion }),
    L.dato("desempleo", { titulo: NOMBRES.desempleo }),
    L.dato("informalidad", { titulo: NOMBRES.informalidad })
  ]);
  main.appendChild(L.bloque(["Actividad de los jóvenes", L.llamada("1", "mercado-laboral", "Nota sobre el mercado laboral")], null, [el("div", { clase: "laboral-bloque" }, [diagrama(), tasas])]));

  // «No estudia y no se encuentra ocupado» no va en un bloque aparte: su número y su porcentaje están en la leyenda
  // NOE del diagrama, y la cifra sigue en la comparación entre localidades.

  // En el orden de la página
  var rk = el("article", { clase: "grafico" });
  L.ranking(rk, [
    ["participacion_laboral", NOMBRES.participacion_laboral], ["ocupacion", NOMBRES.ocupacion],
    ["desempleo", NOMBRES.desempleo], ["informalidad", NOMBRES.informalidad],
    ["no_estudia_no_trabaja", NOMBRES.no_estudia_no_trabaja]
  ], "no_estudia_no_trabaja");
  main.appendChild(L.bloque("Comparación entre localidades", null, [rk]));

  // Diagrama del mercado laboral, como la figura de actividades de los jóvenes: los de 15 a 28 años en edad de
  // trabajar, repartidos en ocupados (formales e informales), fuera de la fuerza de trabajo y desocupados (estos dos
  // según estudien o no).
  // Los de 14 años no van, porque la encuesta no les pregunta por trabajo. El ancho de cada columna y el alto de cada
  // caja van según el número de jóvenes, con un mínimo para que se lea la cifra. Las cajas de quienes no estudian y
  // no se encuentran ocupados (NOE) llevan borde y la marca NOE.
  function diagrama() {
    var a = (L.D.actividad[loc] || {})[anio];
    if (!a) return L.aviso("No hay datos del mercado laboral de " + anio + ".");
    // Cada caja lleva * si sale de menos de 30 casos de la muestra (a.n trae los casos de cada caja)
    var casos = a.n || {};
    function cifra(n, clave) { return el("span", { clase: "laboral-cifra", texto: L.miles(n) + L.marcaCasos(casos[clave]) }); }
    function marca(texto) { return el("span", { clase: "laboral-marca", texto: texto }); }
    function parte(rotulo, n, clave, marcas) {
      marcas = marcas || [];
      var hijos = [el("span", { clase: "laboral-rotulo", texto: rotulo }), cifra(n, clave)];
      if (marcas.length) hijos.push(el("span", { clase: "laboral-marcas" }, marcas.map(marca)));
      var p = el("div", { clase: "laboral-parte" + (marcas.length ? " marcada" : "") }, hijos);
      p.style.setProperty("--peso", n);
      return p;
    }
    // Una caja en cero no se dibuja: no hay jóvenes en ella.
    function siHay(rotulo, n, clave, marcas) { return n > 0 ? parte(rotulo, n, clave, marcas) : null; }
    function columna(clase, rotulo, n, partes) {
      var col = el("div", { clase: "laboral-col " + clase }, [
        el("div", { clase: "laboral-cabeza" }, [el("span", { clase: "laboral-rotulo", texto: rotulo }), cifra(n, clase)]),
        el("div", { clase: "laboral-partes" }, partes.filter(function (x) { return x; }))
      ]);
      col.style.setProperty("--peso", n);
      return col;
    }

    var columnas = el("div", { clase: "laboral-columnas" }, [
      columna("ocupados", "Ocupados", a.ocupados, [
        siHay("Formales", a.formales, "formales"),
        siHay("Informales", a.informales, "informales")
      ]),
      columna("fuera", "Fuera de la fuerza de trabajo", a.fuera, [
        siHay("Estudian", a.fuera_estudian, "fuera_estudian"), siHay("No estudian", a.fuera_no_estudian, "fuera_no_estudian", ["NOE"])
      ]),
      columna("desocupados", "Desocupados", a.desocupados, [
        siHay("Estudian", a.desocupados_estudian, "desocupados_estudian"),
        siHay("No estudian", a.desocupados_no_estudian, "desocupados_no_estudian", ["NOE"])
      ])
    ]);
    var noe = L.valor("no_estudia_no_trabaja", loc);
    function leyenda(texto, nombre, n, parte) {
      return el("p", { clase: "laboral-leyenda" }, [marca(texto), document.createTextNode(" " + nombre + ": "),
        el("strong", { texto: L.miles(n) + L.marcaCasos(casos.noe) }), document.createTextNode(parte ? " (" + parte + ")" : "")]);
    }
    return el("div", { clase: "laboral" }, [
      el("p", { clase: "laboral-grupo-rotulo" }, [document.createTextNode("Jóvenes de 15 a 28 años en edad de trabajar "), cifra(a.pet, "pet")]),
      columnas,
      leyenda("NOE", "No estudian y no se encuentran ocupados", a.noe, noe)
    ]);
  }
});
