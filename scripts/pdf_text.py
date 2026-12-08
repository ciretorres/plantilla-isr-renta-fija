"""Extracción de texto de PDF con pypdf (sin Swift ni PDFKit).

Uso:
    from pdf_text import extraer_texto
    texto = extraer_texto(ruta_pdf)

O por CLI:
    python scripts/pdf_text.py archivo.pdf
"""

from pathlib import Path
import sys

from pypdf import PdfReader


def extraer_texto(ruta):
    """Devuelve el texto plano del PDF; "" si no se puede leer."""
    try:
        lector = PdfReader(str(ruta))
        paginas = []
        for pagina in lector.pages:
            paginas.append(pagina.extract_text() or "")
        return "\n".join(paginas)
    except Exception:
        return ""


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Uso: python pdf_text.py archivo.pdf")
    sys.stdout.write(extraer_texto(Path(sys.argv[1])))
