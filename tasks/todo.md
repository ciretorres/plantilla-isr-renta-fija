# Lista de tareas (SDD)

Estado: las tareas T01–T07 están completadas y verificadas; T08 queda como trabajo humano/no automatizable.

- [x] **T01 — Fase jurídica y matriz**
  - Acceptance: matriz con artículo, ejercicio, URL, riesgo; parámetros 2025/2026 separados; pendientes documentados.
  - Verify: lectura de `docs/matriz_juridica.md`, `docs/parametros.md`, `docs/estado_validacion.md`.
  - Files: `docs/*`.

- [x] **T02 — Especificación y casos de prueba**
  - Acceptance: spec con 9 apartados; 9 casos en CSV.
  - Verify: `specs/spec-isr-intereses.md`, `tests/casos_prueba.csv`.
  - Files: `specs/`, `tests/`.

- [x] **T03 — Lógica de cálculo y pruebas unitarias**
  - Acceptance: tarifa progresiva, interés real, exención, saldos, RESICO independiente.
  - Verify: `pytest -q tests/test_calc.py` (8/8).
  - Files: `scripts/calc.py`, `tests/test_calc.py`.

- [x] **T04 — Generador del libro y parámetros**
  - Acceptance: 14 hojas, 693 fórmulas nativas, sin enlaces externos, nombres de rango.
  - Verify: `scripts/verify_workbook.py`.
  - Files: `scripts/build_workbook.py`, `plantilla/plantilla_isr_intereses.xlsx`.

- [x] **T05 — Captura de constancias y saldos promedio**
  - Acceptance: 6 filas con documento fuente; saldos promedio con método y días; pendientes visibles.
  - Verify: `scripts/verify_workbook.py`, `docs/constancias_2025.md`.
  - Files: `scripts/build_workbook.py`, `docs/constancias_2025.md`, `entradas/constancias/2025/comparativa.csv`.

- [x] **T06 — Escenarios, comparador y hoja de pruebas**
  - Acceptance: seis escenarios con cálculo doble sin/con intereses; comparador; contraste con el video.
  - Verify: inspección del libro y `scripts/verify_workbook.py`.
  - Files: `scripts/build_workbook.py`.

- [x] **T07 — Alineamiento SDD de los agentes**
  - Acceptance: coordinator redacta spec con gates; planner produce plan/tasks; implementer por tareas; reviewer sin edición.
  - Verify: lectura de `.opencode/agents/*.md`, `tasks/plan.md`, `tasks/todo.md`.
  - Files: `.opencode/agents/`, `tasks/`, `README.md`.

- [ ] **T08 — Validación profesional de puntos pendientes**
  - Acceptance: confirmar con fuente primaria o con la institución: (a) equivalencia 5 salarios mínimos = 5 UMA para SOFIPO; (b) agrupación de cuentas (Art. 96 RLISR); (c) constancia única de Stori Cuenta+ e Inversión+; (d) saldo promedio de Crediclub y Mercado Pago; (e) facilidad $20,000 para 2026.
  - Verify: documento de validación firmado/aceptado por el humano; actualización de `docs/estado_validacion.md`.
  - Files: `docs/estado_validacion.md`.
  - Nota: **no automatizable**; requiere decisión humana. No se marca como hecha hasta que el humano lo confirme.
