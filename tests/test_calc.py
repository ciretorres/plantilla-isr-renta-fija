import csv
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from openpyxl import load_workbook

from calc import (TASA_RETENCION, UMA_ANUAL, clasificar_exencion, interes_real,
                   saldos, tarifa, tasa_resico)
import build_workbook as bw
import verify_workbook as verify
import render_constancias as render

CABECERA_COMPARATIVA = (
    "institucion,tipo_institucion,producto,institucion_fuente,interes_nominal,"
    "interes_real,ajuste_inflacion_derivado,monto_exento_reportado,"
    "monto_gravado_reportado,isr_retenido,base_retencion,saldo_promedio_diario,documento"
)


def _comparativa(tmp_path, filas):
    ruta = tmp_path / "comparativa.csv"
    ruta.write_text(CABECERA_COMPARATIVA + "\n" + "\n".join(filas) + "\n", encoding="utf-8")
    return ruta


def test_tarifa_progresiva_visible():
    # 2025: tramo 6, cuota 19,682.13 + 21.36% del excedente sobre 185,852.58
    assert tarifa(200000, 2025) == round(19682.13 + (200000 - 185852.58) * 0.2136, 2)
    # 2026: tabla distinta, no copiada de 2025 (tramo 175,735.67 - 210,403.69)
    assert tarifa(200000, 2026) == round(16069.64 + (200000 - 175735.67) * 0.1792, 2)
    assert tarifa(300000, 2026) == round(22282.14 + (300000 - 210403.70) * 0.2136, 2)


def test_tasas_por_ejercicio():
    assert TASA_RETENCION[2025] == 0.0050
    assert TASA_RETENCION[2026] == 0.0090
    assert UMA_ANUAL[2026] != UMA_ANUAL[2025]


def test_retencion_sobre_capital():
    capital = 300000
    assert round(capital * TASA_RETENCION[2026], 2) == 2700.00


def test_exencion_limites():
    limite = UMA_ANUAL[2025] * 5
    assert clasificar_exencion(True, 180000, limite) == "Potencialmente exento"
    assert clasificar_exencion(True, limite, limite) == "Potencialmente exento"
    assert clasificar_exencion(True, 300000, limite) == "No cumple condición de exención"
    assert clasificar_exencion(True, None, limite) == "Requiere revisión"
    assert clasificar_exencion(False, 100000, limite) == "Requiere revisión"


def test_interes_real_y_perdida():
    real, ajuste = interes_real(1000, 200000, 100, 101)
    assert ajuste == 2000.00
    assert real == -1000.00


def test_saldos():
    assert saldos(1000, 1500) == (0.0, 500.0)
    assert saldos(2000, 1500) == (500.0, 0.0)


def test_resico_no_sobre_intereses():
    assert tasa_resico(500000) == 0.0110
    assert tasa_resico(3000000) == 0.0250
    # Los intereses no se multiplican por la tasa RESICO: se calculan aparte.
    assert round(30000 * 0.0150, 2) != tarifa(30000, 2026)


def test_casos_csv():
    with (ROOT / "tests" / "casos_prueba.csv").open(encoding="utf-8") as fh:
        filas = list(csv.DictReader(fh))
    assert len(filas) == 9
    ids = [f["id"] for f in filas]
    assert ids == [f"T0{i}" for i in range(1, 10)]


# --- P2: generador parametrizado sin datos reales -------------------------


def test_generador_expone_opciones_data_y_out():
    datos = bw.parse_args([])
    assert datos.year == "both"
    assert Path(datos.data).name == "comparativa.example.csv"
    assert Path(datos.out).name == "plantilla_isr_intereses.xlsx"

    datos = bw.parse_args(["--year", "2025", "--data", "datos/local.csv",
                           "--out", "salidas/libro.xlsx"])
    assert datos.year == 2025
    assert str(datos.data) == "datos/local.csv"
    assert str(datos.out) == "salidas/libro.xlsx"


def test_generador_no_contiene_constantes_reales():
    fuente = (SCRIPTS / "build_workbook.py").read_text(encoding="utf-8")
    assert "CONSTANCIAS_2025" not in fuente


def test_csv_ejemplo_es_la_fuente_por_defecto():
    assert bw.DATA_EJEMPLO.exists()
    filas = bw.leer_constancias(bw.DATA_EJEMPLO)
    assert len(filas) == 3
    assert all("Ejemplo ilustrativo" in fila["C"] for fila in filas)


def test_leer_constancias_mapea_csv(tmp_path):
    ruta = _comparativa(tmp_path, [
        "Institución ejemplo,SOFIPO,Inversión SOFIPO,FUENTE EJEMPLO,1000.25,600.5,399.75,"
        "1000.25,0,0,0,10000.5,ejemplo.xml",
        "Banco ejemplo,Banco,Depósito de ahorro,FUENTE EJEMPLO 2,2000,2000,0,2000,0,0,0,,ejemplo.pdf",
    ])
    filas = bw.leer_constancias(ruta)
    assert len(filas) == 2
    assert filas[0]["A"] == 1
    assert filas[0]["B"] == 2025
    assert filas[0]["C"] == "Institución ejemplo"
    assert filas[0]["D"] == "SOFIPO"
    assert filas[0]["H"] == 10000.5
    assert filas[0]["I"] == "Sí"
    assert filas[0]["J"] == 1000.25
    assert filas[0]["L"] == 600.5
    assert filas[0]["S"] == 1000.25
    assert filas[0]["T"] == 0.0
    assert filas[0]["X"] == "ejemplo.xml"
    assert filas[1]["H"] is None
    assert filas[1]["I"] == "No"


def test_main_genera_libro_desde_csv(tmp_path):
    ruta = _comparativa(tmp_path, [
        "Institución ejemplo,SOFIPO,Inversión SOFIPO,FUENTE EJEMPLO,1000.25,600.5,399.75,"
        "1000.25,0,0,0,10000.5,ejemplo.xml",
    ])
    salida = tmp_path / "salidas" / "libro.xlsx"
    bw.main(["--year", "2025", "--data", str(ruta), "--out", str(salida)])

    assert salida.exists()
    wb = load_workbook(salida)
    assert len(wb.sheetnames) == 11, "El libro por ejercicio debe tener 11 hojas"
    assert CATALOGO in wb.sheetnames, "Falta la hoja 'Catálogo de instituciones'"
    captura = wb["Captura de constancias"]
    assert captura["C5"].value == "Institución ejemplo"
    assert captura["J5"].value == 1000.25
    assert captura["H5"].value == 10000.5
    for coord in ("Q5", "R5", "Z5", "AA5"):
        assert str(captura[coord].value).startswith("=")
    for nombre in ("UMA2025_Anual", "TasaRet2025", "Tarifa2025_LS"):
        assert nombre in wb.defined_names
    for nombre in ("UMA2026_Anual", "TasaRet2026", "Tarifa2026_LS"):
        assert nombre not in wb.defined_names


# --- P3: verificacion sanitizada, sin datos de constancias -----------------


def test_verificador_no_compara_valores_de_constancias(tmp_path, monkeypatch, capsys):
    ruta = _comparativa(tmp_path, [
        "Institución ficticia de prueba,Banco,Depósito de ahorro,FUENTE DE PRUEBA,"
        "9876.54,5000.25,3876.29,0,5000.25,50,5000.25,76543.21,ejemplo_verify.xml",
    ])
    libro = tmp_path / "libro_verificable.xlsx"
    bw.main(["--year", "2025", "--data", str(ruta), "--out", str(libro)])
    monkeypatch.setattr(verify, "LIBRO", libro)

    assert verify.main() == 0
    assert "OK" in capsys.readouterr().out


def test_verificador_tolera_celdas_numericas_vacias(tmp_path, monkeypatch):
    ruta = _comparativa(tmp_path, [
        "Institución con datos parciales,Banco,Depósito de ahorro,FUENTE DE PRUEBA,"
        " , , , , , , , ,ejemplo_vacio.xml",
    ])
    libro = tmp_path / "libro_con_vacios.xlsx"
    bw.main(["--year", "2025", "--data", str(ruta), "--out", str(libro)])
    monkeypatch.setattr(verify, "LIBRO", libro)

    assert verify.main() == 0


# --- P4: Markdown sanitizado y renderizador local -------------------------


def test_render_constancias_opciones_por_defecto():
    args = render.parse_args([])
    assert args.data == ROOT / "entradas" / "constancias" / "2025" / "comparativa.csv"
    assert args.out == ROOT / "docs" / "constancias_2025.md"

    args = render.parse_args(["--data", "datos/local.csv", "--out", "salidas/constancias.md"])
    assert str(args.data) == "datos/local.csv"
    assert str(args.out) == "salidas/constancias.md"


