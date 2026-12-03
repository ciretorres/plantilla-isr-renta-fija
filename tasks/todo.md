# Lista de tareas — deltas aprobados (SDD)

Estas tareas implementan los dos deltas aprobados sobre la spec base ya publicada `specs/spec-isr-intereses.md`. Ordenadas por dependencia, no por importancia. Al terminar, los deltas se integran en la spec base (última tarea de la Fase 2).

Antecedente: T01–T07 de la spec base están completos. La validación profesional de los puntos "Pendiente de validar" sigue pendiente y no se automatiza (tarea H1, humana).

## Fase 1 — `privacidad-datos` (primera; detiene la exposición antes de tocar el libro)

- [x] Task: P1 — Definir el contrato de datos y crear el CSV de ejemplo sanitizado
  - Acceptance: `entradas/constancias/2025/comparativa.example.csv` está versionado, usa la misma cabecera que `comparativa.csv` (leído solo en local) y contiene filas ficticias etiquetadas como "Ejemplo ilustrativo"; no aparece el identificador fiscal real ni los montos reales.
  - Verify: revisión manual de la cabecera contra el CSV ignorado; `git grep -n -f <patrones_locales> entradas/constancias/2025/comparativa.example.csv` debe dar 0 coincidencias (patrones generados en local desde `comparativa.csv`, nunca versionados). Nota del coordinador (tras auditoría): los restos sensibles en `scripts/build_workbook.py`, `scripts/verify_workbook.py` y `docs/estado_validacion.md` quedan registrados como deuda de P2, P3 y P4/A4; el `git grep` global se ejecutará en CP1, después de esas tareas. El entregable de P1 (el CSV) está limpio.
  - Files: `entradas/constancias/2025/comparativa.example.csv`

- [x] Task: P2 — Parametrizar el generador sin datos reales
  - Acceptance: `scripts/build_workbook.py` ya no contiene la constante con datos de constancias; acepta `--data RUTA_CSV` y `--out RUTA_XLSX`; sin `--data` genera el libro desde el CSV de ejemplo; con `--data` lee el CSV local ignorado; la lógica fiscal queda intacta.
  - Verify: `.venv/bin/python scripts/build_workbook.py --help` muestra ambas opciones; `grep -n 'CONSTANCIAS_2025' scripts/build_workbook.py` sin coincidencias; `git grep -n -f <patrones_locales>` sin coincidencias.
  - Files: `scripts/build_workbook.py`, `entradas/constancias/2025/comparativa.example.csv`

- [x] Task: P3 — Adaptar la verificación al libro sanitizado
  - Acceptance: `scripts/verify_workbook.py` valida las 14 hojas, fórmulas nativas, nombres de rango y parámetros sin comparar contra valores reales de constancias; pasa con el libro generado desde el CSV de ejemplo.
  - Verify: `.venv/bin/python scripts/build_workbook.py && .venv/bin/python scripts/verify_workbook.py` → "OK"; `grep` sobre el script sin montos reales.
  - Files: `scripts/verify_workbook.py`

- [x] Task: P4 — Crear el Markdown sanitizado y el renderizador local (paralelo a P2/P3)
  - Acceptance: `docs/constancias_2025.example.md` está versionado y refleja la estructura del documento real con valores ficticios; `scripts/render_constancias.py` lee el CSV local ignorado y regenera `docs/constancias_2025.md` sin subirlo.
  - Verify: revisión manual del Markdown de ejemplo; `git check-ignore -v docs/constancias_2025.md` confirma que sigue ignorado; `git status --porcelain` no lo lista.
  - Files: `docs/constancias_2025.example.md`, `scripts/render_constancias.py`

- [x] Task: P5 — Regenerar el libro publicable y cerrar fugas en el repositorio
  - Acceptance: `plantilla/plantilla_isr_intereses.xlsx` se genera desde el CSV de ejemplo sin datos sensibles; `.gitignore` cubre también `salidas/`; el libro con datos reales se produce solo en `salidas/` (ignorado) cuando se pasa `--data`; `git status` no muestra PDF/XML/CSV reales ni libro con datos reales.
  - Verify: `.venv/bin/python scripts/build_workbook.py && .venv/bin/python scripts/verify_workbook.py && .venv/bin/pytest -q`; ejecutar el generador con `--data` sobre el CSV local con `--out salidas/...xlsx` (solo local); `git status --porcelain`; `git grep -n -f <patrones_locales>`.
  - Files: `.gitignore`, `plantilla/plantilla_isr_intereses.xlsx`

