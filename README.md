# plantilla-isr-renta-fija

Plantilla de Excel (`.xlsx`), en español y auditable, para estimar el ISR de una persona física por intereses recibidos de SOFIPOS y otras inversiones de renta fija.

> **No es una declaración oficial ni asesoría fiscal individual.** Es una herramienta de simulación. Ver [DISCLAIMER.md](DISCLAIMER.md).

## Estado

- ✅ Fase jurídica cerrada para los parámetros verificables.
- ✅ Matriz jurídica con fuentes primarias: [docs/matriz_juridica.md](docs/matriz_juridica.md).
- ⚠️ Reglas no confirmadas se muestran como **"Pendiente de validar"** y no se automatizan: [docs/estado_validacion.md](docs/estado_validacion.md).
- ⏳ H1 (validación profesional de esos puntos) sigue **pendiente** y no se automatiza.

## Estructura

| Ruta | Contenido |
|---|---|
| `plantilla/plantilla_2025.xlsx` | Libro publicable de 11 hojas del ejercicio 2025 (tasa 0.50 %, tarifas y reglas de 2025) |
| `plantilla/plantilla_2026.xlsx` | Libro publicable de 11 hojas del ejercicio 2026 (tasa 0.90 %, tarifas y reglas de 2026) |
| `docs/` | Matriz jurídica, parámetros, arquitectura, guía de uso, pruebas, limitaciones y extracción de constancias 2025 (`constancias_2025.md`) |
| `specs/` | Especificación SDD aprobada |
| `scripts/build_workbook.py` | Generador reproducible del libro con `openpyxl` |
| `scripts/verify_workbook.py` | Auditoría de fórmulas, errores y enlaces |
| `tests/` | Casos de prueba y pruebas de la lógica de cálculo |
| `fuentes/` | Manifiesto de URLs oficiales y, opcionalmente, los PDF descargados |
| `entradas/`, `salidas/` | Carpetas permitidas por el servidor MCP `excel` |
| `.opencode/` | Agentes (coordinator, planner, implementer, reviewer) y skills SDD |

## Uso rápido

1. Abrir `plantilla/plantilla_2025.xlsx` o `plantilla/plantilla_2026.xlsx` según el ejercicio que se vaya a estimar.
2. Leer **Inicio y guía**: cada libro contiene solo los parámetros, tasas, tarifas y reglas de ese ejercicio (0.50 % en 2025, 0.90 % en 2026, cada uno con su fuente propia).
3. Capturar las constancias en **Captura de constancias** (celdas amarillas) con el ejercicio del libro.
4. Revisar **Catálogo de instituciones** (hoja 6) como referencia de entidad legal + periodo para la clasificación.
5. Revisar las tres hojas de escenarios del ejercicio y el **Comparador de escenarios** (que compara RESICO, sueldos y actividad empresarial de ese año).
6. Ejecutar las pruebas descritas en **Pruebas y validación**.

## Catálogo de instituciones (hoja 6)

Cada libro tiene **11 hojas**. La hoja 6, **"Catálogo de instituciones"**, es una referencia de entidad legal + periodo para clasificar por entidad pagadora y vigencia, no por marca comercial. Sus campos son `Marca`, `Tipo`, `Entidad legal`, `RFC de la entidad`, `Vigencia desde`, `Vigencia hasta` y `Notas`; no calcula ISR ni dictamina exenciones.

Los datos no confirmados (RFC, razón social exacta y fechas de vigencia) se dejan como **"Pendiente de completar"**: no se inventan valores ni se copian datos de constancias. La nota de Nu registra la etapa SOFIPO y la etapa como banco desde el 6 de agosto de 2026 (fecha reportada) como **"requiere verificación con fuente oficial"**; ninguna lógica altera el régimen ni automatiza el cambio de clasificación.

La validación profesional (H1) de los puntos "Pendiente de validar" sigue pendiente y no se automatiza.

## Regenerar los libros por ejercicio

