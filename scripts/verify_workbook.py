"""Auditoría estática del libro generado (sin abrir Excel)."""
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

    for nombre in ["UMA2025_Anual", "UMA2026_Anual", "TasaRet2025", "TasaRet2026",
                   "Tarifa2025_LS", "Tarifa2026_LS"]:
        if nombre not in wb.defined_names:
            errores.append(f"Falta el nombre de rango: {nombre}")

    p25 = wb["Parámetros fiscales 2025"]
    p26 = wb["Parámetros fiscales 2026"]
    if abs(p25["B7"].value - 41273.52) > 0.001:
        errores.append("UMA anual 2025 incorrecta")
    if abs(p26["B7"].value - 42794.64) > 0.001:
        errores.append("UMA anual 2026 incorrecta")
    if abs(p25["B9"].value - 0.005) > 1e-9:
        errores.append("Tasa 2025 incorrecta")
    if abs(p26["B9"].value - 0.009) > 1e-9:
        errores.append("Tasa 2026 incorrecta")
    if p26["B19"].value != 10135.11:
        errores.append("Tarifa 2026 copiada de 2025")

    captura = wb["Captura de constancias"]
    if captura["B5"].protection.locked:
        errores.append("Las celdas de captura no están desbloqueadas")
    if not captura["Z5"].value.startswith("="):
        errores.append("Falta el control de datos faltantes")
    if captura["C5"].value != "NU México Financiera":
        errores.append("La captura no contiene la constancia de NU")
    if abs(captura["J5"].value - 12130.49) > 0.001:
        errores.append("Interés nominal de NU incorrecto")
    if abs(captura["L5"].value - 7536.82) > 0.001:
        errores.append("Interés real de NU incorrecto")
    if "Didi" not in str(captura["C10"].value):
        errores.append("Falta la constancia de Didi")
    for coord, esperado in [("H5", 125492.67), ("H6", 384393.80), ("H10", 82346.55)]:
        if abs(captura[coord].value - esperado) > 0.01:
            errores.append(f"Saldo promedio incorrecto en {coord}")
    if captura["I7"].value != "No":
        errores.append("Crediclub no debe marcar saldo promedio reportado")
    if not (ROOT / "docs" / "constancias_2025.md").exists():
        errores.append("Falta docs/constancias_2025.md")

    print(f"Hojas: {len(nombres)} | Fórmulas nativas: {n_formulas}")
    if errores:
        for e in errores:
            print("ERROR:", e)
        return 1
    print("OK: libro auditable, sin enlaces externos ni errores de referencia.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
