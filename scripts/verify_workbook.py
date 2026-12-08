"""Auditoría estática del libro generado (sin abrir Excel).

Acepta la ruta de un libro como argumento y detecta su ejercicio; también
acepta --year para exigir un ejercicio concreto. Sin argumentos verifica los
dos libros publicables por ejercicio cuando existen, y si no, el libro
histórico de 15 hojas.

Solo comprueba estructura, fórmulas nativas, nombres de rango, parámetros
fiscales públicos, la estructura del catálogo de instituciones y que la
protección permita el formato de columnas/filas con una leyenda visible. En los
libros por ejercicio exige además una sola celda editable para el ingreso y el
interés, y que B10/B7 de los tres escenarios sean fórmulas que las leen. No
dictamina reglas ni exención, no calcula el excedente, no automatiza el caso Nu
y no compara los datos capturados de las constancias con valores concretos.
"""
import argparse
import sys
import unicodedata
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
LIBRO_PREDETERMINADO = ROOT / "plantilla" / "plantilla_isr_intereses.xlsx"
LIBRO = LIBRO_PREDETERMINADO  # se puede sustituir en pruebas
ANIOS = (2025, 2026)

BASE_INICIO = ["Inicio y guía", "Matriz jurídica y criterios"]
BASE_MEDIO = ["Captura de constancias", "Clasificación de inversiones",
              "Catálogo de instituciones"]
BASE_FIN = ["Comparador de escenarios", "Pruebas y validación"]

ESPERADAS_POR_ANIO = {
    anio: BASE_INICIO + [f"Parámetros fiscales {anio}"] + BASE_MEDIO
          + [f"{anio} RESICO", f"{anio} Sueldos", f"{anio} Actividad empresarial"]
          + BASE_FIN
    for anio in ANIOS
}
# Libro histórico de 15 hojas, conservado como referencia de compatibilidad.
ESPERADAS = (BASE_INICIO
             + [f"Parámetros fiscales {anio}" for anio in ANIOS]
             + BASE_MEDIO
             + [f"{anio} {regimen}" for anio in ANIOS
                for regimen in ("RESICO", "Sueldos", "Actividad empresarial")]
             + BASE_FIN)

CATALOGO = "Catálogo de instituciones"
CABECERAS_CATALOGO = (
    "Marca", "Tipo", "Entidad legal", "RFC de la entidad",
    "Vigencia desde", "Vigencia hasta", "Notas",
)
MARCADOR_PENDIENTE = "Pendiente de completar"
NOTA_VERIFICACION = "requiere verificación"
FILA_CABECERAS_CATALOGO = 4
# Alias acortados que Calc no resuelve; en modo --compat libreoffice deben
# estar escritos con el nombre completo de la hoja entre comillas.
ALIAS_HOJA_CALC = ("Captura!", "Clasificación!")

NOMBRES_RANGO_POR_ANIO = {
    anio: [f"UMA{anio}_Anual", f"TasaRet{anio}", f"Tarifa{anio}_LS",
           f"Tarifa{anio}_LI", f"Tarifa{anio}_CF", f"Tarifa{anio}_PM"]
    for anio in ANIOS
}

# Parámetros públicos (fuentes oficiales), ajenos a las constancias.
PARAMETROS_POR_ANIO = {
    2025: [("Parámetros fiscales 2025", "B7", 41273.52, 0.001, "UMA anual 2025 incorrecta"),
           ("Parámetros fiscales 2025", "B9", 0.005, 1e-9, "Tasa 2025 incorrecta"),
           ("Parámetros fiscales 2025", "B19", 8952.49, 0.001, "Tarifa 2025 incorrecta")],
    2026: [("Parámetros fiscales 2026", "B7", 42794.64, 0.001, "UMA anual 2026 incorrecta"),
           ("Parámetros fiscales 2026", "B9", 0.009, 1e-9, "Tasa 2026 incorrecta"),
           ("Parámetros fiscales 2026", "B19", 10135.11, 0.001, "Tarifa 2026 copiada de 2025")],
}

FILAS_CAPTURA = range(5, 35)

