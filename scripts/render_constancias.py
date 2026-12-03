"""Regenera el Markdown local de constancias desde un CSV.

Los datos personales solo se leen del CSV local ignorado por Git; este
script no contiene datos de constancias y no imprime valores de las filas.
"""

import argparse
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_LOCAL = ROOT / "entradas" / "constancias" / "2025" / "comparativa.csv"
OUT = ROOT / "docs" / "constancias_2025.md"

# (clave del CSV, encabezado Markdown, es importe)
COLUMNAS = (
    ("institucion", "Institución", False),
    ("tipo_institucion", "Tipo", False),
    ("producto", "Producto", False),
    ("institucion_fuente", "Institución fuente", False),
    ("interes_nominal", "Interés nominal", True),
    ("interes_real", "Interés real (constancia)", True),
    ("ajuste_inflacion_derivado", "Ajuste inflación derivado", True),
    ("monto_exento_reportado", "Exento reportado", True),
    ("monto_gravado_reportado", "Gravado reportado", True),
    ("isr_retenido", "ISR retenido", True),
    ("base_retencion", "Base ret.", True),
    ("saldo_promedio_diario", "Saldo promedio diario", True),
    ("documento", "Documento fuente", False),
)
IMPORTES = {clave for clave, _, es_importe in COLUMNAS if es_importe}
ETIQUETA_EJEMPLO = "Ejemplo ilustrativo"

OBSERVACIONES = (
    'El "ajuste inflación derivado" se calcula como `interés nominal − interés real`; '
    "la constancia no trae un campo separado de ajuste.",
    "Los importes se muestran con dos decimales y separador de miles; "
    "no se redondean pasos intermedios del cálculo.",
    'Los campos sin dato se muestran como "No reportado" y requieren revisión manual.',
    'Las reglas marcadas "Pendiente de validar" no se automatizan.',
)

TRAZABILIDAD = (
    "Versión legible por máquina (local, ignorada por Git): "
    "`entradas/constancias/2025/comparativa.csv`.",
    "Contrato sanitizado versionado: "
    "`entradas/constancias/2025/comparativa.example.csv`.",
    "Índice documental (local): `entradas/constancias/2025/indice.csv`.",
    "Este archivo se regenera en local con `scripts/render_constancias.py` "
    "y no se versiona.",
)


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Regenera el Markdown local de constancias desde un CSV.")
    parser.add_argument(
        "--data", type=Path, default=DATA_LOCAL,
        help="CSV local de constancias (por defecto, entradas/constancias/2025/comparativa.csv).")
    parser.add_argument(
        "--out", type=Path, default=OUT,
        help="Destino del Markdown local (por defecto, docs/constancias_2025.md).")
    return parser.parse_args(argv)


def _celda(clave, valor):
    """Da formato a un valor del CSV sin inventar datos ni redondear pasos."""
    texto = str(valor or "").strip()
    if clave in IMPORTES and texto:
        try:
            texto = f"{float(texto):,.2f}"
        except ValueError:
            pass
    texto = texto.replace("|", "\\|") if texto else "No reportado"
    return f"`{texto}`" if clave == "documento" and texto != "No reportado" else texto


def renderizar(filas):
    """Devuelve el Markdown completo para las filas leídas del CSV."""
    lineas = ["# Constancias 2025 — extracción y trazabilidad", ""]
    if any(ETIQUETA_EJEMPLO in str(valor or "")
           for fila in filas for valor in fila.values()):
        lineas += [
            f"> **{ETIQUETA_EJEMPLO}:** los datos de esta tabla son ficticios "
            "y documentan la estructura del archivo real.",
            "",
        ]
    lineas += [
        "Fuente: CFDI de retenciones e información de pagos (complemento de "
        "intereses) en `entradas/constancias/2025/`. Los archivos de esa carpeta "
        "**no se versionan** (`.gitignore`).",
        "",
        "| " + " | ".join(titulo for _, titulo, _ in COLUMNAS) + " |",
        "|" + "|".join("---:" if es_importe else "---"
                      for _, _, es_importe in COLUMNAS) + "|",
    ]
    for fila in filas:
        lineas.append("| " + " | ".join(
            _celda(clave, fila.get(clave, "")) for clave, _, _ in COLUMNAS) + " |")

    lineas += ["", "## Observaciones", ""]
    lineas += [f"- {texto}" for texto in OBSERVACIONES]
    lineas += ["", "## Trazabilidad", ""]
    lineas += [f"- {texto}" for texto in TRAZABILIDAD]
    return "\n".join(lineas) + "\n"


def main(argv=None):
    args = parse_args(argv)
    with args.data.open(newline="", encoding="utf-8-sig") as fh:
        filas = list(csv.DictReader(fh))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(renderizar(filas), encoding="utf-8")
    # Solo se informa la ruta y el número de filas: nunca valores del CSV.
    print(f"Generado: {args.out} ({len(filas)} filas)")


if __name__ == "__main__":
    main()
