# Plan técnico — deltas de privacidad y parámetros Anexo 8

Derivado de `specs/capability-map.md`, `specs/SPEC-privacidad-datos.md` y `specs/SPEC-parametros-anexo8.md` (aprobados por el humano). Los dos deltas son cambios sobre la spec base ya publicada e implementada `specs/spec-isr-intereses.md`; al final se integran en esa misma spec.

Esta planificación **no escribe código ni modifica el libro `.xlsx`**: solo ordena tareas para las sesiones de implementación posteriores.

## Estado previo (spec base)

- `specs/spec-isr-intereses.md` ya está publicada; T01–T07 del plan anterior están completados.
- T08 (validación profesional de puntos pendientes) sigue pendiente y **no es automatizable**: permanece como tarea humana.
- `docs/estado_validacion.md` lista los puntos "Pendiente de validar": ninguno se convierte en automatización; solo se documenta su estado.

## Componentes y dependencias

| Componente / delta | Depende de | Entregable | Orden |
|---|---|---|---|
| `privacidad-datos` — contrato de datos | spec base, matriz jurídica, CSV local ignorado | `comparativa.example.csv`, firma CLI del generador | 1 |
| `privacidad-datos` — generador sin datos reales | contrato de datos | `scripts/build_workbook.py` sin constantes sensibles | 2 |
| `privacidad-datos` — verificación sanitizada | generador | `scripts/verify_workbook.py` sin valores reales | 3 |
| `privacidad-datos` — Markdown local | contrato de datos | `docs/constancias_2025.example.md`, `scripts/render_constancias.py` | paralelo a 2–3 |
| `privacidad-datos` — cierre de fugas | generador + verificación | libro sanitizado, `.gitignore`, `README.md`, `git status` limpio | 4 |
| `parametros-anexo8` — tarifas | cierre de privacidad; Anexo 8 2025/2026 (locales, ignorados) | tablas en `docs/parametros.md` con 4 columnas por tramo | 5 |
| `parametros-anexo8` — reglas RMF | cierre de privacidad; RMF 2025/2026 | `docs/matriz_juridica.md` con 3.16.3 y 3.17.3 | paralelo a 5 |
| `parametros-anexo8` — libro y estado | tarifas + reglas | nota de parcialidades en el libro, `docs/estado_validacion.md` | 6 |
| Integración de deltas | ambos deltas validados | `specs/spec-isr-intereses.md` consolidada | 7 |

Interfaces (según `specs/capability-map.md`):
- `privacidad-datos` expone `scripts/build_workbook.py [--data RUTA_CSV] [--out RUTA_XLSX]`; sin `--data` usa filas de ejemplo sanitizadas.
- `parametros-anexo8` consume solo hojas de parámetros y la matriz jurídica; **no lee constancias reales**.

## Orden de implementación

Secuencial, por dependencia:

1. Fijar el contrato de datos y el CSV de ejemplo (sin valores sensibles).
2. Quitar las constantes con datos reales del generador y leer el CSV/example.
3. Ajustar `verify_workbook.py` para que valide el libro sanitizado.
4. Cerrar fugas: Markdown de ejemplo + renderizador local, regenerar el libro publicable, ignorar `salidas/`, documentar README. **Checkpoint CP2 antes de pasar al siguiente delta.**
5. Extraer y documentar tarifas mensuales y de pagos provisionales 2025/2026.
6. Documentar reglas 3.16.3 y 3.17.3 en la matriz (paralelo al paso 5).
7. Nota informativa de parcialidades en el libro y actualización de `estado_validacion.md` solo si aparece un criterio no confirmado.
8. Integrar ambos deltas en `specs/spec-isr-intereses.md`.

No se modifica la lógica fiscal: los deltas solo cambian la procedencia de los datos de captura y la documentación normativa.

## Paralelo vs secuencial

