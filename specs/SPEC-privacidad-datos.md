# Spec Delta: Privacidad de datos de constancias

Status: implemented
Cierre (2026-12-02): implementado y verificado; integrado en `specs/spec-isr-intereses.md`. Se conserva como registro histórico.

Módulo: `privacidad-datos` (ver `specs/capability-map.md`)

## Objective

Eliminar de todos los archivos versionados cualquier dato sensible procedente de constancias y estados de cuenta (RFC, montos, instituciones concretas), manteniendo la plantilla auditable mediante datos de ejemplo y una fuente local ignorada que el generador consume en tiempo de ejecución.

## Current Behavior

- `scripts/build_workbook.py` contiene la constante `CONSTANCIAS_2025` con montos reales de seis instituciones (línea 345 aprox.).
- `plantilla/plantilla_isr_intereses.xlsx` versionado contiene esos mismos datos en la hoja “Captura de constancias”.
- `docs/constancias_2025.md` ya está ignorado, pero no existe una versión sanitizada sustituta.
- `entradas/constancias/2025/comparativa.csv` e `indice.csv` están ignorados y contienen los datos reales.

## New Behavior

1. `scripts/build_workbook.py` ya no contendrá montos ni identificadores reales. Aceptará:
   - `--data RUTA_CSV` (opcional): ruta a un CSV local ignorado con la estructura de `comparativa.csv`.
   - `--out RUTA_XLSX` (opcional): destino del libro generado.
   - Sin `--data`: genera el libro con filas de ejemplo sanitizadas.
2. Se agregará `entradas/constancias/2025/comparativa.example.csv`, versionado, con la misma cabecera y valores ficticios.
3. El libro versionado `plantilla/plantilla_isr_intereses.xlsx` se regenerará desde el CSV de ejemplo, sin datos reales.
4. El libro con datos reales se generará en `salidas/`, ignorado por Git.
5. Se agregará `docs/constancias_2025.example.md`, versionado y sanitizado.
6. Se agregará `scripts/render_constancias.py`, que lee el CSV local ignorado y regenera el Markdown local `docs/constancias_2025.md` sin subirlo.
7. `.gitignore` cubrirá `entradas/constancias/`, `entradas/estados_de_cuenta/`, `salidas/` y `docs/constancias_2025.md`.
8. `README.md` documentará el flujo de generación con datos reales en local y el uso del CSV de ejemplo.

## Success Criteria

- `grep` sobre archivos versionados no encuentra identificadores fiscales de contribuyente ni ninguno de los montos reales extraídos.
- `git status` no muestra PDF, XML, CSV real ni el libro con datos reales como pendientes de subir.
- `scripts/verify_workbook.py` pasa con el libro sanitizado.
- `pytest` sigue en verde.
- Ejecutar el generador con `--data` sobre el CSV local produce un libro con los datos reales en `salidas/`.
- Ejecutar el generador sin `--data` produce el libro publicable con datos de ejemplo.

## Boundaries (solo deltas)

- Igual que la spec original: sin macros, sin enlaces externos, sin valores pegados en celdas calculadas.
- No se automatizan reglas marcadas “Pendiente de validar”.
- No se modifica la lógica fiscal; solo la procedencia de los datos de captura.
- No se sube información sensible a ningún archivo versionado.

## Open Questions

- ¿Debe el CSV de ejemplo usar ceros o montos ficticios claramente marcados como “Ejemplo ilustrativo”? (Recomendación: montos fictivos y etiqueta visible.)
- ¿Se conserva `docs/constancias_2025.md` solo en local o se elimina y se regenera siempre con `render_constancias.py`? (Recomendación: conservarlo ignorado y regenerable.)
