# Lupa local de juventud

Tablero con los datos de los jóvenes de 14 a 28 años por localidad de Bogotá, a partir de la Encuesta Multipropósito 2021 y 2025. Las cifras son de Bogotá urbana, con sus 19 localidades.

## Cómo verlo

Abrir `index.html` con doble clic. No necesita servidor; las fuentes tipográficas se cargan de Google Fonts.

## Cómo actualizar las cifras

Todas las cifras están en `insumos/cifras-lupa.xlsx`, con una hoja por sección y una fila por cifra. Para agregar un año se agregan filas en ese archivo y se corre:

```
python programas/2_excel_a_tablero.py
```

El programa revisa el Excel, avisa en qué fila hay un problema y escribe `data/datos.js`, que es lo que lee el tablero. La hoja Léeme del Excel explica los pasos.

## Los demás programas

`1_crear_excel_cifras.py` arma el Excel con los resultados del procesamiento de la encuesta, y `3_verificar_contra_multiproposito.py` compara cada cifra del tablero con esos resultados. Los dos necesitan la carpeta del procesamiento, que no está en este repositorio. `4_preparar_portada.py` recorta la imagen de la portada.
