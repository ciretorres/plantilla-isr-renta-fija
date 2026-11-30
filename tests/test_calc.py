import csv
from pathlib import Path

import pytest

from calc import (TASA_RETENCION, UMA_ANUAL, clasificar_exencion, interes_real,
                  saldos, tarifa, tasa_resico)

ROOT = Path(__file__).resolve().parents[1]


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


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-q"]))
