# Spec Delta: Compatibilidad con LibreOffice Calc

Status: implemented

Módulo: `libreoffice-compat` (ver `specs/capability-map.md`)

## Objective
Que el libro abierto en **LibreOffice Calc** recalcule las fórmulas sin mostrar `#NAME?`, especialmente en la hoja “Clasificación de inversiones”.

## Current Behavior
- Las fórmulas están escritas con nombres de función internos de Excel (`IF`, `OR`, `ISNUMBER`, `NOT`, `INDIRECT`) y nombres de rango (`UMA2025_Anual`).
- En LibreOffice Calc, esas celdas muestran `#NAME?`.
- En Excel las fórmulas son válidas y `verify_workbook.py` no detecta errores porque openpyxl no evalúa celdas.

## New Behavior
1. Agregar una opción de generación `--compat libreoffice` (o equivalente) que ajuste la escritura de fórmulas para que Calc las interprete.
2. Verificar con LibreOffice en modo headless (si está disponible) que la hoja de clasificación ya no muestre `#NAME?`.
3. Mantener la lógica fiscal idéntica: mismos resultados, solo compatibilidad de sintaxis/recalc.
4. Documentar en `README.md` qué archivo usar según el programa.

## Success Criteria
- Al abrir el libro generado con `--compat libreoffice` en Calc, las celdas de clasificación muestran texto (“Potencialmente exento”, “Requiere revisión”, etc.) y no `#NAME?`.
- Las hojas de escenarios y el comparador también recalculan sin errores en Calc.
- `pytest` y `verify_workbook.py` siguen en verde.

## Boundaries
- No cambiar reglas fiscales ni valores.
- No pegar resultados como valores.
- No eliminar fórmulas para evitar el error.

## Open Questions
- ¿Se prefiere adaptar la sintaxis de fórmulas o regenerar con el propio LibreOffice? (Recomendación: adaptar sintaxis y verificar; si no basta, regenerar con headless.)
Cierre (2026-12-03): implementado y verificado en la Fase 4 (tarea D2); integrado en `specs/spec-isr-intereses.md`. Registro histórico: se conserva íntegro el contenido original.