INICIO = "Inicio y guía"
REGIMENES = ("RESICO", "Sueldos", "Actividad empresarial")
NOMBRE_INGRESO = "IngresoAnual"
NOMBRE_INTERES = "InteresRealCapturado"
# (nombre de rango, etiqueta legible, fórmula esperada en la hoja de escenario)
CELDAS_UNICAS = (
    (NOMBRE_INGRESO, "ingreso anual de la actividad", "B10"),
    (NOMBRE_INTERES, "interés real gravado", "B7"),
)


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


def _sin_acentos(valor):
    return "".join(c for c in unicodedata.normalize("NFD", valor)
                   if unicodedata.category(c) != "Mn")


def es_formula(celda):
    return texto(celda).startswith("=")


def comprobar_parametros(wb, errores, anios):
    for anio in anios:
        for hoja, coord, esperado, tolerancia, mensaje in PARAMETROS_POR_ANIO[anio]:
            if hoja not in wb.sheetnames:
                continue  # Ya lo informó la comprobación de hojas esperadas.
            valor = numero(wb[hoja][coord])
            if valor is None or abs(valor - esperado) > tolerancia:
                errores.append(mensaje)


def comprobar_anio(wb, errores, anio):
    """En un libro de un solo ejercicio no debe aparecer el otro ejercicio."""
    otro = 2026 if anio == 2025 else 2025
    nombres = wb.sheetnames
    if f"Parámetros fiscales {otro}" in nombres:
        errores.append(f"El libro de {anio} no debe incluir parámetros de {otro}")
    if f"{otro} RESICO" in nombres:
        errores.append(f"El libro de {anio} no debe incluir escenarios de {otro}")
    for nombre in NOMBRES_RANGO_POR_ANIO[otro]:
        if nombre in wb.defined_names:
            errores.append(f"El libro de {anio} no debe usar el rango de {otro}: {nombre}")
    tasa_otra = PARAMETROS_POR_ANIO[otro][1][2]
    for ws in wb.worksheets:
        for fila in ws.iter_rows():
            for celda in fila:
                if numero(celda) == tasa_otra:
                    errores.append(
                        f"Tasa de {otro} reutilizada en el libro de {anio} "
                        f"({ws.title}!{celda.coordinate})")
                    return


def comprobar_captura(wb, errores, anio):
    if "Captura de constancias" not in wb.sheetnames:
        return  # Ya lo informó la comprobación de hojas esperadas.
    captura = wb["Captura de constancias"]
    if captura["B5"].protection.locked:
        errores.append("Las celdas de captura no están desbloqueadas")
    if numero(captura["B5"]) != anio:
        errores.append(f"El ejercicio de la primera fila de captura debe ser {anio}")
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


def comprobar_catalogo(wb, errores):
    """Comprueba solo la estructura del catálogo; sin dictamen ni cálculo."""
    if CATALOGO not in wb.sheetnames:
        return  # Ya lo informó la comprobación de hojas esperadas.
    ws = wb[CATALOGO]
    fila = FILA_CABECERAS_CATALOGO
    anchas = len(CABECERAS_CATALOGO)
    cabeceras = tuple(texto(ws.cell(fila, c)) for c in range(1, anchas + 1))
    extra = (texto(ws.cell(fila, anchas + 1))
             if ws.max_column > anchas else "")
    if cabeceras != CABECERAS_CATALOGO or extra:
        errores.append(
            "Cabeceras del catálogo incorrectas en A4:G4: se esperan "
            + ", ".join(CABECERAS_CATALOGO)
        )

    if ws.max_row <= fila:
        errores.append(f"Falta el marcador '{MARCADOR_PENDIENTE}' en el catálogo")
        errores.append(f"Falta la nota '{NOTA_VERIFICACION}' en el catálogo")
        return

    filas = range(fila + 1, ws.max_row + 1)
    celdas = (ws.cell(r, c) for r in filas for c in range(1, anchas + 1))
    if not any(texto(celda) == MARCADOR_PENDIENTE for celda in celdas):
        errores.append(f"Falta el marcador '{MARCADOR_PENDIENTE}' en el catálogo")

    col_notas = CABECERAS_CATALOGO.index("Notas") + 1
    notas = [ws.cell(r, col_notas).value for r in filas]
    if any(isinstance(v, str) and v.strip().startswith("=")
           and NOTA_VERIFICACION in v for v in notas):
        errores.append(
            f"La nota '{NOTA_VERIFICACION}' del catálogo debe ser texto plano, no fórmula"
        )
    if not any(isinstance(v, str) and not v.strip().startswith("=")
               and NOTA_VERIFICACION in v for v in notas):
        errores.append(f"Falta la nota '{NOTA_VERIFICACION}' en texto plano en el catálogo")

    # El catálogo es solo referencia: no debe contener fórmulas que calculen,
    # dictaminen o automaticen el cambio de régimen (incluido el caso Nu).
    for r in range(fila + 1, ws.max_row + 1):
        for c in range(1, anchas + 1):
            valor = ws.cell(r, c).value
            if isinstance(valor, str) and valor.startswith("="):
                errores.append(
                    "El catálogo es solo referencia: no debe contener fórmulas "
                    f"en {ws.title}!{ws.cell(r, c).coordinate}")
                return