- **Secuencial:** CSV de ejemplo → generador → verificación → regeneración del libro. `verify_workbook.py` depende del libro generado; no tiene sentido ajustarlo antes.
- **Secuencial entre deltas:** `parametros-anexo8` empieza solo después del checkpoint CP2 de `privacidad-datos` (el capability map lo exige para detener la exposición antes de seguir tocando el libro).
- **En paralelo dentro de `privacidad-datos`:** el Markdown sanitizado y `scripts/render_constancias.py` (tarea P4) no dependen del generador, solo del contrato del CSV; pueden ejecutarse mientras P2/P3.
- **En paralelo dentro de `parametros-anexo8`:** la extracción de tarifas (A1) y la adición de reglas a la matriz (A2) tocan archivos distintos y solo dependen de los PDF locales. La nota en el libro (A3) también es independiente de A1/A2, pero debe esperar a que el libro ya esté sanitizado.
- **Secuencial al final:** la integración de los deltas en la spec base (A5) requiere que ambos deltas estén validados.

## Riesgos y mitigaciones

| Riesgo | Mitigación |
|---|---|
| Fuga de datos sensibles en `build_workbook.py` (constante `CONSTANCIAS_2025`) y en `verify_workbook.py` (expectativas con valores reales) | Reemplazar por lectura del CSV de ejemplo / por expectativas derivadas del CSV; verificación de fugas con patrones generados en local desde el CSV ignorado (ver CP1) |
| El libro publicable se regenere todavía con datos reales | Generar siempre desde `comparativa.example.csv` sin `--data`; `verify_workbook.py` debe pasar con ese libro |
| Datos reales que se suban por accidente en `salidas/` o en el Markdown local | `.gitignore` cubre `entradas/constancias/`, `entradas/estados_de_cuenta/`, `docs/constancias_2025.md` y debe cubrir `salidas/`; `git status` limpio antes del checkpoint |
| Reutilizar tarifas 2025 en 2026 sin verificación | Cada tabla lleva su fuente y fecha de verificación; comparación explícita entre ejercicios antes de documentar |
| Mezclar reglas de ejercicios (p. ej., facilidad de $20,000 solo 2025) | La matriz ya distingue ejercicio por regla; no trasladar valores entre años sin fuente propia |
| Automatizar un punto "Pendiente de validar" | Los puntos de `docs/estado_validacion.md` siguen siendo tarea humana; el libro los muestra como "Requiere revisión", sin dictamen automático |
| Datos sensibles ya presentes en commits anteriores | Fuera del alcance de los deltas; se registra como pregunta abierta, no como tarea automática |
| Conflicto entre `.gitignore` (`plantilla/*.xlsx`) y el "libro versionado" de la spec | Pregunta abierta al coordinador; no se decide en esta planificación |

## Checkpoints de verificación

- **CP0 (dado):** capability map y ambos deltas aprobados por el humano.
- **CP1 — scripts y datos limpios:** tras P1–P3. `grep` sobre archivos versionados sin RFC ni montos reales (usar archivo de patrones generado en local desde el CSV ignorado); `.venv/bin/python scripts/build_workbook.py --help` muestra `--data/--out`; `.venv/bin/python scripts/verify_workbook.py` pasa con el libro sanitizado; `.venv/bin/pytest -q` en verde.
- **CP2 — repo publicable:** tras P4–P6. `git status --porcelain` no muestra CSV/PDF/XML reales ni libro con datos reales; `docs/constancias_2025.md` sigue ignorado; README documenta el flujo local. **Gate humano:** solo después de CP2 se inicia `parametros-anexo8`. Decisión humana (2026-12-02): **Opción B** — `plantilla/plantilla_isr_intereses.xlsx` permanece ignorado y no versionado; se regenera con `build_workbook.py` desde el CSV de ejemplo. Fase 2 confirmada.
- **CP3 — trazabilidad jurídica:** tras A1–A2. `docs/parametros.md` y `docs/matriz_juridica.md` contienen las tarifas de ambos ejercicios con sus cuatro columnas por tramo y las reglas 3.16.3/3.17.3 con URL oficial; ningún valor de 2025 se reutiliza en 2026 sin nota de verificación. Revisión manual contra los Anexo 8 locales.
- **CP4 — libro y validación:** tras A3–A4. `.venv/bin/python scripts/verify_workbook.py` y `.venv/bin/pytest -q` en verde; la nota de parcialidades existe y no toca fórmulas de ISR; las reglas pendientes siguen marcadas como tal.
- **CP5 — cierre:** spec base consolidada con ambos deltas integrados y aprobación humana final.

