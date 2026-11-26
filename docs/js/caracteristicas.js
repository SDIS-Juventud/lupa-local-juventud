// Sección 1: características de los jóvenes, en el año escogido.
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
    edad_14_17: "% de jóvenes de 14 a 17 años con respecto al total de jóvenes de ",
    etnico_indigena: "% de jóvenes que se reconocen como indígenas",
    etnico_negro: "% de jóvenes que se reconocen como negros, mulatos, afrodescendientes o afrocolombianos",
    etnico_otro: "% de jóvenes que se reconocen como raizales, palenqueros o Rrom",
    discapacidad: "% de jóvenes con discapacidad",
    orientacion_diversa: "% de jóvenes de 18 a 28 años que se reconocen como homosexuales o bisexuales"
  };

  // Cuántos son y dónde está la localidad. Arriba va el número de jóvenes en grande. Debajo, cada cifra suelta y
  // con aire, con el nombre completo de la Lupa anterior.
  var heroe = L.dato("jovenes", { titulo: "Jóvenes en " + (loc === "Bogotá" ? "Bogotá" : loc) + ", " + anio, principal: "personas", heroe: true });
  var datos = el("div", { clase: "datos" }, [
    L.dato("jovenes", { titulo: NOMBRES.jovenes + donde }),
    loc === "Bogotá" ? null : L.dato("parte_bogota", { titulo: NOMBRES.parte_bogota }),
    L.dato("mujeres", { titulo: NOMBRES.mujeres + donde })
  ]);
  // El mapa ocupa todo el alto de las cifras de la izquierda (clase apertura-mapa en estilos.css).
  var mapa = el("article", { clase: "grafico apertura-mapa" }, [
    el("h3", { clase: "tarjeta-titulo", texto: loc === "Bogotá" ? "Localidades de Bogotá" : "Ubicación de la localidad: " + loc }),
    L.mapa(false)
  ]);
  main.appendChild(L.bloque("Cuántos son", null, [el("div", { clase: "apertura" }, [el("div", {}, [heroe, datos]), mapa])]));

  // Pirámide por edad simple y sexo, como la del tablero CIJ. Al lado, las tres etapas con su número de jóvenes y
  // su porcentaje, que son las mismas cifras de la barra «Por grupos de edad».
  main.appendChild(L.bloque("Por edad y sexo", null, [piramide()]));

  // Por edad, con las etapas de la Política Pública Distrital de Juventud
  var etapas = [
    { clave: "edad_14_17", nombre: "14 a 17 años", color: "#f79297", textoOscuro: true },
    { clave: "edad_18_22", nombre: "18 a 22 años", color: "#f4676e", textoOscuro: true },
    { clave: "edad_23_28", nombre: "23 a 28 años", color: "#c35258" }
  ];
  main.appendChild(L.bloque("Por grupos de edad", null, [el("article", { clase: "grafico" }, [L.apilada(etapas)])]));

  // Enfoque diferencial: la parte de los jóvenes de la localidad en cada grupo, como el autorreconocimiento étnico
  // de la Lupa anterior. Orientación sexual es de 18 a 28 años, porque la encuesta la pregunta desde los 18.
  main.appendChild(L.bloque("Enfoque diferencial", null, [el("div", { clase: "datos datos-doble" }, [
    L.dato("etnico_indigena", { titulo: NOMBRES.etnico_indigena }),
    L.dato("etnico_negro", { titulo: NOMBRES.etnico_negro }),
    L.dato("etnico_otro", { titulo: NOMBRES.etnico_otro }),
    L.dato("discapacidad", { titulo: NOMBRES.discapacidad }),
    L.dato("orientacion_diversa", { titulo: NOMBRES.orientacion_diversa })
  ])]));

  // Todas las localidades
  var rk = el("article", { clase: "grafico" });
  L.ranking(rk, [
    ["jovenes", NOMBRES.jovenes + "la localidad"], ["mujeres", NOMBRES.mujeres + "la localidad"],
    ["edad_14_17", NOMBRES.edad_14_17 + "la localidad"],
    ["etnico_indigena", NOMBRES.etnico_indigena], ["etnico_negro", NOMBRES.etnico_negro], ["etnico_otro", NOMBRES.etnico_otro],
    ["discapacidad", NOMBRES.discapacidad], ["orientacion_diversa", NOMBRES.orientacion_diversa]
  ], "jovenes");
  main.appendChild(L.bloque("Comparación entre localidades", null, [rk]));

  // Dibuja la pirámide de la localidad y el año escogidos con las cifras de D.piramide, que salen de la hoja
  // Pirámide del Excel. Cada barra se mide contra la más larga de la pirámide, de cualquiera de los dos sexos.
  // Va en la misma rejilla de la apertura: la pirámide a la izquierda y las etapas a la derecha, bajo el mapa.
  function piramide() {
    var barras = (D.piramide[loc] || {})[anio];
    if (!barras) return L.aviso("No hay datos por edad y sexo de " + anio + ".");
    // La pirámide se ve en número de jóvenes (por defecto) o en porcentaje del total de la pirámide. La opción
    // escogida se guarda en Lupa.estado, para que se conserve al cambiar de localidad o de año.
    var izquierda = el("div", { clase: "grafico" });
    var sexos = [{ id: "hombres", nombre: "Hombres", color: "var(--hombres)" }, { id: "mujeres", nombre: "Mujeres", color: "var(--mujeres)" }];
    var ley = el("ul", { clase: "leyenda" });
    sexos.forEach(function (s) {
      var i = el("i");
      i.style.background = s.color;
      ley.appendChild(el("li", {}, [i, document.createTextNode(s.nombre)]));
    });
    var medida = el("div", { clase: "selector-anio selector-medida", role: "group", "aria-label": "Ver la pirámide en" });
    var filas = el("div", { clase: "piramide-filas" });
    [["numero", "Número"], ["porcentaje", "Porcentaje"]].forEach(function (o) {
      var b = el("button", { type: "button", texto: o[1] });
      b.addEventListener("click", function () { L.estado.piramide = o[0]; dibujarBarras(); });
      medida.appendChild(b);
    });
    izquierda.appendChild(el("div", { clase: "piramide-cabeza" }, [ley, medida]));
    izquierda.appendChild(filas);
    dibujarBarras();

    function dibujarBarras() {
      var enPorcentaje = L.estado.piramide === "porcentaje";
      medida.querySelectorAll("button").forEach(function (b, i) {
        b.setAttribute("aria-pressed", (i === 1) === enPorcentaje ? "true" : "false");
      });
      var valores = enPorcentaje ? D.piramide_porcentaje[loc][anio] : barras;
      // Casos de la muestra de cada barra, para el * de menos de 30 casos
      var casos = (D.piramide_casos[loc] || {})[anio];
      function texto(v) { return enPorcentaje ? L.decimal(v, 1) + " %" : L.miles(v); }
      var maximo = Math.max.apply(null, valores.Hombres.concat(valores.Mujeres).map(function (v) { return v || 0; })) || 1;
      // Si la barra mide menos que esta parte de la más larga, el número va por fuera. En el celular las barras son
      // más cortas; el corte es el mismo del CSS.
      var umbral = window.matchMedia("(max-width: 760px)").matches ? 40 : 28;
      filas.innerHTML = "";
      // Convención de las pirámides: la menor edad abajo (14) y la mayor arriba (28).
      for (var k = valores.Hombres.length - 1; k >= 0; k--) {
        var edad = 14 + k;
        var lados = sexos.map(function (s) {
          var v = valores[s.nombre][k];
          // Sin dato no se dibuja barra, para que no parezca un valor pequeño.
          if (v === null) return el("div", { clase: "piramide-lado " + s.id }, [el("span", { clase: "piramide-fuera", texto: "Sin dato" })]);
          var ancho = 100 * v / maximo;
          var barra = el("div", { clase: "piramide-barra" });
          barra.style.width = ancho + "%";
          var cifra = texto(v) + L.marcaCasos(casos ? casos[s.nombre][k] : null);
          var fuera = ancho < umbral ? el("span", { clase: "piramide-fuera", texto: cifra }) : null;
          if (!fuera) barra.textContent = cifra;
          return el("div", { clase: "piramide-lado " + s.id }, s.id === "hombres" ? [fuera, barra] : [barra, fuera]);
        });
        // Sin recuadro al pasar el mouse: las cifras ya están en las barras.
        filas.appendChild(el("div", { clase: "piramide-fila" }, [lados[0], el("span", { clase: "piramide-edad", texto: String(edad) }), lados[1]]));
      }
    }
    // Las tres etapas, una por renglón, con los mismos nombres y cifras de la barra «Por edad».
    var derecha = el("div", { clase: "piramide-etapas" }, [el("h3", { clase: "tarjeta-titulo", texto: "Jóvenes por etapa" })]);
    [["edad_14_17", "14 a 17 años"], ["edad_18_22", "18 a 22 años"], ["edad_23_28", "23 a 28 años"]].forEach(function (e) {
      var n = L.personas(e[0], loc), p = L.valor(e[0], loc);
      derecha.appendChild(el("div", { clase: "piramide-etapa" }, [
        el("span", { clase: "piramide-etapa-nombre", texto: e[1] }),
        el("span", { clase: "piramide-etapa-cifra", texto: n === null ? "Sin dato" : L.miles(n) + L.asterisco(e[0], loc) }),
        el("span", { clase: "piramide-etapa-parte", texto: p || "" })
      ]));
    });
    return el("div", { clase: "apertura piramide-bloque" }, [izquierda, derecha]);
  }
});
