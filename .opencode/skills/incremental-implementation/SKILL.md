---
name: Incremental Implementation
description: Implementa el libro en pasos pequeños y verificables con commits frecuentes
---

## Objetivo
Reducir el riesgo de un "gran commit" que mezcle jurídico, código y libro.

## Secuencia
1. Estructura y configuración (`opencode.jsonc`, agentes, skills).
2. Documentación jurídica y matriz.
3. Spec y casos de prueba.
4. Funciones puras de cálculo en `scripts/` + `tests/test_calc.py`.
5. Generación del `.xlsx` por hojas: parámetros → captura → clasificación → escenarios → pruebas.
6. Auditoría final con `scripts/verify_workbook.py`.

## Reglas
- Cada paso termina con pruebas en verde o con un hallazgo documentado.
- No reorganizar archivos ya aprobados sin razón explicada en el CHANGELOG.
- Un commit por paso; mensajes cortos y descriptivos.
