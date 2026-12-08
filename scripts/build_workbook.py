"""Genera plantilla/plantilla_isr_intereses.xlsx con formulas nativas.

Sin macros, sin enlaces externos y sin resultados pegados como valores.
Las formulas estan en ingles (las almacena asi Excel) y se muestran traducidas
en la interfaz en espanol.
"""
import argparse
import csv
import re
import unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path

from openpyxl import Workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Protection, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from pypdf import PdfReader
from openpyxl.workbook.defined_name import DefinedName

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "plantilla" / "plantilla_isr_intereses.xlsx"  # ruta base para --out
ANIOS = (2025, 2026)
DATA_EJEMPLO = ROOT / "entradas" / "constancias" / "2025" / "comparativa.example.csv"

AMARILLO = "FFF2CC"
AZUL = "DDEBF7"
GRIS = "E7E6E6"
ROJO = "FCE4D6"
VERDE = "E2EFDA"
TITULO = "1F4E78"
BORDE = Side(style="thin", color="B7B7B7")
BORDER = Border(left=BORDE, right=BORDE, top=BORDE, bottom=BORDE)

TARIFAS = {
    2025: [
        (0.01, 8952.49, 0.00, 0.0192),
        (8952.50, 75984.55, 171.88, 0.0640),
        (75984.56, 133536.07, 4461.94, 0.1088),
        (133536.08, 155229.80, 10723.55, 0.1600),
        (155229.81, 185852.57, 14194.54, 0.1792),
        (185852.58, 374837.88, 19682.13, 0.2136),
        (374837.89, 590795.99, 60049.40, 0.2352),
        (590796.00, 1127926.84, 110842.74, 0.3000),
        (1127926.85, 1503902.46, 271981.99, 0.3200),
        (1503902.47, 4511707.37, 392294.17, 0.3400),
        (4511707.38, 4511707.38, 1414947.85, 0.3500),
    ],
    2026: [
        (0.01, 10135.11, 0.00, 0.0192),
        (10135.12, 86022.11, 194.59, 0.0640),
        (86022.12, 151176.19, 5051.37, 0.1088),
        (151176.20, 175735.66, 12140.13, 0.1600),
        (175735.67, 210403.69, 16069.64, 0.1792),
        (210403.70, 424353.97, 22282.14, 0.2136),
        (424353.98, 668840.14, 67981.92, 0.2352),
        (668840.15, 1276925.98, 125485.07, 0.3000),
        (1276925.99, 1702567.97, 307910.81, 0.3200),
        (1702567.98, 5107703.92, 444116.23, 0.3400),
        (5107703.93, 5107703.93, 1601862.46, 0.3500),
    ],
}
# El ultimo tramo se muestra como "En adelante"; el nombre de rango sigue siendo util.
for anio in TARIFAS:
    li, ls, cf, pm = TARIFAS[anio][-1]
    TARIFAS[anio][-1] = (li, 1e15, cf, pm)

UMA = {2025: (113.14, 3439.46, 41273.52), 2026: (117.31, 3566.22, 42794.64)}
TASA = {2025: 0.0050, 2026: 0.0090}
FUENTE_UMA = {
    2025: "INEGI boletin 1/25 (DOF 10-01-2025)",
    2026: "INEGI boletin 1/26 (DOF 09-01-2026)",
}
FUENTE_LIF = {
    2025: "LIF 2025 articulo 21 (DOF 19-12-2024)",
    2026: "LIF 2026 articulo 24 (DOF 07-11-2025)",
}
FUENTE_TARIFA = {
    2025: "Anexo 8 RMF 2025 (DOF 30-12-2024)",
    2026: "Anexo 8 RMF 2026 (DOF 28-12-2025)",
}

PENDIENTE = "Pendiente de completar"

# D4: una sola celda editable por libro para el ingreso y para el interés.
# Cada libro (2025/2026) define los mismos nombres de rango apuntando a sus
# propias celdas de "Inicio y guía"; los tres escenarios solo las leen.
NOMBRE_INGRESO_ANUAL = "IngresoAnual"
NOMBRE_INTERES_REAL = "InteresRealCapturado"
FILA_TITULO_CAPTURA = 15
FILA_INGRESO_UNICO = 16
FILA_INTERES_UNICO = 17
CELDA_INGRESO_UNICO = f"B{FILA_INGRESO_UNICO}"
CELDA_INTERES_UNICO = f"B{FILA_INTERES_UNICO}"
MARCADOR_EJEMPLO = "Ejemplo ilustrativo — reemplazar por datos propios"
EJEMPLO_INGRESO_ANUAL = 500000
EJEMPLO_INTERES_REAL = 30000

# Las hojas tienen espacios en su nombre: toda referencia se escribe desde el
# origen con el nombre completo entre comillas, que resuelven tanto Excel como
# LibreOffice Calc. No hay alias que corregir después de generar.
REF_CAPTURA = "'Captura de constancias'!"
REF_CLASIFICACION = "'Clasificación de inversiones'!"

# D6: fuentes locales de 2025. Las carpetas se leen tal como están: no se
# reordenan, no se renombran y el libro público no las consulta.
DECLARACIONES_2025 = ROOT / "entradas" / "declaraciones" / "2025"
CFDI_2025 = ROOT / "entradas" / "cfdi" / "2025"
DEDUCIBLES_2025 = ROOT / "entradas" / "deducibles" / "2025"
MESES_DECLARACION = (
    ("41_mayo", 5, "mayo"),
    ("42_junio", 6, "junio"),
    ("43_julio", 7, "julio"),
    ("44_agosto", 8, "agosto"),
    ("45_septiembre", 9, "septiembre"),
    ("46_octubre", 10, "octubre"),
    ("47_noviembre", 11, "noviembre"),
    ("48_diciembre", 12, "diciembre"),
)

MARCADOR_DECLARACIONES = "Dato consolidado de declaraciones mensuales 2025"
NOTA_DECISION_ANUAL = (
    "DECISIÓN ANUAL 2025 — CRITERIO SUJETO A VALIDACIÓN (H1): la decisión de no "
    "presentar la declaración anual 2025 apoyada en pagos mensuales oportunos queda "
    "documentada como criterio sujeto a validación, no como hecho confirmado. Existen "
    "ingresos del Capítulo VI y su determinación es independiente de la actividad "
    "RESICO (RMF 3.13.8); debe cotejarse con fuente primaria antes de darla por correcta. "
    "No se automatiza ninguna conclusión sobre la obligación de declarar."
)
NOTA_RESICO_SIN_DEDUCCIONES = (
    "Art. 113-E: base RESICO sin deducciones, sin deducción alguna. Los CFDI de gastos no se restan "
    "de esta base; solo se usan en los otros regímenes y en deducciones personales "
    "con su límite legal."
)
NOTA_LIMITE_DEDUCCIONES = (
    "Límite legal de deducciones personales (Art. 151 LISR): MIN(5 × UMA anual, "
    "15 % × ingresos). No se redondean los pasos intermedios."
)


def ajustar_formulas_para_calc(wb):
    """No-op de retrocompatibilidad para `--compat libreoffice`.

    Antes esta función calificaba alias acortados. Ahora todas las fórmulas se
    escriben correctamente en el generador, así que no hay nada que reescribir:
    la bandera se conserva y ambos libros tienen las mismas fórmulas y resultados.
    """
    return wb


CABECERAS_CATALOGO = (
    "Marca",
    "Tipo",
    "Entidad legal",
    "RFC de la entidad",
    "Vigencia desde",
    "Vigencia hasta",
    "Notas",
)
NOTA_NU_SOFIPO = (
    "Etapa SOFIPO reportada: requiere verificación con fuente oficial. "
    "La clasificación fiscal depende de la entidad pagadora y del periodo, no de la marca comercial; "
    "no se automatiza ningún cambio de régimen."
)
NOTA_NU_BANCO = (
    "Etapa como banco a partir del 6 de agosto de 2026 (fecha reportada, no confirmada): "
    "requiere verificación con fuente oficial. Sin lógica que altere el régimen ni automatice "
    "el cambio de clasificación; la entidad pagadora y el periodo determinan el tratamiento."
)


NOTA_REFERENCIA_LOCAL = (
    "Dato leído del XML de la constancia local: entidad pagadora y periodo. "
    "Solo referencia; no calcula, no dictamina y no automatiza ningún régimen."
)
NOTA_SIN_XML = (
    "Sin XML de constancia: entidad, RFC y vigencia no confirmados; "
    + PENDIENTE + ". Solo referencia, sin cálculo ni dictamen."
)


def _etiqueta_local(elemento):
    """Nombre de etiqueta sin namespace (los CFDI usan namespaces del SAT)."""
    if not isinstance(elemento.tag, str):
        return ""
    return elemento.tag.rsplit("}", 1)[-1]


def _valor_atributo(elemento, nombre):
    if elemento is None:
        return PENDIENTE
    valor = elemento.get(nombre, "").strip()
    return valor or PENDIENTE


def extraer_entidad_xml(ruta_xml):
    """Extrae entidad legal, RFC de la entidad y periodo de un CFDI de retenciones.

    Los datos se leen de los atributos RfcE y NomDenRazSocE del elemento Emisor
    (nunca del Receptor/contribuyente); el periodo, del elemento Periodo. Todo
    dato ausente, vacío o ilegible se escribe como PENDIENTE. No calcula ni
    dictamina: solo reporta lo que consta en el XML.
    """
    resultado = {
        "entidad": PENDIENTE, "rfc": PENDIENTE,
        "desde": PENDIENTE, "hasta": PENDIENTE,
    }
    try:
        raiz = ET.parse(Path(ruta_xml)).getroot()
    except (ET.ParseError, OSError, ValueError):
        return resultado
    emisor = next((el for el in raiz.iter() if _etiqueta_local(el) == "Emisor"), None)
    periodo = next((el for el in raiz.iter() if _etiqueta_local(el) == "Periodo"), None)
    resultado["entidad"] = _valor_atributo(emisor, "NomDenRazSocE")
    resultado["rfc"] = _valor_atributo(emisor, "RfcE")
    ejercicio = _valor_atributo(periodo, "Ejercicio")
    mes_ini = _valor_atributo(periodo, "MesIni")
    mes_fin = _valor_atributo(periodo, "MesFin")
    if PENDIENTE not in (ejercicio, mes_ini):
        resultado["desde"] = f"{ejercicio}-{mes_ini}"
    if PENDIENTE not in (ejercicio, mes_fin):
        resultado["hasta"] = f"{ejercicio}-{mes_fin}"
    return resultado