Nota sobre la verificación de fugas: los patrones sensibles se generan **en local** a partir del CSV ignorado (`entradas/constancias/2025/comparativa.csv`) en un archivo temporal no versionado; luego se aplica `git grep -n -f <patrones>` sobre archivos versionados. Así no se transcriben valores sensibles en `tasks/`.

## Preguntas abiertas para el coordinador

1. `SPEC-privacidad-datos` pregunta si el CSV de ejemplo usa ceros o montos ficticios etiquetados. Recomendación de la spec: montos ficticios con etiqueta visible. Esta planificación asume esa recomendación.
2. ¿Conservar `docs/constancias_2025.md` solo en local y regenerable, o eliminarlo? Recomendación de la spec: conservarlo ignorado y regenerable. Esta planificación asume esa recomendación.
3. `SPEC-parametros-anexo8` pregunta si las tarifas mensuales/provisionales se parametrizan en hojas nuevas o solo se documentan como referencia. Recomendación de la spec: parametrizar en el libro solo si este las usa; si no, documentar en `docs/parametros.md`. Esta planificación asume la documentación como referencia hasta que se confirme lo contrario.
4. ¿La columna "Diferencia constancia vs cálculo" se agrega en este delta o se difiere? Recomendación de la spec: diferir si no hay fórmula auditada. Esta planificación la deja como valoración pendiente, sin implementarla.
5. Conflicto detectado: `.gitignore` excluye `plantilla/*.xlsx`, pero la spec habla del "libro versionado" sanitizado. ¿Se fuerza el añadido (`git add -f`) o se ajusta `.gitignore`? (No se decide aquí.)
6. `scripts/verify_workbook.py` contiene hoy expectativas con datos reales. La spec exige que pase con el libro sanitizado; ¿se parametrizan las expectativas desde el CSV de ejemplo o se sustituyen por literales ficticios? (Esta planificación asume parametrizar desde el CSV de ejemplo.)

## Fase 3 — `catalogo-instituciones-y-estados` (tercer delta aprobado)

El humano aprobó también `specs/SPEC-catalogo-instituciones-y-estados.md` (según confirmación del coordinador, 2026-12-02). Esta sección se **agrega** al plan ya existente: no reescribe las Fases 1 y 2 ni sus tareas auditadas P1–P6 y A1–A5. La spec base `specs/spec-isr-intereses.md` sigue siendo la única fuente de verdad vigente; al cierre de esta fase se integra el delta y se marca como `implemented` (registro histórico).

### Estado previo al iniciar la Fase 3

- P1–P6 y A1–A5 completados y auditados; CP1–CP5 superados.
- `specs/spec-isr-intereses.md` consolidada con los deltas `privacidad-datos` y `parametros-anexo8` (Opción B: libro ignorado y regenerable).
- H1 sigue pendiente y no automatizable; la Fase 3 no lo convierte en tarea automática.
- El libro publicable se genera desde `comparativa.example.csv` sin `--data`; cualquier libro con datos reales queda en `salidas/` (ignorado).

### Componentes y dependencias (Fase 3)