def test_render_constancias_formatea_tabla_y_no_imprime_datos(tmp_path, capsys):
    datos = _comparativa(tmp_path, [
        "Ejemplo ilustrativo - Ficticia A,SOFIPO,Inversión SOFIPO (ejemplo ilustrativo),"
        "FUENTE FICTICIA A,1234.56,800,434.56,1234.56,0,0,0,10000.5,ejemplo_a.xml",
    ])
    salida = tmp_path / "docs" / "constancias_2025.md"
    render.main(["--data", str(datos), "--out", str(salida)])

    texto = salida.read_text(encoding="utf-8")
    assert texto.startswith("# Constancias 2025 — extracción y trazabilidad")
    assert "Ejemplo ilustrativo" in texto
    assert "| Institución | Tipo | Producto | Institución fuente | Interés nominal |" in texto
    for titulo in ("Interés real (constancia)", "Ajuste inflación derivado",
                   "Exento reportado", "Gravado reportado", "ISR retenido",
                   "Base ret.", "Saldo promedio diario", "Documento fuente"):
        assert titulo in texto
    assert "| Ejemplo ilustrativo - Ficticia A | SOFIPO |" in texto
    assert "1,234.56" in texto
    assert "800.00" in texto
    assert "10,000.50" in texto
    assert "| `ejemplo_a.xml` |" in texto
    assert "## Observaciones" in texto
    assert "## Trazabilidad" in texto
    consola = capsys.readouterr().out
    assert "Ficticia A" not in consola
    assert "1,234.56" not in consola


def test_render_constancias_muestra_faltantes(tmp_path):
    datos = _comparativa(tmp_path, [
        "Banco ficticio,Banco,Depósito de ahorro,FUENTE FICTICIA,100,100,0,100,0,0,0,,ejemplo.pdf",
    ])
    salida = tmp_path / "constancias.md"
    render.main(["--data", str(datos), "--out", str(salida)])
    texto = salida.read_text(encoding="utf-8")
    assert "No reportado" in texto


def test_markdown_ejemplo_coincide_con_renderizado(tmp_path):
    ejemplo = ROOT / "entradas" / "constancias" / "2025" / "comparativa.example.csv"
    salida = tmp_path / "constancias_2025.example.md"
    render.main(["--data", str(ejemplo), "--out", str(salida)])
    versionado = (ROOT / "docs" / "constancias_2025.example.md").read_text(encoding="utf-8")
    assert salida.read_text(encoding="utf-8") == versionado



# --- P5: libro publicable y cierre de fugas en el repositorio --------------