def filas_catalogo_base():
    """Catálogo público: solo la marca Nu y campos no confirmados."""
    return [
        ("Nu", PENDIENTE, PENDIENTE, PENDIENTE, PENDIENTE, PENDIENTE, NOTA_NU_SOFIPO),
        ("Nu", PENDIENTE, PENDIENTE, PENDIENTE, PENDIENTE, PENDIENTE, NOTA_NU_BANCO),
    ]


def construir_catalogo_local(datos, carpeta_xml):
    """Arma el catálogo local a partir de los XML de las constancias.

    `datos` son las filas de leer_constancias (C = marca comercial, D = tipo,
    X = documento). Solo se leen .xml que existen en `carpeta_xml`; si el
    documento no es XML o el dato falta, se escribe PENDIENTE. La marca y el
    periodo se guardan en columnas separadas: ninguno decide el régimen.
    """
    filas = list(filas_catalogo_base())
    for dato in datos:
        marca = str(dato.get("C") or "").strip() or PENDIENTE
        tipo = str(dato.get("D") or "").strip() or PENDIENTE
        documento = str(dato.get("X") or "").strip()
        extraido = {
            "entidad": PENDIENTE, "rfc": PENDIENTE,
            "desde": PENDIENTE, "hasta": PENDIENTE,
        }
        nota = NOTA_SIN_XML
        if documento.lower().endswith(".xml"):
            ruta = Path(carpeta_xml) / Path(documento).name
            if ruta.is_file():
                extraido = extraer_entidad_xml(ruta)
                nota = NOTA_REFERENCIA_LOCAL
        valores = (marca, tipo, extraido["entidad"], extraido["rfc"],
                   extraido["desde"], extraido["hasta"], nota)
        if re.search(r"\bnu\b", marca, re.IGNORECASE):
            # Nu: etapa SOFIPO con el emisor del XML; la etapa como banco
            # desde el 6 de agosto de 2026 sigue pendiente en la segunda fila.
            filas[0] = valores[:6] + (NOTA_NU_SOFIPO,)
        else:
            filas.append(valores)
    return filas


def _sin_acentos(texto):
    return "".join(c for c in unicodedata.normalize("NFD", texto)
                   if unicodedata.category(c) != "Mn")


def _xmls_de(carpeta):
    """Devuelve los XML de una carpeta, sin reordenar ni renombrar archivos."""
    if not carpeta.is_dir():
        return []
    return sorted(p for p in carpeta.rglob("*")
                  if p.is_file() and p.suffix.lower() == ".xml")


def _total_de_xml(ruta):
    try:
        raiz = ET.parse(ruta).getroot()
    except (ET.ParseError, OSError, ValueError):
        return None
    if _etiqueta_local(raiz) != "Comprobante":
        return None
    return _numero(raiz.get("Total"))


def leer_cfdi(carpeta):
    """Control informativo: cuenta y total de CFDI emitidos."""
    importes = [t for t in (_total_de_xml(p) for p in _xmls_de(carpeta)) if t is not None]
    return {"archivos": len(importes), "total": sum(importes) if importes else None}


def leer_deducibles(carpeta):
    """Facturas de gasto: cuenta y total, solo para los otros regímenes."""
    importes = [t for t in (_total_de_xml(p) for p in _xmls_de(carpeta)) if t is not None]
    return {"archivos": len(importes), "total": sum(importes) if importes else None}


def limite_deducciones_personales(ingresos, uma_anual):
    """MIN(5 × UMA anual, 15 % × ingresos), sin redondeo intermedio."""
    return min(5 * uma_anual, 0.15 * ingresos)


def rutas_fuentes_locales(ruta_csv):
    """Las fuentes de D6 solo se consultan junto a un CSV local de constancias."""
    ruta = Path(ruta_csv).resolve()
    if ruta.parent.name != "2025" or ruta.parent.parent.name != "constancias":
        return None
    entradas = ruta.parent.parent.parent
    return {
        "declaraciones": entradas / "declaraciones" / "2025",
        "cfdi": entradas / "cfdi" / "2025",
        "deducibles": entradas / "deducibles" / "2025",
    }


def leer_fuentes_locales(ruta_csv):
    rutas = rutas_fuentes_locales(ruta_csv)
    if rutas is None:
        return None
    return {
        "declaraciones": leer_declaraciones_2025(rutas["declaraciones"]),
        "cfdi": leer_cfdi(rutas["cfdi"]),
        "deducibles": leer_deducibles(rutas["deducibles"]),
    }


def extraer_texto_pdf(ruta):
    """Texto plano de un PDF con pypdf; '' si no se puede leer.

    El documento se consume tal cual (acuse o línea de captura): no se pide al
    usuario que lo reordene ni se renombra. Sin texto extraíble no se inventa dato.
    """
    try:
        lector = PdfReader(str(ruta))
        return "\n".join((pagina.extract_text() or "") for pagina in lector.pages)
    except Exception:
        return ""


def _linea_es_importe(linea):
    """True si la línea contiene solo un importe (sin fecha, tasa ni texto)."""
    return bool(re.fullmatch(r"\$?\s*\d[\d,]*(?:\.\d{1,2})?", linea.strip()))


def _ultimo_importe(linea):
    """Último número de una línea con etiqueta, normalizando comas y $."""
    limpio = str(linea).replace("$", "").replace(",", "")
    numeros = re.findall(r"-?\d+(?:\.\d{1,2})?", limpio)
    return float(numeros[-1]) if numeros else None


def parsear_declaracion(texto):
    """Extrae ingreso mensual e ISR pagado del acuse o de la determinación.

    Con pypdf se localizan dos etiquetas: 'TOTAL DE INGRESOS EFECTIVAMENTE
    COBRADOS' (el importe va en la línea siguiente) y 'Cantidad a pagar'
    (el importe va en la misma línea). Si falta alguna o el cociente ISR/ingreso
    es inverosímil, el mes queda marcado como no confiable y no se usa.
    """
    resultado = {"ingreso": None, "isr": None, "confiable": False}
    if not texto:
        return resultado
    lineas = [linea.strip() for linea in texto.replace("\u00a0", " ").splitlines()
              if "---PAGINA---" not in linea]
    normales = [_sin_acentos(linea).upper() for linea in lineas]

    indice = next((i for i, linea in enumerate(normales)
                   if "TOTAL DE INGRESOS EFECTIVAMENTE" in linea), None)
    ingreso = None
    if indice is not None:
        for aux in lineas[indice + 1:indice + 5]:
            if _linea_es_importe(aux):
                ingreso = _ultimo_importe(aux)
                break
    if ingreso is None or ingreso <= 0:
        indice = next((i for i, linea in enumerate(normales)
                       if "TOTAL DE INGRESOS AMPARADOS POR COMPROBANTES FISCALES" in linea), None)
        if indice is not None:
            for aux in lineas[indice + 1:indice + 6]:
                if _linea_es_importe(aux):
                    candidato = _ultimo_importe(aux)
                    if candidato is not None and candidato > 0:
                        ingreso = candidato
                        break
    if ingreso is None or ingreso <= 0:
        indice = next((i for i, linea in enumerate(normales)
                       if "TOTAL DE INGRESOS PERCIBIDOS POR LA ACTIVIDAD" in linea), None)
        if indice is not None:
            for aux in lineas[indice + 1:indice + 4]:
                candidato = _ultimo_importe(aux)
                if candidato is not None and candidato > 0:
                    ingreso = candidato
                    break
    if ingreso is None or ingreso <= 0:
        indice = next((i for i, linea in enumerate(normales)
                       if "INGRESOS COBRADOS SIN IMPUESTOS" in linea), None)
        if indice is not None:
            for aux in lineas[indice:indice + 2]:
                candidato = _ultimo_importe(aux)
                if candidato is not None and candidato > 0:
                    ingreso = candidato
                    break

    isr = None
    for i, linea in enumerate(normales):
        if "CANTIDAD A PAGAR" in linea:
            isr = _ultimo_importe(lineas[i])
            if isr is not None:
                break
    if isr is None or isr <= 0:
        for i, linea in enumerate(normales):
            if "IMPUESTO A CARGO" in linea and "A FAVOR" not in linea:
                isr = _ultimo_importe(lineas[i])
                if isr is not None and isr > 0:
                    break
    if isr is None or isr <= 0:
        # Cuando el ISR ya fue retenido, "Cantidad a pagar" puede ser 0.00;
        # en ese caso se usa el ISR retenido a adicionar de la determinación.
        for i, linea in enumerate(normales):
            if "ISR RETENIDO A ADICIONAR" in linea:
                isr = _ultimo_importe(lineas[i])
                if isr is not None and isr > 0:
                    break

    resultado = {"ingreso": ingreso, "isr": isr, "confiable": False}
    if None in (ingreso, isr) or ingreso <= 0 or isr <= 0:
        return resultado
    if 0.001 <= isr / ingreso <= 0.08:
        resultado["confiable"] = True
    return resultado


def consolidar_declaraciones(resultados):
    """Consolida solo si los ocho meses son confiables; si falta uno, no inventa."""
    procesados = sum(1 for r in resultados if r.get("confiable"))
    confiable = procesados == len(MESES_DECLARACION)
    ingreso = (sum(r["ingreso"] for r in resultados if r.get("confiable"))
               if confiable else None)
    isr = (sum(r["isr"] for r in resultados if r.get("confiable"))
           if confiable else None)
    return {"meses_procesados": procesados, "ingreso_anual": ingreso,
            "isr_pagado": isr, "confiable": confiable}


