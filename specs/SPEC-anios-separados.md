# Spec Delta: Libros separados por ejercicio

Status: implemented

Módulo: `anios-separados` (ver `specs/capability-map.md`)

## Objective
Generar un libro por ejercicio (2025 y 2026) en vez de un único archivo de 15 hojas, para reducir confusión y evitar mezclar tasas, tarifas y reglas de años distintos.

## Current Behavior
- `scripts/build_workbook.py` genera un solo libro de 15 hojas con parámetros y escenarios de 2025 y 2026 juntos.
- El libro con datos reales se genera en `salidas/`, ignorado por Git.

## New Behavior
1. El generador aceptará `--year 2025|2026`.
2. Cada libro tendrá menos hojas: Inicio y guía, Matriz jurídica, Parámetros del ejercicio, Captura de constancias, Clasificación de inversiones, Catálogo de instituciones, tres escenarios del ejercicio, Comparador, Pruebas y validación.
3. Cada libro solo contendrá los parámetros de su ejercicio: 0.50 % en 2025, 0.90 % en 2026; tarifas correspondientes; reglas vigentes en ese año.
4. Se conservarán dos salidas: libros sanitizados publicables (desde `comparativa.example.csv`) y libros con datos reales en `salidas/` (ignorados).
5. `README.md` y `docs/arquitectura.md` explicarán los dos archivos.

## Success Criteria
- Existen `plantilla/plantilla_2025.xlsx` y `plantilla/plantilla_2026.xlsx` generados desde el CSV de ejemplo, sin datos sensibles.
- Cada libro contiene solo su ejercicio y sus parámetros; ningún valor de 2025 se usa en 2026 sin fuente propia.
- `verify_workbook.py` valida ambos libros; `pytest` en verde.
- Ningún dato personal se versiona.

## Boundaries
- No cambiar lógica fiscal, tasas ni tarifas.
- No subir libros con datos reales.
- No modificar la matriz jurídica sustantiva.

## Open Questions
- ¿Los nombres de archivo serán `plantilla_2025.xlsx` y `plantilla_2026.xlsx`? (Recomendación: sí.)
Cierre (2026-12-03): implementado y verificado en la Fase 4 (tarea D1); integrado en `specs/spec-isr-intereses.md`. Registro histórico: se conserva íntegro el contenido original.
