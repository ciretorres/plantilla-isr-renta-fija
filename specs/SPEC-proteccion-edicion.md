# Spec Delta: Permitir edición de diseño

Status: implemented

Módulo: `proteccion-edicion` (ver `specs/capability-map.md`)

## Objective
Permitir al usuario ensanchar columnas y ajustar el diseño visual del libro sin borrar fórmulas ni parámetros.

## Current Behavior
- Las hojas están protegidas con `sheet.protection.sheet = True`, lo que impide ajustar columnas.
- Las celdas de captura están desbloqueadas; las fórmulas, bloqueadas.

## New Behavior
1. Configurar la protección para permitir operaciones de formato (al menos `formatColumns` y `formatRows`), manteniendo bloqueadas las celdas con fórmulas.
2. Si la compatibilidad con LibreOffice lo exige, desactivar la protección de hoja y documentar que las fórmulas no deben editarse.
3. Actualizar la leyenda de “Inicio y guía” para explicar qué se puede cambiar.

## Success Criteria
- El usuario puede ensanchar columnas en el libro abierto en LibreOffice/Excel.
- Las celdas de fórmulas siguen protegidas o, si se desactiva la protección, hay una advertencia visible.
- `verify_workbook.py` y `pytest` en verde.

## Boundaries
- No modificar fórmulas, parámetros ni resultados.
- No subir datos sensibles.

## Open Questions
- ¿Mantener protección parcial o quitarla del todo? (Recomendación: permitir formato y mantener celdas de fórmula bloqueadas si es posible en Calc.)
Cierre (2026-12-03): implementado y verificado en la Fase 4 (tarea D3); integrado en `specs/spec-isr-intereses.md`. Registro histórico: se conserva íntegro el contenido original.