def leer_declaraciones_2025(carpeta):
    """Lee los ocho folders de mayo a diciembre sin reordenarlos ni renombrarlos."""
    resultados = []
    for codigo, _, _ in MESES_DECLARACION:
        mes = carpeta / codigo
        ingreso = None
        isr = None
        if mes.is_dir():
            # El acuse y la determinación pueden venir en PDFs distintos:
            # se combinan los datos de todos los archivos del mismo mes.
            for pdf in sorted(mes.glob("*.pdf")):
                extraido = parsear_declaracion(extraer_texto_pdf(pdf))
                candidato = extraido.get("ingreso")
                if candidato is not None and candidato > 0 and (ingreso is None or ingreso <= 0):
                    ingreso = candidato
                candidato = extraido.get("isr")
                if candidato is not None and candidato > 0 and (isr is None or isr <= 0):
                    isr = candidato
        confiable = False
        if None not in (ingreso, isr) and ingreso > 0 and isr > 0:
            confiable = 0.001 <= isr / ingreso <= 0.08
        resultados.append({"ingreso": ingreso, "isr": isr, "confiable": confiable})
    return consolidar_declaraciones(resultados)


def estilo(ws, celda, relleno=None, negrita=False, formato=None, alineacion=None):
    c = ws[celda]
    c.border = BORDER
    c.font = Font(name="Calibri", size=10, bold=negrita)
    if relleno:
        c.fill = PatternFill("solid", fgColor=relleno)
    if formato:
        c.number_format = formato
    if alineacion:
        c.alignment = Alignment(horizontal=alineacion, vertical="center", wrap_text=True)
    return c


def titulo(ws, texto, fin="H1"):
    ws.merge_cells(f"A1:{fin}")
    c = ws["A1"]
    c.value = texto
    c.font = Font(name="Calibri", size=14, bold=True, color="FFFFFF")
    c.fill = PatternFill("solid", fgColor=TITULO)
    c.alignment = Alignment(vertical="center")
    ws.row_dimensions[1].height = 24




def ancho(ws, columnas):
    for col, val in columnas.items():
        ws.column_dimensions[col].width = val


def desbloquear(ws, celdas):
    for coord in celdas:
        ws[coord].protection = Protection(locked=False)


def bloquear(ws, celdas):
    for coord in celdas:
        ws[coord].protection = Protection(locked=True)


def anadir_nombre(wb, nombre, hoja, rango):
    dn = DefinedName(nombre, attr_text=f"'{hoja}'!{rango}")
    try:
        wb.defined_names.add(dn)
    except AttributeError:
        wb.defined_names[nombre] = dn


def hoja_parametros(wb, anio):
    ws = wb.create_sheet(f"Parámetros fiscales {anio}")
    titulo(ws, f"Parámetros fiscales {anio} — fuentes oficiales verificadas 29/11/2026", "J1")
    ws["A2"] = "Gris = parámetro/fuente. Todos los valores llevan disposición, URL y fecha de verificación."
    estilo(ws, "A2", GRIS)

    cols = ["Parámetro", "Valor", "Ejercicio", "Disposición", "Artículo/Regla",
            "Publicación/vigencia", "URL oficial", "Verificada", "Nota/alcance", "Estado"]
    for i, h in enumerate(cols, 1):
        estilo(ws, f"{get_column_letter(i)}4", GRIS, negrita=True, alineacion="center")
        ws[f"{get_column_letter(i)}4"] = h

    diaria, mensual, anual = UMA[anio]
    filas = [
        ("UMA diaria", diaria, anio, "Ley UMA / INEGI", "Art. 4", "DOF enero " + str(anio),
         "https://www.inegi.org.mx/temas/uma/", "29/11/2026", FUENTE_UMA[anio], "Verificado"),
        ("UMA mensual", mensual, anio, "Ley UMA / INEGI", "Art. 4", "DOF enero " + str(anio),
         "https://www.inegi.org.mx/temas/uma/", "29/11/2026", "UMA diaria × 30.4", "Verificado"),
        ("UMA anual", anual, anio, "Ley UMA / INEGI", "Art. 4", "Vigente 01-feb a 31-ene",
         "https://www.inegi.org.mx/temas/uma/", "29/11/2026", "UMA mensual × 12", "Verificado"),
        ("5 × UMA anual", "=B7*5", anio, "RMF 3.16.6", "93 XX(a)", "30-12-2024" if anio == 2025 else "28-12-2025",
         "https://www.sat.gob.mx/", "29/11/2026",
         "Aplica literalmente a cuentas bancarias; para SOFIPO es interpretación no confirmada", "Parcial"),
        ("Tasa retención anual", TASA[anio], anio, "LIF", "Art. 21" if anio == 2025 else "Art. 24",
         "19-12-2024" if anio == 2025 else "07-11-2025",
         "https://www.diputados.gob.mx/LeyesBiblio/", "29/11/2026",
         FUENTE_LIF[anio] + ". Base: capital", "Verificado"),
        ("Base de retención", "Capital", anio, "LISR", "Art. 135 párrafo 1", "DOF 01-04-2024",
         "https://www.diputados.gob.mx/LeyesBiblio/pdf/LISR.pdf", "29/11/2026",
         "No es el interés nominal", "Verificado"),
        ("Límite pago definitivo", 100000, anio, "LISR", "Art. 135 párrafo 2", "DOF 01-04-2024",
         "https://www.diputados.gob.mx/LeyesBiblio/pdf/LISR.pdf", "29/11/2026",
         "Solo ingresos del Capítulo VI; interés acumulable", "Verificado"),
        ("Límite no declarar", 400000, anio, "LISR", "Art. 150 párrafo 2", "DOF 01-04-2024",
         "https://www.diputados.gob.mx/LeyesBiblio/pdf/LISR.pdf", "29/11/2026",
         "Solo Capítulos I y VI", "Verificado"),
        ("Informar todos si totales >", 500000, anio, "LISR", "Art. 150 párrafo 3", "DOF 01-04-2024",
         "https://www.diputados.gob.mx/LeyesBiblio/pdf/LISR.pdf", "29/11/2026",
         "Incluye ingresos exentos y de tasa definitiva", "Verificado"),
        ("Límite RESICO", 3500000, anio, "LISR", "Art. 113-E", "DOF 01-04-2024",
         "https://www.diputados.gob.mx/LeyesBiblio/pdf/LISR.pdf", "29/11/2026",
         "El techo de $5,000,000 de la reforma 13-11-2026 aplica desde 2027", "Verificado"),
        ("Retención especial", 0.20, anio, "LISR", "Arts. 134-II y 135-I", "DOF 01-04-2024",
         "https://www.diputados.gob.mx/LeyesBiblio/pdf/LISR.pdf", "29/11/2026",
         "20% sobre intereses nominales del segundo párrafo del Art. 134", "Verificado"),
        ("Facilidad anual asalariados", 20000 if anio == 2025 else "No asumir",
         anio, "RMF", "3.17.11" if anio == 2025 else "RMF 2027 pendiente",
         "28-12-2025" if anio == 2025 else "—",
         "https://www.sat.gob.mx/", "29/11/2026",
         "Solo ejercicio 2025; intereses nominales; no trasladar a 2026",
         "Verificado" if anio == 2025 else "Pendiente de validar"),
    ]
    for r, fila in enumerate(filas, 5):
        for c, val in enumerate(fila, 1):
            celda = estilo(ws, f"{get_column_letter(c)}{r}", GRIS)
            celda.value = val
        if isinstance(fila[1], float):
            ws[f"B{r}"].number_format = "0.00%" if fila[1] < 1 else '"$"#,##0.00'
        elif isinstance(fila[1], int):
            ws[f"B{r}"].number_format = '"$"#,##0.00'

    # Tarifa anual
    for c, h in enumerate(["Límite inferior", "Límite superior", "Cuota fija", "% marginal",
                           "Disposición", "Fuente"], 1):
        ws.cell(18, c, h)
        estilo(ws, f"{get_column_letter(c)}18", GRIS, negrita=True, alineacion="center")
    for i, (li, ls, cf, pm) in enumerate(TARIFAS[anio], 19):
        vals = [li, "En adelante" if ls >= 1e14 else ls, cf, pm, "LISR art. 152", FUENTE_TARIFA[anio]]
        for c, val in enumerate(vals, 1):
            ws.cell(i, c, val)
            estilo(ws, f"{get_column_letter(c)}{i}", GRIS,
                   formato='"$"#,##0.00' if c < 4 else "0.00%")
    anadir_nombre(wb, f"Tarifa{anio}_LI", ws.title, "$A$19:$A$29")
    anadir_nombre(wb, f"Tarifa{anio}_LS", ws.title, "$B$19:$B$29")
    anadir_nombre(wb, f"Tarifa{anio}_CF", ws.title, "$C$19:$C$29")
    anadir_nombre(wb, f"Tarifa{anio}_PM", ws.title, "$D$19:$D$29")
    anadir_nombre(wb, f"UMA{anio}_Anual", ws.title, "$B$7")
    anadir_nombre(wb, f"TasaRet{anio}", ws.title, "$B$9")

    # RESICO
    for c, h in enumerate(["Ingresos mensuales hasta", "Tasa"], 1):
        ws.cell(31, c, h)
        estilo(ws, f"{get_column_letter(c)}31", GRIS, negrita=True)
    mensual = [(25000, 0.0100), (50000, 0.0110), (83333.33, 0.0150),
               (208333.33, 0.0200), (3500000, 0.0250)]
    for i, (lim, t) in enumerate(mensual, 32):
        ws.cell(i, 1, lim)
        ws.cell(i, 2, t)
        estilo(ws, f"A{i}", GRIS, formato='"$"#,##0.00')
        estilo(ws, f"B{i}", GRIS, formato="0.00%")
    for c, h in enumerate(["Ingresos anuales hasta", "Tasa"], 1):
        ws.cell(38, c, h)
        estilo(ws, f"{get_column_letter(c)}38", GRIS, negrita=True)
    anuales = [(300000, 0.0100), (600000, 0.0110), (1000000, 0.0150),
               (2500000, 0.0200), (3500000, 0.0250)]
    for i, (lim, t) in enumerate(anuales, 39):
        ws.cell(i, 1, lim)
        ws.cell(i, 2, t)
        estilo(ws, f"A{i}", GRIS, formato='"$"#,##0.00')
        estilo(ws, f"B{i}", GRIS, formato="0.00%")
    ws["A45"] = "Nota: las tasas RESICO se aplican solo a ingresos propios de la actividad. No se aplican a intereses (RMF 3.13.8)."
    estilo(ws, "A45", ROJO)
    ancho(ws, {"A": 26, "B": 18, "C": 12, "D": 22, "E": 20, "F": 26, "G": 60, "H": 14, "I": 46, "J": 16})
    ws.freeze_panes = "A5"
    return ws


