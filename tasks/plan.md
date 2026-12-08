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

## Fase 4 — uso real, compatibilidad y declaraciones 2025

El humano aprobó los seis deltas `anios-separados`, `libreoffice-compat`, `proteccion-edicion`, `regimenes-mismos-ingresos`, `catalogo-entidades` y `declaraciones-resico-2025`, así como el capability map actualizado. Esta sección se **agrega** al plan existente: no reescribe las Fases 1, 2 y 3 ni sus tareas P1–P6, A1–A5 y C1–C8 (todas `[x]`) ni la tarea H1 (`[ ]`, no automatizable). Las recomendaciones de todas las preguntas abiertas quedan aceptadas y se registran como decisiones, no como requisitos nuevos.

### Estado previo (Fase 4)

- P1–P6, A1–A5 y C1–C8 completados y auditados; CP1–CP8 superados.
- `specs/spec-isr-intereses.md` es la única fuente de verdad vigente. Sigue en pie la Opción B: los libros sanitizados se regeneran y no se versionan.
- H1 sigue `[ ]` y no automatizable. Los puntos bajo "Pendiente de validar" en `docs/estado_validacion.md` permanecen como "Requiere revisión".
- Los XML, PDF, CSV y las carpetas de declaraciones, CFDI y deducibles se leen solo en local; ningún dato sensible se versiona ni se transcribe en `tasks/`.

### Componentes y dependencias (Fase 4)

| Tarea | Módulo | Depende de | Entregable | Orden |
|---|---|---|---|---|
| D1 | `anios-separados` | — | Generador con `--year 2025|2026`; dos libros con menos hojas; salidas locales ignoradas y libros públicos sanitizados; README/arquitectura al final | 1 |
| D2 | `libreoffice-compat` | D1 | Opción `--compat libreoffice` (o equivalente); sin `#NAME?` en "Clasificación de inversiones"; verificación headless si está disponible; sin cambiar lógica fiscal | 2 (paralelo con D3) |
| D3 | `proteccion-edicion` | D1 | Protección que permite `formatColumns`/`formatRows`; fórmulas bloqueadas si es posible en Calc; leyenda actualizada | 3 (paralelo con D2) |
| D4 | `regimenes-mismos-ingresos` | D1 | Celda editable única de ingreso anual → B10 de RESICO/Sueldos/Actividad; celda única de interés → B7; B15 queda como fórmula | 4 |
| D5 | `catalogo-entidades` | D1 | `RfcE` y `NomDenRazSocE` de XML locales; marca Comercial/Nu separada; "Pendiente de completar" si falta dato; solo en libros locales | 5 |
| D6 | `declaraciones-resico-2025` | D1 + D4 | Ingreso e ISR de mayo–diciembre a la celda única; CFDI solo como control; deducibles solo en Sueldos/Actividad y deducciones personales; decisión de no anual como pendiente | 6 |
| D7 | verificación final | D1–D6 | `pytest`, verificación de ambos libros, `git status` sin datos sensibles, integración de los seis deltas y marcado como `implemented` conservando historial | 7 |

Interfaces (según `specs/capability-map.md`):
- D1 expone `scripts/build_workbook.py --year 2025|2026`; produce los libros con datos reales en `salidas/` (ignorados) y los libros públicos sanitizados desde `comparativa.example.csv`.
- D2 solo cambia la sintaxis/recalc de las fórmulas; no la lógica fiscal.
- D4 consume una celda editable única por ejercicio y la refleja en las tres hojas de régimen.
- D5 es solo referencia: no calcula ni dictamina.
- D6 lee archivos locales ignorados; no sube ningún dato.

### Orden de implementación (Fase 4)

Secuencial por dependencia, con los paralelos indicados:

1. D1 fija `--year`, reduce las hojas de cada libro, regenera los dos libros y **al final** actualiza `README.md` y `docs/arquitectura.md`.
2. D2 y D3 se ejecutan **en paralelo** tras D1: D2 ajusta la escritura de fórmulas para Calc; D3 ajusta protección y leyenda. Ninguno toca tasas, tarifas ni resultados.
3. D4 arranca tras D1: define la celda única de ingreso y la de interés en "Inicio y guía" y las conecta con las tres hojas de régimen.
4. D5 arranca tras D1: extrae entidad legal y RFC de los XML locales; el libro público conserva placeholders.
5. D6 arranca tras D1 y D4: consume la celda única y alimenta el escenario 2025 con las declaraciones reales.
6. D7 cierra e integra los seis deltas en la spec base y marca cada delta como `implemented` sin borrar su historial.

No se modifica la lógica fiscal ya auditada (tarifa anual, RESICO, exención SOFIPO/SOCAP) y no se automatiza ninguna regla pendiente.

### Paralelo vs secuencial (Fase 4)

- **En paralelo:** D2 y D3 (tras D1; archivos de fórmulas y protección/leyenda, sin dependencia entre sí).
- **Secuencial:** D1 primero; D4 y D5 después de D1; D6 después de D1 + D4; D7 al final, tras D1–D6.
- **Respecto a fases anteriores:** la Fase 4 arranca solo con CP8 cerrado (Fase 3 integrada y C1–C8 auditados), igual que la Fase 3 arrancó tras CP5.

