import csv
import re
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
    assert Path(datos.data).name == "comparativa.example.csv"
    assert Path(datos.out).name == "plantilla_isr_intereses.xlsx"

    datos = bw.parse_args(["--data", "datos/local.csv", "--out", "salidas/libro.xlsx"])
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
    bw.main(["--data", str(ruta), "--out", str(salida)])

    assert salida.exists()
    wb = load_workbook(salida)
    assert len(wb.sheetnames) == 15, "El libro debe tener 15 hojas"
    assert CATALOGO in wb.sheetnames, "Falta la hoja 'Catálogo de instituciones'"
    captura = wb["Captura de constancias"]
    assert captura["C5"].value == "Institución ejemplo"
    assert captura["J5"].value == 1000.25
    assert captura["H5"].value == 10000.5
    for coord in ("Q5", "R5", "Z5", "AA5"):
        assert str(captura[coord].value).startswith("=")
    for nombre in ("UMA2025_Anual", "UMA2026_Anual", "TasaRet2025",
                   "TasaRet2026", "Tarifa2025_LS", "Tarifa2026_LS"):
        assert nombre in wb.defined_names


# --- P3: verificacion sanitizada, sin datos de constancias -----------------


def test_verificador_no_compara_valores_de_constancias(tmp_path, monkeypatch, capsys):
    ruta = _comparativa(tmp_path, [
        "Institución ficticia de prueba,Banco,Depósito de ahorro,FUENTE DE PRUEBA,"
        "9876.54,5000.25,3876.29,0,5000.25,50,5000.25,76543.21,ejemplo_verify.xml",
    ])
    libro = tmp_path / "libro_verificable.xlsx"
    bw.main(["--data", str(ruta), "--out", str(libro)])
    monkeypatch.setattr(verify, "LIBRO", libro)

    assert verify.main() == 0
    assert "OK" in capsys.readouterr().out


def test_verificador_tolera_celdas_numericas_vacias(tmp_path, monkeypatch):
    ruta = _comparativa(tmp_path, [
        "Institución con datos parciales,Banco,Depósito de ahorro,FUENTE DE PRUEBA,"
        " , , , , , , , ,ejemplo_vacio.xml",
    ])
    libro = tmp_path / "libro_con_vacios.xlsx"
    bw.main(["--data", str(ruta), "--out", str(libro)])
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
    bw.main(["--out", str(salida)])
    captura = load_workbook(salida)["Captura de constancias"]
    nombres = [captura[f"C{r}"].value for r in range(5, 35)]
    assert sum(v is not None for v in nombres) == 3
    assert all("Ejemplo ilustrativo" in v for v in nombres if v is not None)


# --- A3: nota informativa sobre parcialidades (RMF 3.17.3) -----------------


def test_libro_incluye_nota_parcialidades_sin_modificar_calculo(tmp_path):
    salida = tmp_path / "libro_parcialidades.xlsx"
    bw.main(["--out", str(salida)])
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
    bw.main(["--out", str(salida)])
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


def test_libro_tiene_quince_hojas_incluido_catalogo(tmp_path):
    wb = _libro_catalogo(tmp_path, "libro_c4_hojas.xlsx")
    assert len(wb.sheetnames) == 15, "El libro debe tener 15 hojas"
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
    bw.main(["--out", str(salida)])
    if mutar is not None:
        wb = load_workbook(salida)
        mutar(wb)
        wb.save(salida)
    return salida


def _verificar(salida, monkeypatch, capsys):
    monkeypatch.setattr(verify, "LIBRO", salida)
    codigo = verify.main()
    return codigo, capsys.readouterr().out


def test_verificador_espera_quince_hojas_incluido_catalogo():
    assert len(verify.ESPERADAS) == 15
    assert CATALOGO in verify.ESPERADAS


def test_verificador_acepta_libro_generado_desde_csv_ejemplo(tmp_path, monkeypatch, capsys):
    salida = _libro_para_verificar(tmp_path, "libro_c6_ok.xlsx")
    codigo, salida_consola = _verificar(salida, monkeypatch, capsys)
    assert codigo == 0
    assert "Hojas: 15" in salida_consola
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


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-q"]))
