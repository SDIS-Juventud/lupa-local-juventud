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
                                          tablaMedia()]),
    el("article", { clase: "grafico" }, [el("h3", { clase: "tarjeta-titulo", texto: "Saber 11, " + L.anioDe("saber11_oficial") }),
      el("div", { clase: "datos datos-doble" }, [
        L.dato("saber11_oficial", { titulo: "Puntaje global de los colegios distritales (de 0 a 500)" }),
        L.dato("saber11_privado", { titulo: "Puntaje global de los colegios privados (de 0 a 500)" })
      ])]),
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
  // la Lupa anterior
  function tablaMedia() {
    var cabeza = el("tr", {}, [el("th", { scope: "col", texto: "Tasa" }), el("th", { clase: "num", scope: "col", texto: "Oficiales" }),
                               el("th", { clase: "num", scope: "col", texto: "Privados" })]);
    var cuerpo = el("tbody", {}, [["Aprobación", "aprobacion"], ["Reprobación", "reprobacion"], ["Deserción", "desercion"]].map(function (f) {
      return el("tr", {}, [el("td", { texto: f[0] }),
                           el("td", { clase: "num", texto: L.valor(f[1] + "_media_oficial", loc) || "Sin dato" }),
                           el("td", { clase: "num", texto: L.valor(f[1] + "_media_no_oficial", loc) || "Sin dato" })]);
    }));
    return el("div", { clase: "tabla-contenedor" }, [el("table", { clase: "tabla" }, [el("thead", {}, [cabeza]), cuerpo])]);
  }
});