def hoja_inicio(wb, anio, fuentes=None):
    ws = wb.active
    ws.title = "Inicio y guía"
    titulo(ws, f"PLANTILLA AUDITABLE DE ISR POR INTERESES — {anio}", "F1")
    reglas = (
        "Exención SOFIPO en términos de UMA (inciso b), cómputo global entre "
        "SOFIPO distintas, financieras comunitarias, "
    )
    reglas += ("facilidad de $20,000 para 2025" if anio == 2025 else
               "facilidades no verificadas para el ejercicio")
    reglas += (" y criterios SAT no confirmados. Aparecen como 'Pendiente de validar'."
               if anio == 2025 else
               ". Aparecen como 'Pendiente de validar'; la facilidad de asalariados "
               "no se asume sin fuente propia del ejercicio.")
    diferencias = (
        "Art. 135: pago definitivo si solo intereses del Cap. VI y ≤ $100,000. "
        "Art. 150: no presentar anual si solo Caps. I y VI, suma ≤ $400,000, interés real "
        "≤ $100,000 y retención aplicada. Art. 93 XX: exención por saldo promedio diario, "
        "no por monto de intereses. "
    )
    diferencias += (
        "RMF 3.17.11: facilidad de anual 2025 con intereses nominales ≤ $20,000."
        if anio == 2025 else
        "Para 2026 no se asume la facilidad de anual de asalariados sin fuente propia."
    )
    bloques = [
        ("ADVERTENCIA", "Herramienta de simulación. No es declaración oficial ni asesoría fiscal individual. "
                        "Los resultados dependen de los datos capturados y de supuestos editables."),
        ("OBJETIVO", "Estimar el ISR anual, el ISR incremental atribuible a intereses, las retenciones "
                     "acreditables y el saldo a cargo o a favor."),
        ("QUÉ COPIAR DE LA CONSTANCIA", "Ejercicio, institución, tipo de institución, producto, saldo promedio "
                                        "diario, intereses nominales, ajuste por inflación, interés real, ISR retenido "
                                        "y nombre del documento. Si falta un dato, anótalo en Notas; no lo inventes."),
        ("CELDAS EDITABLES", "Amarillo = captura manual. Azul = fórmula nativa (protegida). Gris = parámetro/fuente. "
                             "Rojo = alerta. El texto de la alerta siempre acompaña al color."),
        ("FORMATO Y PROTECCIÓN", "Puedes ensanchar columnas, ajustar la altura de filas y cambiar el formato visual "
                                  "(colores, fuentes, anchos) sin alterar los cálculos. La protección de hoja permite "
                                  "ese formato. No desactives la protección. No edites las celdas azules: son "
                                  "fórmulas nativas; no pegues valores sobre ellas. Las grises son parámetros de "
                                  "consulta y las amarillas son las únicas de captura."),
        ("CAPTURA ÚNICA Y B15", "En cada hoja de escenario, B15 ('Base gravable sin intereses') "
                              "es una celda calculada (fórmula), no de captura: no pegues valores en ella. "
                              "La captura se hace únicamente en las celdas amarillas de esta hoja: "
                              "B16 'Ingreso anual de la actividad' y B17 'Interés real gravado'. "
                              "B10 y B7 de RESICO, Sueldos y Actividad empresarial son fórmulas "
                              "(=IngresoAnual y =InteresRealCapturado) que leen esas celdas únicas; "
                              "cambiar la celda única actualiza los tres escenarios con el mismo "
                              "ingreso base e interés."),
        ("REGLAS QUE NO SE AUTOMATIZAN", reglas),
        ("GLOSARIO", "Interés nominal = rendimiento antes de inflación. Interés real = nominal menos ajuste por "
                     "inflación (Art. 134). Saldo promedio diario = suma de saldos diarios ÷ días, sin intereses "
                     "devengados no pagados. Retención = ISR retenido por el pagador, en general pago provisional. "
                     "Saldo a cargo = impuesto mayor que créditos. Saldo a favor = créditos mayores que impuesto."),
        ("DIFERENCIAS IMPORTANTES", diferencias),
        ("FUENTES", "Ver hoja 'Matriz jurídica y criterios' y docs/matriz_juridica.md. "
                    "Verificación: 29/11/2026."),
        ("PARCIALIDADES (RMF 3.17.3)", "Con impuesto a cargo se puede pagar el saldo hasta en seis "
                    "parcialidades mensuales y sucesivas si la declaración se presenta en plazo y se paga "
                    "la primera en plazo. Son forma de pago del saldo: NO disminuyen el ISR ni cambian la "
                    "tarifa anual. La RMF aplicable depende del ejercicio de la declaración. Nota "
                    "informativa: no automatiza ningún cálculo."),
    ]
    if anio == 2025:
        bloques.append(("DECISIÓN ANUAL 2025 (H1)", NOTA_DECISION_ANUAL))
    r = 3
    for titulo_bloque, texto in bloques:
        ws.cell(r, 1, titulo_bloque)
        estilo(ws, f"A{r}", TITULO, negrita=True)
        ws[f"A{r}"].font = Font(bold=True, color="FFFFFF")
        ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=6)
        ws.cell(r, 2, texto)
        estilo(ws, f"B{r}", AMARILLO, alineacion="left")
        ws[f"B{r}"].alignment = Alignment(wrap_text=True, vertical="top")
        ws.row_dimensions[r].height = (60 if titulo_bloque in
                                       ("FORMATO Y PROTECCIÓN", "CAPTURA ÚNICA Y B15",
                                        "PARCIALIDADES (RMF 3.17.3)") else 46)
        r += 1

    # Fila en blanco (14) y zona de captura única (15-17).
    ws.merge_cells(start_row=FILA_TITULO_CAPTURA, start_column=1,
                   end_row=FILA_TITULO_CAPTURA, end_column=6)
    cabecera = ws.cell(FILA_TITULO_CAPTURA, 1,
                       "CAPTURA ÚNICA — celdas amarillas editables (un solo lugar por libro)")
    estilo(ws, f"A{FILA_TITULO_CAPTURA}", TITULO, negrita=True)
    cabecera.font = Font(bold=True, color="FFFFFF")

    declaraciones = (fuentes or {}).get("declaraciones") or {}
    ingreso_real = declaraciones.get("ingreso_anual") if declaraciones.get("confiable") else None
    for fila, etiqueta, valor, nombre, nota in (
        (FILA_INGRESO_UNICO, "Ingreso anual de la actividad",
         EJEMPLO_INGRESO_ANUAL if ingreso_real is None else ingreso_real,
         NOMBRE_INGRESO_ANUAL, "Alimenta B10 de RESICO, Sueldos y Actividad empresarial."),
        (FILA_INTERES_UNICO, "Interés real gravado", EJEMPLO_INTERES_REAL,
         NOMBRE_INTERES_REAL, "Alimenta B7 de las tres hojas. No se aplica tasa RESICO a intereses."),
    ):
        texto_nota = MARCADOR_EJEMPLO + ". " + nota + " Nombre de rango: " + nombre + "."
        if fila == FILA_INGRESO_UNICO and ingreso_real is not None:
            texto_nota = (MARCADOR_DECLARACIONES + " ("
                          + str(declaraciones["meses_procesados"]) + " meses). " + nota
                          + " Nombre de rango: " + nombre + ". "
                          + MARCADOR_EJEMPLO + " si se decide reemplazar por datos propios.")
        ws.cell(fila, 1, etiqueta)
        estilo(ws, f"A{fila}", GRIS, negrita=True, alineacion="left")
        ws.cell(fila, 2, valor)
        estilo(ws, f"B{fila}", AMARILLO, formato='"$"#,##0.00')
        ws.merge_cells(start_row=fila, start_column=3, end_row=fila, end_column=6)
        ws.cell(fila, 3, texto_nota)
        estilo(ws, f"C{fila}", GRIS, alineacion="left")
        ws[f"C{fila}"].alignment = Alignment(wrap_text=True, vertical="top")
        ws.row_dimensions[fila].height = 34
    desbloquear(ws, [CELDA_INGRESO_UNICO, CELDA_INTERES_UNICO])

    ancho(ws, {"A": 34, "B": 24, "C": 24, "D": 24, "E": 24, "F": 24})
    return ws


MATRIZ = [
    ("Interés acumulable", "LISR art. 134", "2025/2026",
     "Se acumula el interés real; ajuste por saldo promedio diario y factor INPC",
     "https://www.diputados.gob.mx/LeyesBiblio/pdf/LISR.pdf", "Base gravable", "Bajo"),
    ("Retención ordinaria", "LISR art. 135 + LIF 21/24", "2025/2026",
     "Tasa sobre capital, como pago provisional: 0.50% en 2025 y 0.90% en 2026",
     "https://www.diputados.gob.mx/LeyesBiblio/pdf/LIF_2026.pdf", "Parámetro por ejercicio", "Bajo"),
    ("Retención especial", "LISR arts. 134-II y 135-I", "2025/2026",
     "20% sobre intereses nominales del segundo párrafo del Art. 134",
     "https://www.diputados.gob.mx/LeyesBiblio/pdf/LISR.pdf", "Tipo distinto de retención", "Medio"),
    ("Pago definitivo", "LISR art. 135-II", "2025/2026",
     "Solo ingresos del Capítulo VI y hasta $100,000",
     "https://www.diputados.gob.mx/LeyesBiblio/pdf/LISR.pdf", "Control independiente", "Medio"),
    ("Declaración anual", "LISR art. 150", "2025/2026",
     "Solo Caps. I y VI, suma ≤ $400,000, interés real ≤ $100,000, retención aplicada",
     "https://www.diputados.gob.mx/LeyesBiblio/pdf/LISR.pdf", "Prueba distinta de la anterior", "Medio"),
    ("Exención SOFIPO", "LISR art. 93 XX(b)", "2025/2026",
     "Saldo promedio diario ≤ límite; sin exención proporcional al excedente",
     "https://www.diputados.gob.mx/LeyesBiblio/pdf/LISR.pdf", "Por entidad legal; no automatizar UMA", "Alto"),
    ("Exención bancaria", "LISR 93 XX(a) + RMF 3.16.6", "2025/2026",
     "Saldo promedio diario ≤ valor anual de 5 UMA; 8,668 USD en moneda extranjera",
     "https://www.sat.gob.mx/", "Automatizable", "Medio"),
    ("Agrupación de cuentas", "RLISR art. 96 (fuente secundaria)", "2025/2026",
     "Cuentas de la misma entidad legal; no global entre SOFIPO distintas",
     "https://www.diputados.gob.mx/", "Agrupar por entidad legal", "Medio-Alto"),
    ("RESICO + intereses", "LISR 113-E a 113-J + RMF 3.13.8", "2025/2026",
     "Tasas 1%-2.5% solo a ingresos propios; Cap. VI se determina de forma independiente",
     "https://www.sat.gob.mx/", "Bloques separados", "Medio-Alto"),
    ("Tarifa anual", "LISR art. 152 + RMF 3.17.1", "2025/2026",
     "Cuota fija más porcentaje sobre excedente del límite inferior",
     "https://www.sat.gob.mx/", "Cálculo progresivo visible", "Bajo"),
    ("Deducciones personales", "LISR art. 151", "2025/2026",
     "Menor entre 5 veces UMA anual y 15% de los ingresos",
     "https://www.diputados.gob.mx/LeyesBiblio/pdf/LISR.pdf", "Límite en sueldos", "Medio"),
    ("Facilidad asalariados", "RMF 3.17.11", "Solo 2025",
     "Sin anual 2025 si salario de un solo empleador, intereses nominales ≤ $20,000 y CFDI de nómina",
     "https://www.sat.gob.mx/", "No trasladar a 2026", "Medio"),
    ("Reforma 13-nov-2026", "DOF 13-11-2026", "No aplicable",
     "No modifica 93, 134, 135 ni 150; entra en vigor el 01-01-2027",
     "https://sidof.segob.gob.mx/notas/5803758", "Nota de texto futuro", "Bajo"),
]


