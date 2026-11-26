// Funciones comunes del tablero Lupa local de juventud.
// Cada página llama a Lupa.iniciar(seccion, titulo, dibujar). La localidad y el año escogidos viajan en la
// dirección (?loc=&anio=), así se conservan al cambiar de sección y se puede compartir el enlace.
// El tablero muestra un año a la vez; las cifras salen de insumos/cifras-lupa.xlsx.
(function () {
  "use strict";
  var D = window.LUPA;

  var SECCIONES = [
    { id: "caracteristicas", nombre: "Características de los jóvenes", archivo: "caracteristicas.html" },
    { id: "educacion", nombre: "Educación y mercado laboral", archivo: "educacion-empleo.html" },
    { id: "pobreza", nombre: "Pobreza", archivo: "pobreza.html" },
    { id: "salud", nombre: "Salud integral y autocuidado", archivo: "salud.html" },
    { id: "participacion", nombre: "Participación", archivo: "participacion.html" }
  ];

  // ---------- Formato colombiano: miles con punto, decimales con coma ----------
  function agrupar(entero) { return entero.replace(/\B(?=(\d{3})+(?!\d))/g, "."); }
  function decimal(x, n) {
    if (x === null || x === undefined) return null;
    var partes = Math.abs(x).toFixed(n).split(".");
    // Sin signo cuando el número redondeado es cero, para no mostrar "-0,0".
    var negativo = x < 0 && Number(Math.abs(x).toFixed(n)) !== 0;
    return (negativo ? "-" : "") + agrupar(partes[0]) + (partes[1] ? "," + partes[1] : "");
  }
  function miles(x) { return decimal(x, 0); }
  function decimalesDe(ind) { return ind.medida === "media" ? 2 : ind.medida === "personas" ? 0 : 1; }

  // ---------- Lectura de cifras: indicador, territorio y año ----------
  function celda(mapa, terr, anio) {
    var t = mapa[terr];
    if (!t) return null;
    var v = t[anio];
    return v === undefined ? null : v;
  }
  function numero(clave, terr, anio) { return celda(D.indicadores[clave].v, terr, anio === undefined ? estado.anio : anio); }
  function personas(clave, terr, anio) { return celda(D.indicadores[clave].t, terr, anio === undefined ? estado.anio : anio); }
  // Cifras que salen de menos de 30 casos de la muestra: llevan * y su bloque lleva la nota (notaPocos)
  var POCOS_CASOS = 30, NOTA_POCOS = "* Menos de 30 casos muestrales.";
  function marcaCasos(n) { return n !== null && n !== undefined && n < POCOS_CASOS ? "*" : ""; }
  function casos(clave, terr, anio) {
    var n = D.indicadores[clave].n;
    return n ? celda(n, terr, anio === undefined ? estado.anio : anio) : null;
  }
  function asterisco(clave, terr, anio) { return marcaCasos(casos(clave, terr, anio)); }
  function notaPocos() { return el("p", { clase: "nota-bloque nota-pocos", texto: NOTA_POCOS }); }
  function valor(clave, terr, anio) {
    var ind = D.indicadores[clave], v = numero(clave, terr, anio);
    if (v === null) return null;
    var t = decimal(v, decimalesDe(ind));
    return (ind.medida === "porcentaje" ? t + " %" : t) + asterisco(clave, terr, anio);
  }
  // Un indicador "existe" en un año si algún territorio tiene la fila, aunque sea vacía.
  function existeEnAnio(clave, anio) {
    var v = D.indicadores[clave].v;
    return Object.keys(v).some(function (t) { return Object.prototype.hasOwnProperty.call(v[t], anio === undefined ? estado.anio : anio); });
  }
  function aniosDe(clave) {
    var v = D.indicadores[clave].v, a = {};
    Object.keys(v).forEach(function (t) { Object.keys(v[t]).forEach(function (x) { a[x] = 1; }); });
    return Object.keys(a).sort();
  }

  // ---------- Localidad y año escogidos ----------
  var estado = { loc: "Bogotá", anio: null, redibujar: null, rankings: {} };

  function inicial() {
    var p = new URLSearchParams(window.location.search);
    var loc = p.get("loc"), anio = Number(p.get("anio"));
    if (!loc || D.territorios.indexOf(loc) < 0) {
      try { loc = window.localStorage.getItem("lupa-localidad"); } catch (e) { loc = null; }
      if (!loc || D.territorios.indexOf(loc) < 0) loc = "Bogotá";
    }
    if (D.anios.indexOf(anio) < 0) anio = D.anios[D.anios.length - 1];
    estado.loc = loc;
    estado.anio = anio;
  }

  function guardarEnDireccion() {
    var url = new URL(window.location.href);
    url.searchParams.set("loc", estado.loc);
    url.searchParams.set("anio", estado.anio);
    window.history.replaceState(null, "", url);
    try { window.localStorage.setItem("lupa-localidad", estado.loc); } catch (e) { /* nada */ }
  }

  function cambiar(loc, anio) {
    if (loc !== null && D.territorios.indexOf(loc) >= 0) estado.loc = loc;
    if (anio !== null && D.anios.indexOf(anio) >= 0) estado.anio = anio;
    guardarEnDireccion();
    var sel = document.getElementById("localidad");
    if (sel) sel.value = estado.loc;
    document.querySelectorAll(".selector-anio button").forEach(function (b) {
      b.setAttribute("aria-pressed", Number(b.dataset.anio) === estado.anio ? "true" : "false");
    });
    actualizarEnlaces();
    if (estado.redibujar) estado.redibujar();
  }
  function cambiarLocalidad(loc) { if (loc !== estado.loc) cambiar(loc, null); }

  function actualizarEnlaces() {
    document.querySelectorAll("a[data-con-localidad]").forEach(function (a) {
      // El ancla (#…) va al final, después de la localidad y el año, para que el salto a una nota funcione
      var partes = a.getAttribute("href").split("#"), ancla = partes[1] ? "#" + partes[1] : "";
      var base = partes[0].split("?")[0];
      a.setAttribute("href", base + "?loc=" + encodeURIComponent(estado.loc) + "&anio=" + estado.anio + ancla);
    });
  }

  // ---------- Piezas de la página ----------
  function el(etiqueta, atributos, hijos) {
    var n = document.createElement(etiqueta);
    Object.keys(atributos || {}).forEach(function (k) {
      if (k === "texto") n.textContent = atributos[k];
      else if (k === "clase") n.className = atributos[k];
      else n.setAttribute(k, atributos[k]);
    });
    (hijos || []).forEach(function (h) { if (h) n.appendChild(typeof h === "string" ? document.createTextNode(h) : h); });
    return n;
  }

  function encabezado(seccion) {
    var nav = el("nav", { clase: "navegacion", "aria-label": "Secciones" });
    SECCIONES.concat([{ id: "fuentes", nombre: "Fuentes y notas", archivo: "fuentes.html" }]).forEach(function (s) {
      var a = el("a", { href: s.archivo, "data-sec": s.id, "data-con-localidad": "", texto: s.nombre });
      if (s.id === seccion) a.setAttribute("aria-current", "page");
      nav.appendChild(a);
    });
    // Casita para volver al inicio, dibujada en SVG (un ícono de texto se vería como emoji en el celular).
    var casa = el("a", { clase: "casita", href: "index.html", "data-con-localidad": "", "aria-label": "Inicio", title: "Inicio" });
    casa.innerHTML = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" ' +
      'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 11.5 12 4l9 7.5"/>' +
      '<path d="M5.5 10v10h5v-6h3v6h5V10"/></svg>';
    nav.appendChild(casa);
    // El encabezado es una banda del mismo gris oscuro de la banda de cierre, que cubre el nombre del tablero y los
    // botones de sección. El nombre sigue la portada de Comunicaciones: «Lupa local» en un bloque verde lima y
    // «de juventud» en un bloque azul marino.
    var marca = el("a", { clase: "marca", href: "index.html", "data-con-localidad": "" }, [
      el("span", { clase: "marca-lima", texto: "Lupa local" }), el("span", { clase: "marca-marino", texto: "de juventud" })
    ]);
    return el("header", { clase: "encabezado" }, [el("div", { clase: "contenedor" }, [marca, nav])]);
  }

  function selectorLocalidad() {
    var sel = el("select", { id: "localidad" });
    var localidades = D.territorios.filter(function (t) { return t !== "Bogotá"; });
    // Orden alfabético con las reglas del español, sin depender del orden en que vienen los datos.
    localidades.sort(function (a, b) { return a.localeCompare(b, "es"); });
    sel.appendChild(el("option", { value: "Bogotá", texto: "Bogotá" }));
    var og = el("optgroup", { label: "Localidades" });
    localidades.forEach(function (t) { og.appendChild(el("option", { value: t, texto: t })); });
    sel.appendChild(og);
    sel.value = estado.loc;
    sel.addEventListener("change", function () { cambiarLocalidad(sel.value); });
    return el("div", { clase: "selector" }, [el("label", { "for": "localidad", texto: "Localidad" }), sel]);
  }

  function selectorAnio() {
    var grupo = el("div", { clase: "selector-anio", role: "group", "aria-label": "Año" });
    D.anios.forEach(function (a) {
      var b = el("button", { type: "button", "data-anio": a, texto: String(a), "aria-pressed": a === estado.anio ? "true" : "false" });
      b.addEventListener("click", function () { cambiar(null, a); });
      grupo.appendChild(b);
    });
    return el("div", { clase: "selector" }, [el("span", { clase: "rotulo-selector", texto: "Año" }), grupo]);
  }

  function cierre(seccion) {
    var img = el("img", { src: "img/cierre-distrito-joven.png", alt: "Distrito Joven, Secretaría Distrital de Integración Social" });
    // En la página de fuentes la nota repetiría lo que la página ya dice.
    if (seccion === "fuentes") return [el("footer", { clase: "cierre" }, [img])];
    var notas = el("div", { clase: "contenedor notas" }, [
      el("p", { texto: "Fuente: elaboración propia con los microdatos de la Encuesta Multipropósito. " +
        "Datos expandidos con proyecciones de población con base en el CNPV 2018. " +
        "Las cifras son estimaciones de una encuesta por muestreo; este tablero no considera los coeficientes de variación. " +
        "«Sin dato» indica que la encuesta no tiene esa cifra para ese año." }),
      el("p", {}, [el("a", { href: "fuentes.html", "data-con-localidad": "", texto: "Fuentes y notas" })])
    ]);
    return [notas, el("footer", { clase: "cierre" }, [img])];
  }

  function aviso(texto) { return el("p", { clase: "aviso", texto: texto }); }
  function avisoAnio(clave) {
    var anios = aniosDe(clave);
    return "No hay datos de " + estado.anio + " para este indicador. Hay datos de " + anios.join(" y ") + ".";
  }

  // Tarjeta de un indicador en el año escogido: solo el nombre y la cifra.
  // opciones: titulo (el nombre que se muestra), principal: "personas" (muestra el número de personas en vez del
  // porcentaje) y grande (la cifra va más grande).
  function tarjeta(clave, opciones) {
    opciones = opciones || {};
    var ind = D.indicadores[clave], loc = estado.loc;
    var hijos = [el("h3", { clase: "tarjeta-titulo", texto: opciones.titulo || ind.nombre })];
    if (!existeEnAnio(clave)) {
      hijos.push(el("p", { clase: "tarjeta-cifra sin-dato", texto: "No se preguntó en " + estado.anio }));
      return el("article", { clase: "tarjeta" + (opciones.grande ? " tarjeta-grande" : "") }, hijos);
    }
    var principal = opciones.principal === "personas" ? (personas(clave, loc) === null ? null : miles(personas(clave, loc)) + asterisco(clave, loc)) : valor(clave, loc);
    hijos.push(el("p", { clase: "tarjeta-cifra" + (principal ? "" : " sin-dato"), texto: principal || "Sin dato" }));
    return el("article", { clase: "tarjeta" + (opciones.grande ? " tarjeta-grande" : "") }, hijos);
  }

  // Dato suelto, sin caja y con aire alrededor: la cifra de la localidad en grande y el nombre al lado. No lleva la
  // cifra de Bogotá al lado, porque repetida en cada dato confundía; Bogotá se ve escogiéndola en el selector.
  // opciones: titulo, principal: "personas" (número de personas en vez del porcentaje) y heroe (la cifra más grande
  // de la página, con el nombre encima).
  function dato(clave, opciones) {
    opciones = opciones || {};
    var ind = D.indicadores[clave], loc = estado.loc;
    var nombre = el("h3", { clase: "dato-nombre", texto: opciones.titulo || ind.nombre });
    var hay = existeEnAnio(clave), propia = null;
    if (hay) propia = opciones.principal === "personas" ? (personas(clave, loc) === null ? null : miles(personas(clave, loc)) + asterisco(clave, loc)) : valor(clave, loc);
    var cifra = el("p", { clase: "dato-cifra" + (propia ? "" : " sin-dato"),
                          texto: propia || (hay ? "Sin dato" : "No se preguntó en " + estado.anio) });
    return el("article", { clase: "dato" + (opciones.heroe ? " dato-heroe" : "") }, opciones.heroe ? [nombre, cifra] : [cifra, nombre]);
  }

  // Ranking de todas las localidades en el año escogido, con la escogida resaltada. Bogotá va como una barra más,
  // en el gris del encabezado y en el puesto que le toca por su cifra, para comparar sin una línea encima de las barras.
  // Cuando Bogotá es la escogida, toma el color de la sección como cualquier territorio escogido.
  // opciones: [[clave, nombre que se muestra, color opcional], ...], en el orden en que aparecen en la página.
  // inicial: el indicador con el que abre. El indicador escogido se recuerda al cambiar de localidad o de año.
  function ranking(contenedor, opciones, inicial) {
    var claves = opciones.map(function (o) { return o[0]; });
    var nombres = {}, colores = {};
    opciones.forEach(function (o) { nombres[o[0]] = o[1]; colores[o[0]] = o[2] || null; });
    var llave = claves.join("|");
    var actual = estado.rankings[llave] || inicial || claves[0];
    function dibujar() {
      contenedor.innerHTML = "";
      var ind = D.indicadores[actual];
      var cabeza = el("div", { clase: "ranking-cabeza" });
      cabeza.appendChild(el("h3", { clase: "tarjeta-titulo", texto: "Localidades, " + estado.anio }));
      if (claves.length > 1) {
        var sel = el("select", { "aria-label": "Indicador que se compara" });
        claves.forEach(function (k) { sel.appendChild(el("option", { value: k, texto: nombres[k] })); });
        sel.value = actual;
        sel.addEventListener("change", function () { actual = sel.value; estado.rankings[llave] = actual; dibujar(); });
        cabeza.appendChild(sel);
      } else {
        cabeza.appendChild(el("span", { clase: "bloque-bajada", texto: nombres[actual] }));
      }
      contenedor.appendChild(cabeza);
      if (!existeEnAnio(actual)) { contenedor.appendChild(aviso(avisoAnio(actual))); return; }
      var filas = D.territorios.map(function (t) { return { t: t, v: numero(actual, t) }; });
      filas.sort(function (a, b) { return (b.v === null ? -1 : b.v) - (a.v === null ? -1 : a.v); });
      var maximo = ind.medida === "media" ? 10 : Math.max.apply(null, filas.map(function (f) { return f.v || 0; }));
      var lista = el("ol", { clase: "ranking" });
      filas.forEach(function (f) {
        var li = el("li", { tabindex: "0" });
        if (f.t === estado.loc) li.classList.add("activa");
        else if (f.t === "Bogotá") li.classList.add("bogota");
        if (f.v === null) li.classList.add("sin-dato");
        var pista = el("div", { clase: "pista" });
        var barra = el("div", { clase: "barra" });
        barra.style.width = (f.v === null ? 0 : 100 * f.v / maximo) + "%";
        // El territorio escogido, Bogotá incluida, va en el color de la sección (o el del indicador, si lo tiene)
        if (f.t === estado.loc && colores[actual]) barra.style.background = colores[actual];
        pista.appendChild(barra);
        li.appendChild(el("span", { clase: "nombre", texto: f.t }));
        li.appendChild(pista);
        li.appendChild(el("span", { clase: "valor", texto: valor(actual, f.t) || "Sin dato" }));
        li.addEventListener("click", function () { cambiarLocalidad(f.t); });
        li.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); cambiarLocalidad(f.t); } });
        lista.appendChild(li);
      });
      contenedor.appendChild(lista);
      // El ranking se vuelve a dibujar al cambiar de indicador, así que lleva su propia nota de pocos casos
      if (lista.textContent.indexOf("*") >= 0) contenedor.appendChild(notaPocos());
    }
    dibujar();
  }

  // Barras apiladas al 100 % en el año escogido: las partes de un todo (etapas, nivel educativo, ansiedad).
  // partes: [{clave, nombre, color, textoOscuro}]. Filas: la localidad y, si no es Bogotá, Bogotá para comparar.
  function apilada(partes) {
    var cont = el("div", { clase: "apilada" });
    if (!existeEnAnio(partes[0].clave)) { cont.appendChild(aviso(avisoAnio(partes[0].clave))); return cont; }
    var filas = [estado.loc].concat(estado.loc === "Bogotá" ? [] : ["Bogotá"]);
    // El número va dentro del segmento solo si cabe; en pantallas angostas los segmentos son más cortos.
    var umbral = window.innerWidth < 760 ? 15 : 9;
    filas.forEach(function (terr) {
      var barra = el("div", { clase: "apilada-barra", role: "img" });
      var descripcion = [];
      partes.forEach(function (p) {
        var v = numero(p.clave, terr);
        if (v === null) { descripcion.push(p.nombre + " sin dato"); return; }
        if (v <= 0) return;
        var s = el("span");
        // Cada parte mide su porcentaje; si una no tiene dato, la barra no se estira para llenar el 100 %.
        s.style.flex = "0 0 calc(" + v + "% - 2px)";
        s.style.background = p.color;
        if (p.textoOscuro) s.classList.add("oscuro-texto");
        // El recuadro al pasar el mouse solo va cuando el número no cabe dentro de la parte.
        if (v >= umbral) s.textContent = decimal(v, 1) + " %" + asterisco(p.clave, terr);
        else s.title = p.nombre + ": " + valor(p.clave, terr);
        barra.appendChild(s);
        descripcion.push(p.nombre + " " + valor(p.clave, terr));
      });
      barra.setAttribute("aria-label", terr + ", " + estado.anio + ": " + descripcion.join(", "));
      cont.appendChild(el("div", { clase: "apilada-fila" }, [el("span", { clase: "rotulo", texto: terr }), barra]));
    });
    var ley = el("ul", { clase: "leyenda" });
    partes.forEach(function (p) {
      var i = el("i");
      i.style.background = p.color;
      ley.appendChild(el("li", {}, [i, document.createTextNode(p.nombre)]));
    });
    cont.appendChild(ley);
    return cont;
  }

  // Llamada de nota: número junto a un título que lleva a su nota en Fuentes y notas (ancla = id de la nota)
  function llamada(numero, ancla, etiqueta) {
    return el("sup", {}, [el("a", { clase: "nota-al-pie", href: "fuentes.html#" + ancla, "data-con-localidad": "",
                                     "aria-label": etiqueta, texto: numero })]);
  }

  // Barras horizontales simples de 0 a 100, con la línea de Bogotá. Cada fila puede llevar una clase que cambia el
  // color de su barra ("localidad-total" en Pobreza y Participación; los colores están en estilos.css).
  function barras(items) {
    var lista = el("ul", { clase: "barras" });
    items.forEach(function (x) {
      var pista = el("div", { clase: "pista" });
      var b = el("div", { clase: "barra" });
      b.style.width = (x.v === null ? 0 : x.v) + "%";
      pista.appendChild(b);
      if (x.ref !== null && x.ref !== undefined) {
        var r = el("div", { clase: "referencia" });
        r.style.left = x.ref + "%";
        pista.appendChild(r);
      }
      var hijos = [el("div", { clase: "fila-texto" }, [el("span", { texto: x.nombre }), el("strong", { texto: x.texto || "Sin dato" })]), pista];
      if (x.nota) hijos.push(el("div", { clase: "nota-fila", texto: x.nota }));
      lista.appendChild(el("li", x.clase ? { clase: x.clase } : {}, hijos));
    });
    return lista;
  }

  // Mapa de las 19 localidades urbanas. Con conNombre en false no escribe el nombre de la localidad debajo,
  // para cuando ya va en el título.
  function mapa(conNombre) {
    var loc = estado.loc;
    var vista = D.mapa.bogota;
    var ns = "http://www.w3.org/2000/svg";
    var svg = document.createElementNS(ns, "svg");
    svg.setAttribute("viewBox", "0 0 " + vista.ancho + " " + vista.alto);
    svg.setAttribute("role", "img");
    svg.setAttribute("aria-label", "Mapa de Bogotá con la localidad " + loc);
    Object.keys(vista.caminos).forEach(function (n) {
      var p = document.createElementNS(ns, "path");
      p.setAttribute("d", vista.caminos[n]);
      if (n === loc) p.setAttribute("class", "activa");
      var t = document.createElementNS(ns, "title");
      t.textContent = n;
      p.appendChild(t);
      p.addEventListener("click", function () { cambiarLocalidad(n); });
      svg.appendChild(p);
    });
    var cont = el("div", { clase: "mapa" }, [svg]);
    var nota = loc === "Bogotá" ? "Haga clic en una localidad para verla." : (conNombre === false ? null : loc);
    if (nota) cont.appendChild(el("p", { clase: "nota-mapa", texto: nota }));
    return cont;
  }

  function bloque(titulo, bajada, hijos) {
    var b = el("section", { clase: "bloque" }, [el("h2", { clase: "bloque-titulo", texto: titulo })]);
    if (bajada) b.appendChild(el("p", { clase: "bloque-bajada", texto: bajada }));
    (hijos || []).forEach(function (h) { if (h) b.appendChild(h); });
    // Si alguna cifra del bloque lleva * (menos de 30 casos), la nota va al final. El ranking pone la suya.
    if (!b.querySelector(".nota-pocos") && b.textContent.indexOf("*") >= 0) b.appendChild(notaPocos());
    return b;
  }

  // En el celular los botones de sección van en una fila que se desliza. Al abrir la página la fila se mueve hasta
  // el botón de la sección abierta, para que se vea sin tener que deslizar. En pantallas anchas no cambia nada.
  function mostrarSeccionAbierta() {
    var nav = document.querySelector(".navegacion");
    var abierta = nav && nav.querySelector('[aria-current="page"]');
    if (abierta) nav.scrollLeft = abierta.offsetLeft - nav.offsetLeft - (nav.clientWidth - abierta.offsetWidth) / 2;
  }

  // Arma la página: encabezado, fila de localidad y año, contenido y cierre.
  function iniciar(seccion, titulo, dibujar) {
    inicial();
    document.body.setAttribute("data-seccion", seccion);
    var main = el("main", { clase: "contenedor", id: "contenido" });
    // En el inicio no va la barra de secciones: la portada y los botones del centro ya cumplen ese papel,
    // como en la Lupa anterior.
    var piezas = seccion === "inicio" ? [] : [encabezado(seccion)];
    if (titulo !== null) {
      var controles = seccion === "fuentes" ? null : el("div", { clase: "controles" }, [selectorLocalidad(), selectorAnio()]);
      piezas.push(el("div", { clase: "filtro" }, [el("div", { clase: "contenedor" }, [
        el("h1", { clase: "seccion-titulo", texto: titulo }), controles
      ])]));
    }
    piezas.push(main);
    piezas = piezas.concat(cierre(seccion));
    piezas.forEach(function (p) { document.body.appendChild(p); });
    estado.redibujar = function () { main.innerHTML = ""; dibujar(main, estado.loc, estado.anio); actualizarEnlaces(); };
    estado.redibujar();
    // Se repite cuando termina de cargar, porque los botones cambian un poco de ancho al llegar las fuentes.
    mostrarSeccionAbierta();
    window.addEventListener("load", mostrarSeccionAbierta);
  }

  window.Lupa = {
    D: D, SECCIONES: SECCIONES, el: el, valor: valor, numero: numero, personas: personas, existeEnAnio: existeEnAnio,
    aniosDe: aniosDe, miles: miles, decimal: decimal, tarjeta: tarjeta, dato: dato, ranking: ranking, apilada: apilada, barras: barras,
    llamada: llamada, casos: casos, marcaCasos: marcaCasos, asterisco: asterisco,
    mapa: mapa, bloque: bloque, aviso: aviso, iniciar: iniciar, selectorLocalidad: selectorLocalidad,
    cambiarLocalidad: cambiarLocalidad, estado: estado
  };
})();
