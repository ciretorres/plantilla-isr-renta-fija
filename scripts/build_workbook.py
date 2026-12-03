"""Genera plantilla/plantilla_isr_intereses.xlsx con formulas nativas.

Sin macros, sin enlaces externos y sin resultados pegados como valores.
Las formulas estan en ingles (las almacena asi Excel) y se muestran traducidas
en la interfaz en espanol.
"""
import argparse
import csv
from pathlib import Path

from openpyxl import Workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Protection, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.workbook.defined_name import DefinedName

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "plantilla" / "plantilla_isr_intereses.xlsx"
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
        ("5 × UMA anual", "=B7*5", anio, "RMF 3.16.6", "93 XX(a)", "30-12-2024 / 28-12-2025",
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


def hoja_inicio(wb):
    ws = wb.active
    ws.title = "Inicio y guía"
    titulo(ws, "PLANTILLA AUDITABLE DE ISR POR INTERESES — 2025 / 2026", "F1")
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
        ("REGLAS QUE NO SE AUTOMATIZAN", "Exención SOFIPO en términos de UMA (inciso b), cómputo global entre "
                                         "SOFIPO distintas, financieras comunitarias, facilidad de $20,000 para 2026 "
                                         "y criterios SAT no confirmados. Aparecen como 'Pendiente de validar'."),
        ("GLOSARIO", "Interés nominal = rendimiento antes de inflación. Interés real = nominal menos ajuste por "
                     "inflación (Art. 134). Saldo promedio diario = suma de saldos diarios ÷ días, sin intereses "
                     "devengados no pagados. Retención = ISR retenido por el pagador, en general pago provisional. "
                     "Saldo a cargo = impuesto mayor que créditos. Saldo a favor = créditos mayores que impuesto."),
        ("DIFERENCIAS IMPORTANTES", "Art. 135: pago definitivo si solo intereses del Cap. VI y ≤ $100,000. "
                                    "Art. 150: no presentar anual si solo Caps. I y VI, suma ≤ $400,000, interés real "
                                    "≤ $100,000 y retención aplicada. Art. 93 XX: exención por saldo promedio diario, "
                                    "no por monto de intereses. RMF 3.17.11: facilidad de anual 2025 con intereses "
                                    "nominales ≤ $20,000."),
        ("FUENTES", "Ver hoja 'Matriz jurídica y criterios' y docs/matriz_juridica.md. "
                    "Verificación: 29/11/2026."),
        ("PARCIALIDADES (RMF 3.17.3)", "Con impuesto a cargo se puede pagar el saldo hasta en seis "
                    "parcialidades mensuales y sucesivas si la declaración se presenta en plazo y se paga "
                    "la primera en plazo. Son forma de pago del saldo: NO disminuyen el ISR ni cambian la "
                    "tarifa anual. La RMF aplicable depende del ejercicio de la declaración. Nota "
                    "informativa: no automatiza ningún cálculo."),
    ]
    r = 3
    for titulo_bloque, texto in bloques:
        ws.cell(r, 1, titulo_bloque)
        estilo(ws, f"A{r}", TITULO, negrita=True)
        ws[f"A{r}"].font = Font(bold=True, color="FFFFFF")
        ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=6)
        ws.cell(r, 2, texto)
        estilo(ws, f"B{r}", AMARILLO, alineacion="left")
        ws[f"B{r}"].alignment = Alignment(wrap_text=True, vertical="top")
        ws.row_dimensions[r].height = 46
        r += 1
    ws.row_dimensions[r - 1].height = 60  # La nota de parcialidades es más larga.
    ancho(ws, {"A": 26, "B": 24, "C": 24, "D": 24, "E": 24, "F": 24})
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


def hoja_matriz(wb):
    ws = wb.create_sheet("Matriz jurídica y criterios")
    titulo(ws, "Matriz jurídica — cada fórmula se vincula a una disposición", "G1")
    ws["A2"] = "Riesgo = nivel de interpretación. Los puntos en rojo no se automatizan sin validación profesional."
    estilo(ws, "A2", ROJO)
    heads = ["Tema", "Disposición", "Ejercicio", "Texto clave", "Fuente oficial", "Aplicación en Excel", "Riesgo"]
    for c, h in enumerate(heads, 1):
        ws.cell(4, c, h)
        estilo(ws, f"{get_column_letter(c)}4", GRIS, negrita=True, alineacion="center")
    for r, fila in enumerate(MATRIZ, 5):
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

def hoja_captura(wb, datos):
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

    dv_ej = DataValidation(type="list", formula1='"2025,2026"', allow_blank=True)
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