def filas_matriz(anio):
    """Devuelve la matriz canónica adaptada al ejercicio del libro."""
    tasa = "0.50%" if anio == 2025 else "0.90%"
    url_lif = ("https://www.diputados.gob.mx/LeyesBiblio/abro/lif_2025/"
               "Ley_de_Ingresos_2025-Abro.pdf" if anio == 2025 else
               "https://www.diputados.gob.mx/LeyesBiblio/pdf/LIF_2026.pdf")
    filas = []
    for fila in MATRIZ:
        if fila[0] == "Facilidad asalariados" and anio == 2026:
            continue  # Regla de otro ejercicio: no se traslada sin fuente propia.
        fila = list(fila)
        if fila[2] == "2025/2026":
            fila[2] = str(anio)
        if fila[0] == "Retención ordinaria":
            fila[1] = f"LISR art. 135 + LIF art. {21 if anio == 2025 else 24}"
            fila[3] = f"Tasa sobre capital, como pago provisional: {tasa} en {anio}"
            fila[4] = url_lif
        filas.append(tuple(fila))
    return filas


def hoja_matriz(wb, anio):
    ws = wb.create_sheet("Matriz jurídica y criterios")
    titulo(ws, "Matriz jurídica — cada fórmula se vincula a una disposición", "G1")
    ws["A2"] = "Riesgo = nivel de interpretación. Los puntos en rojo no se automatizan sin validación profesional."
    estilo(ws, "A2", ROJO)
    heads = ["Tema", "Disposición", "Ejercicio", "Texto clave", "Fuente oficial", "Aplicación en Excel", "Riesgo"]
    for c, h in enumerate(heads, 1):
        ws.cell(4, c, h)
        estilo(ws, f"{get_column_letter(c)}4", GRIS, negrita=True, alineacion="center")
    for r, fila in enumerate(filas_matriz(anio), 5):
        for c, val in enumerate(fila, 1):
            ws.cell(r, c, val)
            relleno = ROJO if fila[6] in ("Alto", "Medio-Alto") else (VERDE if fila[6] == "Bajo" else AMARILLO)
            estilo(ws, f"{get_column_letter(c)}{r}", relleno, alineacion="left")
        ws.row_dimensions[r].height = 34
    ancho(ws, {"A": 24, "B": 30, "C": 14, "D": 56, "E": 58, "F": 32, "G": 12})
    ws.freeze_panes = "A5"
    return ws


CABECERA_CAPTURA = [
    "ID", "Ejercicio", "Institución", "Tipo de institución", "Producto/instrumento", "Moneda",
    "Capital/saldo inicial", "Saldo promedio diario (constancia)", "¿Reporta saldo?",
    "Intereses nominales", "Ajuste por inflación (constancia)", "Intereses reales (constancia)",
    "¿Calcular interés real?", "Saldo prom. para cálculo", "INPC inicial", "INPC final",
    "Interés real calculado", "Interés real usado", "Interés exento reportado", "ISR retenido",
    "Base de retención reportada", "Tasa aplicada por institución", "¿Pago definitivo?",
    "Documento fuente", "Notas", "Faltante (fórmula)", "Estado (fórmula)",
]

def hoja_captura(wb, datos, anio):
    ws = wb.create_sheet("Captura de constancias")
    titulo(ws, "Captura de constancias — una fila por institución / cuenta / instrumento", "AA1")
    ws["A2"] = "Amarillo = editable. No inventes datos: si faltan, escríbelos en Notas. La constancia prevalece sobre el cálculo."
    estilo(ws, "A2", AMARILLO)
    for c, h in enumerate(CABECERA_CAPTURA, 1):
        ws.cell(4, c, h)
        estilo(ws, f"{get_column_letter(c)}4", GRIS, negrita=True, alineacion="center")
    ws.row_dimensions[4].height = 42
    for r in range(5, 35):
        for c in range(1, 26):
            ws.cell(r, c)
            estilo(ws, f"{get_column_letter(c)}{r}", AMARILLO,
                   formato='"$"#,##0.00' if c in (7, 8, 10, 11, 12, 14, 17, 18, 19, 20, 21) else None)
        fila = datos[r - 5] if r - 5 < len(datos) else {}
        for col, valor in fila.items():
            ws[f"{col}{r}"] = valor
        ws[f"Z{r}"] = (f'=IF(B{r}="","Ejercicio; ","")&IF(C{r}="","Institución; ","")&'
                       f'IF(D{r}="","Tipo; ","")&IF(E{r}="","Instrumento; ","")&'
                       f'IF(NOT(ISNUMBER(H{r})),"Saldo promedio; ","")&'
                       f'IF(NOT(ISNUMBER(J{r})),"Intereses nominales; ","")&'
                       f'IF(NOT(ISNUMBER(T{r})),"ISR retenido; ","")')
        ws[f"AA{r}"] = f'=IF(LEN(Z{r})>0,"Revisar","OK")'
        estilo(ws, f"Z{r}", AZUL)
        estilo(ws, f"AA{r}", AZUL)
        ws[f"Q{r}"] = (f'=IF(M{r}<>"Sí","",IF(OR(N{r}="",O{r}="",P{r}="",J{r}=""),"",'
                       f'J{r}-N{r}*(P{r}/O{r}-1)))')
        ws[f"R{r}"] = f'=IF(ISNUMBER(L{r}),L{r},IF(ISNUMBER(Q{r}),Q{r},""))'
        estilo(ws, f"Q{r}", AZUL, formato='"$"#,##0.00')
        estilo(ws, f"R{r}", AZUL, formato='"$"#,##0.00')

    dv_ej = DataValidation(type="list", formula1=f'"{anio}"', allow_blank=True)
    dv_ti = DataValidation(type="list",
                           formula1='"SOFIPO,SOCAP,Banco,Casa de bolsa,Gubernamental,Otro"', allow_blank=True)
    dv_pr = DataValidation(type="list",
                           formula1='"Inversión SOFIPO,Depósito de ahorro,Cuenta de cheques,Cuenta de nómina,Valores gubernamentales,Bono corporativo,Fondo de deuda,Otro"',
                           allow_blank=True)
    dv_sn = DataValidation(type="list", formula1='"Sí,No"', allow_blank=True)
    dv_mo = DataValidation(type="list", formula1='"MXN,USD"', allow_blank=True)
    for dv, col in [(dv_ej, "B"), (dv_ti, "D"), (dv_pr, "E"), (dv_mo, "F"),
                    (dv_sn, "I"), (dv_sn, "M"), (dv_sn, "W")]:
        ws.add_data_validation(dv)
        dv.add(f"{col}5:{col}34")
    ws.conditional_formatting.add("Z5:AA34", FormulaRule(
        formula=['$AA5="Revisar"'], fill=PatternFill("solid", fgColor=ROJO)))
    ancho(ws, {get_column_letter(i): 18 for i in range(1, 28)})
    ws.column_dimensions["C"].width = 22
    ws.column_dimensions["D"].width = 20
    ws.column_dimensions["E"].width = 24
    ws.column_dimensions["X"].width = 26
    ws.column_dimensions["Y"].width = 30
    ws.column_dimensions["Z"].width = 34
    ws.freeze_panes = "A5"
    return ws


