# plantilla-isr-renta-fija

Plantilla de Excel (`.xlsx`), en español y auditable, para estimar el ISR de una persona física por intereses recibidos de SOFIPOS y otras inversiones de renta fija en los ejercicios 2025 y 2026.

> **No es una declaración oficial ni asesoría fiscal individual.** Es una herramienta de simulación. Ver [DISCLAIMER.md](DISCLAIMER.md).

## Estado

- ✅ Fase jurídica cerrada para los parámetros verificables.
- ✅ Matriz jurídica con fuentes primarias: [docs/matriz_juridica.md](docs/matriz_juridica.md).
- ⚠️ Reglas no confirmadas se muestran como **"Pendiente de validar"** y no se automatizan: [docs/estado_validacion.md](docs/estado_validacion.md).

## Estructura

| Ruta | Contenido |
|---|---|
| `plantilla/plantilla_isr_intereses.xlsx` | Libro generado (autocontenido, sin macros ni enlaces externos) |
| `docs/` | Matriz jurídica, parámetros, arquitectura, guía de uso, pruebas y limitaciones |
| `specs/` | Especificación SDD aprobada |
| `scripts/build_workbook.py` | Generador reproducible del libro con `openpyxl` |
| `scripts/verify_workbook.py` | Auditoría de fórmulas, errores y enlaces |
| `tests/` | Casos de prueba y pruebas de la lógica de cálculo |
| `fuentes/` | Manifiesto de URLs oficiales y, opcionalmente, los PDF descargados |
| `entradas/`, `salidas/` | Carpetas permitidas por el servidor MCP `excel` |
| `.opencode/` | Agentes (coordinator, planner, implementer, reviewer) y skills SDD |

## Uso rápido

1. Abrir `plantilla/plantilla_isr_intereses.xlsx`.
2. Leer **Inicio y guía**.
3. Capturar las constancias en **Captura de constancias** (cedlas amarillas).
4. Revisar las seis hojas de escenarios y el **Comparador de escenarios**.
5. Ejecutar las pruebas descritas en **Pruebas y validación**.

## Regenerar el libro

```sh
uv venv .venv
uv pip install --python .venv/bin/python -r scripts/requirements.txt
.venv/bin/python scripts/build_workbook.py
.venv/bin/python scripts/verify_workbook.py
.venv/bin/pytest -q
```

## Configuración de OpenCode

`opencode.jsonc` define el agente por defecto (`coordinator`) y el servidor MCP local `excel`. Los cambios se recargan con `/reload`. Para comprobar el MCP: `opencode mcp list`.
