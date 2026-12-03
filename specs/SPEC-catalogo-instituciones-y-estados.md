# Spec Delta: Catálogo de instituciones y estados jurídicos

Status: implemented

Módulo: `catalogo-instituciones-y-estados` (cambio sobre la spec base publicada `specs/spec-isr-intereses.md`)

## Objective

Ajustar la matriz jurídica y el estado de validación para reflejar los puntos que ya tienen sustento normativo (agrupación por entidad legal, conversión salario mínimo → UMA, LIF 2025/2026), dejar como **única advertencia interpretativa** el tratamiento cuando se excede el límite de la exención SOFIPO, y agregar un catálogo de instituciones que clasifique por **entidad pagadora + periodo**, no por marca comercial.

## Current Behavior

- `docs/estado_validacion.md marca como pendientes: agrupación de cuentas, agregación entre SOFIPOs, conversión UMA y exceso del límite, entre otros.
- `docs/matriz_juridica.md` no incluye filas explícitas para LIF 2025 art. 21, LIF 2026 art. 24, Art. 96 del Reglamento de la LISR ni el tercer transitorio de la desindexación del salario mínimo.
- El libro tiene 14 hojas; no existe un catálogo de instituciones y la clasificación depende de los valores escritos en “Captura de constancias”.
- No se distingue la etapa de Nu como SOFIPO de su etapa como banco (cambio reportado el 6 de agosto de 2026).

## New Behavior

1. **Estados jurídicos actualizados**
   - Varias cuentas/inversiones dentro de la misma SOFIPO/SOCAP: **resuelto**; se consolidan por entidad legal conforme al Art. 96 del Reglamento de la LISR (regla localizada en fuente secundaria; cotejar con texto oficial si se exige fuente primaria estricta).
   - Varias SOFIPOs jurídicamente distintas: **criterio implementado = evaluación por entidad legal individual**; no se localizó disposición expresa de agregación global. Estado: Media-Alta, con nota precisada, no “pendiente”.
   - Conversión salario mínimo → UMA: **cerrada** con el tercer transitorio del decreto constitucional de desindexación (DOF 27‑ene‑2016); límite = 5 × UMA anual del ejercicio: $206,367.60 (2025) y $213,973.20 (2026).
   - Exceso del límite SOFIPO: **única zona interpretativa**; no se localizó criterio SAT expreso que permita gravar solo el excedente en el inciso b). El libro muestra “Cumple límite / No cumple límite / Requiere validación”, sin fórmula de gravamen proporcional. La regla 3.16.6 de “la parte que exceda” pertenece al inciso a) bancario y no se traslada por analogía.
   - LIF 2025 art. 21 (0.50 %) y LIF 2026 art. 24 (0.90 %): filas explícitas en la matriz, con URL y ejercicio.

2. **Catálogo de instituciones (nueva hoja del libro)**
   - Columnas: `Marca`, `Tipo`, `Entidad legal`, `RFC de la entidad`, `Vigencia desde`, `Vigencia hasta`, `Notas`.
   - La clasificación fiscal depende de **entidad pagadora + periodo**, no del nombre comercial.
   - Incluir la distinción reportada para Nu: etapa SOFIPO y etapa como banco a partir del 6 de agosto de 2026, marcada como **“requiere verificar con fuente oficial”**; no automatizar el cambio de régimen sin esa verificación.
   - Los datos no confirmados (RFC, razón social exacta, fechas) se dejan como “Pendiente de completar”; **no se inventan**.

3. **Archivos a actualizar**
   - `docs/matriz_juridica.md`, `docs/estado_validacion.md`, `docs/parametros.md`, `docs/arquitectura.md`, `README.md`.
   - `scripts/build_workbook.py` (nueva hoja y notas), `scripts/verify_workbook.py` (de 14 a 15 hojas esperadas), `tests/test_calc.py`.
   - `specs/spec-isr-intereses.md` al cierre del delta.

## Success Criteria

- `docs/estado_validacion.md` muestra como resueltos la agrupación por entidad y la conversión UMA; conserva como advertencia el exceso del límite SOFIPO y el caso Nu pendiente de verificación.
- La matriz jurídica contiene las filas LIF 2025/2026, Art. 96 RLISR y tercer transitorio UMA, con URL y fecha de verificación.
- El libro tiene 15 hojas, incluido “Catálogo de instituciones”, sin datos inventados.
- La tasa de retención sigue siendo 0.50 % (2025) y 0.90 % (2026), sobre capital.
- La exención SOFIPO sigue sin dictamen automático; el excedente no se prorratea.
- `pytest` y `verify_workbook.py` en verde.
- Ningún dato sensible de constancias se escribe en archivos versionados; el catálogo usa solo entidad/periodo y campos públicos o marcados como pendientes.

## Boundaries (solo deltas)

- No se cambia la lógica fiscal ya auditada (tarifas, interés real, RESICO, declaración anual).
- No se traslada la regla bancaria 3.16.6 a SOFIPO.
- No se inventan RFC, razones sociales ni fechas de vigencia.
- No se automatiza el cambio de clasificación de Nu sin fuente oficial verificada.
- No se versionan datos personales ni libros con datos reales (Opción B vigente).

## Open Questions

- ¿La hoja “Catálogo de instituciones” se alimenta solo con datos públicos/verificados y deja el resto como “Pendiente de completar”? (Recomendación: sí.)
- ¿El cambio de Nu a banco se documenta como nota con fecha reportada y estado “requiere verificación”, sin alterar cálculos? (Recomendación: sí.)
- ¿Se mantiene el ID de hoja en 15 o se integra el catálogo dentro de “Clasificación de inversiones”? (Recomendación: hoja nueva para trazabilidad.)

Cierre: implementado el 2026-12-02 e integrado en `specs/spec-isr-intereses.md` como única fuente de verdad vigente. Este delta se conserva como registro histórico.