def hoja_clasificacion(wb):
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
            ws.cell(r, c, f"=Captura!{col}{r}")
            estilo(ws, f"{get_column_letter(c)}{r}", AZUL)
        ws[f"F{r}"] = f'=IF(OR(C{r}="SOFIPO",C{r}="SOCAP",C{r}="Banco"),"Sí","No")'
        ws[f"G{r}"] = (f'=IF(F{r}="No","",IF(OR(C{r}="SOFIPO",C{r}="SOCAP"),'
                       f'IF($B$2="Sí",5*IF(E{r}=2025,UMA2025_Anual,UMA2026_Anual),"Pendiente de validar"),'
                       f'5*IF(E{r}=2025,UMA2025_Anual,UMA2026_Anual)))')
        ws[f"H{r}"] = f'=IF(ISNUMBER(Captura!H{r}),Captura!H{r},"")'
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


def hoja_catalogo(wb):
    """Catálogo por entidad pagadora + periodo; dato sin verificar queda pendiente."""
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

    filas = [
        ("Nu", PENDIENTE, PENDIENTE, PENDIENTE, PENDIENTE, PENDIENTE, NOTA_NU_SOFIPO),
        ("Nu", PENDIENTE, PENDIENTE, PENDIENTE, PENDIENTE, PENDIENTE, NOTA_NU_BANCO),
    ]
    for r, fila in enumerate(filas, 5):
        for c, val in enumerate(fila, 1):
            ws.cell(r, c, val)
            relleno = GRIS if c == 1 else (ROJO if c == 7 else AMARILLO)
            estilo(ws, f"{get_column_letter(c)}{r}", relleno, alineacion="left")
        ws.row_dimensions[r].height = 54

    ancho(ws, {"A": 16, "B": 24, "C": 26, "D": 24, "E": 20, "F": 20, "G": 72})
    ws.freeze_panes = "A5"
    return ws


ESCENARIOS = [
    (2025, "RESICO", 500000, 0, 0, 0, 30000, 270),
    (2025, "Sueldos", 300000, 50000, 0, 12000, 30000, 270),
    (2025, "Actividad empresarial", 800000, 200000, 60000, 0, 30000, 270),
    (2026, "RESICO", 500000, 0, 0, 0, 30000, 270),
    (2026, "Sueldos", 300000, 50000, 0, 12000, 30000, 270),
    (2026, "Actividad empresarial", 800000, 200000, 60000, 0, 30000, 270),
]


def hoja_escenario(wb, anio, regimen, ingresos, deducciones, provisionales, ret_emp,
                   intereses, ret_intereses):
    nombre = f"{anio} {regimen}"
    ws = wb.create_sheet(nombre)
    titulo(ws, f"{nombre} — escenario ilustrativo", "C1")
    ws["A2"] = "Ejemplo ilustrativo — reemplazar por datos propios. Las celdas amarillas son editables; las azules son fórmulas."
    estilo(ws, "A2", AMARILLO)
    ws["A3"] = "Los intereses no se multiplican por tasas RESICO. Si hay RESICO y Cap. VI, se determinan de forma independiente (RMF 3.13.8)."
    estilo(ws, "A3", ROJO)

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
    suma_intereses = (f'=IF(B7<>"",B7,SUMIFS(Captura!$R$5:$R$34,Captura!$B$5:$B$34,B4,'
                      f'Clasificación!$I$5:$I$34,"No cumple condición de exención")+'
                      f'SUMIFS(Captura!$R$5:$R$34,Captura!$B$5:$B$34,B4,'
                      f'Clasificación!$I$5:$I$34,"No exento / Requiere validación"))')
    fila(6, "Interés real gravado", suma_intereses, "formula", '"$"#,##0.00',
         "De constancias; override manual en B7")
    fila(7, "Interés real gravado (override manual)", intereses, "input", '"$"#,##0.00',
         "Ejemplo. Borrar para usar las constancias")
    fila(8, "ISR retenido a intereses (constancias)",
         f'=SUMIFS(Captura!$T$5:$T$34,Captura!$B$5:$B$34,B4)', "formula")
    fila(9, "ISR retenido a intereses (override manual)", ret_intereses, "input", '"$"#,##0.00',
         "Ejemplo. Borrar para usar las constancias")
    fila(10, "Ingresos del régimen / sueldos", ingresos, "input")
    fila(11, "Deducciones autorizadas / personales", deducciones, "input")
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
         '=IF(COUNTIF(Clasificación!$I$5:$I$34,"Requiere revisión")>0,'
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

    desbloquear(ws, [f"B{r}" for r in (7, 9, 10, 11, 12, 13)])
    ws.conditional_formatting.add("B25:B26", FormulaRule(
        formula=["B25>0"], fill=PatternFill("solid", fgColor=ROJO)))
    ancho(ws, {"A": 42, "B": 32, "C": 60})
    ws.freeze_panes = "A4"
    return ws


