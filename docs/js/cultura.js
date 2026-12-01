// Sección 7: cultura y Casas de Juventud, con el recorrido de las otras secciones. Primero la localidad: cultura y
// deporte de la Encuesta Multipropósito, y las Casas de Juventud del directorio de la SDIS con su mapa. Al final, la
// comparación entre localidades
Lupa.iniciar("cultura", "Cultura y Casas de Juventud", function (main, loc, anio) {
  "use strict";
  var L = Lupa, el = L.el;

  // Nombres que dicen de quién es cada cifra; se usan en las cifras sueltas y en la comparación entre localidades
  var NOMBRES = {
    cultura_alguna: "% de jóvenes de 14 a 28 años que hicieron al menos una actividad cultural en los últimos 30 días",
    deporte_semanal: "% de jóvenes de 14 a 28 años que hicieron deporte o actividad física al menos una vez por semana",
    cultura_cine: "% de jóvenes de 14 a 28 años que fueron a cine en los últimos 30 días",
    cultura_libros: "% de jóvenes de 14 a 28 años que leyeron libros en los últimos 30 días",
    cultura_espectaculos: "% de jóvenes de 14 a 28 años que fueron a teatro, danza o música en vivo en los últimos 30 días",
    cultura_bibliotecas: "% de jóvenes de 14 a 28 años que fueron a bibliotecas en los últimos 30 días",
    cultura_museos: "% de jóvenes de 14 a 28 años que fueron a exposiciones de arte o museos en los últimos 30 días"
  };
  // las cinco actividades que cuenta «al menos una actividad cultural», en el orden de Bogotá
  var ACTIVIDADES = [["cultura_cine", "Fueron a cine"], ["cultura_libros", "Leyeron libros"],
                     ["cultura_espectaculos", "Fueron a teatro, danza o música en vivo"],
                     ["cultura_bibliotecas", "Fueron a bibliotecas"], ["cultura_museos", "Fueron a exposiciones de arte o museos"]];

  // Barras de la localidad, de 0 a 100 y de mayor a menor, con la línea de Bogotá y su cifra al pasar por la fila
  function grafico(texto, filas) {
    var items = filas.slice().sort(function (a, b) {
      return (L.numero(b[0], loc) || -1) - (L.numero(a[0], loc) || -1);
    }).map(function (f) {
      var conBogota = loc !== "Bogotá";
      return { nombre: f[1], v: L.numero(f[0], loc), texto: L.valor(f[0], loc), ref: conBogota ? L.numero(f[0], "Bogotá") : null,
               refTexto: conBogota ? "Jóvenes de Bogotá: " + (L.valor(f[0], "Bogotá") || "sin dato") : null };
    });
    return el("article", { clase: "grafico grafico-aparte" }, [el("h3", { clase: "tarjeta-titulo", texto: texto }), L.barras(items)]);
  }

  main.appendChild(L.bloque("Cultura y deporte", null, [
    el("div", { clase: "datos datos-doble" }, [
      L.dato("cultura_alguna", { titulo: NOMBRES.cultura_alguna,
                                 llamada: L.llamada("1", "actividades-culturales", "Nota sobre las actividades culturales") }),
      L.dato("deporte_semanal", { titulo: NOMBRES.deporte_semanal,
                                  llamada: L.llamada("2", "deporte", "Nota sobre deporte y actividad física") })
    ]),
    el("div", { clase: "rejilla-2" }, [grafico("Jóvenes de 14 a 28 años de " + loc + " en su tiempo libre, últimos 30 días, " + anio, ACTIVIDADES)]),
    loc === "Bogotá" ? null : el("div", { clase: "leyenda-referencia" }, [el("span", { clase: "linea" }), "Jóvenes de Bogotá"]),
    L.fuente("SDP, Encuesta Multipropósito " + anio + ".")
  ]));

  // Casas de Juventud: cuántas tiene la localidad, cuáles y dónde quedan. El mapa muestra todas, y las de la
  // localidad van más fuertes; una Casa con coordenadas fuera de su localidad va en la lista pero no en el mapa
  var todas = L.D.casas || [];
  var casas = todas.filter(function (c) { return loc === "Bogotá" || c.localidad === loc; });
  // en orden alfabético; en Bogotá, por localidad y después por nombre
  casas.sort(function (a, b) {
    return (loc === "Bogotá" ? a.localidad.localeCompare(b.localidad, "es") : 0) || a.nombre.localeCompare(b.nombre, "es");
  });
  var conCasa = {};
  todas.forEach(function (c) { conCasa[c.localidad] = true; });
  var cifra = el("article", { clase: "dato" }, [
    el("p", { clase: "dato-cifra", texto: String(casas.length) }),
    // la llamada va pegada a la última palabra, como en L.dato
    el("h3", { clase: "dato-nombre" }, [loc === "Bogotá" ? "Casas de Juventud en " + Object.keys(conCasa).length + " de las 19 " :
      (casas.length === 1 ? "Casa de Juventud en " : "Casas de Juventud en "),
      el("span", { clase: "sin-corte" }, [loc === "Bogotá" ? "localidades" : loc, L.llamada("3", "casas-juventud", "Nota sobre las Casas de Juventud")])])
  ]);
  var lista = casas.length ? el("ul", { clase: "casas-lista" + (loc === "Bogotá" ? " casas-lista-bogota" : "") }, casas.map(function (c) {
    return el("li", {}, [el("strong", { texto: c.nombre }),
      el("span", { texto: loc === "Bogotá" ? c.localidad : c.direccion + (c.barrio ? ", barrio " + c.barrio : "") })]);
  })) : null;
  // la leyenda de la localidad va solo si alguna de sus Casas tiene punto en el mapa
  var conPunto = casas.some(function (c) { return c.x !== null; });
  var leyenda = el("ul", { clase: "leyenda leyenda-casas" }, [
    conPunto ? el("li", {}, [el("i", { clase: "punto-leyenda" }), loc === "Bogotá" ? "Casas de Juventud" : "Casas de " + loc]) : null,
    loc === "Bogotá" ? null : el("li", {}, [el("i", { clase: "punto-leyenda otras" }), "Casas de las demás localidades"])
  ]);
  var mapa = el("article", { clase: "grafico mapa-casas" }, [
    el("h3", { clase: "tarjeta-titulo", texto: "Dónde quedan las Casas de Juventud" }), L.mapa(false, todas), leyenda]);
  main.appendChild(L.bloque("Casas de Juventud", null, [
    el("div", { clase: "apertura" }, [el("div", {}, [cifra, lista]), mapa]),
    L.fuente(L.D.casas_fuente + ".")
  ]));

  // En el orden de los bloques: las dos cifras grandes y las cinco actividades
  var rk = el("article", { clase: "grafico" });
  L.ranking(rk, ["cultura_alguna", "deporte_semanal"].concat(ACTIVIDADES.map(function (a) { return a[0]; }))
    .map(function (k) { return [k, NOMBRES[k]]; }), "cultura_alguna");
  main.appendChild(L.bloque("Comparación entre localidades", null, [rk]));
});
