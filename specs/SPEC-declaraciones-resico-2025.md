# Spec Delta: Declaraciones y CFDI de RESICO 2025

Status: implemented

Módulo: `declaraciones-resico-2025` (ver `specs/capability-map.md`)

## Objective
Usar la información real de las declaraciones mensuales de RESICO (mayo–diciembre 2025), sus CFDI y las facturas deducibles para alimentar el escenario 2025 con datos propios, manteniendo la privacidad y documentando la decisión de no presentar declaración anual como criterio sujeto a validación.

## Current Behavior
- El escenario 2025 RESICO usa supuestos editables (ingreso 500000, interés 30000).
- El usuario tiene carpetas locales con declaraciones, CFDI y deducibles que aún no se leen.

## New Behavior
1. Leer, sin reordenar ni renombrar, las carpetas:
   - `entradas/declaraciones/2025/41_mayo` … `48_diciembre` (acuse o línea de captura),
   - `entradas/cfdi/2025/` (facturas emitidas por la actividad),
   - `entradas/deducibles/2025/` (facturas de gastos por proveedor).
2. Extraer el ingreso mensual y el ISR pagado de las declaraciones; consolidar el ingreso anual de mayo a diciembre y alimentar la celda única de ingreso.
3. Contrastar el total de CFDI emitidos contra el ingreso declarado; mostrar la diferencia como control informativo.
4. Usar los deducibles **solo** en los escenarios de Sueldos y Actividad empresarial y en deducciones personales con su límite legal; **no** reducir la base RESICO (Art. 113-E, sin deducción alguna).
5. Documentar que el contribuyente decidió no presentar declaración anual 2025 con base en pagos mensuales oportunos, pero marcarlo como **criterio sujeto a validación** por la existencia de ingresos del Capítulo VI (RMF 3.13.8).
6. Agregar `entradas/declaraciones/`, `entradas/cfdi/` y `entradas/deducibles/` a `.gitignore`.
7. Si falta información en algún mes, dejar el supuesto marcado como ilustrativo y no inventar datos.

## Success Criteria
- La hoja 2025 RESICO muestra el ingreso real de mayo–diciembre cuando los archivos están presentes.
- Si no hay dato, aparece un supuesto claramente marcado.
- Los CFDI se contrastan con el ingreso declarado sin subirlos al repo.
- Los deducibles no aparecen restando la base RESICO.
- La decisión de no declarar queda documentada como pendiente de validación, no como hecho confirmado.
- `pytest` y `verify_workbook.py` en verde; `git status` sin declaraciones, CFDI ni deducibles.

## Boundaries
- No subir información personal ni facturas al repo.
- No dar por correcta la decisión de no declarar sin validación.
- No cambiar reglas fiscales ni tarifas.
- No inventar datos faltantes.

## Open Questions
- ¿Las declaraciones en PDF se leen tal cual están (acuse/línea de captura)? (Recomendación: sí, sin pedir reordenamiento.)
- ¿El ingreso por CFDI se usa solo como control o también como sustituto del declarado? (Recomendación: solo control; manda el dato declarado.)
Cierre (2026-12-03): implementado y verificado en la Fase 4 (tarea D6); integrado en `specs/spec-isr-intereses.md`. Registro histórico: se conserva íntegro el contenido original.