def hoja_comparador(wb):
    ws = wb.create_sheet("Comparador de escenarios")
    titulo(ws, "Comparador de escenarios — 2025 vs 2026", "H1")
    heads = ["Escenario", "ISR sin intereses", "ISR con intereses", "ISR incremental",
             "Retenciones", "Saldo a cargo", "Saldo a favor", "Observación"]
    for c, h in enumerate(heads, 1):
        ws.cell(3, c, h)
        estilo(ws, f"{get_column_letter(c)}3", GRIS, negrita=True, alineacion="center")
    for i, (anio, regimen, *_resto) in enumerate(ESCENARIOS, 4):
        nombre = f"{anio} {regimen}"
        ws.cell(i, 1, nombre)
        for c, fila in [(2, 16), (3, 18), (4, 19), (5, 22), (6, 25), (7, 26)]:
            ws.cell(i, c, f"='{nombre}'!B{fila}")
            estilo(ws, f"{get_column_letter(c)}{i}", AZUL, formato='"$"#,##0.00')
        ws.cell(i, 8, "Ejemplo ilustrativo; reemplazar por datos propios")
        estilo(ws, f"A{i}", GRIS)
        estilo(ws, f"H{i}", AMARILLO)
        ws[f"H{i}"].alignment = Alignment(wrap_text=True)
    ws["A11"] = "Tasa de retención aplicada por ejercicio"
    estilo(ws, "A11", GRIS, negrita=True)
    ws["B11"] = "=TasaRet2025"
    ws["C11"] = "=TasaRet2026"
    for c in ("B11", "C11"):
        estilo(ws, c, AZUL, formato="0.00%")
    ws["A12"] = "Diferencia de tasas (puntos porcentuales)"
    ws["B12"] = "=(C11-B11)*100"
    estilo(ws, "B12", AZUL, formato="0.00")
    ancho(ws, {"A": 30, "B": 20, "C": 20, "D": 20, "E": 20, "F": 20, "G": 20, "H": 44})
    return ws


