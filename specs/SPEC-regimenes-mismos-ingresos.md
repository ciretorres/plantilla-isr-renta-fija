# Spec Delta: Mismos ingresos entre regímenes

Status: implemented

Módulo: `regimenes-mismos-ingresos` (ver `specs/capability-map.md`)

## Objective
Que los tres escenarios (RESICO, Sueldos y Actividad empresarial) usen exactamente la misma cantidad de ingresos editables, para comparar solo el efecto del régimen fiscal.

## Current Behavior
- Cada hoja de escenario tiene su propio valor editable en B10 (ejemplo: 500000) y su propio interés de ejemplo en B7 (30000).
- B15 es una celda calculada, no de captura.

## New Behavior
1. Crear una celda editable única por ejercicio (“Ingreso anual de la actividad”) que alimente B10 de las tres hojas de régimen.
2. Crear una celda editable única para “Interés real gravado” que alimente B7 de las tres hojas, con opción de usar el dato de las constancias.
3. Los interests que she use deben provenir de la misma fuente, sin duplicar el valor en cada hoja.
4. Aclarar en “Inicio y guía” que B15 es una fórmula y que la captura se hace en la celda única.

## Success Criteria
- Al cambiar la celda única de ingreso, los tres escenarios se actualizan.
- Los tres escenarios muestran el mismo ingreso base y el mismo interés gravado.
- `pytest` y `verify_workbook.py` en verde.

## Boundaries
- No cambiar la lógica de cálculo de cada régimen.
- No aplicar tasa RESICO a intereses.
- No escribir datos sensibles.

## Open Questions
- ¿La celda única vive en “Inicio y guía” o en “Parámetros del ejercicio”? (Recomendación: “Inicio y guía”.)
Cierre (2026-12-03): implementado y verificado en la Fase 4 (tarea D4); integrado en `specs/spec-isr-intereses.md`. Registro histórico: se conserva íntegro el contenido original.