`scripts/build_workbook.py` acepta `--year 2025|2026|both`:

- `--year 2025` genera `plantilla/plantilla_2025.xlsx` (11 hojas, solo parámetros de 2025).
- `--year 2026` genera `plantilla/plantilla_2026.xlsx` (11 hojas, solo parámetros de 2026).
- Sin `--year` (equivalente a `--year both`) se generan **ambos** libros; así siguen funcionando los comandos anteriores. Con `--out nombre.xlsx` y `both`, las salidas son `nombre_2025.xlsx` y `nombre_2026.xlsx` en la misma carpeta.

```sh
uv venv .venv
uv pip install --python .venv/bin/python -r scripts/requirements.txt
.venv/bin/python scripts/build_workbook.py --help
.venv/bin/python scripts/build_workbook.py            # ambos libros
.venv/bin/python scripts/verify_workbook.py           # verifica ambos
.venv/bin/python scripts/verify_workbook.py plantilla/plantilla_2025.xlsx
.venv/bin/python scripts/verify_workbook.py plantilla/plantilla_2026.xlsx
.venv/bin/pytest -q
```

`scripts/verify_workbook.py` acepta la ruta de un libro y, opcionalmente, `--year` para exigir un ejercicio concreto. Comprueba las 11 hojas, las fórmulas nativas, los nombres de rango y los parámetros públicos del ejercicio; no compara contra datos de constancias reales.

## Abrir el libro en Excel o en LibreOffice Calc

`plantilla/plantilla_2025.xlsx` y `plantilla/plantilla_2026.xlsx` funcionan igual en **Excel** y en **LibreOffice Calc**: no hay un archivo distinto según el programa. Todas las fórmulas se escriben desde el generador con los nombres completos y entre comillas de las hojas (`'Captura de constancias'!` y `'Clasificación de inversiones'!`). Así Calc no muestra `#NAME?` y "Clasificación de inversiones", los escenarios y el comparador recalculan sin errores. No se eliminan fórmulas ni se pegan resultados: tasas, tarifas y reglas fiscales quedan idénticas.

La opción `--compat libreoffice` se conserva por **retrocompatibilidad** con invocaciones anteriores: es una operación neutra (no-op) que genera exactamente el mismo libro que por defecto.

```sh
.venv/bin/python scripts/build_workbook.py --year 2025 --compat libreoffice --out plantilla/plantilla_2025.xlsx
.venv/bin/python scripts/verify_workbook.py plantilla/plantilla_2025.xlsx --compat libreoffice
```

Si `soffice` está disponible, se puede recalcular en modo headless y comprobar que el libro por defecto no muestra `#NAME?`:

```sh
soffice -env:UserInstallation=file:///tmp/perfil_calc_isr --headless \
  --convert-to xlsx:"Calc MS Excel 2007 XML" --outdir /tmp/recalc_isr \
  plantilla/plantilla_2025.xlsx
```

## Flujo de generación local (datos personales)

El generador `scripts/build_workbook.py` acepta `--year`, `--data RUTA_CSV` y `--out RUTA_XLSX`. El CSV `entradas/constancias/2025/comparativa.example.csv` está **sanitizado y versionado**: usa la misma cabecera que el archivo real, con filas ficticias etiquetadas como "Ejemplo ilustrativo" y sin el identificador fiscal ni los montos reales.

### Libro publicable (sin `--data`)

Sin `--data`, el generador lee el CSV de ejemplo y escribe `plantilla/plantilla_2025.xlsx` y `plantilla/plantilla_2026.xlsx`: son los **libros publicables**, sin datos sensibles. Están ignorados por Git (Opción B) y se regeneran con:

```sh
.venv/bin/python scripts/build_workbook.py
.venv/bin/python scripts/verify_workbook.py
```

### Libro con datos reales (solo en local)

Los datos personales se leen únicamente en local desde `entradas/constancias/2025/comparativa.csv` (carpeta ignorada). Para generar un libro con datos reales, indica `--data` y dirige la salida a `salidas/` (también ignorada):