def hoja_pruebas(wb):
    ws = wb.create_sheet("Pruebas y validación")
    titulo(ws, "Pruebas y validación — supuestos, esperado y resultado", "F1")
    heads = ["Id", "Prueba", "Resultado esperado", "Resultado en el libro", "Estado", "Nota"]
    for c, h in enumerate(heads, 1):
        ws.cell(3, c, h)
        estilo(ws, f"{get_column_letter(c)}3", GRIS, negrita=True, alineacion="center")
    pruebas = [
        ("T01", "Tasa retención 2025", "0.50%", "=TasaRet2025", "0.005"),
        ("T02", "Tasa retención 2026", "0.90%", "=TasaRet2026", "0.009"),
        ("T03", "UMA anual 2025", "$41,273.52", "=UMA2025_Anual", "41273.52"),
        ("T04", "UMA anual 2026", "$42,794.64", "=UMA2026_Anual", "42794.64"),
        ("T05", "Límite 5 UMA 2025", "$206,367.60", "=5*UMA2025_Anual", "206367.60"),
        ("T06", "Límite 5 UMA 2026", "$213,973.20", "=5*UMA2026_Anual", "213973.20"),
        ("T07", "Saldo a cargo (escenario Sueldos 2025)", ">= 0", "='2025 Sueldos'!B25", "OK"),
        ("T08", "Saldo a favor", ">= 0", "='2026 Sueldos'!B26", "OK"),
        ("T09", "Interés no se grava a tasa RESICO", "Independiente", "='2025 RESICO'!B28", "OK"),
        ("T10", "Punto pendiente documentado", "Pendiente de validar", "='Clasificación de inversiones'!G5", "OK"),
    ]
    for r, (pid, prueba, esperado, formula, criterio) in enumerate(pruebas, 4):
        ws.cell(r, 1, pid)
        ws.cell(r, 2, prueba)
        ws.cell(r, 3, esperado)
        ws.cell(r, 4, formula)
        if criterio in ("0.005", "0.009", "41273.52", "42794.64", "206367.60", "213973.20"):
            ws.cell(r, 5, f'=IF(ABS(D{r}-{criterio})<0.01,"OK","REVISAR")')
        else:
            ws.cell(r, 5, "Verificar manualmente")
        ws.cell(r, 6, "Ejemplo ilustrativo / validación de parámetros")
        for c in range(1, 7):
            estilo(ws, f"{get_column_letter(c)}{r}", AZUL if c == 4 else GRIS,
                   formato="0.00%" if pid in ("T01", "T02") else None,
                   alineacion="left")
    r = 16
    ws.cell(r, 1, "Contraste con la transcripción del video")
    estilo(ws, f"A{r}", TITULO, negrita=True)
    ws[f"A{r}"].font = Font(bold=True, color="FFFFFF")
    contrastes = [
        ("Retención sobre interés nominal", "Incorrecto", "Art. 135: tasa sobre capital", "LISR 135 + LIF 21/24"),
        ("ISR plano al interés real", "Incorrecto", "Tarifa progresiva del Art. 152", "LISR 152"),
        ("2% RESICO al interés", "Incorrecto", "Determinación independiente (RMF 3.13.8)", "LISR 113-E/F + RMF 3.13.8"),
        ("Exención = 5 UMA por saldo promedio", "Parcial", "Texto legal: salarios mínimos; UMA confirmado solo para bancos", "LISR 93 XX + RMF 3.16.6"),
        ("Al rebasar, solo excedente gravado", "Incorrecto", "La condición de exención falla; sin prorrateo", "LISR 93 XX"),
        ("0.50% en 2026", "Incorrecto", "0.90% en 2026 (LIF art. 24)", "LIF 2026"),
    ]
    for i, (afirmacion, verdict, correcto, fuente) in enumerate(contrastes, r + 1):
        ws.cell(i, 1, afirmacion)
        ws.cell(i, 2, verdict)
        ws.cell(i, 3, correcto)
        ws.cell(i, 4, fuente)
        for c in range(1, 5):
            estilo(ws, f"{get_column_letter(c)}{i}", ROJO if verdict == "Incorrecto" else AMARILLO,
                   alineacion="left")
    ancho(ws, {"A": 38, "B": 26, "C": 56, "D": 62, "E": 22, "F": 42})
    return ws


def _numero(valor):
    """Convierte a float sin redondear; vacio se deja como celda vacia."""
    if valor is None or str(valor).strip() == "":
        return None
    return float(valor)


def leer_constancias(ruta_csv):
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
                "B": 2025,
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


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Genera el libro de ISR por intereses desde un CSV de constancias.")
    parser.add_argument(
        "--data", type=Path, default=DATA_EJEMPLO,
        help="CSV de constancias (por defecto, el ejemplo sanitizado versionado).")
    parser.add_argument(
        "--out", type=Path, default=OUT,
        help="Ruta del libro .xlsx a generar (por defecto, plantilla/plantilla_isr_intereses.xlsx).")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    datos = leer_constancias(args.data)
    wb = Workbook()
    hoja_inicio(wb)
    hoja_matriz(wb)
    hoja_parametros(wb, 2025)
    hoja_parametros(wb, 2026)
    hoja_captura(wb, datos)
    hoja_clasificacion(wb)
    hoja_catalogo(wb)
    for anio, regimen, ingresos, ded, prov, ret_emp, intereses, ret_int in ESCENARIOS:
        hoja_escenario(wb, anio, regimen, ingresos, ded, prov, ret_emp, intereses, ret_int)
    hoja_comparador(wb)
    hoja_pruebas(wb)

    anadir_nombre(wb, "LimitePagoDefinitivo", "Parámetros fiscales 2025", "$B$11")
    anadir_nombre(wb, "LimiteNoDeclarar", "Parámetros fiscales 2025", "$B$12")

    for ws in wb.worksheets:
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.protection.sheet = True
        ws.protection.enable()
        # Desbloquear entradas en captura y clasificacion
        if ws.title == "Captura de constancias":
            desbloquear(ws, [f"{get_column_letter(c)}{r}" for r in range(5, 35) for c in range(1, 26)])
        if ws.title == "Clasificación de inversiones":
            desbloquear(ws, ["B2"])
        if ws.title == "Catálogo de instituciones":
            desbloquear(ws, [f"{get_column_letter(c)}{r}" for r in range(5, 25) for c in range(1, 8)])

    args.out.parent.mkdir(parents=True, exist_ok=True)
    wb.save(args.out)
    print(f"Generado: {args.out} ({len(wb.worksheets)} hojas) desde {args.data}")


if __name__ == "__main__":
    main()