def test_gitignore_cubre_salidas():
    reglas = [
        linea.strip()
        for linea in (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
        if linea.strip() and not linea.lstrip().startswith("#")
    ]
    assert "salidas/" in reglas


def test_libro_publicable_se_genera_desde_csv_ejemplo(tmp_path):
    salida = tmp_path / "publicable.xlsx"
    bw.main(["--year", "2025", "--out", str(salida)])
    captura = load_workbook(salida)["Captura de constancias"]
    nombres = [captura[f"C{r}"].value for r in range(5, 35)]
    assert sum(v is not None for v in nombres) == 3
    assert all("Ejemplo ilustrativo" in v for v in nombres if v is not None)


# --- A3: nota informativa sobre parcialidades (RMF 3.17.3) -----------------


def test_libro_incluye_nota_parcialidades_sin_modificar_calculo(tmp_path):
    salida = tmp_path / "libro_parcialidades.xlsx"
    bw.main(["--year", "2025", "--out", str(salida)])
    wb = load_workbook(salida)

    # La nota debe ser texto plano en "Inicio y guía" o "Pruebas y validación",
    # nunca una fórmula ni un resultado pegado en una celda calculada.
    notas = []
    for nombre in ("Inicio y guía", "Pruebas y validación"):
        for fila in wb[nombre].iter_rows():
            for celda in fila:
                if isinstance(celda.value, str) and "parcialidad" in celda.value.lower():
                    notas.append((nombre, celda.coordinate, celda.value))
    assert notas, "Falta la nota informativa sobre parcialidades"

    texto = " ".join(valor for _, _, valor in notas).lower()
    assert "3.17.3" in texto
    assert "forma de pago" in texto
    assert "no disminuyen el isr" in texto
    assert "seis" in texto
    assert all(not valor.startswith("=") for _, _, valor in notas)

    # La nota es solo informativa: cálculo de ISR y tarifa anual intactos.
    escenario = wb["2025 Sueldos"]
    for coord in ("B25", "B39", "C39"):
        assert str(escenario[coord].value).startswith("=")
    parametros = wb["Parámetros fiscales 2025"]
    assert parametros["B19"].value == 8952.49
    assert parametros["D19"].value == 0.0192
    assert "UMA2025_Anual" in wb.defined_names


# --- C4: catálogo de instituciones y libro de 15 hojas (TDD en rojo) -------
# Estas pruebas son nuevas: con el generador actual (14 hojas, sin catálogo)
# deben fallar. No se escriben datos sensibles ni valores inventados: solo se
# exigen marcadores genéricos y la etiqueta pública "Nu" ya documentada.

CATALOGO = "Catálogo de instituciones"
CABECERAS_CATALOGO = (
    "Marca",
    "Tipo",
    "Entidad legal",
    "RFC de la entidad",
    "Vigencia desde",
    "Vigencia hasta",
    "Notas",
)
MARCADOR_PENDIENTE = "Pendiente de completar"
CAMPOS_NO_CONFIRMADOS = (
    "Entidad legal",
    "RFC de la entidad",
    "Vigencia desde",
    "Vigencia hasta",
)


def _sin_acentos(texto):
    return "".join(
        c for c in unicodedata.normalize("NFD", texto)
        if unicodedata.category(c) != "Mn"
    )


def _libro_catalogo(tmp_path, nombre):
    """Genera el libro desde el CSV de ejemplo (sin datos sensibles)."""
    salida = tmp_path / nombre
    bw.main(["--year", "2025", "--out", str(salida)])
    return load_workbook(salida)


def _cabeceras_catalogo(ws):
    """Localiza las siete cabeceras exactas, en orden, en una sola fila.

    Devuelve (fila, {cabecera: columna}) o None si no están presentes.
    No exige una fila concreta: el generador puede colocar primero un título.
    """
    for fila in ws.iter_rows(min_row=1, max_row=min(ws.max_row, 12)):
        for celda in fila:
            if celda.value != CABECERAS_CATALOGO[0]:
                continue
            inicio = celda.column - 1
            columnas = {}
            for offset, cabecera in enumerate(CABECERAS_CATALOGO):
                indice = inicio + offset
                if indice >= len(fila) or fila[indice].value != cabecera:
                    break
                columnas[cabecera] = fila[indice].column
            else:
                return celda.row, columnas
    return None


def test_libro_tiene_once_hojas_incluido_catalogo(tmp_path):
    wb = _libro_catalogo(tmp_path, "libro_c4_hojas.xlsx")
    assert len(wb.sheetnames) == 11, "El libro por ejercicio debe tener 11 hojas"
    assert CATALOGO in wb.sheetnames, "Falta la hoja 'Catálogo de instituciones'"


def test_catalogo_tiene_siete_cabeceras_exactas(tmp_path):
    wb = _libro_catalogo(tmp_path, "libro_c4_cabeceras.xlsx")
    ws = wb[CATALOGO]
    encontradas = _cabeceras_catalogo(ws)
    assert encontradas is not None, (
        "La hoja 'Catálogo de instituciones' debe tener, en una misma fila y en orden, "
        "las siete cabeceras exactas: " + ", ".join(CABECERAS_CATALOGO)
    )
    fila, columnas = encontradas
    # "Siete cabeceras exactas" también implica que no hay columnas extra después.
    assert all(
        ws.cell(fila, c).value is None
        for c in range(columnas["Notas"] + 1, ws.max_column + 1)
    ), "El catálogo no debe tener cabeceras adicionales a las siete acordadas"


def test_catalogo_marca_datos_no_verificados_con_marcador_literal(tmp_path):
    wb = _libro_catalogo(tmp_path, "libro_c4_marcadores.xlsx")
    ws = wb[CATALOGO]
    encontradas = _cabeceras_catalogo(ws)
    assert encontradas is not None, "Faltan las cabeceras del catálogo"
    fila, columnas = encontradas
    filas = range(fila + 1, ws.max_row + 1)

    con_marcador = {
        nombre
        for nombre in CAMPOS_NO_CONFIRMADOS
        if any(ws.cell(r, columnas[nombre]).value == MARCADOR_PENDIENTE for r in filas)
    }
    assert "RFC de la entidad" in con_marcador, (
        f"El RFC no verificado debe escribirse literalmente como '{MARCADOR_PENDIENTE}'"
    )
    assert len(con_marcador) >= 2, (
        f"Al menos dos campos no confirmados deben usar el marcador literal "
        f"'{MARCADOR_PENDIENTE}'"
    )

    # No se inventa ningún RFC: ningún valor del catálogo puede parecer uno.
    for r in filas:
        valor = ws.cell(r, columnas["RFC de la entidad"]).value
        if valor is None or valor == MARCADOR_PENDIENTE:
            continue
        assert not re.fullmatch(
            r"[A-ZÑ&]{3,4}\d{6}[A-Z0-9]{3}", str(valor).strip(), re.IGNORECASE
        ), "No se debe inventar un RFC en el catálogo"


def test_catalogo_nota_nu_requiere_verificacion_sin_automatizar(tmp_path):
    wb = _libro_catalogo(tmp_path, "libro_c4_nu.xlsx")
    ws = wb[CATALOGO]
    encontradas = _cabeceras_catalogo(ws)
    assert encontradas is not None, "Faltan las cabeceras del catálogo"
    fila, columnas = encontradas
    col_marca = columnas["Marca"]
    col_notas = columnas["Notas"]

    filas_nu = [
        r for r in range(fila + 1, ws.max_row + 1)
        if re.search(r"\bnu\b", str(ws.cell(r, col_marca).value or ""), re.IGNORECASE)
    ]
    assert filas_nu, "El catálogo debe incluir la fila etiquetada como Nu"

    notas = " ".join(str(ws.cell(r, col_notas).value or "") for r in filas_nu)
    normalizado = _sin_acentos(notas).lower()
    assert re.search(r"requiere\s+verific", normalizado), (
        "La nota de Nu debe indicar 'requiere verificación' (sin fuente oficial confirmada)"
    )
    assert "agosto" in normalizado and "2026" in normalizado, (
        "La nota de Nu debe registrar la fecha reportada del cambio"
    )

    # Sin lógica que altere el régimen: la fila de Nu es texto plano, no fórmula.
    for r in filas_nu:
        for c in range(1, ws.max_column + 1):
            valor = ws.cell(r, c).value
            assert not (isinstance(valor, str) and valor.startswith("=")), (
                "La fila de Nu no debe contener fórmulas que automaticen el cambio de régimen"
            )
        assert any(
            ws.cell(r, columnas[nombre]).value == MARCADOR_PENDIENTE
            for nombre in CAMPOS_NO_CONFIRMADOS
        ), "Los datos no confirmados de Nu deben quedar como marcador, no como valor inventado"


# --- C6: verificador a 15 hojas y estructura del catálogo -------------------
# El verificador solo audita estructura: no dictamina reglas ni exención, no
# calcula el excedente, no automatiza Nu y no compara con valores de constancias.


def _libro_para_verificar(tmp_path, nombre, mutar=None):
    salida = tmp_path / nombre
    bw.main(["--year", "2025", "--out", str(salida)])
    if mutar is not None:
        wb = load_workbook(salida)
        mutar(wb)
        wb.save(salida)
    return salida


def _verificar(salida, monkeypatch, capsys):
    monkeypatch.setattr(verify, "LIBRO", salida)
    codigo = verify.main()
    return codigo, capsys.readouterr().out


def test_verificador_espera_once_hojas_por_ejercicio_incluido_catalogo():
    assert len(verify.ESPERADAS) == 15  # libro histórico de 15 hojas
    for anio in (2025, 2026):
        esperadas = verify.ESPERADAS_POR_ANIO[anio]
        otro = 2026 if anio == 2025 else 2025
        assert len(esperadas) == 11
        assert CATALOGO in esperadas
        assert f"Parámetros fiscales {anio}" in esperadas
        assert f"Parámetros fiscales {otro}" not in esperadas


def test_verificador_acepta_libro_generado_desde_csv_ejemplo(tmp_path, monkeypatch, capsys):
    salida = _libro_para_verificar(tmp_path, "libro_c6_ok.xlsx")
    codigo, salida_consola = _verificar(salida, monkeypatch, capsys)
    assert codigo == 0
    assert "Hojas: 11" in salida_consola
    assert "OK" in salida_consola


def test_verificador_rechaza_catalogo_ausente(tmp_path, monkeypatch, capsys):
    def mutar(wb):
        del wb[CATALOGO]

    salida = _libro_para_verificar(tmp_path, "libro_c6_sin_catalogo.xlsx", mutar)
    codigo, salida_consola = _verificar(salida, monkeypatch, capsys)
    assert codigo == 1
    assert CATALOGO in salida_consola


def test_verificador_rechaza_cabeceras_del_catalogo_incorrectas(tmp_path, monkeypatch, capsys):
    def mutar(wb):
        ws = wb[CATALOGO]
        ws["D4"] = "RFC inventado"
        ws["H4"] = "Columna extra"

    salida = _libro_para_verificar(tmp_path, "libro_c6_cabeceras.xlsx", mutar)
    codigo, salida_consola = _verificar(salida, monkeypatch, capsys)
    assert codigo == 1
    assert "cabeceras" in salida_consola.lower()


def test_verificador_rechaza_marcador_pendiente_ausente(tmp_path, monkeypatch, capsys):
    def mutar(wb):
        ws = wb[CATALOGO]
        for fila in range(5, ws.max_row + 1):
            for col in range(1, 8):
                celda = ws.cell(fila, col)
                if celda.value == MARCADOR_PENDIENTE:
                    celda.value = None

    salida = _libro_para_verificar(tmp_path, "libro_c6_marcador.xlsx", mutar)
    codigo, salida_consola = _verificar(salida, monkeypatch, capsys)
    assert codigo == 1
    assert MARCADOR_PENDIENTE in salida_consola


def test_verificador_rechaza_nota_nu_sin_requiere_verificacion(tmp_path, monkeypatch, capsys):
    def mutar(wb):
        ws = wb[CATALOGO]
        for fila in range(5, ws.max_row + 1):
            celda = ws.cell(fila, 7)
            if isinstance(celda.value, str):
                celda.value = celda.value.replace("requiere verificación", "verificado")

    salida = _libro_para_verificar(tmp_path, "libro_c6_nota.xlsx", mutar)
    codigo, salida_consola = _verificar(salida, monkeypatch, capsys)
    assert codigo == 1
    assert "requiere verificación" in salida_consola


def test_verificador_exige_nota_catalogo_en_texto_plano(tmp_path, monkeypatch, capsys):
    def mutar(wb):
        wb[CATALOGO]["G5"] = '="requiere verificación con fuente oficial"'

    salida = _libro_para_verificar(tmp_path, "libro_c6_nota_formula.xlsx", mutar)
    codigo, salida_consola = _verificar(salida, monkeypatch, capsys)
    assert codigo == 1
    assert "texto plano" in salida_consola


# --- D1: libros separados por ejercicio (TDD en rojo) ----------------------
# El valor por defecto genera ambos libros; --year 2025|2026 genera uno solo.
# Ninguna prueba escribe datos sensibles: todas parten del CSV de ejemplo o
# de CSV ficticios creados en tmp_path.


def test_parse_args_year_por_defecto_genera_ambos():
    assert bw.parse_args([]).year == "both"
    assert bw.parse_args(["--year", "2025"]).year == 2025
    assert bw.parse_args(["--year", "2026"]).year == 2026
    with pytest.raises(SystemExit) as exc:
        bw.parse_args(["--year", "2027"])
    assert exc.value.code == 2


def test_help_documenta_year_y_los_dos_libros(capsys):
    with pytest.raises(SystemExit) as exc:
        bw.parse_args(["--help"])
    assert exc.value.code == 0
    ayuda = capsys.readouterr().out
    assert "--year" in ayuda
    assert "2025" in ayuda and "2026" in ayuda
    assert "ambos" in ayuda.lower() or "both" in ayuda.lower()


def test_rutas_publicables_por_ejercicio():
    assert bw.rutas_salida("both", bw.OUT)[2025].name == "plantilla_2025.xlsx"
    assert bw.rutas_salida("both", bw.OUT)[2026].name == "plantilla_2026.xlsx"
    base = ROOT / "salidas" / "libro.xlsx"
    rutas = bw.rutas_salida("both", base)
    assert rutas[2025] == ROOT / "salidas" / "libro_2025.xlsx"
    assert rutas[2026] == ROOT / "salidas" / "libro_2026.xlsx"
    assert bw.rutas_salida(2025, base)[2025] == base


def _libro_del_ejercicio(tmp_path, anio):
    salida = tmp_path / f"libro_{anio}.xlsx"
    bw.main(["--year", str(anio), "--out", str(salida)])
    return salida, load_workbook(salida)


def test_libro_2025_tiene_once_hojas_y_solo_sus_parametros(tmp_path):
    salida, wb = _libro_del_ejercicio(tmp_path, 2025)
    assert salida.exists()
    assert len(wb.sheetnames) == 11
    for hoja in ("Inicio y guía", "Matriz jurídica y criterios",
                 "Parámetros fiscales 2025", "Captura de constancias",
                 "Clasificación de inversiones", "Catálogo de instituciones",
                 "2025 RESICO", "2025 Sueldos", "2025 Actividad empresarial",
                 "Comparador de escenarios", "Pruebas y validación"):
        assert hoja in wb.sheetnames
    for hoja in ("Parámetros fiscales 2026", "2026 RESICO", "2026 Sueldos"):
        assert hoja not in wb.sheetnames
    for nombre in ("UMA2025_Anual", "TasaRet2025", "Tarifa2025_LS"):
        assert nombre in wb.defined_names
    for nombre in ("UMA2026_Anual", "TasaRet2026", "Tarifa2026_LS"):
        assert nombre not in wb.defined_names
    assert wb["Parámetros fiscales 2025"]["B9"].value == 0.005
    assert wb["Parámetros fiscales 2025"]["B7"].value == 41273.52
    # La tasa y la UMA de 2026 no se reutilizan en el libro de 2025.
    valores = [celda.value for ws in wb for fila in ws.iter_rows() for celda in fila]
    assert 0.009 not in valores
    assert 42794.64 not in valores


def test_libro_2026_tiene_once_hojas_y_solo_sus_parametros(tmp_path):
    salida, wb = _libro_del_ejercicio(tmp_path, 2026)
    assert salida.exists()
    assert len(wb.sheetnames) == 11
    for hoja in ("Inicio y guía", "Matriz jurídica y criterios",
                 "Parámetros fiscales 2026", "Captura de constancias",
                 "Clasificación de inversiones", "Catálogo de instituciones",
                 "2026 RESICO", "2026 Sueldos", "2026 Actividad empresarial",
                 "Comparador de escenarios", "Pruebas y validación"):
        assert hoja in wb.sheetnames
    for hoja in ("Parámetros fiscales 2025", "2025 RESICO", "2025 Sueldos"):
        assert hoja not in wb.sheetnames
    for nombre in ("UMA2026_Anual", "TasaRet2026", "Tarifa2026_LS"):
        assert nombre in wb.defined_names
    for nombre in ("UMA2025_Anual", "TasaRet2025", "Tarifa2025_LS"):
        assert nombre not in wb.defined_names
    assert wb["Parámetros fiscales 2026"]["B9"].value == 0.009
    assert wb["Parámetros fiscales 2026"]["B7"].value == 42794.64
    # La tasa y la UMA de 2025 no se reutilizan en el libro de 2026.
    valores = [celda.value for ws in wb for fila in ws.iter_rows() for celda in fila]
    assert 0.005 not in valores
    assert 41273.52 not in valores


def test_year_por_defecto_genera_ambos_libros_desde_ejemplo(tmp_path):
    base = tmp_path / "libro.xlsx"
    bw.main(["--out", str(base)])
    rutas = {anio: tmp_path / f"libro_{anio}.xlsx" for anio in (2025, 2026)}
    assert all(ruta.exists() for ruta in rutas.values())
    for anio, ruta in rutas.items():
        wb = load_workbook(ruta)
        assert len(wb.sheetnames) == 11
        captura = wb["Captura de constancias"]
        nombres = [captura[f"C{r}"].value for r in range(5, 35)]
        assert sum(v is not None for v in nombres) == 3
        assert all("Ejemplo ilustrativo" in v for v in nombres if v is not None)
        assert captura["B5"].value == anio


def test_verify_acepta_la_ruta_y_el_ejercicio_de_cada_libro(tmp_path, capsys):
    for anio in (2025, 2026):
        salida, _ = _libro_del_ejercicio(tmp_path, anio)
        assert verify.main([str(salida)]) == 0
        salida_consola = capsys.readouterr().out
        assert f"Ejercicio: {anio}" in salida_consola
        assert "OK" in salida_consola
        otro = 2026 if anio == 2025 else 2025
        assert verify.main([str(salida), "--year", str(otro)]) == 1
        capsys.readouterr()


def test_documentacion_explica_ambos_libros_y_el_flujo_local():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    arquitectura = (ROOT / "docs" / "arquitectura.md").read_text(encoding="utf-8")
    for documento in (readme, arquitectura):
        assert "plantilla_2025.xlsx" in documento
        assert "plantilla_2026.xlsx" in documento
        assert "--year" in documento
    assert "salidas/" in readme


# --- D2: compatibilidad con LibreOffice Calc -------------------------------
# La corrección está en el origen: todas las fórmulas se escriben con los
# nombres completos y entre comillas de las hojas. `--compat libreoffice` se
# conserva como bandera de retrocompatibilidad (no-op): ambos libros tienen
# las mismas fórmulas, parámetros y resultados, y funcionan en Excel y Calc.

REF_CAPTURA_D2 = "'Captura de constancias'!"
REF_CLASIFICACION_D2 = "'Clasificación de inversiones'!"
ALIAS_PROHIBIDOS_D2 = ("Captura!", "Clasificación!")


def _libro_d2(tmp_path, nombre, compat=False):
    salida = tmp_path / nombre
    opciones = (["--year", "2025", "--compat", "libreoffice", "--out", str(salida)]
                if compat else ["--year", "2025", "--out", str(salida)])
    bw.main(opciones)
    return salida, load_workbook(salida)


def test_parse_args_compat_libreoffice():
    assert bw.parse_args([]).compat == "excel"
    assert bw.parse_args(["--compat", "libreoffice"]).compat == "libreoffice"
    with pytest.raises(SystemExit) as exc:
        bw.parse_args(["--compat", "otro"])
    assert exc.value.code == 2


def test_help_documenta_compat_libreoffice(capsys):
    with pytest.raises(SystemExit) as exc:
        bw.parse_args(["--help"])
    assert exc.value.code == 0
    ayuda = capsys.readouterr().out
    assert "--compat" in ayuda
    assert "libreoffice" in ayuda


def test_codigo_generador_sin_alias_acortados():
    fuente = (SCRIPTS / "build_workbook.py").read_text(encoding="utf-8")
    for alias in ALIAS_PROHIBIDOS_D2:
        assert alias not in fuente, f"Queda el alias {alias} en el generador"


def test_formulas_usan_nombres_completos_en_ambos_libros(tmp_path):
    for compat in (False, True):
        _, wb = _libro_d2(tmp_path, f"d2_{'calc' if compat else 'excel'}.xlsx", compat)

        for ws in wb.worksheets:
            for fila in ws.iter_rows():
                for celda in fila:
                    valor = celda.value
                    if isinstance(valor, str) and valor.startswith("="):
                        for alias in ALIAS_PROHIBIDOS_D2:
                            assert alias not in valor, (ws.title, celda.coordinate, valor)

        clasificacion = wb["Clasificación de inversiones"]
        for coord in ("A5", "B5", "C5", "F5", "G5", "H5", "I5", "J5", "K5"):
            assert str(clasificacion[coord].value).startswith("="), coord
        assert REF_CAPTURA_D2 in clasificacion["A5"].value
        assert REF_CAPTURA_D2 in clasificacion["H5"].value
        assert "H5" in clasificacion["I5"].value and "G5" in clasificacion["I5"].value

        for regimen in ("RESICO", "Sueldos", "Actividad empresarial"):
            escenario = wb[f"2025 {regimen}"]
            assert REF_CAPTURA_D2 in escenario["B8"].value
            assert REF_CLASIFICACION_D2 in escenario["B30"].value

        comparador = wb["Comparador de escenarios"]
        for coord in ("B4", "C4", "D4", "E4", "F4", "G4"):
            assert str(comparador[coord].value).startswith("="), coord


def test_compat_libreoffice_es_no_op_y_resultados_identicos(tmp_path):
    _, normal = _libro_d2(tmp_path, "d2_normal.xlsx")
    _, compatible = _libro_d2(tmp_path, "d2_compatible.xlsx", compat=True)

    assert normal.sheetnames == compatible.sheetnames
    for hoja in normal.sheetnames:
        a, b = normal[hoja], compatible[hoja]
        assert (a.max_row, a.max_column) == (b.max_row, b.max_column), hoja
        for fila in a.iter_rows():
            for celda in fila:
                assert celda.value == b[celda.coordinate].value, (hoja, celda.coordinate)
    assert len(compatible.defined_names) == len(normal.defined_names)
    for nombre in ("UMA2025_Anual", "TasaRet2025", "Tarifa2025_LS"):
        assert nombre in compatible.defined_names


def test_verify_acepta_libro_default_y_rechaza_alias_no_resueltos(tmp_path, capsys):
    salida, wb = _libro_d2(tmp_path, "d2_verificar.xlsx")
    assert verify.main([str(salida)]) == 0
    assert "OK" in capsys.readouterr().out
    assert verify.main([str(salida), "--compat", "libreoffice"]) == 0
    assert "OK" in capsys.readouterr().out

    # Reintroducir el alias acortado debe detectarse como regresión.
    ws = wb["Clasificación de inversiones"]
    ws["A5"] = "=Captura!A5"
    wb.save(salida)
    assert verify.main([str(salida), "--compat", "libreoffice"]) == 1
    assert "Captura" in capsys.readouterr().out


def _soffice_d2():
    candidatos = [Path("/Applications/LibreOffice.app/Contents/MacOS/soffice"),
                  Path("/usr/bin/soffice"), Path("/usr/local/bin/soffice")]
    for ruta in candidatos:
        if ruta.is_file():
            return ruta
    encontrado = shutil.which("soffice") or shutil.which("libreoffice")
    return Path(encontrado) if encontrado else None


SOFFICE_D2 = _soffice_d2()


@pytest.mark.skipif(SOFFICE_D2 is None, reason="LibreOffice headless no disponible")
def test_calc_headless_libro_default_sin_name_error(tmp_path):
    """El libro por defecto (sin bandera) debe recalcular bien en Calc."""
    salida, _ = _libro_d2(tmp_path, "d2_headless.xlsx")
    perfil = tmp_path / "perfil_lo"
    salida_recalc = tmp_path / "recalc"
    salida_recalc.mkdir()
    comando = [str(SOFFICE_D2), f"-env:UserInstallation={perfil.resolve().as_uri()}",
               "--headless", "--convert-to", "xlsx:Calc MS Excel 2007 XML",
               "--outdir", str(salida_recalc), str(salida)]
    resultado = subprocess.run(comando, capture_output=True, text=True, timeout=180)
    assert resultado.returncode == 0, resultado.stderr
    recalculado = salida_recalc / salida.name
    assert recalculado.exists(), resultado.stdout + resultado.stderr

    wb = load_workbook(recalculado, data_only=True)
    errores = [
        (ws.title, celda.coordinate, celda.value)
        for ws in wb.worksheets
        for fila in ws.iter_rows()
        for celda in fila
        if isinstance(celda.value, str) and "#NAME?" in celda.value
    ]
    assert not errores, errores[:5]

    clasificacion = wb["Clasificación de inversiones"]
    textos = [clasificacion.cell(fila, 9).value for fila in range(5, 35)]
    assert any(texto in ("Potencialmente exento", "Requiere revisión",
                         "No cumple condición de exención") for texto in textos)
    for hoja in ("2025 RESICO", "2025 Sueldos", "2025 Actividad empresarial",
                 "Comparador de escenarios"):
        ws = wb[hoja]
        coord = "B4" if hoja == "Comparador de escenarios" else "B25"
        assert isinstance(ws[coord].value, (int, float)), (hoja, coord)


def test_readme_explica_mismo_libro_para_excel_y_calc():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "--compat libreoffice" in readme
    assert "LibreOffice Calc" in readme
    assert "Excel" in readme
    assert "plantilla_2025.xlsx" in readme and "plantilla_2026.xlsx" in readme
    assert "_calc.xlsx" not in readme, "Ya no debe haber un archivo distinto para Calc"

if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-q"]))


# --- D3: edición de diseño sin tocar fórmulas (TDD en rojo) ----------------
# Con el generador de D2 las hojas están protegidas con formatColumns/formatRows
# activos (prohíben el formato) y la leyenda no explica qué se puede cambiar.
# Estas pruebas deben fallar en rojo antes de tocar build_workbook.py.


def _libro_d3(tmp_path, nombre, anio=2025, compat=False):
    salida = tmp_path / nombre
    opciones = ["--year", str(anio), "--out", str(salida)]
    if compat:
        opciones += ["--compat", "libreoffice"]
    bw.main(opciones)
    return salida, load_workbook(salida)


def _texto_inicio_d3(wb):
    return " ".join(celda.value for fila in wb["Inicio y guía"].iter_rows()
                    for celda in fila if isinstance(celda.value, str))


def _coord_rango_d3(wb, nombre):
    """Coordenda (sin $) del nombre de rango en la hoja indicada."""
    hoja, coord = next(iter(wb.defined_names[nombre].destinations))
    assert hoja == "Inicio y guía"
    return coord.replace("$", "")


def test_proteccion_permite_formato_de_columnas_y_filas(tmp_path):
    """Se pueden ensanchar columnas y ajustar filas/formato en ambos libros."""
    for anio in (2025, 2026):
        for compat in (False, True):
            _, wb = _libro_d3(tmp_path, f"d3_proteccion_{anio}_{compat}.xlsx",
                              anio=anio, compat=compat)
            for ws in wb.worksheets:
                proteccion = ws.protection
                if proteccion.sheet:
                    # En openpyxl True = prohibido; False = permitido.
                    assert not proteccion.formatColumns, (anio, compat, ws.title,
                                                          "No se pueden ensanchar columnas")
                    assert not proteccion.formatRows, (anio, compat, ws.title,
                                                       "No se pueden ajustar filas")
                    assert not proteccion.formatCells, (anio, compat, ws.title,
                                                        "No se puede ajustar el formato")
                # Si la compatibilidad obligó a desactivar la protección, la
                # leyenda debe advertirlo (se comprueba en la prueba siguiente).


def test_leyenda_inicio_explica_que_se_puede_cambiar(tmp_path):
    """La leyenda dice qué se puede cambiar y qué no se debe editar."""
    for anio in (2025, 2026):
        _, wb = _libro_d3(tmp_path, f"d3_leyenda_{anio}.xlsx", anio=anio)
        texto = _sin_acentos(_texto_inicio_d3(wb)).lower()
        assert "columna" in texto, "La leyenda no menciona el ancho de columnas"
        assert "fila" in texto, "La leyenda no menciona el alto de filas"
        assert "formato" in texto, "La leyenda no explica el ajuste de formato"
        assert "formula" in texto, "La leyenda no identifica las fórmulas"
        assert any(aviso in texto for aviso in
                   ("no edites", "no editar", "no cambies", "no modifiques")), \
            "La leyenda no advierte que las fórmulas no se editan"
        if not all(ws.protection.sheet for ws in wb.worksheets):
            assert "proteccion" in texto, \
                "Sin protección de hoja debe advertirse expresamente en la leyenda"


def test_celdas_de_formula_siguen_bloqueadas_y_captura_editable(tmp_path):
    """Si se conserva la protección, las fórmulas siguen bloqueadas."""
    _, wb = _libro_d3(tmp_path, "d3_celdas.xlsx")
    escenario = wb["2025 Sueldos"]
    captura = wb["Captura de constancias"]
    if escenario.protection.sheet:
        for coord in ("B16", "B25", "B39", "C39"):
            assert escenario[coord].protection.locked, coord
    for coord in ("Q5", "R5", "Z5", "AA5"):
        assert captura[coord].protection.locked, coord
    for coord in ("B5", "C5", "H5", "J5"):
        assert not captura[coord].protection.locked, coord
    # D4: B10 ya no es de captura: lee la celda única de "Inicio y guía".
    assert escenario["B10"].protection.locked, coord
    assert not wb["Inicio y guía"][_coord_rango_d3(wb, "IngresoAnual")].protection.locked


def test_verificador_valida_proteccion_y_leyenda(tmp_path, capsys):
    """El verificador acepta la configuración D3 y detecta regresiones."""
    salida, _ = _libro_d3(tmp_path, "d3_verificar.xlsx")
    assert verify.main([str(salida)]) == 0
    assert "OK" in capsys.readouterr().out

    # Regresión: volver a proteger con formato de columnas/filas prohibido.
    _, wb = _libro_d3(tmp_path, "d3_regresion.xlsx")
    for ws in wb.worksheets:
        ws.protection.sheet = True
        ws.protection.enable()
        ws.protection.formatColumns = True
        ws.protection.formatRows = True
        ws.protection.formatCells = True
    wb.save(salida)
    assert verify.main([str(salida)]) == 1
    assert "formato de columnas" in capsys.readouterr().out

    # Regresión: quitar la leyenda de "Inicio y guía".
    _, wb = _libro_d3(tmp_path, "d3_sin_leyenda.xlsx")
    for fila in wb["Inicio y guía"].iter_rows():
        for celda in fila:
            if isinstance(celda.value, str) and "columna" in _sin_acentos(celda.value).lower():
                celda.value = None
    wb.save(salida)
    assert verify.main([str(salida)]) == 1
    assert "leyenda" in capsys.readouterr().out


# --- D4: celdas únicas de ingreso e interés (TDD en rojo) -------------------
# Un solo lugar de captura por libro: "Inicio y guía". B10 y B7 de los tres
# escenarios son fórmulas que leen esos nombres de rango; B15 sigue calculado.
# Ninguna prueba escribe datos sensibles: se usan los ejemplos del generador.

ANIOS_D4 = (2025, 2026)
REGIMENES_D4 = ("RESICO", "Sueldos", "Actividad empresarial")
NOMBRE_INGRESO_D4 = "IngresoAnual"
NOMBRE_INTERES_D4 = "InteresRealCapturado"


def _libro_d4(tmp_path, anio, nombre):
    salida = tmp_path / nombre
    bw.main(["--year", str(anio), "--out", str(salida)])
    return salida, load_workbook(salida)


def _destino_rango_d4(wb, nombre):
    """Devuelve (hoja, celda) del nombre de rango, sin depender de la versión."""
    hoja, coord = next(iter(wb.defined_names[nombre].destinations))
    return hoja, wb[hoja][coord.replace("$", "")]


def test_d4_nombres_de_rango_apuntan_a_celdas_unicas_editables(tmp_path):
    for anio in ANIOS_D4:
        _, wb = _libro_d4(tmp_path, anio, f"d4_nombres_{anio}.xlsx")
        inicio = wb["Inicio y guía"]
        for nombre, etiqueta in ((NOMBRE_INGRESO_D4, "Ingreso anual de la actividad"),
                                 (NOMBRE_INTERES_D4, "Interés real gravado")):
            assert nombre in wb.defined_names, f"Falta el nombre de rango {nombre} en {anio}"
            hoja, celda = _destino_rango_d4(wb, nombre)
            assert hoja == "Inicio y guía"
            assert isinstance(celda.value, (int, float)) and celda.value > 0
            assert not celda.protection.locked, f"{nombre} debe ser la única celda editable"
            fila = celda.row
            texto = " ".join(str(inicio.cell(fila, c).value or "") for c in range(1, 7))
            assert etiqueta in texto, (anio, nombre, texto)
            assert "Ejemplo ilustrativo" in texto, (anio, nombre, texto)
            assert "reemplazar por datos propios" in texto, (anio, nombre, texto)


def test_d4_b10_y_b7_de_los_tres_escenarios_son_formulas_que_leen_las_celdas_unicas(tmp_path):
    for anio in ANIOS_D4:
        _, wb = _libro_d4(tmp_path, anio, f"d4_referencias_{anio}.xlsx")
        for regimen in REGIMENES_D4:
            ws = wb[f"{anio} {regimen}"]
            assert str(ws["B10"].value).strip() == f"={NOMBRE_INGRESO_D4}", (ws.title, ws["B10"].value)
            assert str(ws["B7"].value).strip() == f"={NOMBRE_INTERES_D4}", (ws.title, ws["B7"].value)
            # B6 y B15 siguen siendo fórmulas: no se pegaron valores calculados.
            assert str(ws["B6"].value).startswith("="), ws.title
            assert str(ws["B15"].value).startswith("="), ws.title
            if ws.protection.sheet:
                for coord in ("B7", "B10", "B15"):
                    assert ws[coord].protection.locked, (ws.title, coord)


def test_d4_el_interes_no_se_duplica_en_los_escenarios(tmp_path):
    for anio in ANIOS_D4:
        _, wb = _libro_d4(tmp_path, anio, f"d4_duplicado_{anio}.xlsx")
        _, celda_interes = _destino_rango_d4(wb, NOMBRE_INTERES_D4)
        for regimen in REGIMENES_D4:
            ws = wb[f"{anio} {regimen}"]
            for coord in ("B6", "B7"):
                valor = ws[coord].value
                assert isinstance(valor, str) and valor.startswith("="), (ws.title, coord)
                assert celda_interes.value not in (
                    c.value for fila in ws.iter_rows() for c in fila
                    if isinstance(c.value, (int, float))), (ws.title, coord)


def test_d4_leyenda_inicio_explica_b15_formula_y_captura_unica(tmp_path):
    for anio in ANIOS_D4:
        _, wb = _libro_d4(tmp_path, anio, f"d4_leyenda_{anio}.xlsx")
        texto = _sin_acentos(_texto_inicio_d3(wb)).lower()
        assert "b15" in texto, "La leyenda no identifica la celda B15"
        assert "celda calculada" in texto or "celda de calculo" in texto, \
            "La leyenda no dice que B15 es celda calculada"
        assert "captura" in texto and "unica" in texto, \
            "La leyenda no indica que la captura se hace en las celdas únicas"
        assert "ingreso anual de la actividad" in texto
        assert "interes real gravado" in texto


@pytest.mark.skipif(SOFFICE_D2 is None, reason="LibreOffice headless no disponible")
def test_d4_cambiar_celda_unica_actualiza_b10_y_b7_en_los_tres_escenarios(tmp_path):
    """Recalculación real: una sola edición mueve ingreso e interés en las 3 hojas."""
    salida, wb = _libro_d4(tmp_path, 2025, "d4_recalc.xlsx")
    _, celda_ingreso = _destino_rango_d4(wb, NOMBRE_INGRESO_D4)
    _, celda_interes = _destino_rango_d4(wb, NOMBRE_INTERES_D4)
    celda_ingreso.value = 640000
    celda_interes.value = 45000
    wb.save(salida)

    perfil = tmp_path / "perfil_lo_d4"
    destino = tmp_path / "recalc_d4"
    destino.mkdir()
    comando = [str(SOFFICE_D2), f"-env:UserInstallation={perfil.resolve().as_uri()}",
               "--headless", "--convert-to", "xlsx:Calc MS Excel 2007 XML",
               "--outdir", str(destino), str(salida)]
    resultado = subprocess.run(comando, capture_output=True, text=True, timeout=180)
    assert resultado.returncode == 0, resultado.stderr
    recalculado = destino / salida.name
    assert recalculado.exists()
    wb_calc = load_workbook(recalculado, data_only=True)

    for regimen in REGIMENES_D4:
        ws = wb_calc[f"2025 {regimen}"]
        assert ws["B10"].value == pytest.approx(640000), (ws.title, ws["B10"].value)
        assert ws["B7"].value == pytest.approx(45000), (ws.title, ws["B7"].value)
        assert ws["B6"].value == pytest.approx(45000), (ws.title, ws["B6"].value)

    # La lógica fiscal no cambió: RESICO aplica su tasa solo al ingreso propio
    # (640,000 → 1.5 %), y los intereses siguen por la tarifa del Art. 152,
    # nunca por la tasa RESICO (1.5 % sobre 45,000 sería 675.00).
    resico = wb_calc["2025 RESICO"]
    assert resico["B39"].value == pytest.approx(9600.00)
    assert isinstance(resico["C39"].value, (int, float))
    assert resico["C39"].value > 0
    assert resico["C39"].value != pytest.approx(round(45000 * 0.0150, 2))
    formula_interes = load_workbook(salida)["2025 RESICO"]["C39"].value
    assert all(ref in formula_interes for ref in ("C36", "C37", "C38")), formula_interes


def test_d4_verificador_exige_las_celdas_unicas_y_rechaza_valores_fijos(tmp_path, monkeypatch, capsys):
    salida = tmp_path / "d4_verificar.xlsx"
    bw.main(["--year", "2025", "--out", str(salida)])
    assert verify.main([str(salida)]) == 0
    capsys.readouterr()

    wb = load_workbook(salida)
    wb["2025 Sueldos"]["B10"] = 500000
    wb["2025 Actividad empresarial"]["B7"] = 30000
    wb.save(salida)
    assert verify.main([str(salida)]) == 1
    errores = capsys.readouterr().out
    assert "IngresoAnual" in errores and "InteresRealCapturado" in errores


def test_d4_verificador_rechaza_nombres_ausentes_y_leyenda_incompleta(tmp_path, monkeypatch, capsys):
    salida = tmp_path / "d4_verificar_regresion.xlsx"
    bw.main(["--year", "2026", "--out", str(salida)])

    wb = load_workbook(salida)
    del wb.defined_names[NOMBRE_INGRESO_D4]
    wb.save(salida)
    assert verify.main([str(salida)]) == 1
    assert "IngresoAnual" in capsys.readouterr().out

    _, wb = _libro_d4(tmp_path, 2026, "d4_verificar_leyenda.xlsx")
    for fila in wb["Inicio y guía"].iter_rows():
        for celda in fila:
            valor = celda.value
            if isinstance(valor, str) and "b15" in _sin_acentos(valor).lower():
                celda.value = "Captura libre en cada escenario"
    wb.save(salida)
    assert verify.main([str(salida)]) == 1
    assert "b15" in capsys.readouterr().out.lower()


# --- D5: catálogo de entidades desde XML (solo en libros locales) ----------
# Todos los datos de estas pruebas son ficticios y se crean en tmp_path:
# ningún RFC ni razón social de una constancia real se escribe en el repo.

RFC_FICTICIO_D5 = "EMU810101ABC"
ENTIDAD_FICTICIA_D5 = "Entidad Ficticia De Prueba"
RFC_CONTRIBUYENTE_D5 = "CONTRIBUYENTE987"
MARCA_FICTICIA_D5 = "Institución Ficticia De Prueba"
CAMPO_ENTIDAD = "entidad"
CAMPO_RFC = "rfc"
CAMPO_DESDE = "desde"
CAMPO_HASTA = "hasta"


def _xml_constancia_d5(path, *, con_emisor=True, con_periodo=True, rfc=RFC_FICTICIO_D5,
                       entidad=ENTIDAD_FICTICIA_D5):
    """Constancia de retenciones sintética, con el namespace del SAT."""
    emisor = (
        f'<cfdi:Emisor RfcE="{rfc}" NomDenRazSocE="{entidad}" RegimenFiscalE="601"/>'
        if con_emisor else '<cfdi:Emisor RegimenFiscalE="601"/>'
    )
    periodo = ('<cfdi:Periodo Ejercicio="2024" MesIni="03" MesFin="11"/>'
               if con_periodo else "")
    path.write_text(
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<cfdi:Retenciones xmlns:cfdi="http://www.sat.gob.mx/esquemas/retencionpago/2" Version="2.0">'
        + emisor
        + f'<cfdi:Receptor RfcR="{RFC_CONTRIBUYENTE_D5}" NacionalidadR="Nacional"/>'
        + periodo
        + '</cfdi:Retenciones>',
        encoding="utf-8",
    )
    return path


def _csv_d5(tmp_path, filas):
    return _comparativa(tmp_path, filas)


def _libro_local_d5(tmp_path, nombre, filas=None):
    if filas is None:
        filas = [
            (f"{MARCA_FICTICIA_D5},SOFIPO,Inversión SOFIPO,FUENTE FICTICIA,"
             "1000.25,600.5,399.75,1000.25,0,0,0,10000.5,constancia_prueba.xml"),
            ("NU de prueba,SOFIPO,Inversión SOFIPO,FUENTE FICTICIA,"
             "1000.25,600.5,399.75,1000.25,0,0,0,10000.5,constancia_nu_prueba.xml"),
        ]
    ruta = _csv_d5(tmp_path, filas)
    _xml_constancia_d5(tmp_path / "constancia_prueba.xml")
    _xml_constancia_d5(tmp_path / "constancia_nu_prueba.xml",
                       rfc="EMU010101XYZ", entidad="Entidad NU De Prueba")
    salida = tmp_path / nombre
    bw.main(["--year", "2025", "--data", str(ruta), "--out", str(salida)])
    return salida


def _texto_catalogo(wb):
    ws = wb[CATALOGO]
    return " ".join(str(celda.value or "") for fila in ws.iter_rows() for celda in fila)


def test_d5_extrae_rfc_y_entidad_del_elemento_emisor(tmp_path):
    ruta = _xml_constancia_d5(tmp_path / "constancia.xml")
    extraido = bw.extraer_entidad_xml(ruta)

    assert extraido[CAMPO_ENTIDAD] == ENTIDAD_FICTICIA_D5
    assert extraido[CAMPO_RFC] == RFC_FICTICIO_D5
    assert extraido[CAMPO_DESDE] == "2024-03"
    assert extraido[CAMPO_HASTA] == "2024-11"
    # El RFC es de la entidad pagadora, nunca del contribuyente.
    assert RFC_CONTRIBUYENTE_D5 not in str(extraido)


def test_d5_dato_ausente_o_xml_invalido_es_marcador_literal(tmp_path):
    sin_datos = _xml_constancia_d5(tmp_path / "sin_datos.xml",
                                   con_emisor=False, con_periodo=False)
    extraido = bw.extraer_entidad_xml(sin_datos)
    assert all(extraido[c] == MARCADOR_PENDIENTE
               for c in (CAMPO_ENTIDAD, CAMPO_RFC, CAMPO_DESDE, CAMPO_HASTA))

    incompleto = _xml_constancia_d5(tmp_path / "incompleto.xml", rfc="   ")
    parcial = bw.extraer_entidad_xml(incompleto)
    assert parcial[CAMPO_RFC] == MARCADOR_PENDIENTE
    assert parcial[CAMPO_ENTIDAD] == ENTIDAD_FICTICIA_D5

    invalido = tmp_path / "invalido.xml"
    invalido.write_text("<no cerrado", encoding="utf-8")
    assert all(bw.extraer_entidad_xml(invalido)[c] == MARCADOR_PENDIENTE
               for c in (CAMPO_ENTIDAD, CAMPO_RFC, CAMPO_DESDE, CAMPO_HASTA))


def test_d5_catalogo_local_incluye_entidad_y_rfc_y_publico_no(tmp_path):
    publico_path = tmp_path / "publico_d5.xlsx"
    bw.main(["--year", "2025", "--out", str(publico_path)])
    publico = load_workbook(publico_path)
    texto_publico = _texto_catalogo(publico)
    assert RFC_FICTICIO_D5 not in texto_publico
    assert ENTIDAD_FICTICIA_D5 not in texto_publico
    assert MARCADOR_PENDIENTE in texto_publico

    local_path = _libro_local_d5(tmp_path, "local_d5.xlsx")
    texto_local = _texto_catalogo(load_workbook(local_path))
    assert ENTIDAD_FICTICIA_D5 in texto_local
    assert RFC_FICTICIO_D5 in texto_local
    assert MARCADOR_PENDIENTE in texto_local  # dato no confirmado: nota de Nu
    assert "6 de agosto de 2026" in texto_local
    assert "requiere verificación con fuente oficial" in texto_local


def test_d5_marca_tipo_y_periodo_quedan_en_columnas_separadas(tmp_path):
    local = load_workbook(_libro_local_d5(tmp_path, "columnas_d5.xlsx"))
    ws = local[CATALOGO]
    _, columnas = _cabeceras_catalogo(ws)
    filas = [
        r for r in range(5, ws.max_row + 1)
        if ws.cell(r, columnas["Marca"]).value == MARCA_FICTICIA_D5
    ]
    assert len(filas) == 1
    fila = filas[0]
    assert ws.cell(fila, columnas["Tipo"]).value == "SOFIPO"
    assert ws.cell(fila, columnas["Entidad legal"]).value == ENTIDAD_FICTICIA_D5
    assert ws.cell(fila, columnas["RFC de la entidad"]).value == RFC_FICTICIO_D5
    assert ws.cell(fila, columnas["Vigencia desde"]).value == "2024-03"
    assert ws.cell(fila, columnas["Vigencia hasta"]).value == "2024-11"
    # La marca no decide el régimen: el catálogo es solo referencia.
    for fila_ws in range(5, ws.max_row + 1):
        for col in range(1, 8):
            valor = ws.cell(fila_ws, col).value
            assert not (isinstance(valor, str) and valor.startswith("="))


def test_d5_libro_publico_no_lee_los_xml_de_constancias(tmp_path, monkeypatch):
    def prohibido(*args, **kwargs):
        raise AssertionError("El libro público no debe leer XML de constancias reales")

    monkeypatch.setattr(bw, "extraer_entidad_xml", prohibido)
    salida = tmp_path / "publico_sin_xml.xlsx"
    bw.main(["--year", "2025", "--out", str(salida)])
    assert MARCADOR_PENDIENTE in _texto_catalogo(load_workbook(salida))


def test_d5_no_cambia_la_logica_fiscal_entre_libro_publico_y_local(tmp_path):
    publico = tmp_path / "publico_logic.xlsx"
    bw.main(["--year", "2025", "--out", str(publico)])
    local = _libro_local_d5(tmp_path, "local_logic.xlsx")
    pub, loc = load_workbook(publico), load_workbook(local)
    for hoja in ("2025 RESICO", "2025 Sueldos", "2025 Actividad empresarial"):
        for coord in ("B6", "B7", "B10", "B15", "B25", "B39", "C39"):
            assert pub[hoja][coord].value == loc[hoja][coord].value, (hoja, coord)
    assert pub["Parámetros fiscales 2025"]["B9"].value == loc["Parámetros fiscales 2025"]["B9"].value
    assert pub["Parámetros fiscales 2025"]["B19"].value == loc["Parámetros fiscales 2025"]["B19"].value


def test_d5_verificador_acepta_catalogo_local_y_rechaza_formulas(tmp_path, monkeypatch, capsys):
    salida = _libro_local_d5(tmp_path, "local_verify_d5.xlsx")
    monkeypatch.setattr(verify, "LIBRO", salida)
    assert verify.main() == 0
    capsys.readouterr()

    wb = load_workbook(salida)
    wb[CATALOGO]["C5"] = "=1+1"
    wb.save(salida)
    assert verify.main() == 1
    assert "fórmula" in capsys.readouterr().out.lower()


# --- D6: declaraciones, CFDI y deducibles de RESICO 2025 (TDD en rojo) -----
# Todos los datos de estas pruebas son ficticios y se crean en tmp_path. No se
# escribe ningún valor, RFC, monto ni nombre real en tests ni en el repositorio.

MESES_D6 = (
    ("41_mayo", 5), ("42_junio", 6), ("43_julio", 7), ("44_agosto", 8),
    ("45_septiembre", 9), ("46_octubre", 10), ("47_noviembre", 11),
    ("48_diciembre", 12),
)
INGRESO_FICTICIO_D6 = 10000.0
ISR_FICTICIO_D6 = 110.0
ISR_FICTICIO_EXTRA_D6 = 125.0
CFDI_FICTICIO_D6 = 10450.0
DEDUCIBLE_FICTICIO_D6 = 2000.0


def _texto_declaracion_d6():
    """Texto sintético con la misma estructura de una declaración RESICO."""
    return "\n".join([
        "Declaración Provisional o Definitiva de Impuestos Federales",
        "ISR simplificado de confianza. Personas físicas",
        "TOTAL DE INGRESOS EFECTIVAMENTE",
        "COBRADOS",
        str(INGRESO_FICTICIO_D6),
        "ISR RETENIDO POR PERSONAS FÍSICAS",
        "1.10%",
        f"Cantidad a pagar: {ISR_FICTICIO_D6}",
        "ISR RETENIDO",
    ])


def _xml_total_d6(ruta, total):
    ruta.write_text(
        '<cfdi:Comprobante xmlns:cfdi="http://www.sat.gob.mx/cfd/4" '
        f'Total="{total}" SubTotal="{total}" Moneda="MXN" Version="4.0"/>',
        encoding="utf-8",
    )
    return ruta


def _fuentes_d6(tmp_path, meses=MESES_D6, *, con_cfdi=True, con_deducibles=True):
    """Crea la estructura local de entradas, sin tocar los datos reales."""
    base = tmp_path / "entradas"
    constancias = base / "constancias" / "2025"
    constancias.mkdir(parents=True)
    csv = constancias / "comparativa.csv"
    csv.write_text(CABECERA_COMPARATIVA + "\n" + "\n".join([
        "Entidad ficticia D6,SOFIPO,Inversión SOFIPO,FUENTE FICTICIA,"
        "1000.25,600.5,399.75,1000.25,0,0,0,10000.5,ejemplo.xml",
    ]) + "\n", encoding="utf-8")
    for codigo, _ in meses:
        carpeta = base / "declaraciones" / "2025" / codigo
        carpeta.mkdir(parents=True, exist_ok=True)
        (carpeta / "declaracion.pdf").write_bytes(b"%PDF-1.4 ficticio")
    if con_cfdi:
        carpeta = base / "cfdi" / "2025"
        carpeta.mkdir(parents=True, exist_ok=True)
        _xml_total_d6(carpeta / "factura.xml", CFDI_FICTICIO_D6)
    if con_deducibles:
        carpeta = base / "deducibles" / "2025"
        carpeta.mkdir(parents=True, exist_ok=True)
        _xml_total_d6(carpeta / "deducible.xml", DEDUCIBLE_FICTICIO_D6)
    return csv, base


def _parchear_pdf_d6(monkeypatch, base, meses=MESES_D6):
    codigos = {codigo for codigo, _ in meses}

    def falso(path):
        if Path(path).parent.name not in codigos:
            return ""
        return _texto_declaracion_d6()

    monkeypatch.setattr(bw, "extraer_texto_pdf", falso)


def _libro_local_d6(tmp_path, monkeypatch, nombre="local_d6.xlsx", meses=MESES_D6):
    csv, base = _fuentes_d6(tmp_path, meses)
    _parchear_pdf_d6(monkeypatch, base, meses)
    salida = tmp_path / nombre
    bw.main(["--year", "2025", "--data", str(csv), "--out", str(salida)])
    return salida, load_workbook(salida)


def test_d6_gitignore_cubre_las_tres_carpetas_sin_duplicarlas():
    lineas = [
        linea.strip()
        for linea in (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
        if linea.strip() and not linea.lstrip().startswith("#")
    ]
    for carpeta in ("entradas/declaraciones/", "entradas/cfdi/", "entradas/deducibles/"):
        assert lineas.count(carpeta) == 1, f"{carpeta} debe aparecer una sola vez"


def test_d6_parsea_ingreso_e_isr_de_la_declaracion():
    extraido = bw.parsear_declaracion(_texto_declaracion_d6())
    assert extraido["confiable"] is True
    assert extraido["ingreso"] == pytest.approx(INGRESO_FICTICIO_D6)
    assert extraido["isr"] == pytest.approx(ISR_FICTICIO_D6)
    # Sin la tabla de determinación no se inventa dato: queda marcado.
    assert bw.parsear_declaracion("acuse sin tabla de determinación")["confiable"] is False


def test_d6_consolida_solo_meses_confiables_y_marca_faltantes():
    meses = MESES_D6[:-1]
    texto = _texto_declaracion_d6()
    resultados = [bw.parsear_declaracion(texto) for _ in meses] + [
        bw.parsear_declaracion("sin determinación")
    ]
    assert sum(r["confiable"] for r in resultados) == len(meses)
    assert bw.consolidar_declaraciones(resultados)["confiable"] is False
    assert bw.consolidar_declaraciones(resultados)["ingreso_anual"] is None


def test_d6_libro_local_toma_el_ingreso_de_declaraciones(tmp_path, monkeypatch):
    salida, wb = _libro_local_d6(tmp_path, monkeypatch)
    _, celda = _destino_rango_d4(wb, NOMBRE_INGRESO_D4)
    assert celda.value == pytest.approx(INGRESO_FICTICIO_D6 * len(MESES_D6))
    texto = " ".join(str(wb["Inicio y guía"].cell(celda.row, c).value or "")
                     for c in range(1, 7))
    assert "declaraciones" in _sin_acentos(texto).lower()
    assert "reemplazar por datos propios" in texto


def test_d6_resico_no_resta_deducibles(tmp_path, monkeypatch):
    _, wb = _libro_local_d6(tmp_path, monkeypatch)
    resico = wb["2025 RESICO"]
    assert str(resico["B10"].value).strip() == f"={NOMBRE_INGRESO_D4}"
    assert str(resico["B15"].value).startswith('=IF(B5="RESICO",B10,')
    assert resico["B11"].value == 0
    for fila in resico.iter_rows():
        for celda in fila:
            valor = celda.value
            if isinstance(valor, str) and valor.startswith("=") and "B11" in valor:
                assert celda.coordinate == "B15", (celda.coordinate, valor)
    texto = " ".join(str(c.value or "") for fila in resico.iter_rows() for c in fila)
    assert "113-E" in texto and "sin deducciones" in texto.lower()


def test_d6_deducibles_solo_en_sueldos_y_actividad_con_limite(tmp_path, monkeypatch):
    _, wb = _libro_local_d6(tmp_path, monkeypatch)
    limite = 0.15 * (INGRESO_FICTICIO_D6 * len(MESES_D6))
    for regimen in ("Sueldos", "Actividad empresarial"):
        ws = wb[f"2025 {regimen}"]
        assert ws["B11"].value == pytest.approx(min(DEDUCIBLE_FICTICIO_D6, limite))
        formulas = " ".join(str(c.value or "") for fila in ws.iter_rows()
                            for c in fila if isinstance(c.value, str)
                            and c.value.startswith("="))
        assert "MIN(5*UMA2025_Anual,15%*IngresoAnual)" in formulas.replace(" ", "")
    assert wb["2025 RESICO"]["B11"].value == 0


def test_d6_cfdi_es_control_informativo_y_no_sustituye_lo_declarado(tmp_path, monkeypatch):
    _, wb = _libro_local_d6(tmp_path, monkeypatch)
    _, celda = _destino_rango_d4(wb, NOMBRE_INGRESO_D4)
    assert celda.value == pytest.approx(INGRESO_FICTICIO_D6 * len(MESES_D6))
    texto = " ".join(str(c.value or "") for fila in wb["Pruebas y validación"].iter_rows()
                     for c in fila)
    assert "CFDI" in texto and "control informativo" in texto
    assert "declarado" in texto.lower()


def test_d6_decision_anual_queda_como_criterio_sujeto_a_validacion(tmp_path, monkeypatch):
    _, wb = _libro_local_d6(tmp_path, monkeypatch)
    texto = " ".join(str(c.value or "") for fila in wb["Inicio y guía"].iter_rows()
                     for c in fila)
    normal = _sin_acentos(texto).lower()
    assert "criterio sujeto a validacion" in normal
    assert "3.13.8" in normal and "capitulo vi" in normal
    assert "h1" in normal


def test_d6_sin_mes_deja_el_supuesto_ilustrativo(tmp_path, monkeypatch):
    _, wb = _libro_local_d6(tmp_path, monkeypatch, nombre="parcial_d6.xlsx",
                            meses=MESES_D6[:-1])
    _, celda = _destino_rango_d4(wb, NOMBRE_INGRESO_D4)
    assert celda.value == bw.EJEMPLO_INGRESO_ANUAL
    texto = " ".join(str(wb["Inicio y guía"].cell(celda.row, c).value or "")
                     for c in range(1, 7))
    assert "ilustrativo" in _sin_acentos(texto).lower()


def test_d6_libro_publico_no_lee_fuentes_locales(tmp_path, monkeypatch):
    def prohibido(*args, **kwargs):
        raise AssertionError("El libro público no debe leer declaraciones reales")

    monkeypatch.setattr(bw, "extraer_texto_pdf", prohibido)
    monkeypatch.setattr(bw, "leer_cfdi", prohibido)
    monkeypatch.setattr(bw, "leer_deducibles", prohibido)
    salida = tmp_path / "publico_d6.xlsx"
    bw.main(["--year", "2025", "--out", str(salida)])
    wb = load_workbook(salida)
    _, celda = _destino_rango_d4(wb, NOMBRE_INGRESO_D4)
    assert celda.value == bw.EJEMPLO_INGRESO_ANUAL
    assert "Ejemplo ilustrativo" in str(wb["Inicio y guía"].cell(celda.row, 3).value)


def test_d6_verificador_rechaza_resta_de_deducibles_en_resico(tmp_path, capsys):
    salida = tmp_path / "d6_verificar.xlsx"
    bw.main(["--year", "2025", "--out", str(salida)])
    assert verify.main([str(salida)]) == 0
    capsys.readouterr()

    wb = load_workbook(salida)
    wb["2025 RESICO"]["B11"] = 1000
    wb.save(salida)
    assert verify.main([str(salida)]) == 1
    errores = capsys.readouterr().out.lower()
    assert "resico" in errores and "deducc" in errores


def test_d6_verificador_exige_decision_anual_pendiente(tmp_path, capsys):
    salida = tmp_path / "d6_decision.xlsx"
    bw.main(["--year", "2025", "--out", str(salida)])
    assert verify.main([str(salida)]) == 0
    capsys.readouterr()

    wb = load_workbook(salida)
    for fila in wb["Inicio y guía"].iter_rows():
        for celda in fila:
            if isinstance(celda.value, str) and "3.13.8" in celda.value:
                celda.value = None
    wb.save(salida)
    assert verify.main([str(salida)]) == 1
    assert "anual" in capsys.readouterr().out.lower()


def test_d6_estado_validacion_registra_criterio_y_h1():
    texto = (ROOT / "docs" / "estado_validacion.md").read_text(encoding="utf-8")
    normal = _sin_acentos(texto).lower()
    assert "criterio sujeto a validacion" in normal
    assert "3.13.8" in normal and "capitulo vi" in normal
    assert "h1" in normal