def hoja_clasificacion(wb, anio):
    ws = wb.create_sheet("Clasificación de inversiones")
    titulo(ws, "Clasificación de inversiones — Art. 93 fracción XX y RMF 3.16.6", "K1")
    ws["A2"] = "Control editable:"
    estilo(ws, "A2", AMARILLO, negrita=True)
    ws["B2"] = "No"
    estilo(ws, "B2", AMARILLO, negrita=True)
    ws["C2"] = "Aceptar interpretación 5 UMA para SOFIPO/SOCAP (Sí/No). Por defecto NO: el dictamen no se automatiza."
    estilo(ws, "C2", ROJO)
    dv = DataValidation(type="list", formula1='"Sí,No"', allow_blank=False)
    ws.add_data_validation(dv)
    dv.add("B2")
    heads = ["ID", "Institución", "Tipo", "Producto", "Ejercicio", "¿Elegible?", "Límite aplicable",
             "Saldo promedio usado", "Resultado", "Criterio/fórmula utilizada", "Advertencia"]
    for c, h in enumerate(heads, 1):
        ws.cell(4, c, h)
        estilo(ws, f"{get_column_letter(c)}4", GRIS, negrita=True, alineacion="center")
    for r in range(5, 35):
        for c, col in enumerate(["A", "C", "D", "E", "B"], 1):
            ws.cell(r, c, f"={REF_CAPTURA}{col}{r}")
            estilo(ws, f"{get_column_letter(c)}{r}", AZUL)
        ws[f"F{r}"] = f'=IF(OR(C{r}="SOFIPO",C{r}="SOCAP",C{r}="Banco"),"Sí","No")'
        ws[f"G{r}"] = (f'=IF(F{r}="No","",IF(OR(C{r}="SOFIPO",C{r}="SOCAP"),'
                       f'IF($B$2="Sí",5*UMA{anio}_Anual,"Pendiente de validar"),'
                       f'5*UMA{anio}_Anual))')
        ws[f"H{r}"] = f'=IF(ISNUMBER({REF_CAPTURA}H{r}),{REF_CAPTURA}H{r},"")'
        ws[f"I{r}"] = (f'=IF(F{r}="No","No exento / Requiere validación",'
                       f'IF(NOT(ISNUMBER(G{r})),"Requiere revisión",'
                       f'IF(H{r}="","Requiere revisión",'
                       f'IF(H{r}<=G{r},"Potencialmente exento","No cumple condición de exención"))))')
        ws[f"J{r}"] = (f'=IF(C{r}="Banco","Art. 93 XX(a) y RMF 3.16.6",'
                       f'IF(OR(C{r}="SOFIPO",C{r}="SOCAP"),"Art. 93 XX(b): saldo promedio diario; conversión UMA no confirmada","Fuera del Art. 93 XX: intereses del Cap. VI"))')
        ws[f"K{r}"] = (f'=IF(I{r}="Requiere revisión","Falta saldo promedio o clasificación",'
                       f'IF(I{r}="No cumple condición de exención","Se grava la totalidad del interés real; sin prorrateo",""))')
        for c in range(6, 12):
            estilo(ws, f"{get_column_letter(c)}{r}", AZUL,
                   formato='"$"#,##0.00' if c in (7, 8) else None)
        ws[f"G{r}"].alignment = Alignment(wrap_text=True)
        ws[f"J{r}"].alignment = Alignment(wrap_text=True)
        ws[f"K{r}"].alignment = Alignment(wrap_text=True)
    ws.conditional_formatting.add("I5:I34", FormulaRule(
        formula=['OR($I5="Requiere revisión",$I5="No exento / Requiere validación")'],
        fill=PatternFill("solid", fgColor=ROJO)))
    ws.conditional_formatting.add("I5:I34", FormulaRule(
        formula=['$I5="Potencialmente exento"'], fill=PatternFill("solid", fgColor=VERDE)))
    ancho(ws, {"A": 8, "B": 24, "C": 18, "D": 24, "E": 12, "F": 12, "G": 24,
               "H": 22, "I": 30, "J": 50, "K": 42})
    ws.freeze_panes = "A5"
    return ws


def hoja_catalogo(wb, filas=None):
    """Catálogo por entidad pagadora + periodo; dato sin verificar queda pendiente.

    Sin `filas` se genera el catálogo público (placeholders). Con `filas` se
    genera el catálogo local con los datos leídos de los XML de constancias.
    """
    ws = wb.create_sheet("Catálogo de instituciones")
    titulo(ws, "Catálogo de instituciones — clasificación por entidad pagadora + periodo", "G1")
    ws.merge_cells("A2:G2")
    ws["A2"] = (
        "La marca comercial no determina el tratamiento fiscal: se clasifica por entidad legal "
        "pagadora y periodo de vigencia. Los datos no confirmados se escriben como '"
        + PENDIENTE + "'; no se inventan RFC, razones sociales ni fechas."
    )
    estilo(ws, "A2", AMARILLO, alineacion="left")
    ws["A2"].alignment = Alignment(wrap_text=True, vertical="top")
    ws.row_dimensions[2].height = 42

    for c, h in enumerate(CABECERAS_CATALOGO, 1):
        ws.cell(4, c, h)
        estilo(ws, f"{get_column_letter(c)}4", GRIS, negrita=True, alineacion="center")
    ws.row_dimensions[4].height = 30

    filas = list(filas_catalogo_base() if filas is None else filas)
    for r, fila in enumerate(filas, 5):
        for c, val in enumerate(fila, 1):
            ws.cell(r, c, val)
            relleno = GRIS if c == 1 else (ROJO if c == 7 else AMARILLO)
            estilo(ws, f"{get_column_letter(c)}{r}", relleno, alineacion="left")
        ws.row_dimensions[r].height = 54

    ancho(ws, {"A": 16, "B": 24, "C": 26, "D": 24, "E": 20, "F": 20, "G": 72})
    ws.freeze_panes = "A5"
    return ws


# (ejercicio, régimen, deducciones, provisionales, retención empleador/actividad,
#  retención a intereses). El ingreso y el interés ya no se repiten aquí: se
#  capturan una sola vez en "Inicio y guía" (D4).
ESCENARIOS = [
    (2025, "RESICO", 0, 0, 0, 270),
    (2025, "Sueldos", 50000, 0, 12000, 270),
    (2025, "Actividad empresarial", 200000, 60000, 0, 270),
    (2026, "RESICO", 0, 0, 0, 270),
    (2026, "Sueldos", 50000, 0, 12000, 270),
    (2026, "Actividad empresarial", 200000, 60000, 0, 270),
]


def hoja_escenario(wb, anio, regimen, deducciones, provisionales, ret_emp,
                   ret_intereses, fuentes=None):
    nombre = f"{anio} {regimen}"
    ws = wb.create_sheet(nombre)
    titulo(ws, f"{nombre} — escenario ilustrativo", "C1")
    ws["A2"] = "Ejemplo ilustrativo — reemplazar por datos propios. Las celdas amarillas son editables; las azules son fórmulas."
    estilo(ws, "A2", AMARILLO)
    ws["A3"] = "Los intereses no se multiplican por tasas RESICO. Si hay RESICO y Cap. VI, se determinan de forma independiente (RMF 3.13.8)."
    estilo(ws, "A3", ROJO)

    if anio == 2025 and regimen in ("Sueldos", "Actividad empresarial"):
        declaraciones = (fuentes or {}).get("declaraciones") or {}
        deducibles = (fuentes or {}).get("deducibles") or {}
        if declaraciones.get("confiable") and deducibles.get("total") is not None:
            limite = limite_deducciones_personales(declaraciones["ingreso_anual"], UMA[anio][2])
            deducciones = min(deducibles["total"], limite)

    def fila(r, etiqueta, valor, tipo="formula", formato='"$"#,##0.00', nota=""):
        ws.cell(r, 1, etiqueta)
        estilo(ws, f"A{r}", GRIS, negrita=True)
        ws.cell(r, 2, valor)
        relleno = AMARILLO if tipo == "input" else (GRIS if tipo == "fijo" else AZUL)
        estilo(ws, f"B{r}", relleno, formato=formato)
        if nota:
            ws.cell(r, 3, nota)
            estilo(ws, f"C{r}", GRIS)
            ws[f"C{r}"].alignment = Alignment(wrap_text=True)

    fila(4, "Ejercicio", anio, "fijo", "0", "Coherente con la hoja")
    fila(5, "Régimen", regimen, "fijo", "General", "RESICO / Sueldos / Actividad empresarial")
    suma_intereses = (f'=IF(B7<>"",B7,SUMIFS({REF_CAPTURA}$R$5:$R$34,{REF_CAPTURA}$B$5:$B$34,B4,'
                      f'{REF_CLASIFICACION}$I$5:$I$34,"No cumple condición de exención")+'
                      f'SUMIFS({REF_CAPTURA}$R$5:$R$34,{REF_CAPTURA}$B$5:$B$34,B4,'
                      f'{REF_CLASIFICACION}$I$5:$I$34,"No exento / Requiere validación"))')
    fila(6, "Interés real gravado", suma_intereses, "formula", '"$"#,##0.00',
         "De constancias si se deja vacía la captura única en B7")
    fila(7, "Interés real gravado (captura única)",
         f"={NOMBRE_INTERES_REAL}", "formula", '"$"#,##0.00',
         "Celda única en 'Inicio y guía'; " + MARCADOR_EJEMPLO)
    fila(8, "ISR retenido a intereses (constancias)",
         f'=SUMIFS({REF_CAPTURA}$T$5:$T$34,{REF_CAPTURA}$B$5:$B$34,B4)', "formula")
    fila(9, "ISR retenido a intereses (override manual)", ret_intereses, "input", '"$"#,##0.00',
         "Ejemplo. Borrar para usar las constancias")
    fila(10, "Ingreso anual de la actividad (captura única)",
         f"={NOMBRE_INGRESO_ANUAL}", "formula", '"$"#,##0.00',
         "Celda única en 'Inicio y guía'; " + MARCADOR_EJEMPLO)
    fila(11, "Deducciones autorizadas / personales", deducciones, "input",
         nota=NOTA_LIMITE_DEDUCCIONES if regimen != "RESICO" else NOTA_RESICO_SIN_DEDUCCIONES)
    fila(12, "Pagos provisionales", provisionales, "input")
    fila(13, "ISR retenido por empleador / actividad", ret_emp, "input")

    fila(15, "Base gravable sin intereses", '=IF(B5="RESICO",B10,B10-B11)', "formula")
    fila(16, "ISR sin intereses", "=B39", "formula")
    fila(17, "Base con intereses", '=IF(B5="RESICO",B6,B15+B6)', "formula")
    fila(18, "ISR con intereses", '=IF(B5="RESICO",B39+C39,C39)', "formula")
    fila(19, "ISR incremental atribuible a intereses", "=B18-B16", "formula")
    fila(21, "ISR anual estimado antes de retenciones", "=B18", "formula")
    fila(22, "Retenciones acreditables de intereses", '=IF(B9<>"",B9,B8)', "formula")
    fila(23, "Pagos provisionales / retenciones empleador", "=B12+B13", "formula")
    fila(24, "Total créditos", "=B22+B23", "formula")
    fila(25, "Saldo estimado a cargo", "=ROUND(MAX(0,B21-B24),2)", "formula")
    fila(26, "Saldo estimado a favor", "=ROUND(MAX(0,B24-B21),2)", "formula")
    fila(27, "Obligación de declarar",
         '=IF(AND(B5="Sueldos",B10+B6<=400000,B6<=100000,B22>0),'
         '"Opción Art. 150: puede omitir anual","Declaración anual")', "formula", "General")
    fila(28, "Opción pago definitivo Art. 135-II",
         '=IF(AND(B10=0,B6>0,B6<=100000,B22>0),"Posible pago definitivo","No procede automáticamente")',
         "formula", "General")
    fila(29, "Control de datos",
         '=IF(AND(B4<>2025,B4<>2026),"Ejercicio inválido",IF(OR(B6="",B10=""),"Faltan datos","OK"))',
         "formula", "General")
    fila(30, "Alerta de clasificación",
         f'=IF(COUNTIF({REF_CLASIFICACION}$I$5:$I$34,"Requiere revisión")>0,'
         '"Requiere revisión: hay instrumentos sin clasificar","OK")', "formula", "General")

    # Tarifa visible y desglosada
    for c, h in enumerate(["Concepto", "Régimen propio / sin intereses", "Intereses Cap. VI / total"], 1):
        ws.cell(32, c, h)
        estilo(ws, f"{get_column_letter(c)}32", GRIS, negrita=True, alineacion="center")
    ws["A33"], ws["B33"], ws["C33"] = "Base gravable", '=IF(B5="RESICO",B10,B15)', '=IF(B5="RESICO",B6,B17)'
    ws["A34"], ws["B34"], ws["C34"] = "Fila de tarifa", '=MATCH(B33,INDIRECT("Tarifa"&B4&"_LS"),1)', '=MATCH(C33,INDIRECT("Tarifa"&B4&"_LS"),1)'
    for col in ("B", "C"):
        ws[f"{col}35"] = f'=INDEX(INDIRECT("Tarifa"&B4&"_LI"),{col}34)'
        ws[f"{col}36"] = f'=INDEX(INDIRECT("Tarifa"&B4&"_CF"),{col}34)'
        ws[f"{col}37"] = f'=INDEX(INDIRECT("Tarifa"&B4&"_PM"),{col}34)'
        ws[f"{col}38"] = f"=MAX(0,{col}33-{col}35)"
    ws["A35"], ws["A36"], ws["A37"], ws["A38"] = "Límite inferior", "Cuota fija", "% marginal", "Excedente"
    ws["B39"] = ('=IF(B5="RESICO",ROUND(B10*IF(B10<=300000,0.01,IF(B10<=600000,0.011,'
                 'IF(B10<=1000000,0.015,IF(B10<=2500000,0.02,0.025)))),2),ROUND(B36+B38*B37,2))')
    ws["C39"] = "=ROUND(C36+C38*C37,2)"
    ws["A39"] = "Impuesto (cuota fija + % × excedente)"
    for r in range(33, 40):
        for c in range(1, 4):
            estilo(ws, f"{get_column_letter(c)}{r}", AZUL,
                   formato="0.00%" if r == 37 else ('0' if r == 34 else '"$"#,##0.00'),
                   alineacion="left" if c == 1 else None)
    ws["A41"] = ("Criterio: Art. 152 (tarifa progresiva visible). Para RESICO, el impuesto de la actividad se calcula "
                 "con los arts. 113-E/113-F y los intereses del Cap. VI por separado (RMF 3.13.8). "
                 "Redondeo a 2 decimales solo en resultados finales.")
    estilo(ws, "A41", GRIS)
    ws["A41"].alignment = Alignment(wrap_text=True)
    ws.row_dimensions[41].height = 30

    # D6: la base RESICO no se toca; el límite legal vive como fórmula nativa
    # en los regímenes que sí admiten deducciones.
    ws["A43"] = "Deducciones y límite legal"
    estilo(ws, "A43", TITULO, negrita=True)
    ws["A43"].font = Font(bold=True, color="FFFFFF")
    if regimen == "RESICO":
        ws["B43"] = NOTA_RESICO_SIN_DEDUCCIONES
        estilo(ws, "B43", ROJO, alineacion="left")
    else:
        ws["A43"] = "Límite legal de deducciones personales (Art. 151)"
        ws["B43"] = f"=MIN(5*UMA{anio}_Anual,15%*{NOMBRE_INGRESO_ANUAL})"
        estilo(ws, "B43", AZUL, formato='"$"#,##0.00')
        ws["A44"] = "Nota"
        ws["B44"] = NOTA_LIMITE_DEDUCCIONES
        estilo(ws, "B44", GRIS, alineacion="left")
    ws["B43"].alignment = Alignment(wrap_text=True, vertical="top")
    ws.row_dimensions[43].height = 46
    desbloquear(ws, [f"B{r}" for r in (9, 11, 12, 13)])
    ws.conditional_formatting.add("B25:B26", FormulaRule(
        formula=["B25>0"], fill=PatternFill("solid", fgColor=ROJO)))
    ancho(ws, {"A": 42, "B": 32, "C": 60})
    ws.freeze_panes = "A4"
    return ws