def comprobar_proteccion(wb, errores):
    """Exige formato editable, fórmulas bloqueadas y leyenda explicativa."""
    if "Inicio y guía" not in wb.sheetnames:
        return
    inicio = wb["Inicio y guía"]
    leyenda = " ".join(celda.value for fila in inicio.iter_rows()
                       for celda in fila if isinstance(celda.value, str))
    normalizada = _sin_acentos(leyenda).lower()
    for clave, mensaje in (
        ("columna", "Falta la leyenda sobre ensanchar columnas"),
        ("fila", "Falta la leyenda sobre ajustar filas"),
        ("formato", "Falta la leyenda sobre el formato permitido"),
        ("formula", "Falta la leyenda que identifica las fórmulas"),
        ("no edites", "Falta la advertencia de no editar fórmulas en la leyenda"),
    ):
        if clave not in normalizada:
            errores.append(mensaje)

    sin_proteger = [ws.title for ws in wb.worksheets if not ws.protection.sheet]
    if sin_proteger and "proteccion" not in normalizada:
        errores.append(
            "Sin protección de hoja, la leyenda debe advertir que las fórmulas no se editan")

    for ws in wb.worksheets:
        proteccion = ws.protection
        if proteccion.sheet and (proteccion.formatColumns or proteccion.formatRows
                                 or proteccion.formatCells):
            errores.append(
                f"La protección de {ws.title} impide el formato de columnas, filas o celdas")
        if proteccion.sheet and ws.title == "Captura de constancias":
            for coord in ("Q5", "R5", "Z5", "AA5"):
                if not ws[coord].protection.locked:
                    errores.append(f"Fórmula desbloqueada en {ws.title}!{coord}")


def _destino_nombre(wb, nombre):
    """Resuelve un nombre de rango a (hoja, celda) o None si no existe."""
    if nombre not in wb.defined_names:
        return None
    try:
        hoja, coord = next(iter(wb.defined_names[nombre].destinations))
    except (StopIteration, AttributeError, TypeError):
        return None
    return hoja, coord.replace("$", "")


