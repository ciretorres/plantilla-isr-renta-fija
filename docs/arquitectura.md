# Arquitectura de los libros por ejercicio

`scripts/build_workbook.py` genera **un libro por ejercicio**: `plantilla/plantilla_2025.xlsx` y `plantilla/plantilla_2026.xlsx`. Cada libro tiene **11 hojas** y solo los parámetros, tasas, tarifas y reglas de ese año. La lógica fiscal y la matriz jurídica sustantiva no cambian: la tasa de retención es 0.50 % en 2025 (LIF 2025 art. 21) y 0.90 % en 2026 (LIF 2026 art. 24), cada una con su fuente propia, sin reutilizar un ejercicio en el otro.

| # | Hoja (en cada libro) | Entradas | Cálculos principales | Salidas |
|---|---|---|---|---|
| 1 | Inicio y guía | — | — | Instrucciones, glosario, leyenda, advertencias y nota de parcialidades del ejercicio |
| 2 | Matriz jurídica y criterios | — | — | Matriz canónica adaptada al ejercicio: tema, disposición, texto clave, URL, riesgo |
| 3 | Parámetros fiscales del ejercicio | — | — | UMA, tasa propia (0.50 % / 0.90 %), tarifa de 11 tramos, RESICO y límites del año |
| 4 | Captura de constancias | Ejercicio (solo el del libro), institución, tipo, instrumento, saldo diario, intereses, retención, documento | Clasificación por fila, faltantes | Datos listos para los escenarios |
| 5 | Clasificación de inversiones | Tipo de institución/instrumento | Elegibilidad, límite con la UMA del ejercicio, comparación | Resultado visible + criterio |
| 6 | Catálogo de instituciones | Referencia de entidad legal + periodo: `Marca`, `Tipo`, `Entidad legal`, `RFC de la entidad`, `Vigencia desde`, `Vigencia hasta`, `Notas` | — | Referencia para clasificar por entidad pagadora + periodo; dato sin verificar = "Pendiente de completar"; sin cálculo ni dictamen automático |
| 7–9 | Escenarios del ejercicio (RESICO, Sueldos, Actividad empresarial) | Supuestos editables y datos de constancias del ejercicio | Sin intereses / con intereses, tarifa del ejercicio, créditos | ISR anual, incremental, saldos |
| 10 | Comparador de escenarios | Resultados de las tres hojas del ejercicio | Diferencias entre regímenes | Tabla comparativa del año + tasa con su fuente |
| 11 | Pruebas y validación | Casos del ejercicio | Resultados esperados vs. obtenidos | Semáforo y notas |

## Flujo de datos

`Parámetros del ejercicio` → `Captura` → `Clasificación` → `Escenarios del ejercicio` → `Comparador` y `Pruebas`.

La hoja 6 "Catálogo de instituciones" participa como **referencia de entidad legal + periodo** en la etapa de `Clasificación`: identifica a la entidad pagadora y su vigencia para clasificar, en lugar de hacerlo por marca comercial. No es fuente de cálculo automático: no calcula ISR, no dictamina exenciones ni cambia la clasificación por sí sola. Los datos no confirmados se marcan "Pendiente de completar" y la nota de Nu queda como "requiere verificación con fuente oficial", sin lógica que altere el régimen.

## Nombres de rango

Cada libro define solo los nombres de su ejercicio: `UMA<_year>_Anual`, `TasaRet<year>`, `Tarifa<year>_LS/LI/CF/PM`, `LimitePagoDefinitivo` y `LimiteNoDeclarar`. Las fórmulas de los escenarios y de la clasificación resuelven contra esos nombres, por lo que los cálculos siguen siendo idénticos a los del libro único anterior.

## Generación y verificación

```sh
.venv/bin/python scripts/build_workbook.py --help
.venv/bin/python scripts/build_workbook.py --year 2025
.venv/bin/python scripts/build_workbook.py --year 2026
.venv/bin/python scripts/build_workbook.py            # ambos (equivalente a --year both)
.venv/bin/python scripts/verify_workbook.py plantilla/plantilla_2025.xlsx
.venv/bin/python scripts/verify_workbook.py plantilla/plantilla_2026.xlsx
```

El valor por defecto (`--year both`) genera los dos libros para no romper los comandos previos. Sin `--data` se usa `entradas/constancias/2025/comparativa.example.csv` (sanitizado y versionado); los libros resultantes están ignorados por Git (Opción B). Con `--data` se lee el CSV local ignorado y la salida se dirige a `salidas/` (también ignorada), tanto con `--year` como con el valor por defecto. `verify_workbook.py` acepta la ruta de cada libro y verifica sus 11 hojas, fórmulas nativas, nombres de rango y parámetros públicos, sin comparar con datos sensibles. No se automatiza ninguna regla marcada "Pendiente de validar".
