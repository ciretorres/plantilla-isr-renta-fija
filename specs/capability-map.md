# Capability Map: Privacidad y Anexo 8

Status: propuesto — pendiente de aprobación humana.

Esta petición agrupa dos capacidades independientemente verificables. No se escribe ningún delta spec ni se modifica código hasta que este mapa sea aprobado.

| Module id | Responsabilidad | Depende de |
|---|---|---|
| `privacidad-datos` | Eliminar montos, RFC y datos de constancias de todos los archivos versionados; el libro con datos reales se genera solo en local desde un CSV ignorado | `specs/spec-isr-intereses.md`, `docs/matriz_juridica.md` |
| `parametros-anexo8` | Extraer y parametrizar tarifas mensuales y de pagos provisionales de los Anexo 8 2025/2026; documentar reglas 3.16.3 y 3.17.3 | `specs/spec-isr-intereses.md`, Anexo 8 2025/2026 |

## Orden de construcción

```
privacidad-datos → parametros-anexo8
```

`privacidad-datos` va primero porque detiene la exposición de información sensible antes de seguir modificando el libro. `parametros-anexo8` no depende de los valores reales de las constancias.

## Interfaces entre módulos

- `privacidad-datos` expone un contrato: `scripts/build_workbook.py [--data RUTA_CSV] [--out RUTA_XLSX]`. Sin `--data`, genera un libro con datos de ejemplo sanitizados.
- `parametros-anexo8` consume únicamente las hojas de parámetros y la matriz jurídica; no lee constancias reales.

## Reglas para ambos módulos

- Ningún monto, RFC ni dato de constancia se escribe en archivos versionados.
- Los puntos marcados como “Pendiente de validar” en `docs/estado_validacion.md` no se automatizan.
- Cada módulo tendrá su propio delta spec: `specs/SPEC-privacidad-datos.md` y `specs/SPEC-parametros-anexo8.md`.
- Después de implementados y validados, los deltas se integran en `specs/spec-isr-intereses.md`.

# Capability Map: Uso real, compatibilidad y declaraciones 2025

Status: propuesto — pendiente de aprobación humana.

Status final (2026-12-03): aprobado por el humano e implementado y verificado en la Fase 4 (tareas D1–D6); seis deltas integrados en `specs/spec-isr-intereses.md`. La línea de estado original y el texto original se conservan como registro histórico.

Esta petición agrupa seis capacidades independientemente verificables. No se escribe ningún delta spec ni se modifica código hasta que este mapa sea aprobado.

| Module id | Responsabilidad | Depende de |
|---|---|---|
| `anios-separados` | Generar dos libros, uno por ejercicio (2025 y 2026), con menos hojas cada uno | — |
| `libreoffice-compat` | Eliminar `#NAME?` en LibreOffice Calc y verificar que todas las fórmulas recalculen | — |
| `proteccion-edicion` | Permitir ensanchar columnas y editar diseño sin borrar fórmulas | — |
| `regimenes-mismos-ingresos` | Usar una sola celda de ingreso anual para RESICO, Sueldos y Actividad empresarial | `anios-separados` |
| `catalogo-entidades` | Llenar entidad legal y RFC desde el `RfcE` de los XML de constancias; lo que falte queda “Pendiente de completar” | `anios-separados` |
| `declaraciones-resico-2025` | Leer `entradas/declaraciones/2025/`, `entradas/cfdi/2025` y `entradas/deducibles/2025`; alimentar RESICO con datos reales (mayo–diciembre), contrastar CFDI, usar deducibles solo en Sueldos/Actividad y deducciones personales, y documentar la decisión de no presentar anual como criterio sujeto a validación | `anios-separados`, `regimenes-mismos-ingresos` |

## Orden de construcción

```
anios-separados
   → libreoffice-compat  (paralelo)
   → proteccion-edicion  (paralelo)
   → regimenes-mismos-ingresos
   → catalogo-entidades
   → declaraciones-resico-2025
```

`declaraciones-resico-2025` va al final porque necesita los libros separados y la celda única de ingresos ya definida.

## Interfaces entre módulos

- `anios-separados` expone un generador con `--year 2025|2026` que produce `salidas/plantilla_2025.xlsx` y `salidas/plantilla_2026.xlsx` (ignorados por Git), más los libros públicos sanitizados.
- `libreoffice-compat` no cambia la lógica fiscal: solo la forma en que se escriben/verifican las fórmulas.
- `regimenes-mismos-ingresos` consume una celda editable única de ingreso anual y la refleja en las tres hojas de régimen.
- `catalogo-entidades` es solo referencia: no calcula ni dictamina.
- `declaraciones-resico-2025` lee archivos locales ignorados; **no sube ningún dato**.

## Reglas para todos los módulos

- Ningún dato personal, RFC de contribuyente, monto de constancia ni factura se escribe en archivos versionados.
- Las carpetas `entradas/declaraciones/`, `entradas/cfdi/` y `entradas/deducibles/` se agregan a `.gitignore`.
- La decisión del contribuyente de no presentar declaración anual 2025 se documenta como **criterio sujeto a validación**, no como hecho fiscal confirmado.
- Los deducibles **no reducen la base RESICO** (Art. 113-E, sin deducción alguna); solo aplican a Sueldos/Actividad y a deducciones personales con su límite.
- Los puntos “Pendiente de validar” siguen sin automatizarse; H1 permanece como tarea humana.
