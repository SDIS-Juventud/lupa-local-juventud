"""2026
Repara los nombres de UPZ y UTIEM que vienen dañados en la base.
"""

import os
import re
import warnings

import openpyxl

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CUADRO_UPZ = os.path.join(RAIZ, "originales", "dane-anexos-2021", "Anexo_personas_EM_2021.xlsx")

# Estos grupos están escritos distinto en la base y en el anexo, por eso van a mano.
UPZ_A_MANO = {
    "804": "Usaquén: Paseo de Los Libertadores + La Uribe",
    "814": "Santa Fe: Las Nieves + Sagrado Corazón",
    "815": "Ciudad Bolívar: Monteblanco + El Tesoro + El Mochuelo",
    "817": "Chapinero: Chicó Lago + El Refugio",
}
# Errores de escritura en el anexo y en la base de 2025.
ERRATAS_UTIEM = {"Fontibòn": "Fontibón", "Muzu": "Muzú"}


def _clave(texto):
    """Quita lo que la base perdió, para poder emparejar «Cristbal» con «Cristóbal»."""
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in texto if ord(c) < 128).lower())


def _nombres_anexo_upz():
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        libro = openpyxl.load_workbook(CUADRO_UPZ, read_only=True, data_only=True)
    nombres = {}
    for fila in libro["Cuadro 309B"].iter_rows(min_col=1, max_col=1, values_only=True):
        if isinstance(fila[0], str):
            nombres[_clave(fila[0])] = fila[0].strip()
    return nombres


def corregir_nombres(d):
    """Corrige la columna territorio en las filas de UPZ y UTIEM. Falla si una UPZ queda sin nombre."""
    anexo = _nombres_anexo_upz()

    def upz(texto):
        codigo, _, nombre = texto.partition(" ")
        # El código NA es la zona rural, que no tiene UPZ.
        if codigo == "NA":
            return "Zona rural"
        if codigo in UPZ_A_MANO:
            return f"{codigo} {UPZ_A_MANO[codigo]}"
        assert _clave(nombre) in anexo, f"UPZ sin nombre en el anexo: {texto}"
        return f"{codigo} {anexo[_clave(nombre)]}"

    def utiem(texto):
        for mal, bien in ERRATAS_UTIEM.items():
            texto = re.sub(rf"\b{mal}\b", bien, texto)
        return texto

    es_upz, es_utiem = d["tabla"] == "Por UPZ", d["tabla"] == "Por UTIEM"
    d.loc[es_upz, "territorio"] = d.loc[es_upz, "territorio"].map(upz)
    d.loc[es_utiem, "territorio"] = d.loc[es_utiem, "territorio"].map(utiem)
    return d