| Componente / tarea | Depende de | Entregable | Orden |
|---|---|---|---|
| C1 — matriz jurídica | Delta aprobado; matriz vigente | Filas LIF 2025 art. 21, LIF 2026 art. 24, Art. 96 RLISR (fuente secundaria/cotejar), tercer transitorio DOF 27-ene-2016 (límite 5×UMA anual: 206,367.60 en 2025 y 213,973.20 en 2026); estados ajustados | 1 |
| C2 — sustento UMA y LIF en parámetros | Delta aprobado; C1 para coherencia de redacción | `docs/parametros.md` con el sustento UMA y las URLs de LIF; tasas y tarifas sin cambio | 2 |
| C3 — estado de validación | C1 + C2 | Puntos resueltos sacados de "Pendiente de validar"; exceso SOFIPO y Nu como advertencias; nada automatizado | 3 |
| C4 — pruebas TDD del catálogo | Contrato de hojas del delta | `tests/test_calc.py` en rojo: 15 hojas, cabeceras del catálogo, marcadores "Pendiente de completar", nota de Nu "requiere verificación" | 4 (paralelo a C1–C3) |
| C5 — hoja "Catálogo de instituciones" | C4 (tests) + C1–C3 (criterio por entidad/periodo) | `scripts/build_workbook.py` genera 15 hojas; catálogo sin datos inventados; sin lógica de régimen | 5 |
| C6 — verificación del libro | C5 | `scripts/verify_workbook.py` espera 15 hojas y valida estructura del catálogo sin dictaminar reglas | 6 |
| C7 — arquitectura y README | C5 + C6 | `docs/arquitectura.md` y `README.md` a 15 hojas y con la nota de estado del catálogo | 7 (paralelo a C6) |
| C8 — integración y cierre | C1–C7 | `specs/spec-isr-intereses.md` integrada; delta marcado `implemented` como registro histórico | 8 |

Interfaces: la hoja nueva es solo referencia de entidad legal + periodo; **no sustituye** la captura ni las fórmulas de exención. El verificador comprueba estructura, no dictamina reglas.

### Orden de implementación (Fase 3)

Secuencial por dependencia, con los paralelos indicados:

1. C1 documenta la normativa y los estados en la matriz.
2. C2 añade el sustento UMA y las URLs de LIF sin tocar tasas ni tarifas.
3. C3 depende de C1 y C2: su tabla debe reflejar exactamente los estados ya documentados.
4. C4 escribe primero las pruebas (TDD): con el generador actual de 14 hojas deben fallar en rojo. Puede ejecutarse en paralelo a C1–C3 porque solo depende del contrato del delta.
5. C5 implementa la hoja nueva hasta poner en verde las pruebas de C4.
6. C6 ajusta el verificador de 14 a 15 hojas y comprueba la estructura del catálogo.
7. C7 actualiza arquitectura y README (en paralelo a C6, una vez que C5 existe).
8. C8 integra el delta en la spec base y lo marca como implementado. Requiere aprobación humana final.

La lógica fiscal ya auditada no se modifica: no se prorratea el excedente SOFIPO, no se traslada la regla bancaria 3.16.6 y no se automatiza el cambio de Nu.

### Paralelo vs secuencial (Fase 3)

- **En paralelo:** C1 y C2 (archivos distintos), y C4 (tests) con C1–C3; C7 con C6.
- **Secuencial:** C3 después de C1+C2; C5 después de C4; C6 después de C5; C8 al final, tras C1–C7.
- **Secuencial respecto a Fases 1–2:** la Fase 3 arranca solo con CP5 cerrado (spec base consolidada y tareas A1–A5 auditadas), igual que la Fase 2 arrancó tras CP2.

### Riesgos y mitigaciones (Fase 3)

