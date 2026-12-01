// Sección 2: educación, en su año más reciente, en verde como en el tablero CIJ. Sigue el estilo de Características:
// cifras sueltas y sin caja, cada una con su nombre.
Lupa.iniciar("educacion", "Educación", function (main, loc) {
  "use strict";
  var L = Lupa, el = L.el;

  // Nombres con la redacción de la Lupa anterior, que dice sobre quiénes se calcula cada cifra. Se usan en las
  // cifras y en la comparación entre localidades, para que una cifra tenga un solo nombre.
  var NOMBRES = {
    estudia: "% de jóvenes de 14 a 28 años que estudian actualmente",
    nivel_superior: "% de jóvenes de 18 a 28 años que cursan o cursaron educación superior"
  };

  main.appendChild(L.bloque("Cuántos estudian", null, [el("div", { clase: "datos datos-doble" }, [
    L.dato("estudia", { titulo: NOMBRES.estudia }),
    L.dato("nivel_superior", { titulo: NOMBRES.nivel_superior })
  ])]));

  // Nivel educativo, de 18 a 28 años: el más alto alcanzado o el que cursa.
  var niveles = [
    { clave: "nivel_secundaria", nombre: "Hasta básica secundaria", color: "#5cc59c", textoOscuro: true },
    { clave: "nivel_media", nombre: "Media", color: "#1eaf76", textoOscuro: true },
    { clave: "nivel_tecnico", nombre: "Técnico o tecnológico", color: "#14734e" },
    { clave: "nivel_universitario", nombre: "Universitario o posgrado", color: "#0d4b33" }
  ];
  // Nota del nivel educativo: la cifra no es de quienes terminaron, y sin la nota se lee así.
  main.appendChild(L.bloque(["Nivel educativo de 18 a 28 años", L.llamada("1", "nivel-educativo", "Nota sobre el nivel educativo")], null, [
    el("article", { clase: "grafico" }, [L.apilada(niveles)]),
    el("p", { clase: "nota-bloque", texto: "El nivel educativo es el que la persona cursa hoy o el más alto al que llegó, " +
      "lo haya terminado o no. Quien cursa o cursó educación superior está hoy en un técnico, un tecnológico, la universidad " +
      "o un posgrado, o llegó a alguno de esos niveles aunque no tenga el título." })
  ]));

  // Colegios de la localidad, con los boletines de la SED. Son cifras de los colegios que quedan en la localidad,
  // no de los jóvenes que viven en ella
  var donde = loc === "Bogotá" ? "Bogotá" : "la localidad";
  main.appendChild(L.bloque(["Colegios de " + donde, L.llamada("2", "colegios", "Nota sobre los colegios")], null, [
    el("article", { clase: "grafico" }, [el("h3", { clase: "tarjeta-titulo", texto: "Educación media, " + L.anioDe("aprobacion_media_oficial") }),
                                          tablaMedia(),
      el("p", { clase: "nota-bloque", texto: "La diferencia es la tasa de los colegios oficiales menos la de los privados, en puntos porcentuales." })]),
    el("article", { clase: "grafico grafico-aparte" }, [el("h3", { clase: "tarjeta-titulo", texto: "Puntaje global en Saber 11 (de 0 a 500), " + L.anioDe("saber11_oficial") }),
      saber()]),
    L.fuente("Secretaría de Educación del Distrito, boletines «Caracterización del sector educativo 2024». Son cifras de los " +
      "colegios que quedan en " + donde + ".")
  ]));

  // En el orden de la página. Las cifras de los colegios llevan el nombre del catálogo, que dice el sector, y el
  // título del ranking dice su año
  var colegios = ["aprobacion_media_oficial", "aprobacion_media_no_oficial", "reprobacion_media_oficial",
                  "reprobacion_media_no_oficial", "desercion_media_oficial", "desercion_media_no_oficial",
                  "saber11_oficial", "saber11_privado"].map(function (k) { return [k, L.D.indicadores[k].nombre]; });
  var rk = el("article", { clase: "grafico" });
  L.ranking(rk, [["estudia", NOMBRES.estudia], ["nivel_superior", NOMBRES.nivel_superior]].concat(colegios), "estudia");
  main.appendChild(L.bloque("Comparación entre localidades", null, [rk]));

  // Tabla de educación media: las tres tasas, en colegios oficiales y privados (la SED los llama no oficiales), como
  // la Lupa anterior, y la diferencia en puntos porcentuales (oficiales menos privados), para que diga algo de una vez
  function tablaMedia() {
    var cabeza = el("tr", {}, [el("th", { scope: "col", texto: "Tasa" }), el("th", { clase: "num", scope: "col", texto: "Oficiales" }),
                               el("th", { clase: "num", scope: "col", texto: "Privados" }),
                               el("th", { clase: "num", scope: "col", texto: "Diferencia en p.p." })]);
    var cuerpo = el("tbody", {}, [["Aprobación", "aprobacion"], ["Reprobación", "reprobacion"], ["Deserción", "desercion"]].map(function (f) {
      var o = L.numero(f[1] + "_media_oficial", loc), p = L.numero(f[1] + "_media_no_oficial", loc);
      var dif = o === null || p === null ? null : Math.round(10 * (o - p)) / 10;
      return el("tr", {}, [el("td", { texto: f[0] }),
                           el("td", { clase: "num", texto: L.valor(f[1] + "_media_oficial", loc) || "Sin dato" }),
                           el("td", { clase: "num", texto: L.valor(f[1] + "_media_no_oficial", loc) || "Sin dato" }),
                           el("td", { clase: "num", texto: dif === null ? "Sin dato" : (dif > 0 ? "+" : "") + L.decimal(dif, 1) })]);
    }));
    return el("div", { clase: "tabla-contenedor" }, [el("table", { clase: "tabla" }, [el("thead", {}, [cabeza]), cuerpo])]);
  }

  // Saber 11: una sola pista de 0 a 500 con los dos sectores, círculo para los distritales y cuadrado para los
  // privados, y entre los dos el tramo de la diferencia. La cifra menor va a la izquierda de su marca y la mayor a la
  // derecha, para que no se monten cuando quedan cerca
  function saber() {
    var sectores = [{ clave: "saber11_oficial", nombre: "Colegios distritales", forma: "circulo" },
                    { clave: "saber11_privado", nombre: "Colegios privados", forma: "cuadro" }];
    sectores.forEach(function (s) { s.v = L.numero(s.clave, loc); s.texto = L.valor(s.clave, loc); });
    var hay = sectores.filter(function (s) { return s.v !== null; }).sort(function (a, b) { return a.v - b.v; });
    var pista = el("div", { clase: "saber-pista" });
    function poner(clase, texto, desde, ancho) {
      var s = el("span", { clase: clase, texto: texto });
      s.style.left = (100 * desde / 500) + "%";
      if (ancho !== undefined) s.style.width = (100 * ancho / 500) + "%";
      pista.appendChild(s);
    }
    var etiqueta = sectores.map(function (s) { return s.nombre + " " + (s.texto || "sin dato"); }).join(", ") + ", de 500";
    if (hay.length === 2) {
      var dif = L.decimal(Math.round(10 * (hay[1].v - hay[0].v)) / 10, 1) + " puntos de diferencia";
      poner("saber-tramo", "", hay[0].v, hay[1].v - hay[0].v);
      poner("saber-dif", dif, (hay[0].v + hay[1].v) / 2);
      etiqueta += "; " + dif;
    }
    hay.forEach(function (s, i) {
      poner("saber-marca saber-" + s.forma, "", s.v);
      poner(hay.length === 2 && i === 0 ? "saber-cifra a-la-izquierda" : "saber-cifra", s.texto, s.v);
    });
    return el("div", { clase: "saber" }, [
      el("div", { role: "img", "aria-label": etiqueta }, [pista,
        el("div", { clase: "saber-escala" }, [el("span", { texto: "0" }), el("span", { texto: "500" })])]),
      el("ul", { clase: "leyenda saber-leyenda" }, sectores.map(function (s) {
        return el("li", {}, [el("i", { clase: "saber-" + s.forma }), s.v === null ? s.nombre + ", sin dato" : s.nombre]);
      }))
    ]);
  }
});
