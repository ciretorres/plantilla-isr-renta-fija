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

## Fase 3 — `catalogo-instituciones-y-estados` (tercer delta aprobado; después de CP5)

Ordenadas por dependencia, no por importancia. H1 permanece como tarea humana pendiente y no se automatiza. Ninguna tarea de esta fase escribe datos sensibles ni valores inventados.

- [x] Task: C1 — Actualizar la matriz jurídica con LIF, Art. 96 RLISR y el tercer transitorio UMA
  - Acceptance: `docs/matriz_juridica.md` agrega filas explícitas para LIF 2025 art. 21 (0.50 %) y LIF 2026 art. 24 (0.90 %) con URL y ejercicio; Art. 96 del Reglamento de la LISR con nota de fuente secundaria y aviso de cotejar si se exige fuente primaria; tercer transitorio del decreto de desindexación (DOF 27-ene-2016) para la conversión salario mínimo → UMA, con límite 5 × UMA anual de $206,367.60 (2025) y $213,973.20 (2026), URL y fecha de verificación. Quedan ajustados los estados: agrupación por entidad legal = resuelta; conversión UMA = cerrada; varias SOFIPO jurídicamente distintas = criterio de evaluación por entidad, sin agregación global; exceso del límite SOFIPO = única zona interpretativa, sin prorrateo ni traslado de la regla bancaria 3.16.6.
  - Verify: revisión manual de las filas y sus URLs; `git grep -nE 'LIF 2025|LIF 2026|Art. 96|27-ene-2016|206,367.60|213,973.20' docs/matriz_juridica.md` las encuentra; comprobar que no aparece "Pendiente" en las filas de agrupación/UMA.
  - Files: `docs/matriz_juridica.md`

