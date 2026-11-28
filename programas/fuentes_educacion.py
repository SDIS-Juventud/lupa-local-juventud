"""2026
Baja y lee los boletines «Caracterización del sector educativo» 2024 de la Secretaría de Educación del Distrito, uno
por localidad y el de Bogotá. Lo usan 5_crear_excel_cifras.py y 7_verificar_tablero.py.
Los PDF se guardan en originales/sed-boletines-2024/ y solo se bajan si no están.
"""

import os
import re
import sys
import unicodedata
import urllib.parse
import urllib.request
from decimal import ROUND_HALF_UP, Decimal

import fitz  # PyMuPDF, lee el texto de los PDF

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)
from catalogo_indicadores import LOCALIDADES  # noqa: E402

CARPETA = os.path.join(RAIZ, "originales", "sed-boletines-2024")
BASE_SED = "https://www.educacionbogota.edu.co/portal_institucional/sites/default/files/inline-files/2022/"
FUENTE_SED = "SED, Caracterización del sector educativo 2024"


def bajar(url, destino):
    if not os.path.exists(destino):
        os.makedirs(os.path.dirname(destino), exist_ok=True)
        pedido = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(pedido, timeout=300) as respuesta, open(destino, "wb") as f:
            f.write(respuesta.read())
    return destino


def boletin(codigo, nombre):
    # la SED escribe las tildes descompuestas en el nombre del archivo
    archivo = unicodedata.normalize("NFD", f"{codigo:02d} Boletín {nombre} 2024.pdf")
    return bajar(BASE_SED + urllib.parse.quote(archivo), os.path.join(CARPETA, f"{codigo:02d} {nombre}.pdf"))


def numero(texto):
    # con un decimal y el 5 hacia arriba (271,25 da 271,3), que round() no hace así
    if texto in ("-", "N.D.", "ND"):
        return None
    return float(Decimal(texto.replace(".", "").replace(",", ".")).quantize(Decimal("0.1"), ROUND_HALF_UP))


def tabla(pdf, titulo):
    """Palabras de la tabla cuyo título coincide con el patrón, desde el título hasta su fuente, y el año del título
    (el último). El título cambia un poco entre boletines, por eso es un patrón"""
    paginas = [p.get_text() for p in fitz.open(pdf)]
    for k, texto in enumerate(paginas):
        for m in re.finditer(titulo, texto):
            encabezado = texto[m.start():m.start() + 250]
            if "...." in encabezado:
                continue  # es el índice
            # se suma la página siguiente, porque hay tablas que siguen en ella
            resto = texto[m.start():] + (paginas[k + 1] if k + 1 < len(paginas) else "")
            anio = int(re.findall(r"20\d\d", encabezado.split("\n\n")[0][:200])[-1])
            return resto[:resto.find("Fuente:")].split(), anio
    raise ValueError(f"No se encontró «{titulo}» en {pdf}")


def tasas_media_localidad(pdf):
    """Aprobación, reprobación y deserción en media (total de hombres y mujeres), oficial y no oficial"""
    palabras, anio = tabla(pdf, r"eficiencia interna por sector,? nivel educativo y sexo")
    medias = [i for i, p in enumerate(palabras) if p == "Media"]
    assert len(medias) == 2 and "No" in palabras[medias[0]:medias[1]], f"{pdf}: no se reconoció la tabla"
    salida = {}
    for sector, i in zip(("oficial", "no_oficial"), medias):
        cifras = [numero(p) for p in palabras[i + 1:i + 10]]  # M, H y total de cada tasa
        for k, indicador in enumerate(("aprobacion", "reprobacion", "desercion")):
            salida[f"{indicador}_media_{sector}"] = cifras[3 * k + 2]
    return salida, anio


def tasas_media_bogota(pdf):
    """De las tablas de un solo año por clase de colegio (74, 77 y 80). Las de evolución no sirven: la de reprobación
    (76) viene corrida un año y muestra 2022 como 2023"""
    salida = {}
    for indicador in ("aprobación", "reprobación", "deserción"):
        palabras, anio = tabla(pdf, rf"Tabla \d+\. Tasa de {indicador} por clase de colegio y nivel educativo")
        texto = " ".join(palabras)
        clave = unicodedata.normalize("NFD", indicador).encode("ascii", "ignore").decode()
        for sector, fila in (("oficial", r"(?<!No )Oficial"), ("no_oficial", "No Oficial")):
            m = re.search(fila + r" ((?:[\d,]+ ){4}[\d,]+)", texto)
            assert m, f"{pdf}: no se reconoció la tabla de {indicador}"
            salida[f"{clave}_media_{sector}"] = numero(m.group(1).split()[3])  # preescolar, primaria, secundaria, media, total
    return salida, anio


def saber11(pdf):
    """Puntaje global y evaluados de los colegios oficiales (IED) y privados, de la localidad y de Bogotá"""
    palabras, anio = tabla(pdf, r"Puntaje promedio por área (de \w+ )?en las [Pp]ruebas (de Estado ICFES |de )?Saber 11")
    texto = " ".join(palabras)

    def fila(patron):
        # cinco áreas, el puntaje global y el número de evaluados; unos boletines traen dos decimales
        m = re.search(patron + r" ((?:[\d.,]+ ){6}[\d.]+)", texto)
        if not m:
            return None, None
        cifras = m.group(1).split()
        return numero(cifras[5]), int(numero(cifras[6]))

    return {"saber11_oficial": fila("IED Localidad"), "saber11_privado": fila("Privados Localidad"),
            "saber11_oficial_bogota": fila(r"IED (?:de )?Bogotá D\.C\."),
            "saber11_privado_bogota": fila(r"Privados Bogotá D\.C\.")}, anio


def leer():
    """Una fila por cifra: clave, territorio, año, valor, personas (evaluados en Saber 11) y fuente"""
    filas = []
    for codigo, nombre in LOCALIDADES.items():
        pdf = boletin(codigo, nombre)
        tasas, anio_tasas = tasas_media_localidad(pdf)
        filas += [(clave, nombre, anio_tasas, valor, None, FUENTE_SED) for clave, valor in tasas.items()]
        puntajes, anio_saber = saber11(pdf)
        for clave in ("saber11_oficial", "saber11_privado"):
            filas.append((clave, nombre, anio_saber, puntajes[clave][0], puntajes[clave][1], FUENTE_SED))
    bogota = bajar(BASE_SED + "boletin-bogota-2024_.pdf", os.path.join(CARPETA, "00 Bogotá.pdf"))
    tasas, anio_tasas = tasas_media_bogota(bogota)
    filas += [(clave, "Bogotá", anio_tasas, valor, None, FUENTE_SED) for clave, valor in tasas.items()]
    # Bogotá en Saber 11 sale de la misma tabla de cualquier boletín local; se toma el último leído
    for clave in ("saber11_oficial", "saber11_privado"):
        filas.append((clave, "Bogotá", anio_saber, puntajes[clave + "_bogota"][0], puntajes[clave + "_bogota"][1], FUENTE_SED))
    return filas