def comprobar_celdas_unicas(wb, errores, anios):
    """Exige captura única en "Inicio y guía" y fórmulas en B10/B7 y B15."""
    if INICIO not in wb.sheetnames:
        return
    inicio = wb[INICIO]

    for nombre, etiqueta, _ in CELDAS_UNICAS:
        destino = _destino_nombre(wb, nombre)
        if destino is None:
            errores.append(f"Falta el nombre de rango {nombre} de la celda única")
            continue
        hoja, coord = destino
        if hoja != INICIO:
            errores.append(f"El nombre de rango {nombre} debe apuntar a '{INICIO}'")
            continue
        celda = inicio[coord]
        valor = numero(celda)
        if valor is None or valor <= 0:
            errores.append(f"La celda única {nombre} debe contener un valor numérico de ejemplo")
        if celda.protection.locked:
            errores.append(f"La celda única {nombre} ({coord}) debe ser editable")
        fila = celda.row
        texto_fila = _sin_acentos(" ".join(
            str(inicio.cell(fila, c).value or "") for c in range(1, 7))).lower()
        if (_sin_acentos(etiqueta).lower() not in texto_fila
                or not ("ejemplo ilustrativo" in texto_fila
                        or "declaraciones" in texto_fila)
                or "reemplazar por datos propios" not in texto_fila):
            errores.append(
                f"La celda única {nombre} debe estar etiquetada como '{etiqueta}' "
                "y marcada como ejemplo ilustrativo a reemplazar")

    leyenda = _sin_acentos(" ".join(
        celda.value for fila in inicio.iter_rows()
        for celda in fila if isinstance(celda.value, str))).lower()
    if not ("b15" in leyenda
            and ("celda calculada" in leyenda or "celda de calculo" in leyenda)
            and "captura" in leyenda and "unica" in leyenda):
        errores.append(
            "La leyenda debe aclarar que B15 es celda calculada (fórmula) y que "
            "la captura se hace en las celdas únicas de 'Inicio y guía'")

    for anio in anios:
        for regimen in REGIMENES:
            nombre_hoja = f"{anio} {regimen}"
            if nombre_hoja not in wb.sheetnames:
                continue  # Ya lo informó la comprobación de hojas esperadas.
            ws = wb[nombre_hoja]
            for nombre, _, coord in CELDAS_UNICAS:
                valor = texto(ws[coord])
                if valor.strip() != f"={nombre}":
                    errores.append(
                        f"{nombre_hoja}!{coord} debe ser la fórmula ={nombre} "
                        "de la celda única, no un valor fijo")
                if not ws[coord].protection.locked and ws.protection.sheet:
                    errores.append(f"{nombre_hoja}!{coord} debe quedar protegido como fórmula")
            if not es_formula(ws["B15"]):
                errores.append(f"{nombre_hoja}!B15 debe seguir siendo una fórmula")


def comprobar_fuentes_d6(wb, errores, anios):
    """Audita estructura D6: sin deducciones en RESICO, límite legal y decisión H1.

    No lee declaraciones, CFDI ni deducibles; no calcula impuestos y no dictamina
    si la decisión de no declarar es correcta. Solo exige que las reglas queden
    documentadas como pendientes y que la lógica auditada siga intacta.
    """
    for anio in anios:
        nombre = f"{anio} RESICO"
        if nombre in wb.sheetnames:
            ws = wb[nombre]
            valor = numero(ws["B11"])
            if valor is not None and valor != 0:
                errores.append(
                    f"{nombre}: la base RESICO no admite deducciones (Art. 113-E)")
            for fila in ws.iter_rows():
                for celda in fila:
                    valor_celda = texto(celda)
                    if (valor_celda.startswith("=") and "B11" in valor_celda
                            and celda.coordinate != "B15"):
                        errores.append(
                            f"{nombre}: ninguna fórmula debe restar deducciones "
                            f"de la base RESICO ({celda.coordinate})")
            if not texto(ws["B15"]).startswith('=IF(B5="RESICO",B10,'):
                errores.append(f"{nombre}: B15 debe conservar la lógica auditada")

        for regimen in ("Sueldos", "Actividad empresarial"):
            nombre = f"{anio} {regimen}"
            if nombre not in wb.sheetnames:
                continue
            esperada = (f"=min(5*uma{anio}_anual,15%*"
                        f"{NOMBRE_INGRESO.lower()})")
            obtenida = _sin_acentos(texto(wb[nombre]["B43"]).replace(" ", "")).lower()
            if obtenida != esperada:
                errores.append(
                    f"{nombre}: falta la fórmula del límite legal de deducciones "
                    "personales MIN(5 × UMA anual, 15 % × ingresos)")

    if 2025 in anios and INICIO in wb.sheetnames:
        inicio = wb[INICIO]
        texto_inicio = _sin_acentos(" ".join(
            celda.value for fila in inicio.iter_rows()
            for celda in fila if isinstance(celda.value, str))).lower()
        claves = ("criterio sujeto a validacion", "3.13.8", "capitulo vi", "h1")
        if all(clave in texto_inicio for clave in claves):
            return
        errores.append(
            "La decisión anual 2025 debe figurar como criterio sujeto a validación "
            "(H1, RMF 3.13.8, Capítulo VI), no como hecho confirmado")


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Audita un libro de ISR por intereses; sin ruta verifica ambos ejercicios.")
    parser.add_argument("libro", nargs="?", type=Path, default=None,
                        help="Ruta del .xlsx a verificar (por defecto, los libros por ejercicio).")
    parser.add_argument("--year", type=int, choices=ANIOS, default=None,
                        help="Ejercicio esperado; si se omite se detecta del libro.")
    parser.add_argument("--compat", choices=("excel", "libreoffice"), default="excel",
                        help="Si es 'libreoffice', exige referencias de hoja calificadas "
                             "para Calc y ningún alias acortado.")
    return parser.parse_args(argv)


