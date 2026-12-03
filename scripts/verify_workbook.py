"""Auditoría estática del libro generado (sin abrir Excel).

Solo comprueba estructura, fórmulas nativas, nombres de rango y parámetros
fiscales públicos. No compara los datos capturados de las constancias con
valores concretos: el libro puede generarse desde cualquier CSV con la misma
cabecera.
"""
import sys
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
LIBRO = ROOT / "plantilla" / "plantilla_isr_intereses.xlsx"

ESPERADAS = [
    "Inicio y guía", "Matriz jurídica y criterios", "Parámetros fiscales 2025",
    "Parámetros fiscales 2026", "Captura de constancias", "Clasificación de inversiones",
    "2025 RESICO", "2025 Sueldos", "2025 Actividad empresarial", "2026 RESICO",
    "2026 Sueldos", "2026 Actividad empresarial", "Comparador de escenarios",
    "Pruebas y validación",
]

NOMBRES_RANGO = [
    "UMA2025_Anual", "UMA2026_Anual", "TasaRet2025", "TasaRet2026",
    "Tarifa2025_LS", "Tarifa2026_LS",
]

# Parámetros públicos (fuentes oficiales), ajenos a las constancias.
PARAMETROS = [
    ("Parámetros fiscales 2025", "B7", 41273.52, 0.001, "UMA anual 2025 incorrecta"),
    ("Parámetros fiscales 2026", "B7", 42794.64, 0.001, "UMA anual 2026 incorrecta"),
    ("Parámetros fiscales 2025", "B9", 0.005, 1e-9, "Tasa 2025 incorrecta"),
    ("Parámetros fiscales 2026", "B9", 0.009, 1e-9, "Tasa 2026 incorrecta"),
    ("Parámetros fiscales 2026", "B19", 10135.11, 0.001, "Tarifa 2026 copiada de 2025"),
]

FILAS_CAPTURA = range(5, 35)


def numero(celda):
    """Valor numérico de una celda, o None si está vacía/no es número."""
    valor = celda.value
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        return None
    return valor


def texto(celda):
    """Contenido de texto de una celda, seguro ante celdas vacías."""
    valor = celda.value
    return valor.strip() if isinstance(valor, str) else ""


def es_formula(celda):
    return texto(celda).startswith("=")


def comprobar_parametros(wb, errores):
    for hoja, coord, esperado, tolerancia, mensaje in PARAMETROS:
        valor = numero(wb[hoja][coord])
        if valor is None or abs(valor - esperado) > tolerancia:
            errores.append(mensaje)


def comprobar_captura(wb, errores):
    captura = wb["Captura de constancias"]
    if captura["B5"].protection.locked:
        errores.append("Las celdas de captura no están desbloqueadas")
    if numero(captura["B5"]) != 2025:
        errores.append("El ejercicio de la primera fila de captura debe ser 2025")
    if not texto(captura["C5"]):
        errores.append("La primera fila de captura no tiene institución")

    documentos = 0
    for fila in FILAS_CAPTURA:
        for col in ("Z", "AA", "Q", "R"):
            if not es_formula(captura[f"{col}{fila}"]):
                errores.append(
                    f"Falta la fórmula nativa {col}{fila} en Captura de constancias")
        if texto(captura[f"X{fila}"]):
            documentos += 1
            if not texto(captura[f"C{fila}"]):
                errores.append(f"Documento fuente sin institución en la fila {fila}")
    if documentos == 0:
        errores.append("No hay filas con documento fuente en la captura")


def main():
    errores = []
    wb = load_workbook(LIBRO)
    nombres = wb.sheetnames
    for hoja in ESPERADAS:
        if hoja not in nombres:
            errores.append(f"Falta la hoja: {hoja}")
    if any(len(n) > 31 for n in nombres):
        errores.append("Hay nombres de hoja de más de 31 caracteres")

    if getattr(wb, "_external_links", None):
        errores.append("El libro contiene enlaces externos")

    n_formulas = 0
    for ws in wb.worksheets:
        for fila in ws.iter_rows():
            for celda in fila:
                v = celda.value
                if isinstance(v, str) and v.startswith("="):
                    n_formulas += 1
                    if "#REF!" in v or "#N/A" in v or "#VALOR" in v:
                        errores.append(f"Fórmula con error en {ws.title}!{celda.coordinate}")
    if n_formulas < 500:
        errores.append(f"Muy pocas fórmulas nativas: {n_formulas}")

    for nombre in NOMBRES_RANGO:
        if nombre not in wb.defined_names:
            errores.append(f"Falta el nombre de rango: {nombre}")

    comprobar_parametros(wb, errores)
    comprobar_captura(wb, errores)
    # El Markdown sanitizado se comprueba en la tarea que lo incorpora (P4);
    # este verificador solo audita el libro.

    print(f"Hojas: {len(nombres)} | Fórmulas nativas: {n_formulas}")
    if errores:
        for e in errores:
            print("ERROR:", e)
        return 1
    print("OK: libro auditable, sin enlaces externos ni errores de referencia.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
