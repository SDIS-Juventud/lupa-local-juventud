# Lupa local de juventud

Tablero con los datos de los jóvenes de 14 a 28 años por localidad de Bogotá, con lo más reciente de cada fuente: la Encuesta Multipropósito 2025, las proyecciones de población del año en curso, los boletines de la Secretaría de Educación del Distrito, los registros de SaluData y el directorio de Casas de Juventud de la SDIS. Las cifras de la encuesta son de Bogotá urbana, con sus 19 localidades. En Características, la población sale de las proyecciones de población de la SDP y el DANE, con la zona rural; el enfoque diferencial, de la encuesta.

## Cómo verlo

Está publicado en https://sdis-juventud.github.io/lupa-local-juventud/. En el computador, abrir `docs/index.html` con doble clic. No necesita servidor; las fuentes tipográficas se cargan de Google Fonts. El sitio publicado sale de la carpeta `docs/`.

## Cómo correr todo, desde las bases originales

```
pip install -r programas/requirements.txt
python programas/1_programa_maestro.py
```

El programa maestro corre los demás en orden:

1. `2_bajar_bases.py` baja las bases de la Secretaría Distrital de Planeación a `originales/`, si no están. Están guardadas en la versión `bases-sdp` del repositorio (Releases) y se bajan con la herramienta `gh` de GitHub.
2. `3_preparar_base.py` arma la base de Bogotá urbana de cada año y define las variables.
3. `4_calcular_estimaciones.py` calcula todas las cifras y las deja en `resultados/estimaciones.csv`.
4. `5_crear_excel_cifras.py` pasa las cifras a `insumos/cifras-lupa.xlsx`, junto con las de las proyecciones de población que están en `originales/proyecciones-sdp/`, las de la SED, las de SaluData y el directorio de Casas de Juventud de `originales/casas-juventud/`. Si el Excel ya existe no lo toca; con `--reemplazar` lo rehace y guarda antes una copia.
5. `6_excel_a_tablero.py` revisa el Excel y escribe `docs/data/datos.js`, que es lo que lee el tablero, y `docs/data/localidades.js`, con los contornos de las localidades para el mapa de calles de las Casas de Juventud.
6. `7_verificar_tablero.py` compara cada cifra del tablero con las calculadas.
7. `8_marcar_versiones.py` pone en cada página la versión de los archivos que pide, para que el navegador no mezcle archivos viejos con nuevos después de publicar.

## Cómo actualizar

Todas las cifras del tablero están en `insumos/cifras-lupa.xlsx`, con una hoja por sección y una fila por cifra. El tablero muestra el año más reciente de cada indicador. Para actualizar se cambian las filas en ese archivo y se corre:

```
python programas/6_excel_a_tablero.py
python programas/8_marcar_versiones.py
```

La hoja Léeme del Excel explica los pasos. Si se cambia algo en `docs/js` o `docs/css`, también se corre `8_marcar_versiones.py` antes del commit.

## Lo demás

`catalogo_indicadores.py` tiene la lista de indicadores del tablero. `fuentes_educacion.py`, `fuentes_salud.py` y `fuentes_casas.py` leen la SED, SaluData y el directorio de Casas de Juventud. `nombres_territorio.py` corrige los nombres de UPZ y UTIEM. `preparar_portada.py` recorta la imagen de la portada y `preparar_encabezado.py` hace el borde rasgado del encabezado de las secciones; los dos se corren aparte.

El mapa de calles de Cultura y Casas de Juventud usa Leaflet 1.9.4, copiado en `docs/js/leaflet.js` y `docs/css/leaflet.css`, con el fondo de OpenStreetMap.

Las proyecciones de población traen los años hasta el último que publica la SDP, y la página muestra sola el del año en curso. No hay que actualizarlas cada año, solo cuando la SDP publique un corte nuevo.
