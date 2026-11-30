# Pruebas

Ejecutar:

```sh
.venv/bin/pytest -q
.venv/bin/python scripts/verify_workbook.py
```

## Casos obligatorios (`tests/casos_prueba.csv`)

| Id | Caso | Resultado esperado |
|---|---|---|
| T01 | Saldo promedio por debajo del límite | Potencialmente exento |
| T02 | Saldo promedio en el límite | Potencialmente exento |
| T03 | Saldo promedio por encima | No cumple condición de exención; interés real gravado íntegro |
| T04 | Retenciones > impuesto | Saldo a favor |
| T05 | Impuesto > retenciones | Saldo a cargo |
| T06 | Ajuste por inflación > intereses | Pérdida del Art. 134 |
| T07 | Solo intereses ≤ $100,000 con retención | Posible pago definitivo (Art. 135-II) |
| T08 | RESICO + intereses | Cálculo independiente; sin tasa RESICO sobre intereses |
| T09 | Cambio de ejercicio | Tasa 0.50 % → 0.90 % y tarifas distintas |

## Verificación del libro
`verify_workbook.py` comprueba: que no haya `#N/A`, `#VALOR` ni referencias rotas; que no existan enlaces externos; que las tasas por ejercicio sean correctas y que las hojas requeridas estén presentes.
