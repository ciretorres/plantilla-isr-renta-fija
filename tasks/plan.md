# Plan de implementación — plantilla ISR por intereses

Derivado de `specs/spec-isr-intereses.md` (aprobada). Este plan es la entrada de `tasks/todo.md`.

## Componentes y dependencias

| Componente | Depende de | Entregable |
|---|---|---|
| Fase jurídica | Fuentes oficiales | `docs/matriz_juridica.md`, `docs/parametros.md`, `docs/estado_validacion.md` |
| Especificación | Fase jurídica | `specs/spec-isr-intereses.md` |
| Casos de prueba | Especificación | `tests/casos_prueba.csv`, `tests/test_calc.py` |
| Lógica de cálculo | Casos de prueba | `scripts/calc.py` |
| Parámetros del libro | Lógica + matriz | Hojas “Parámetros fiscales 2025/2026” |
| Captura y clasificación | Parámetros | Hojas “Captura de constancias”, “Clasificación de inversiones” |
| Escenarios | Captura + parámetros | Seis hojas de régimen/año |
| Comparador y dashboard | Escenarios | “Comparador de escenarios” |
| Pruebas del libro | Todo lo anterior | “Pruebas y validación”, `scripts/verify_workbook.py` |
| Configuración SDD | Especificación | Agentes, skills, `tasks/` |

## Orden de implementación

1. Fase jurídica y matriz (hecho).
2. Spec y casos de prueba (hecho).
3. Funciones de cálculo y pruebas unitarias (hecho).
4. Generador del libro con parámetros y estructura (hecho).
5. Captura de constancias y saldos promedio (hecho).
6. Escenarios, comparador y pruebas (hecho).
7. Alineamiento de agentes al flujo SDD (hecho).
8. Validación profesional de los puntos pendientes (no automatizables).
9. Tag `v0.2.0` y cierre.

## Riesgos y mitigaciones

| Riesgo | Mitigación |
|---|---|
| Equivalencia UMA para SOFIPO no confirmada | Control editable por defecto en “No”; resultado “Requiere revisión” |
| Saldo promedio parcial o no extraíble | Cada fila lleva método, días y documento; alerta visible |
| Mezcla de ejercicios 2025/2026 | Parámetros y tarifas duplicados por año; verificación automática |
| RESICO sobre intereses | Cálculo independiente; sin tasa RESICO aplicada al interés |
| Datos personales en el repo | `.gitignore` para `entradas/constancias/` y `entradas/estados_de_cuenta/` |

## Checkpoints de verificación

- Cada tarea termina con `pytest` en verde.
- Tras regenerar el libro: `scripts/verify_workbook.py`.
- Antes de cerrar: revisión del `reviewer` y aprobación humana.