### Riesgos y mitigaciones (Fase 4)

| Riesgo | Mitigación |
|---|---|
| Mezclar parámetros, tasas o reglas de 2025 y 2026 | `--year` obligatorio en cada generación; cada libro contiene solo su ejercicio; CP9 revisa las hojas de ambos |
| `#NAME?` en Calc en la hoja de clasificación | Opción `--compat libreoffice`; verificación con LibreOffice headless si está disponible; nunca pegar resultados ni eliminar fórmulas |
| La protección impida ensanchar columnas | Permitir `formatColumns`/`formatRows`; si Calc lo exige, desactivar protección con advertencia visible en la leyenda |
| Duplicar ingreso o interés entre regímenes | Una sola celda editable por ejercicio para ingreso y otra para interés; B15 permanece como fórmula; revisión del diff |
| Inventar RFC o razón social en el catálogo | Usar solo `RfcE`/`NomDenRazSocE` de XML locales; todo lo demás literalmente "Pendiente de completar"; solo en libros ignorados |
| Subir declaraciones, CFDI o deducibles | `.gitignore` cubre las tres carpetas (confirmar sin duplicar); `git status --porcelain` y `git check-ignore` en CP10 |
| Restar deducibles de la base RESICO | Regla explícita: Art. 113-E, sin deducción; deducibles solo en Sueldos/Actividad y deducciones personales con límite; revisión de fórmulas y pruebas |
| Dar por correcta la decisión de no presentar la anual 2025 | Documentarla como "criterio sujeto a validación" (RMF 3.13.8 + Cap. VI) ligado a H1; nunca como hecho confirmado |
| Transcription de valores sensibles a `tasks/` | Solo se nombran rutas y atributos (`RfcE`, `NomDenRazSocE`); los patrones de fuga se generan en local desde archivos ignorados |

### Checkpoints de verificación (Fase 4)

- **CP9 — libros separados y compatibles:** tras D1–D3. Existen los dos libros del ejercicio con menos hojas y solo sus parámetros; "Clasificación de inversiones" no muestra `#NAME?` en Calc (headless si está disponible); se pueden ensanchar columnas y la leyenda explica qué se puede editar; README y arquitectura describen ambos libros; `.venv/bin/python scripts/verify_workbook.py` y `.venv/bin/pytest -q` en verde; `git status --porcelain` sin datos reales.
- **CP10 — datos reales y privacidad:** tras D4–D6. Las celdas únicas alimentan los tres regímenes y B15 sigue siendo fórmula; el catálogo con entidad/RFC existe solo en libros locales y el público conserva placeholders; la hoja 2025 RESICO toma el ingreso de mayo–diciembre con supuesto marcado si falta dato; CFDI solo como control; ningún deducible resta la base RESICO; la decisión de no anual aparece como pendiente de validación; las tres carpetas nuevas están ignoradas y `git status` está limpio. H1 sigue `[ ]`.
- **CP11 — cierre e integración:** tras D7. `specs/spec-isr-intereses.md` integra los seis deltas sin contradicciones; cada delta queda `implemented` con fecha y contenido histórico conservado; el capability map refleja la aprobación; `pytest`, verificación de ambos libros y `git status` en verde; aprobación humana final. H1 sigue `[ ]`.

### Decisiones registradas de preguntas abiertas (recomendaciones aceptadas)

- `anios-separados`: nombres `plantilla_2025.xlsx` y `plantilla_2026.xlsx`.
- `libreoffice-compat`: adaptar sintaxis y verificar; si no basta, regenerar con LibreOffice headless.
- `proteccion-edicion`: permitir formato y mantener las celdas de fórmula bloqueadas si es posible en Calc.
- `regimenes-mismos-ingresos`: la celda única vive en "Inicio y guía".
- `catalogo-entidades`: conservar la marca "Nu" como columna separada de la entidad legal.
- `declaraciones-resico-2025`: leer los acuses/líneas de captura tal cual, sin reordenarlos; el CFDI es solo control, manda el dato declarado.
- Opción B heredada (pregunta abierta 5 de Fase 1): los libros públicos sanitizados siguen regenerables y no versionados; no se decide aquí forzar su añadido.

### Reglas pendientes — no automatizar

Las siguientes reglas de `docs/estado_validacion.md` se documentan como pendientes y **nunca se convierten en tareas de automatización**; permanecen bajo la tarea humana H1 (`[ ]`): sociedades financieras comunitarias; facilidad $20,000 para 2026; criterios SAT específicos sobre acreditamiento; constancia única con dos productos; saldos promedio parciales o no extraíbles de forma confiable; y la decisión de no presentar la declaración anual 2025 (RMF 3.13.8 + Cap. VI) incorporada por D6. Tampoco se automatizan las advertencias acordadas: exceso del límite SOFIPO (sin gravamen proporcional) y la nota de Nu del 6 de agosto de 2026 ("requiere verificación con fuente oficial").