- [x] Task: C2 — Documentar en parámetros el sustento UMA y las URLs de LIF sin cambiar tasas ni tarifas
  - Acceptance: `docs/parametros.md` incorpora el sustento del tercer transitorio del decreto de desindexación (DOF 27-ene-2016) para la conversión salario mínimo → UMA, con fecha de verificación; conserva las URLs de [LIF 2025 art. 21](https://www.diputados.gob.mx/LeyesBiblio/abro/lif_2025/Ley_de_Ingresos_2025-Abro.pdf) y [LIF 2026 art. 24](https://www.diputados.gob.mx/LeyesBiblio/pdf/LIF_2026.pdf) como fuente de las tasas. No cambian las tasas 0.50 %/0.90 %, la base "capital", los límites 5 × UMA anual ni ninguna tarifa anual, mensual o de pagos provisionales ya verificada.
  - Verify: revisión manual de la tabla "Generales" y de la sección de comparación; `git grep -n 'DOF 27-ene-2016' docs/parametros.md`; diff contra la versión anterior para confirmar que no se modificó ningún monto de tarifa ni tasa.
  - Files: `docs/parametros.md`

- [x] Task: C3 — Depurar el estado de validación y dejar solo las advertencias acordadas
  - Acceptance: `docs/estado_validacion.md` saca de "Pendiente de validar" la equivalencia salario mínimo → UMA, la agrupación por entidad legal y el criterio para SOFIPO jurídicamente distintas, documentándolos como resueltos/criterio implementado con su nota de fuente (secundaria para el Art. 96). Permanecen como advertencias, sin fórmula ni dictamen automático: el exceso del límite SOFIPO (sin gravamen proporcional; la regla 3.16.6 no se traslada) y el caso Nu (etapa SOFIPO y etapa como banco desde el 6 de agosto de 2026, marcado como "requiere verificación con fuente oficial"). El resto de puntos pendientes siguen en la tabla y H1 sigue `[ ]`. No se automatiza nada.
  - Verify: revisión manual cruzada contra C1 y C2; `git grep -nE 'requiere verificación con fuente oficial|única advertencia|6 de agosto de 2026' docs/estado_validacion.md`; comprobar que no se agregó ninguna fórmula ni control nuevo.
  - Files: `docs/estado_validacion.md`

- [x] Task: C4 — Escribir primero las pruebas TDD del catálogo y del libro de 15 hojas
  - Acceptance: `tests/test_calc.py` incorpora pruebas nuevas que exigen 15 hojas, la hoja "Catálogo de instituciones" con las siete cabeceras exactas (`Marca`, `Tipo`, `Entidad legal`, `RFC de la entidad`, `Vigencia desde`, `Vigencia hasta`, `Notas`), el marcador literal "Pendiente de completar" para datos no verificados y la nota de Nu como "requiere verificación", sin automatizar el cambio de régimen. Con el generador actual de 14 hojas las pruebas nuevas fallan en rojo; las pruebas preexistentes siguen pasando. No se toca `build_workbook.py` en esta tarea.
  - Verify: `.venv/bin/pytest -q` → fallos exclusivamente en las pruebas nuevas (TDD rojo); revisión manual del diff para confirmar que solo se tocó el archivo de pruebas.
  - Files: `tests/test_calc.py`

- [x] Task: C5 — Agregar la hoja "Catálogo de instituciones" al generador
  - Acceptance: `scripts/build_workbook.py` genera un libro de 15 hojas con la hoja nueva "Catálogo de instituciones" y las siete columnas en el orden del delta. La clasificación queda por entidad pagadora + periodo, no por marca comercial. Todo dato no confirmado (RFC, razón social exacta, fechas de vigencia) se escribe como "Pendiente de completar"; no se inventa ningún valor ni se copia dato de constancias. La nota de Nu registra la fecha reportada del cambio y el estado "requiere verificación con fuente oficial", sin lógica que altere el régimen. No se modifica la lógica fiscal auditada ni se agrega fórmula de gravamen proporcional.
  - Verify: `.venv/bin/pytest -q` en verde (las pruebas de C4 pasan); `.venv/bin/python scripts/build_workbook.py --out <ruta temporal>` y revisión manual de las cabeceras y de los marcadores; `git grep -nE 'requiere verificación|Pendiente de completar' scripts/build_workbook.py`.
  - Files: `scripts/build_workbook.py`

- [x] Task: C6 — Ajustar el verificador a 15 hojas y validar la estructura del catálogo
  - Acceptance: `scripts/verify_workbook.py` espera 15 hojas, incluida "Catálogo de instituciones", y comprueba que sus cabeceras y placeholders existen; no dictamina reglas ni exención, no calcula el excedente y no automatiza el caso Nu. El verificador sigue sin comparar contra valores reales de constancias. `tests/test_calc.py` queda actualizado con las expectativas de 15 hojas y verde.
  - Verify: `.venv/bin/python scripts/build_workbook.py && .venv/bin/python scripts/verify_workbook.py` → "Hojas: 15" y "OK"; `.venv/bin/pytest -q` en verde.
  - Files: `scripts/verify_workbook.py`, `tests/test_calc.py`

- [x] Task: C7 — Actualizar arquitectura y README a 15 hojas
  - Acceptance: `docs/arquitectura.md` describe la hoja 15 "Catálogo de instituciones" como referencia de entidad legal + periodo en el flujo `Parámetros → Captura → Clasificación → Escenarios → Comparador y Pruebas`, sin presentarla como fuente de cálculo automático. `README.md` menciona el libro de 15 hojas, el catálogo con campos "Pendiente de completar", la nota de Nu "requiere verificación" y que H1 sigue pendiente y no se automatiza; no incluye datos sensibles.
  - Verify: revisión manual de ambos documentos; `git grep -nE '14 hojas|14 hojas esperadas' docs/arquitectura.md README.md` sin coincidencias como estado vigente; `git grep -n 'Catálogo de instituciones' docs/arquitectura.md README.md` las encuentra.
  - Files: `docs/arquitectura.md`, `README.md`

- [x] Task: C8 — Integrar el delta en la spec base y marcarlo como implementado
  - Acceptance: `specs/spec-isr-intereses.md` pasa a 15 hojas e incorpora la hoja "Catálogo de instituciones", la clasificación por entidad + periodo, los estados jurídicos ajustados (agrupación resuelta, UMA cerrada, SOFIPO distintas = criterio por entidad, exceso = única advertencia, Nu requiere verificación) y la regla explícita de no automatizarlos, sin contradecir los deltas anteriores. `specs/SPEC-catalogo-instituciones-y-estados.md` queda marcado como `implemented` con fecha y conservado como registro histórico (no se reescribe su contenido). No se modifica la lógica fiscal ni se agregan datos sensibles.
  - Verify: revisión manual de la spec consolidada frente al delta aprobado; `.venv/bin/python scripts/verify_workbook.py` y `.venv/bin/pytest -q` en verde; aprobación humana final.
  - Files: `specs/spec-isr-intereses.md`, `specs/SPEC-catalogo-instituciones-y-estados.md`

## Fase 4 — uso real, compatibilidad y declaraciones 2025

Los seis deltas y el capability map actualizado fueron aprobados por el humano. Ordenadas por dependencia, no por importancia. H1 permanece `[ ]` y no automatizable. Ninguna tarea escribe datos sensibles ni valores de las constancias en `tasks/`.

- [x] Task: D1 — Generar dos libros por ejercicio con `--year 2025|2026`
  - Acceptance: `scripts/build_workbook.py` acepta `--year` y produce dos libros con menos hojas que el libro único de 15: Inicio y guía, Matriz jurídica, Parámetros del ejercicio, Captura de constancias, Clasificación de inversiones, Catálogo de instituciones, tres escenarios del ejercicio, Comparador y Pruebas y validación. Cada libro contiene solo sus parámetros, tasas, tarifas y reglas vigentes (0.50 % en 2025, 0.90 % en 2026), sin reutilizar 2025 en 2026 sin fuente propia. Existen `plantilla/plantilla_2025.xlsx` y `plantilla/plantilla_2026.xlsx` generados desde `comparativa.example.csv`, sin datos sensibles y, por Opción B, no versionados; con `--data` el libro con datos reales se escribe en `salidas/` (ignorado). Al final de la tarea, `README.md` y `docs/arquitectura.md` explican ambos libros y el flujo local. No cambia la lógica fiscal ni la matriz jurídica sustantiva.
  - Verify: `.venv/bin/python scripts/build_workbook.py --help` muestra `--year`; generar ambos libros con `--year` y ejecutar `.venv/bin/python scripts/verify_workbook.py` sobre cada uno; `.venv/bin/pytest -q` en verde; `git status --porcelain` sin libros con datos reales; revisión manual del libro sanitizado usando patrones generados en local, nunca escritos aquí.
  - Files: `scripts/build_workbook.py`, `scripts/verify_workbook.py`, `tests/test_calc.py`, `README.md`, `docs/arquitectura.md`

- [x] Task: D2 — Compatibilidad con LibreOffice Calc (`--compat libreoffice`)
  - Acceptance: existe la opción `--compat libreoffice` (o equivalente) que ajusta la sintaxis de escritura de fórmulas sin alterar resultados: "Clasificación de inversiones" muestra texto ("Potencialmente exento", "Requiere revisión", etc.) y no `#NAME?` al abrirse en Calc; los escenarios y el comparador también recalculan sin errores. No se eliminan fórmulas ni se pegan resultados; lógica fiscal, tasas y tarifas quedan idénticas. `README.md` indica qué archivo usar según el programa. Si LibreOffice headless está disponible se verifica con él; si no, se registra la revisión manual.
  - Verify: `.venv/bin/python scripts/build_workbook.py --year <ejercicio> --compat libreoffice --out <ruta temporal>` y apertura en Calc/headless comprobando ausencia de `#NAME?`; `.venv/bin/python scripts/verify_workbook.py` y `.venv/bin/pytest -q` en verde; revisión del diff para confirmar que solo cambió la sintaxis de fórmulas.
  - Files: `scripts/build_workbook.py`, `scripts/verify_workbook.py`, `tests/test_calc.py`, `README.md`

- [x] Task: D3 — Permitir edición de diseño manteniendo las fórmulas protegidas
  - Acceptance: la protección de hojas permite al menos `formatColumns` y `formatRows`, de modo que se pueden ensanchar columnas y ajustar formato en Calc/Excel; las celdas con fórmulas siguen bloqueadas si Calc lo permite. Si la compatibilidad obliga a desactivar la protección, la leyenda de "Inicio y guía" advierte visiblemente que las fórmulas no deben editarse. La leyenda explica qué se puede cambiar. No se modifica ninguna fórmula, parámetro ni resultado.
  - Verify: revisión manual abriendo ambos libros y ensanchando una columna; `.venv/bin/python scripts/verify_workbook.py && .venv/bin/pytest -q` en verde; revisión del diff contra D2 para confirmar que no cambiaron cálculos.
  - Files: `scripts/build_workbook.py`, `scripts/verify_workbook.py`, `tests/test_calc.py`

- [x] Task: D4 — Celda única de ingreso y de interés para los tres regímenes
  - Acceptance: en cada libro por ejercicio existe una celda editable única en "Inicio y guía" para "Ingreso anual de la actividad" que alimenta B10 de RESICO, Sueldos y Actividad empresarial, y una celda editable única para "Interés real gravado" que alimenta B7 de las tres hojas; el interés proviene de una sola fuente, sin duplicar el valor. "Inicio y guía" aclara que B15 es una fórmula y que la captura se hace en las celdas únicas. Al cambiar la celda única de ingreso se actualizan los tres escenarios con el mismo ingreso base e interés. No cambia el cálculo de cada régimen y no se aplica tasa RESICO a intereses.
  - Verify: revisión manual en ambos libros cambiando la celda única y observando B10 y B7 de las tres hojas; `.venv/bin/python scripts/verify_workbook.py && .venv/bin/pytest -q` en verde; revisión del diff para confirmar que B15 sigue siendo fórmula.
  - Files: `scripts/build_workbook.py`, `scripts/verify_workbook.py`, `tests/test_calc.py`

- [x] Task: D5 — Catálogo de entidades desde los XML de constancias (solo en local)
  - Acceptance: el generador lee los XML de `entradas/constancias/2025/` y extrae `RfcE` y `NomDenRazSocE` como RFC y entidad legal de la entidad pagadora; la marca comercial (incluida "Nu") y el periodo quedan como columnas separadas y no deciden el régimen. Si un dato falta o no se puede confirmar, se escribe literalmente "Pendiente de completar". El catálogo con esos datos se genera solo en libros locales con datos reales (`salidas/`, ignorado); la versión pública conserva placeholders. La nota de Nu del 6 de agosto de 2026 sigue como "requiere verificación con fuente oficial", sin lógica que cambie el régimen. El RFC es de la entidad, no del contribuyente; el catálogo sigue siendo solo referencia, sin cálculo ni dictamen; no se modifica la lógica fiscal. No se transcribe ningún valor sensible a `tasks/`.
  - Verify: generar un libro con `--data`/`--out` hacia `salidas/` y revisar el catálogo solo en local; generar el libro público desde el CSV de ejemplo y comprobar los placeholders; `.venv/bin/python scripts/verify_workbook.py && .venv/bin/pytest -q` en verde; `git status --porcelain` y `git check-ignore -v` sobre los XML.
  - Files: `scripts/build_workbook.py`, `scripts/verify_workbook.py`, `tests/test_calc.py`

- [x] Task: D6 — Declaraciones, CFDI y deducibles de RESICO 2025
  - Acceptance: se leen sin reordenar ni renombrar `entradas/declaraciones/2025/41_mayo` … `48_diciembre` (acuse o línea de captura), `entradas/cfdi/2025/` y `entradas/deducibles/2025/`. De las declaraciones se extraen el ingreso mensual y el ISR pagado de mayo a diciembre y se consolida el ingreso anual que alimenta la celda única de D4; el ISR pagado queda documentado sin cambiar la lógica fiscal. El total de CFDI se contrasta con el ingreso declarado solo como control informativo (manda el dato declarado). Los deducibles se usan únicamente en Sueldos y Actividad empresarial y en deducciones personales con su límite legal (`MIN(5×UMA_anual, 15 % × ingresos)`), nunca restando la base RESICO (Art. 113-E, sin deducción alguna). La decisión de no presentar la declaración anual 2025 queda registrada como "criterio sujeto a validación" con RMF 3.13.8 y Cap. VI, no como hecho confirmado. Si falta un mes, el supuesto queda marcado como ilustrativo y no se inventan datos. `.gitignore` cubre las tres carpetas (ya presentes; confirmar sin duplicarlas).
  - Verify: generar el libro local con datos reales hacia `salidas/` y revisar que la hoja 2025 RESICO toma el ingreso de mayo–diciembre cuando los archivos existen; `git status --porcelain` sin declaraciones, CFDI ni deducibles y `git check-ignore -v` para cada carpeta; revisión del diff para confirmar que ninguna fórmula resta deducibles de la base RESICO y que la decisión anual figura como pendiente; `.venv/bin/python scripts/verify_workbook.py && .venv/bin/pytest -q` en verde.
  - Files: `scripts/build_workbook.py`, `scripts/verify_workbook.py`, `tests/test_calc.py`, `docs/estado_validacion.md`, `.gitignore`

- [x] Task: D7 — Verificación final, integración de los seis deltas y cierre
  - Acceptance: `.venv/bin/pytest -q` y `.venv/bin/python scripts/verify_workbook.py` en verde para ambos libros; `git status --porcelain` sin datos sensibles ni libros con datos reales. `specs/spec-isr-intereses.md` integra sin contradicciones los seis deltas de la Fase 4 (libros por ejercicio, compatibilidad Calc, edición de formato, celdas únicas de ingreso/interés, catálogo desde XML y declaraciones 2025) y conserva que las reglas pendientes no se automatizan. Cada delta queda marcado `implemented` con fecha, conservando su contenido histórico; `specs/capability-map.md` refleja la aprobación humana ya comunicada, sin reescribir su historial. H1 sigue `[ ]`.
  - Verify: `.venv/bin/pytest -q`; generar ambos libros con `--year 2025` y `--year 2026` y verificar cada uno con `scripts/verify_workbook.py` (interfaz definida en D1); `git status --porcelain` y `git grep` con patrones generados en local; revisión manual de la spec consolidada frente a los seis deltas.
  - Files: `specs/spec-isr-intereses.md`, `specs/capability-map.md`, `specs/SPEC-{anios-separados,libreoffice-compat,proteccion-edicion,regimenes-mismos-ingresos,catalogo-entidades,declaraciones-resico-2025}.md`

## Pendiente heredado (no automatizable)

- [ ] Task: H1 — Validación profesional de los puntos "Pendiente de validar" de la spec base
  - Acceptance: el humano confirma con fuente primaria o con la institución los puntos listados en `docs/estado_validacion.md`; mientras tanto siguen marcados como "Requiere revisión" y no se automatizan.
  - Verify: documento de validación aceptado por el humano y actualización de `docs/estado_validacion.md`. **No automatizable:** no se marca como hecha hasta que el humano lo confirme.
  - Files: `docs/estado_validacion.md`