| Riesgo | Mitigación |
|---|---|
| Inventar RFC, razones sociales o fechas en el catálogo | Todo dato no verificado se escribe literalmente como "Pendiente de completar"; revisión manual y prueba que lo comprueba; no se copia valor alguno de constancias |
| Automatizar el cambio de Nu a banco sin fuente oficial | Solo nota textual "requiere verificación" con la fecha reportada; ninguna fórmula decide régimen; revisión de `build_workbook.py` y `calc.py` |
| Trasladar la regla bancaria 3.16.6 ("la parte que exceda") a SOFIPO | El exceso del límite SOFIPO queda como única advertencia; sin gravamen proporcional; pruebas de exención existentes siguen en verde |
| Desincronizar estados entre matriz, parámetros y estado de validación | C3 se ejecuta después de C1+C2; checkpoint CP6 de coherencia; H1 sigue pendiente |
| Cambiar tasas o tarifas al documentar LIF/UMA | C2 prohíbe explícitamente el cambio; revisión del diff contra `docs/parametros.md` vigente |
| Romper el libro al pasar de 14 a 15 hojas | C4 en rojo, C5 en verde, C6 con verificador a 15; CP7 con `pytest` y `verify_workbook.py` |
| El delta dice `Status: proposed` aunque el humano lo aprobó | Se registra la aprobación y se marca `implemented` en C8 sin borrar el historial; discrepancia del encabezado se eleva como pregunta abierta |
| La nota "para SOFIPO es interpretación no confirmada" en la hoja de parámetros del libro quede desfasada | No se decide en esta planificación: pregunta abierta al coordinador; no se agrega como tarea automática |

### Checkpoints de verificación (Fase 3)

- **CP6 — trazabilidad normativa:** tras C1–C3. La matriz contiene las cuatro filas nuevas y los estados ajustados (agrupación resuelta, UMA cerrada, varias SOFIPO = criterio por entidad, exceso = única advertencia); `docs/parametros.md` tiene el sustento UMA y las URLs de LIF sin cambiar tasas ni tarifas; `docs/estado_validacion.md` ya no lista como pendientes los puntos resueltos y conserva solo las advertencias de exceso SOFIPO y Nu; H1 sigue `[ ]`. Revisión manual.
- **CP7 — libro y pruebas:** tras C4–C6. `.venv/bin/python scripts/build_workbook.py && .venv/bin/python scripts/verify_workbook.py && .venv/bin/pytest -q` en verde; el libro tiene 15 hojas; el catálogo no contiene datos inventados; no hay fórmula de gravamen proporcional; el diff de `build_workbook.py` no toca la lógica fiscal.
- **CP8 — cierre:** tras C7–C8. Arquitectura y README describen 15 hojas; `specs/spec-isr-intereses.md` integra el delta sin contradicciones; el delta queda marcado `implemented` como registro histórico; aprobación humana final.

### Preguntas abiertas para el coordinador (Fase 3)

1. El delta trae tres preguntas con recomendación afirmativa: catálogo solo con datos públicos/verificados y el resto como "Pendiente de completar"; nota de Nu con fecha reportada y estado "requiere verificación" sin alterar cálculos; hoja nueva que eleva el libro a 15 hojas en vez de integrarla en "Clasificación de inversiones". Esta planificación asume las tres recomendaciones (coinciden con lo aprobado); confirmar si el humano decidió otra cosa.
2. El encabezado del delta conserva `Status: proposed` aunque el humano aprobó su contenido. Se asume marcarlo `implemented` en C8 sin reescribir el historial; confirmar si se prefiere otro rótulo.
3. En `scripts/build_workbook.py`, la fila "5 × UMA anual" de los parámetros aún dice "para SOFIPO es interpretación no confirmada" y su estado es "Parcial", mientras el delta da por cerrada la conversión salario mínimo → UMA y deja solo el exceso como advertencia. No se agrega una tarea para cambiar esa nota: ¿se ajusta dentro de C5 o se difiere?
4. Los puntos restantes de `docs/estado_validacion.md` (Sociedades financieras comunitarias, facilidad $20,000 para 2026, criterios SAT de acreditamiento, constancia única con dos productos, saldos promedio parciales o no extraíbles) permanecen como "Requiere revisión" y siguen dependiendo de H1. La Fase 3 no los automatiza.