- [x] Task: P6 — Documentar el flujo de generación local
  - Acceptance: `README.md` explica el uso de `comparativa.example.csv`, la generación sin `--data` (libro publicable) y con `--data` hacia `salidas/` (datos reales en local); no incluye datos sensibles.
  - Verify: revisión manual de README.md; `git grep -n -f <patrones_locales>` sin coincidencias. **Checkpoint CP2:** no iniciar la Fase 2 sin aprobación tras esta tarea.
  - Files: `README.md`

## Fase 2 — `parametros-anexo8` (después de CP2; no lee constancias reales)

- [x] Task: A1 — Extraer y documentar las tarifas mensuales y de pagos provisionales 2025/2026
  - Acceptance: `docs/parametros.md` incluye, por ejercicio y por separado, la tarifa mensual y la de pagos provisionales de actividad empresarial con las cuatro columnas por tramo (límite inferior, límite superior, cuota fija, porcentaje marginal), fuente (Anexo 8 de cada RMF) y fecha de verificación; queda documentada la comparación que muestra que 2025 y 2026 no se reutilizan sin verificación. La tarifa anual ya verificada no se cambia.
  - Verify: revisión manual contra `fuentes/oficiales/Anexo8_RMF2025-30122024.pdf` y `fuentes/oficiales/Anexo-8-RMF-2026_DOF-28122025.pdf` (PDF locales ignorados); comprobar que cada tabla trae sus cuatro columnas y su fuente.
  - Files: `docs/parametros.md`

- [x] Task: A2 — Documentar las reglas RMF 3.16.3 y 3.17.3 en la matriz jurídica (paralelo a A1)
  - Acceptance: `docs/matriz_juridica.md` agrega filas para 3.16.3 (intereses nominales/reales, pérdida, ajuste, ISR retenido) y 3.17.3 (hasta seis parcialidades: forma de pago, sin reducción del ISR), con texto clave, ejercicio, URL oficial y aplicación en Excel; no se inventa aplicación automática para puntos pendientes.
  - Verify: revisión manual de las dos filas y de sus URLs; `git grep -nE '3\.16\.3|3\.17\.3' docs/matriz_juridica.md` las encuentra (se usa `-E` porque BSD grep interpreta `\|` como pipe literal).
  - Files: `docs/matriz_juridica.md`

- [x] Task: A3 — Agregar la nota informativa sobre parcialidades al libro
  - Acceptance: la hoja "Inicio y guía" o "Pruebas y validación" contiene una nota que dice que las parcialidades son forma de pago del saldo y no disminuyen el ISR; no se modifica ninguna fórmula de cálculo de ISR ni la tarifa anual.
  - Verify: `.venv/bin/python scripts/build_workbook.py && .venv/bin/python scripts/verify_workbook.py`; revisión manual de la nota en el libro.
  - Files: `scripts/build_workbook.py`

- [x] Task: A4 — Registrar la valoración de la columna "Diferencia constancia vs cálculo" y actualizar el estado de validación
  - Acceptance: queda por escrito la decisión del coordinador sobre la columna (implementar solo con fórmula auditada, o diferir); si de la extracción surgiera algún criterio no confirmado, se documenta como "Pendiente de validar" en `docs/estado_validacion.md` **sin automatizarlo**. Depende de la pregunta abierta 4 del plan.
  - Verify: revisión manual de `docs/estado_validacion.md` y de la decisión registrada; comprobar que no se agregó ninguna fórmula nueva ni dato sensible.
  - Files: `docs/estado_validacion.md`

- [x] Task: A5 — Integrar ambos deltas en la spec base publicada
  - Acceptance: `specs/spec-isr-intereses.md` incorpora el nuevo comportamiento y los límites de `SPEC-privacidad-datos.md` y `SPEC-parametros-anexo8.md` sin contradicciones; los deltas quedan como registro histórico; la spec consolidada refleja que los puntos pendientes siguen sin automatizarse.
  - Verify: revisión manual de la spec consolidada frente a ambos deltas; `.venv/bin/pytest -q` y `.venv/bin/python scripts/verify_workbook.py` en verde. Aprobación humana final.
  - Files: `specs/spec-isr-intereses.md`, `specs/SPEC-privacidad-datos.md`, `specs/SPEC-parametros-anexo8.md`

## Pendiente heredado (no automatizable)

- [ ] Task: H1 — Validación profesional de los puntos "Pendiente de validar" de la spec base
  - Acceptance: el humano confirma con fuente primaria o con la institución los puntos listados en `docs/estado_validacion.md`; mientras tanto siguen marcados como "Requiere revisión" y no se automatizan.
  - Verify: documento de validación aceptado por el humano y actualización de `docs/estado_validacion.md`. **No automatizable:** no se marca como hecha hasta que el humano lo confirme.
  - Files: `docs/estado_validacion.md`