def hoja_comparador(wb, anio):
    ws = wb.create_sheet("Comparador de escenarios")
    titulo(ws, f"Comparador de escenarios — {anio}", "H1")
    heads = ["Escenario", "ISR sin intereses", "ISR con intereses", "ISR incremental",
             "Retenciones", "Saldo a cargo", "Saldo a favor", "Observación"]
    for c, h in enumerate(heads, 1):
        ws.cell(3, c, h)
        estilo(ws, f"{get_column_letter(c)}3", GRIS, negrita=True, alineacion="center")
    escenarios = [esc for esc in ESCENARIOS if esc[0] == anio]
    for i, esc in enumerate(escenarios, 4):
        nombre = f"{esc[0]} {esc[1]}"
        ws.cell(i, 1, nombre)
        for c, fila in [(2, 16), (3, 18), (4, 19), (5, 22), (6, 25), (7, 26)]:
            ws.cell(i, c, f"='{nombre}'!B{fila}")
            estilo(ws, f"{get_column_letter(c)}{i}", AZUL, formato='"$"#,##0.00')
        ws.cell(i, 8, "Ejemplo ilustrativo; reemplazar por datos propios")
        estilo(ws, f"A{i}", GRIS)
        estilo(ws, f"H{i}", AMARILLO)
        ws[f"H{i}"].alignment = Alignment(wrap_text=True)
    fila = 4 + len(escenarios) + 1
    ws.cell(fila, 1, f"Tasa de retención {anio} (fuente propia)")
    estilo(ws, f"A{fila}", GRIS, negrita=True)
    ws.cell(fila, 2, f"=TasaRet{anio}")
    estilo(ws, f"B{fila}", AZUL, formato="0.00%")
    ws.cell(fila + 1, 1,
            f"Fuente: {FUENTE_LIF[anio]}. Los parámetros de otro ejercicio "
            "se consultan en su propio libro.")
    estilo(ws, f"A{fila + 1}", GRIS)
    ancho(ws, {"A": 36, "B": 20, "C": 20, "D": 20, "E": 20, "F": 20, "G": 20, "H": 44})
    return ws


def hoja_pruebas(wb, anio, fuentes=None):
    ws = wb.create_sheet("Pruebas y validación")
    titulo(ws, f"Pruebas y validación — ejercicio {anio}", "F1")
    heads = ["Id", "Prueba", "Resultado esperado", "Resultado en el libro", "Estado", "Nota"]
    for c, h in enumerate(heads, 1):
        ws.cell(3, c, h)
        estilo(ws, f"{get_column_letter(c)}3", GRIS, negrita=True, alineacion="center")
    uanual = UMA[anio][2]
    limite = 5 * uanual
    tasa = "0.50%" if anio == 2025 else "0.90%"
    pruebas = [
        ("T01", f"Tasa retención {anio}", tasa, f"=TasaRet{anio}",
         "0.005" if anio == 2025 else "0.009"),
        ("T02", f"UMA anual {anio}", f"${uanual:,.2f}", f"=UMA{anio}_Anual", f"{uanual:.2f}"),
        ("T03", f"Límite 5 UMA {anio}", f"${limite:,.2f}", f"=5*UMA{anio}_Anual", f"{limite:.2f}"),
        ("T04", f"Saldo a cargo (escenario Sueldos {anio})", ">= 0",
         f"='{anio} Sueldos'!B25", "OK"),
        ("T05", "Saldo a favor", ">= 0", f"='{anio} Sueldos'!B26", "OK"),
        ("T06", "Interés no se grava a tasa RESICO", "Independiente",
         f"='{anio} RESICO'!B28", "OK"),
        ("T07", "Punto pendiente documentado", "Pendiente de validar",
         "='Clasificación de inversiones'!G5", "OK"),
    ]
    for r, (pid, prueba, esperado, formula, criterio) in enumerate(pruebas, 4):
        ws.cell(r, 1, pid)
        ws.cell(r, 2, prueba)
        ws.cell(r, 3, esperado)
        ws.cell(r, 4, formula)
        if criterio in ("0.005", "0.009") or criterio.replace(".", "", 1).isdigit():
            ws.cell(r, 5, f'=IF(ABS(D{r}-{criterio})<0.01,"OK","REVISAR")')
        else:
            ws.cell(r, 5, "Verificar manualmente")
        ws.cell(r, 6, "Ejemplo ilustrativo / validación de parámetros")
        for c in range(1, 7):
            estilo(ws, f"{get_column_letter(c)}{r}", AZUL if c == 4 else GRIS,
                   formato="0.00%" if pid == "T01" else None,
                   alineacion="left")
    r = 14
    ws.cell(r, 1, "Contraste con la transcripción del video")
    estilo(ws, f"A{r}", TITULO, negrita=True)
    ws[f"A{r}"].font = Font(bold=True, color="FFFFFF")
    contrastes = [
        ("Retención sobre interés nominal", "Incorrecto", "Art. 135: tasa sobre capital", "LISR 135"),
        ("ISR plano al interés real", "Incorrecto", "Tarifa progresiva del Art. 152", "LISR 152"),
        ("2% RESICO al interés", "Incorrecto", "Determinación independiente (RMF 3.13.8)", "LISR 113-E/F"),
        ("Exención = 5 UMA por saldo promedio", "Parcial",
         "Texto legal: salarios mínimos; UMA confirmado solo para bancos", "LISR 93 XX"),
        ("Al rebasar, solo excedente gravado", "Incorrecto",
         "La condición de exención falla; sin prorrateo", "LISR 93 XX"),
        ("Tasa de retención incorrecta", "Incorrecto",
         f"Tasa vigente {anio}: {tasa} (LIF art. {21 if anio == 2025 else 24})", f"LIF {anio}"),
    ]
    for i, (afirmacion, verdict, correcto, fuente) in enumerate(contrastes, r + 1):
        ws.cell(i, 1, afirmacion)
        ws.cell(i, 2, verdict)
        ws.cell(i, 3, correcto)
        ws.cell(i, 4, fuente)
        for c in range(1, 5):
            estilo(ws, f"{get_column_letter(c)}{i}", ROJO if verdict == "Incorrecto" else AMARILLO,
                   alineacion="left")
    # D6: control informativo. El dato declarado manda; los CFDI solo se
    # contrastan y los deducibles nunca se restan de la base RESICO.
    fila = 23
    ws.cell(fila, 1, "CONTROL INFORMATIVO — DECLARACIONES, CFDI Y DEDUCIBLES 2025")
    estilo(ws, f"A{fila}", TITULO, negrita=True)
    ws[f"A{fila}"].font = Font(bold=True, color="FFFFFF")
    declaraciones = (fuentes or {}).get("declaraciones") or {}
    cfdi = (fuentes or {}).get("cfdi") or {}
    ded = (fuentes or {}).get("deducibles") or {}
    sin_dato = "Sin dato local: ejemplo ilustrativo"
    filas_control = [
        ("Meses procesados (mayo-diciembre)",
         declaraciones.get("meses_procesados", sin_dato)),
        ("ISR pagado documentado (no altera el cálculo)",
         declaraciones.get("isr_pagado", sin_dato)),
        ("Archivos CFDI (control informativo)", cfdi.get("archivos", sin_dato)),
        ("Total CFDI (control informativo)", cfdi.get("total", sin_dato)),
        ("Ingreso anual declarado (manda)", f"={NOMBRE_INGRESO_ANUAL}"),
        ("Diferencia CFDI menos declarado (solo control)",
         "=B27-B28" if cfdi.get("total") is not None else sin_dato),
        ("Archivos deducibles", ded.get("archivos", sin_dato)),
        ("Nota", "El total de CFDI no sustituye al ingreso declarado; los deducibles "
                 "no reducen la base RESICO (Art. 113-E)."),
    ]
    for offset, (etiqueta, valor) in enumerate(filas_control, fila + 1):
        ws.cell(offset, 1, etiqueta)
        estilo(ws, f"A{offset}", GRIS, negrita=True, alineacion="left")
        ws.cell(offset, 2, valor)
        estilo(ws, f"B{offset}", AZUL if isinstance(valor, str) and valor.startswith("=")
               else AMARILLO, alineacion="left")
        ws[f"B{offset}"].alignment = Alignment(wrap_text=True, vertical="top")
    ws.row_dimensions[fila + 8].height = 42

    ancho(ws, {"A": 38, "B": 26, "C": 56, "D": 62, "E": 22, "F": 42})
    return ws