```sh
.venv/bin/python scripts/build_workbook.py --year 2025 \
  --data entradas/constancias/2025/comparativa.csv \
  --out salidas/plantilla_2025.xlsx

.venv/bin/python scripts/build_workbook.py --year 2026 \
  --data entradas/constancias/2025/comparativa.csv \
  --out salidas/plantilla_2026.xlsx
```

Si se omiten `--year` y `--out`, con `--data` se generan ambos libros en `salidas/`; en todos los casos los libros con datos reales quedan dentro de `salidas/` (ignorado).

### Extracción de constancias en Markdown

`docs/constancias_2025.md` es un archivo **local e ignorado**; se regenera con `scripts/render_constancias.py`, cuyos defaults son precisamente CSV real local → Markdown local:

```sh
.venv/bin/python scripts/render_constancias.py
```

La versión sanitizada y versionada es `docs/constancias_2025.example.md`.

### Regla de privacidad

Ningún PDF/XML/CSV real ni libro generado con datos reales se sube al repositorio: `entradas/constancias/`, `salidas/` y `docs/constancias_2025.md` están cubiertos por `.gitignore`. Para comprobar que no hay fugas, genera los patrones sensibles solo en local (nunca versionados) y revisa:

```sh
git status --porcelain
git grep -n -f <patrones_locales>
```

## Configuración de OpenCode

`opencode.jsonc` define el agente por defecto (`coordinator`) y el servidor MCP local `excel`. Los cambios se recargan con `/reload`. Para comprobar el MCP: `opencode mcp list`.

## Flujo SDD (spec-driven-development)

El repositorio usa la skill oficial `spec-driven-development` con cuatro fases y gates humanos:

```
coordinator → spec.md (aprobada por ti)
   → planner → tasks/plan.md + tasks/todo.md
   → implementer → una tarea por turno (TDD)
   → reviewer → auditoría sin edición
```

- **`specs/spec-isr-intereses.md`**: especificación con objetivos, comandos, estructura, pruebas, límites y criterios.
- **`tasks/plan.md`**: plan técnico con dependencias, orden, riesgos y checkpoints.
- **`tasks/todo.md`**: tareas con criterio de aceptación, verificación y archivos tocados.
- **Agentes** en `.opencode/agents/`: `coordinator`, `planner`, `implementer`, `reviewer`.
- **Skills** en `.opencode/skills/`: las seis skills SDD más `excel-accessibility` (adaptación local).

Regla de oro: no se avanza de fase sin aprobación humana, y ninguna regla marcada como “Pendiente de validar” en `docs/estado_validacion.md` se automatiza.

## Fuentes oficiales y de referencia

Verificación: 29/11/2026. Los PDF en `fuentes/oficiales/` y `fuentes/transcripcion/` son **referencia local** y no se versionan (reglas en `.gitignore`).

### Fuentes verificadas

