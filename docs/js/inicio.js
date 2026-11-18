// Inicio: portada de Comunicaciones, selector de localidad, mapa y botones de las cuatro secciones.
Lupa.iniciar("inicio", null, function (main, loc) {
  "use strict";
  var L = Lupa, el = L.el;

  var texto = el("div", {}, [
    el("h2", { clase: "portada-pregunta", texto: "Selecciona la localidad:" }),
    el("p", { clase: "texto", texto: "Y entra a la sección que quieras ver. La localidad se mantiene en todas las secciones." }),
    el("div", { style: "margin-top:18px" }, [L.selectorLocalidad()])
  ]);
  main.appendChild(el("section", { clase: "portada" }, [el("div", { clase: "portada-rejilla" }, [texto, L.mapa()])]));

  // Botones sencillos, como en la Lupa anterior: solo el nombre de la sección.
  var rej = el("nav", { clase: "secciones", "aria-label": "Secciones del tablero" });
  Lupa.SECCIONES.forEach(function (s) {
    rej.appendChild(el("a", { clase: "acceso", href: s.archivo, "data-sec": s.id, "data-con-localidad": "" }, [
      el("span", { texto: s.nombre })
    ]));
  });
  main.appendChild(el("section", { clase: "bloque" }, [rej]));
});

// Portada que diseñó Comunicaciones, tal cual (programas/preparar_portada.py solo le quita el borde blanco
// de la captura). No cambia con la localidad, así que se pone una sola vez.
(function () {
  "use strict";
  var el = Lupa.el;
  var portada = el("div", { clase: "portada-banner" }, [
    el("img", { src: "img/portada-lupa.jpg", alt: "Lupa Local de Juventud, Secretaría Distrital de Integración Social. " +
      "Los principales datos sobre la juventud en las diferentes localidades de Bogotá." })
  ]);
  var main = document.getElementById("contenido");
  main.parentNode.insertBefore(portada, main);
})();
