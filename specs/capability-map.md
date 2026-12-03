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
