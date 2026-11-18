# Lupa local de juventud

Tablero con los datos de los jóvenes de 14 a 28 años por localidad de Bogotá, a partir de la Encuesta Multipropósito 2021 y 2025. Las cifras son de Bogotá urbana, con sus 19 localidades.

## Cómo verlo

Abrir `docs/index.html` con doble clic. No necesita servidor; las fuentes tipográficas se cargan de Google Fonts. El sitio publicado sale de la carpeta `docs/`.

## Cómo correr todo, desde las bases originales

```
pip install -r programas/requirements.txt
python programas/1_programa_maestro.py
```

El programa maestro corre los demás en orden:

1. `2_bajar_bases.py` baja las bases de la Secretaría Distrital de Planeación a `originales/`, si no están. Están guardadas en la versión `bases-sdp` del repositorio (Releases) y se bajan con la herramienta `gh` de GitHub.
2. `3_preparar_base.py` arma la base de Bogotá urbana de cada año y define las variables.
3. `4_calcular_estimaciones.py` calcula todas las cifras y las deja en `resultados/estimaciones.csv`.
4. `5_crear_excel_cifras.py` pasa las cifras a `insumos/cifras-lupa.xlsx`. Si el Excel ya existe no lo toca; con `--reemplazar` lo rehace y guarda antes una copia.
5. `6_excel_a_tablero.py` revisa el Excel y escribe `docs/data/datos.js`, que es lo que lee el tablero.
6. `7_verificar_tablero.py` compara cada cifra del tablero con las calculadas.

## Cómo agregar un año

Todas las cifras del tablero están en `insumos/cifras-lupa.xlsx`, con una hoja por sección y una fila por cifra. Para agregar un año se agregan filas en ese archivo y se corre:

```
python programas/6_excel_a_tablero.py
```

La hoja Léeme del Excel explica los pasos.

## Lo demás

`catalogo_indicadores.py` tiene la lista de indicadores del tablero y `nombres_territorio.py` corrige los nombres de UPZ y UTIEM. `preparar_portada.py` recorta la imagen de la portada y `preparar_encabezado.py` hace el borde rasgado del encabezado de las secciones; los dos se corren aparte.