def verificar(ruta, anio_forzado=None, compat="excel"):
    errores = []
    wb = load_workbook(ruta)
    nombres = wb.sheetnames
    presentes = [anio for anio in ANIOS if f"Parámetros fiscales {anio}" in nombres]
    if anio_forzado is not None:
        anios = (anio_forzado,)
    elif len(presentes) == 1:
        anios = (presentes[0],)
    else:
        anios = ANIOS  # Libro histórico de 15 hojas o libro sin parámetros.

    esperadas = ESPERADAS if len(anios) == 2 else ESPERADAS_POR_ANIO[anios[0]]
    if len(nombres) != len(esperadas):
        errores.append(
            f"El libro debe tener {len(esperadas)} hojas (tiene {len(nombres)})"
        )
    for hoja in esperadas:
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
                    if any(t in v for t in ("#REF!", "#N/A", "#VALOR", "#NAME?")):
                        errores.append(f"Fórmula con error en {ws.title}!{celda.coordinate}")
                    if compat == "libreoffice":
                        for alias in ALIAS_HOJA_CALC:
                            if alias in v:
                                errores.append(
                                    f"Referencia de hoja no calificada para Calc en "
                                    f"{ws.title}!{celda.coordinate}: {alias}")
    if n_formulas < 500:
        errores.append(f"Muy pocas fórmulas nativas: {n_formulas}")

    for anio in anios:
        for nombre in NOMBRES_RANGO_POR_ANIO[anio]:
            if nombre not in wb.defined_names:
                errores.append(f"Falta el nombre de rango: {nombre}")
    if len(anios) == 1:
        comprobar_anio(wb, errores, anios[0])

    comprobar_parametros(wb, errores, anios)
    comprobar_captura(wb, errores, anios[0])
    comprobar_catalogo(wb, errores)
    comprobar_proteccion(wb, errores)
    if len(anios) == 1:
        # Los libros por ejercicio son los que incorporan la captura única;
        # el libro histórico de 15 hojas se conserva solo como referencia.
        comprobar_celdas_unicas(wb, errores, anios)
        comprobar_fuentes_d6(wb, errores, anios)

    etiqueta = (f"Ejercicio: {anios[0]}" if len(anios) == 1
                else "Ejercicios: 2025, 2026")
    print(f"{ruta.name}: Hojas: {len(nombres)} | Fórmulas nativas: {n_formulas} | {etiqueta}")
    if errores:
        for e in errores:
            print("ERROR:", e)
        return 1
    print("OK: libro auditable, sin enlaces externos ni errores de referencia.")
    return 0


def main(argv=None):
    # Las llamadas desde Python (pruebas) no deben leer los argumentos de pytest.
    args = parse_args([] if argv is None else argv)
    if args.libro is None and LIBRO == LIBRO_PREDETERMINADO:
        publicables = [ROOT / "plantilla" / f"plantilla_{anio}.xlsx" for anio in ANIOS]
        if all(ruta.exists() for ruta in publicables):
            codigo = 0
            for ruta in publicables:
                codigo |= verificar(ruta, args.year, args.compat)
            return codigo
    return verificar(args.libro or LIBRO, args.year, args.compat)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
