---
name: Test Driven Development
description: Escribe primero los casos de prueba y luego las formulas que los satisfacen
---

## Objetivo
Que los resultados fiscales clave estén protegidos por pruebas antes de generar el libro.

## Ciclo
1. Leer `tests/casos_prueba.csv` y `specs/spec-isr-intereses.md`.
2. Escribir/actualizar `tests/test_calc.py` con los resultados esperados.
3. Ejecutar `pytest`: las pruebas nuevas deben fallar.
4. Implementar la función mínima en `scripts/` para que pasen.
5. Regenerar el libro y ejecutar `scripts/verify_workbook.py`.

## Casos obligatorios
- Saldo promedio por debajo, en el límite y por encima del límite de exención.
- Retenciones mayores que el impuesto (saldo a favor) y caso con saldo a cargo.
- Interés real negativo (pérdida del Art. 134).
- Pago definitivo por ≤ $100,000 con solo intereses.
- RESICO con intereses: cálculo independiente, sin tasa RESICO sobre el interés.
- Cambio de ejercicio 2025 ↔ 2026: tasas y tarifas cambian.

## Regla
No eliminar ni debilitar una prueba para hacerla pasar. Si el resultado esperado cambia, documentar el cambio en `docs/estado_validacion.md`.