| Fuente | Uso en el modelo | URL oficial |
|---|---|---|
| LISR consolidada (última reforma aplicable a 2025/2026: DOF 01-04-2024) | Arts. 8, 93, 133–136, 150, 151, 152, 113-E a 113-J | https://www.diputados.gob.mx/LeyesBiblio/pdf/LISR.pdf |
| Ficha de reformas de la LISR (incluye decreto DOF 13-11-2026) | Control de texto vigente vs. texto futuro | https://www.diputados.gob.mx/LeyesBiblio/ref/lisr.htm |
| Decreto de reforma LISR, DOF 13-11-2026 | No modifica arts. 93/134/135/150; vigencia 01-01-2027 | https://sidof.segob.gob.mx/notas/5803758 |
| LIF 2025 (abrogada 01-01-2026) | Art. 21: retención anual 0.50 % | https://www.diputados.gob.mx/LeyesBiblio/abro/lif_2025/Ley_de_Ingresos_2025-Abro.pdf |
| LIF 2026 | Art. 24: retención anual 0.90 % | https://www.diputados.gob.mx/LeyesBiblio/pdf/LIF_2026.pdf |
| Ficha LIF 2026 | Publicación DOF 07-11-2025, sin reforma en 2026 | https://www.diputados.gob.mx/LeyesBiblio/ref/lif_2026.htm |
| RMF 2025 | Capítulos 3.13, 3.16 y 3.17 | https://www.sat.gob.mx/minisitio/NormatividadRMFyRGCE/documentos2025/rmf/rmf/RMF_2025-30122024.pdf |
| Anexo 8 RMF 2025 | Tarifa anual 2025 (11 tramos) | https://www.sat.gob.mx/minisitio/NormatividadRMFyRGCE/documentos2025/rmf/anexos/Anexo8_RMF2025-30122024.pdf |
| RMF 2026 | Capítulos 3.13, 3.16 y 3.17 | https://www.sat.gob.mx/minisitio/NormatividadRMFyRGCE/documentos2026/rmf/rmf/RMF_2026-DOF-28122025.pdf |
| Anexo 8 RMF 2026 | Tarifa anual 2026 (11 tramos) | https://www.sat.gob.mx/minisitio/NormatividadRMFyRGCE/documentos2026/rmf/anexos/Anexo-8-RMF-2026_DOF-28122025.pdf |
| DOF de anexos RMF 2026 | Publicación original de las tarifas | https://dof.gob.mx/nota_detalle_popup.php?codigo=5777219 |
| INEGI, boletín UMA 2025 | UMA diaria $113.14 / anual $41,273.52 | https://www.inegi.org.mx/contenidos/saladeprensa/boletines/2025/uma/uma2025.pdf |
| INEGI, boletín UMA 2026 | UMA diaria $117.31 / anual $42,794.64 | https://www.inegi.org.mx/contenidos/saladeprensa/boletines/2026/uma/uma2026.pdf |

### Fuentes pendientes de incorporar

| Fuente | Para qué | Dónde localizarla |
|---|---|---|
| Reglamento de la LISR, art. 96 | Agrupación de cuentas por entidad legal (hoy con fuente secundaria) | Índice Cámara: https://www.diputados.gob.mx/LeyesBiblio/index.htm · DOF: https://sidof.segob.gob.mx/busquedaAvanzada/busqueda |
| RMF 2025, modificaciones 1a–5a | Cotejo completo del ejercicio 2025 (se tiene la 6a) | Índice SAT: https://www.sat.gob.mx/minisitio/NormatividadRMFyRGCE/ |
| RMF 2026, modificaciones 1a–3a | Cotejo completo del ejercicio 2026 (se tiene la 4a) | Índice SAT: https://www.sat.gob.mx/minisitio/NormatividadRMFyRGCE/ |
| DOF de las resoluciones originales de las RMF 2025 y 2026 | Sustentación legal (el SAT advierte que su portal es referencia) | DOF: https://sidof.segob.gob.mx/busquedaAvanzada/busqueda |

Estos puntos permanecen como **“Pendiente de validar”** en `docs/estado_validacion.md` y no se automatizan.

### Skills SDD instaladas desde skills.sh

- **spec-driven-development** — https://www.skills.sh/addyosmani/agent-skills/spec-driven-development · repositorio: https://github.com/addyosmani/agent-skills
- **accessibility** (WCAG 2.2) — https://www.skills.sh/addyosmani/web-quality-skills/accessibility · repositorio: https://github.com/addyosmani/web-quality-skills
- **excel-accessibility** — adaptación local complementaria para el libro de Excel (`.opencode/skills/excel-accessibility/SKILL.md`).

Instalación equivalente (si `npx` está disponible):

```sh
npx skills add https://github.com/addyosmani/agent-skills --skill spec-driven-development
npx skills add https://github.com/addyosmani/web-quality-skills --skill accessibility
```