def _numero(valor):
    """Convierte a float sin redondear; vacio se deja como celda vacia."""
    if valor is None or str(valor).strip() == "":
        return None
    return float(valor)


def leer_constancias(ruta_csv, anio=2025):
    """Lee un CSV de comparativa y devuelve las filas de 'Captura de constancias'.

    La ruta puede ser el CSV de ejemplo versionado o un CSV local ignorado.
    Solo se mapean las columnas que el generador capturaba antes; se respetan
    las formulas, las hojas y los nombres de rango del libro.
    """
    filas = []
    with Path(ruta_csv).open(newline="", encoding="utf-8-sig") as fh:
        for i, fila in enumerate(csv.DictReader(fh), 1):
            saldo = _numero(fila.get("saldo_promedio_diario"))
            filas.append({
                "A": i,
                "B": anio,
                "C": fila.get("institucion", ""),
                "D": fila.get("tipo_institucion", ""),
                "E": fila.get("producto", ""),
                "F": "MXN",
                "H": saldo,
                "I": "Sí" if saldo is not None else "No",
                "J": _numero(fila.get("interes_nominal")),
                "L": _numero(fila.get("interes_real")),
                "M": "No",
                "S": _numero(fila.get("monto_exento_reportado")),
                "T": _numero(fila.get("isr_retenido")),
                "U": _numero(fila.get("base_retencion")),
                "W": "No",
                "X": fila.get("documento", ""),
            })
    return filas


def _anio_arg(valor):
    return int(valor) if valor in ("2025", "2026") else valor


def rutas_salida(year, out):
    """Resuelve las rutas de salida para uno o ambos ejercicios."""
    anios = ANIOS if year == "both" else (int(year),)
    base = Path(out)
    if base == OUT:
        return {anio: OUT.with_name(f"plantilla_{anio}.xlsx") for anio in anios}
    if year == "both":
        return {anio: base.with_name(f"{base.stem}_{anio}{base.suffix}") for anio in anios}
    return {int(year): base}


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Genera libros de ISR por intereses desde un CSV de constancias.")
    parser.add_argument(
        "--year", type=_anio_arg, choices=(2025, 2026, "both"), default="both",
        help="Ejercicio del libro: 2025 o 2026 generan un libro de 11 hojas solo con "
             "los parámetros de ese año; 'both' (por defecto) genera ambos libros "
             "(plantilla_2025.xlsx y plantilla_2026.xlsx). Con 'both' y --out se "
             "escriben <nombre>_2025.xlsx y <nombre>_2026.xlsx en la misma carpeta.")
    parser.add_argument(
        "--data", type=Path, default=None,
        help="CSV de constancias (por defecto, el ejemplo sanitizado versionado). "
             "Si se da un CSV propio y no se indica --out, la salida va a salidas/.")
    parser.add_argument(
        "--out", type=Path, default=None,
        help="Ruta del libro .xlsx (por defecto, plantilla/plantilla_<ejercicio>.xlsx; "
             "con --year both, plantilla/plantilla_2025.xlsx y plantilla_2026.xlsx).")
    parser.add_argument(
        "--compat", choices=("excel", "libreoffice"), default="excel",
        help="Sintaxis de escritura de fórmulas: 'excel' (por defecto) o 'libreoffice', "
             "que califica las referencias a 'Captura de constancias' y "
             "'Clasificación de inversiones' para Calc sin cambiar la lógica fiscal.")
    args = parser.parse_args(argv)
    if args.data is None:
        args.data = DATA_EJEMPLO
    if args.out is None:
        args.out = OUT
    return args


def construir_libro(anio, datos, compat="excel", catalogo=None, fuentes=None):
    """Arma el libro de 11 hojas de un ejercicio, sin mezclar parámetros.

    `catalogo=None` conserva los placeholders públicos; una lista de filas
    produce el catálogo local con entidad/RFC de los XML de constancias.
    `fuentes=None` conserva los supuestos ilustrativos: nunca activa la lectura
    de declaraciones, CFDI ni deducibles reales.
    """
    wb = Workbook()
    hoja_inicio(wb, anio, fuentes)
    hoja_matriz(wb, anio)
    hoja_parametros(wb, anio)
    hoja_captura(wb, datos, anio)
    hoja_clasificacion(wb, anio)
    hoja_catalogo(wb, catalogo)
    for anio_e, regimen, ded, prov, ret_emp, ret_int in ESCENARIOS:
        if anio_e == anio:
            hoja_escenario(wb, anio_e, regimen, ded, prov, ret_emp, ret_int, fuentes)
    hoja_comparador(wb, anio)
    hoja_pruebas(wb, anio, fuentes)

    if compat == "libreoffice":
        ajustar_formulas_para_calc(wb)

    anadir_nombre(wb, "LimitePagoDefinitivo", f"Parámetros fiscales {anio}", "$B$11")
    anadir_nombre(wb, "LimiteNoDeclarar", f"Parámetros fiscales {anio}", "$B$12")
    anadir_nombre(wb, NOMBRE_INGRESO_ANUAL, "Inicio y guía", f"$B${FILA_INGRESO_UNICO}")
    anadir_nombre(wb, NOMBRE_INTERES_REAL, "Inicio y guía", f"$B${FILA_INTERES_UNICO}")

    for ws in wb.worksheets:
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.protection.sheet = True
        ws.protection.enable()
        # En openpyxl True = operación prohibida. False permite ensanchar
        # columnas, ajustar filas y cambiar formato sin tocar los valores.
        ws.protection.formatColumns = False
        ws.protection.formatRows = False
        ws.protection.formatCells = False
        if ws.title == "Captura de constancias":
            desbloquear(ws, [f"{get_column_letter(c)}{r}" for r in range(5, 35)
                             for c in range(1, 26) if c not in (17, 18)])
            bloquear(ws, [f"{col}{r}" for r in range(5, 35)
                          for col in ("Q", "R", "Z", "AA")])
        if ws.title == "Clasificación de inversiones":
            desbloquear(ws, ["B2"])
        if ws.title == "Catálogo de instituciones":
            desbloquear(ws, [f"{get_column_letter(c)}{r}" for r in range(5, 25) for c in range(1, 8)])
    return wb


def es_csv_ejemplo(ruta):
    """El CSV de ejemplo versionado nunca debe activar la lectura de XML reales."""
    return Path(ruta).resolve() == DATA_EJEMPLO.resolve()


def main(argv=None):
    args = parse_args(argv)
    base = args.out
    if args.data != DATA_EJEMPLO and base == OUT:
        base = ROOT / "salidas" / "plantilla_isr_intereses.xlsx"
    for anio, destino in rutas_salida(args.year, base).items():
        datos = leer_constancias(args.data, anio)
        catalogo = None
        fuentes = None
        if not es_csv_ejemplo(args.data):
            catalogo = construir_catalogo_local(datos, args.data.resolve().parent)
            if anio == 2025:
                fuentes = leer_fuentes_locales(args.data)
        wb = construir_libro(anio, datos, args.compat, catalogo=catalogo, fuentes=fuentes)
        destino.parent.mkdir(parents=True, exist_ok=True)
        wb.save(destino)
        print(f"Generado: {destino} ({len(wb.worksheets)} hojas, ejercicio {anio}) desde {args.data}")


if __name__ == "__main__":
    main()
