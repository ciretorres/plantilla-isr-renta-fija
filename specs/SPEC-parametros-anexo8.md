# Spec Delta: Parámetros del Anexo 8 y reglas RMF

Status: implemented
Cierre (2026-12-02): implementado y verificado; integrado en `specs/spec-isr-intereses.md`. Se conserva como registro histórico.

Módulo: `parametros-anexo8` (ver `specs/capability-map.md`)

## Objective

Completar la trazabilidad del Anexo 8 de las RMF 2025 y 2026 extrayendo las tarifas mensuales y de pagos provisionales de actividad empresarial, e incorporar a la matriz jurídica las reglas 3.16.3 y 3.17.3, sin mezclar ejercicios ni automatizar puntos pendientes de validación.

## Current Behavior

- El libro ya contiene las **tarifas anuales** del Art. 152 para 2025 y 2026, verificadas y separadas.
- La matriz jurídica documenta 3.13.7, 3.13.8, 3.16.6, 3.16.10, 3.16.12, 3.16.13, 3.17.1 y 3.17.2.
- No están documentadas:
  - regla **3.16.3** (información de intereses nominales, reales, pérdida, ajuste, ISR retenido);
  - regla **3.17.3** (pago en hasta seis parcialidades: forma de pago, no reducción del impuesto);
  - tarifas **mensuales** y de **pagos provisionales** de actividad empresarial del Anexo 8.

## New Behavior

1. Extraer literalmente de `fuentes/oficiales/Anexo8_RMF2025-30122024.pdf` y `fuentes/oficiales/Anexo-8-RMF-2026_DOF-28122025.pdf`:
   - tarifa mensual aplicable (Art. 96 LISR);
   - tarifa de pagos provisionales de actividad empresarial (Art. 14 / sección correspondiente del Anexo 8);
   - límites inferior, superior, cuota fija y porcentaje marginal de cada tramo.
2. Verificar que los valores de 2025 y 2026 sean distintos donde corresponda y dokumentar la comparación.
3. Agregar a `docs/matriz_juridica.md` las reglas 3.16.3 y 3.17.3, con texto clave, ejercicio, URL y aplicación en Excel.
4. Agregar a `docs/parametros.md` las tablas mensuales y de pagos provisionales por ejercicio, con fuente y fecha de verificación.
5. Agregar a la hoja “Inicio y guía” o “Pruebas y validación” una nota informativa: las parcialidades son forma de pago del saldo, no disminuyen el ISR.
6. Valorar, sin automatizar nada nuevo, una columna “Diferencia constancia vs cálculo” en “Captura de constancias” para cumplir con la regla 3.16.3.
7. Actualizar `docs/estado_validacion.md` si de la extracción surge algún criterio no confirmado.

## Success Criteria

- Las tarifas mensuales y de pagos provisionales de ambos ejercicios están transcritas con sus cuatro columnas por tramo.
- Ningún valor de 2025 se reutiliza en 2026 sin verificación documentada.
- Las reglas 3.16.3 y 3.17.3 aparecen en la matriz con URL oficial.
- La nota sobre parcialidades existe en el libro y no modifica fórmulas de ISR.
- `verify_workbook.py` y `pytest` siguen en verde.
- No se agrega ningún dato sensible de constancias.

## Boundaries (solo deltas)

- No se cambia la tarifa anual ya verificada.
- No se modifica la lógica de RESICO ni de exención SOFIPO.
- No se automatizan reglas “Pendiente de validar”.
- No se suben PDF ni datos personales; solo texto normativo verificado.

## Open Questions

- ¿Las tarifas mensuales y de pagos provisionales se parametrizan en hojas nuevas o se documentan solo como referencia? (Recomendación: parametrizar en las hojas de parámetros si el libro las usa; si no, documentar como referencia en `docs/parametros.md`.)
- ¿La columna “Diferencia constancia vs cálculo” se agrega en este delta o se difiere al siguiente? (Recomendación: diferi si no hay una fórmula auditada que la alimente.)
