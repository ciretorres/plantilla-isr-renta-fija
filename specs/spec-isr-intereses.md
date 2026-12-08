# Spec: plantilla ISR por intereses (2025–2026)

## Objetivo
Estimar, de forma auditable y sin macros ni enlaces externos, el ISR anual de una persona física, el ISR incremental atribuible a intereses de inversión, las retenciones acreditables y el saldo a cargo o a favor.

Esta spec base consolida los tres deltas aprobados e implementados `privacidad-datos`, `parametros-anexo8` y `catalogo-instituciones-y-estados` (cerrados el 2026-12-02) y los seis deltas aprobados e implementados de la Fase 4 —`anios-separados`, `libreoffice-compat`, `proteccion-edicion`, `regimenes-mismos-ingresos`, `catalogo-entidades` y `declaraciones-resico-2025` (cerrados el 2026-12-03). Los deltas permanecen como registro histórico en `specs/SPEC-privacidad-datos.md`, `specs/SPEC-parametros-anexo8.md`, `specs/SPEC-catalogo-instituciones-y-estados.md`, `specs/SPEC-anios-separados.md`, `specs/SPEC-libreoffice-compat.md`, `specs/SPEC-proteccion-edicion.md`, `specs/SPEC-regimenes-mismos-ingresos.md`, `specs/SPEC-catalogo-entidades.md` y `specs/SPEC-declaraciones-resico-2025.md`; esta especificación es la única fuente de verdad vigente.

## Alcance
- Ejercicios 2025 y 2026 con parámetros independientes.
- Regímenes: RESICO, sueldos y salarios, actividad empresarial.
- Instrumentos: SOFIPO/SOCAP, cuentas bancarias, valores gubernamentales, bonos, fondos de deuda y otros.
- Las constancias y estados de cuenta reales se procesan únicamente en local; ningún dato sensible se versiona.
- No constituye declaración oficial ni asesoría fiscal.

## Libros por ejercicio (11 hojas cada uno)
Se generan dos libros, uno por ejercicio, con `scripts/build_workbook.py --year 2025|2026`. Cada libro contiene solo los parámetros, tasas, tarifas y reglas vigentes de ese ejercicio:

1. Inicio y guía
2. Matriz jurídica y criterios
3. Parámetros fiscales del ejercicio
4. Captura de constancias
5. Clasificación de inversiones
6. Catálogo de instituciones
7. `<ejercicio>` RESICO
8. `<ejercicio>` Sueldos
9. `<ejercicio>` Actividad empresarial
10. Comparador de escenarios
11. Pruebas y validación

El libro único histórico de 15 hojas (con parámetros y escenarios de ambos ejercicios juntos) se conserva únicamente como referencia de compatibilidad en `scripts/verify_workbook.py`; ya no es el entregable publicable. Ningún valor de 2025 se reutiliza en 2026 sin fuente propia del ejercicio (0.50 % en 2025, 0.90 % en 2026).

## Generación de los libros y procedencia de datos
- `scripts/build_workbook.py` acepta `--data RUTA_CSV`, `--out RUTA_XLSX` y `--year 2025|2026|both` (todas opcionales); la lógica fiscal queda intacta.
  - **Sin `--data`**: genera los libros publicables desde `entradas/constancias/2025/comparativa.example.csv` (versionado, con la misma cabecera que `comparativa.csv` y filas ficticias etiquetadas como "Ejemplo ilustrativo"). Es la única variante que se versiona.
  - **Con `--data RUTA_CSV`**: lee un CSV local ignorado con la estructura de `comparativa.csv` y produce el libro con datos reales únicamente en `salidas/` (ignorado por Git) mediante `--out`.
  - **`--year 2025` o `--year 2026`**: genera un solo libro de 11 hojas del ejercicio elegido; `--year both` (por defecto) genera ambos.
  - **`--compat libreoffice`** (o `--compat excel`, por defecto): elige la sintaxis de escritura de las fórmulas sin alterar los resultados; ver la sección de compatibilidad.
- Los libros publicables `plantilla/plantilla_2025.xlsx` y `plantilla/plantilla_2026.xlsx` se regeneran desde el CSV de ejemplo, sin datos sensibles; están ignorados por Git y no se versionan (Opción B aprobada por el humano). El antiguo `plantilla/plantilla_isr_intereses.xlsx` queda solo como referencia histórica.
- `docs/constancias_2025.example.md` (versionado y sanitizado) documenta la estructura del documento; `scripts/render_constancias.py` lee el CSV local ignorado y regenera `docs/constancias_2025.md` (ignorado), sin subirlo.
- `.gitignore` cubre `entradas/constancias/`, `entradas/estados_de_cuenta/`, `entradas/declaraciones/`, `entradas/cfdi/`, `entradas/deducibles/`, `salidas/` y `docs/constancias_2025.md`. El flujo de generación con datos reales en local y con el CSV de ejemplo debe documentarse en `README.md` sin incluir datos sensibles.
- Ningún RFC, monto real ni institución concreta procedente de constancias o estados de cuenta aparece en archivos versionados.

## Catálogo de instituciones y clasificación por entidad + periodo
- La hoja "Catálogo de instituciones" (presente en cada libro por ejercicio) es una referencia de **entidad pagadora + periodo**, no una fuente de cálculo: columnas `Marca`, `Tipo`, `Entidad legal`, `RFC de la entidad`, `Vigencia desde`, `Vigencia hasta` y `Notas`.
- Con datos reales, el generador lee los XML de `entradas/constancias/2025/` y extrae `RfcE` y `NomDenRazSocE` del emisor como RFC y entidad legal; la marca comercial (incluida "Nu") y el periodo quedan como columnas separadas y no deciden el régimen. El RFC es de la entidad pagadora, no del contribuyente.
- El catálogo con datos extraídos se genera **solo en libros locales con datos reales** (`salidas/`, ignorado); la versión pública conserva los placeholders y el marcador "Pendiente de completar".
- La clasificación fiscal depende de la entidad legal que paga y del ejercicio, no de la marca comercial. La agrupación de saldos se hace por entidad legal conforme al Art. 96 del Reglamento de la LISR (fuente secundaria; cotejar con el texto oficial del DOF si se exige fuente primaria estricta). Nunca se suman globalmente SOFIPO/SOCAP jurídicamente distintas.
- Todo dato no confirmado (RFC, razón social exacta o fechas de vigencia) se escribe literalmente como "Pendiente de completar"; no se inventan valores ni se copian datos de constancias o estados de cuenta reales.
- Nu se documenta solo como nota textual: etapa SOFIPO y etapa como banco desde el 6 de agosto de 2026 (fecha reportada), marcada como **"requiere verificación con fuente oficial"**. Sin lógica que altere el régimen ni automatice el cambio de clasificación.
- El catálogo no contiene fórmulas de cálculo, no dictamina exención y no calcula el excedente del límite SOFIPO; apoya únicamente la trazabilidad de la clasificación por entidad/periodo.

## Compatibilidad con LibreOffice Calc
- La opción `--compat libreoffice` ajusta la forma de escribir las fórmulas: califica las referencias a "Captura de constancias" y "Clasificación de inversiones" con el **nombre completo de la hoja entre comillas**, evitando los alias acortados que Calc no resuelve y los errores `#NAME?`.
- Al abrir en Calc el libro generado con `--compat libreoffice`, "Clasificación de inversiones" muestra texto ("Potencialmente exento", "Requiere revisión", etc.) y no `#NAME?`; los escenarios y el comparador también recalculan sin errores.
- No se eliminan fórmulas ni se pegan resultados como valores: la lógica fiscal, las tasas y las tarifas son idénticas a las del libro para Excel. `README.md` indica qué archivo usar según el programa.

## Protección y edición de formato
- La protección de hoja permite `formatColumns`, `formatRows` y `formatCells`: se pueden ensanchar columnas, ajustar la altura de filas y cambiar colores o fuentes sin alterar los cálculos.
- Las celdas con fórmulas permanecen bloqueadas; si por compatibilidad se desactivara la protección, la leyenda de "Inicio y guía" advierte visiblemente que las fórmulas no deben editarse.
- La leyenda de "Inicio y guía" explica qué se puede cambiar y que las celdas azules (fórmulas) no se editan ni se sobreescriben con valores.

## Celdas únicas de ingreso y de interés
- En cada libro por ejercicio, "Inicio y guía" contiene una **celda editable única** para "Ingreso anual de la actividad" (**B16**, nombre de rango `IngresoAnual`) y otra para "Interés real gravado" (**B17**, nombre de rango `InteresRealCapturado`).
- B10 de RESICO, Sueldos y Actividad empresarial es la fórmula `=IngresoAnual` y B7 de las tres hojas es `=InteresRealCapturado`: el interés proviene de una sola fuente, sin duplicar el valor. Al cambiar la celda única de ingreso se actualizan los tres escenarios con el mismo ingreso base y el mismo interés.
- B15 ("Base gravable sin intereses") sigue siendo una celda calculada (fórmula), no de captura; la leyenda lo aclara y la captura se hace únicamente en las celdas únicas.
- No cambia el cálculo de cada régimen y no se aplica la tasa RESICO a los intereses: el bloque de intereses del Cap. VI se mantiene independiente del bloque de actividad.

## Declaraciones, CFDI y deducibles de RESICO 2025
- Se leen sin reordenar ni renombrar `entradas/declaraciones/2025/41_mayo` … `48_diciembre` (acuse o línea de captura), `entradas/cfdi/2025/` y `entradas/deducibles/2025/`; las tres carpetas están ignoradas por Git y solo se consultan en local.
- De las declaraciones se extraen el ingreso mensual y el ISR pagado de mayo a diciembre; el ingreso anual consolidado alimenta la celda única `IngresoAnual` de "Inicio y guía" cuando los archivos existen, y el ISR pagado queda documentado sin cambiar la lógica fiscal.
- El total de CFDI se contrasta con el ingreso declarado **solo como control informativo**: manda el dato declarado, no el CFDI.
- Los deducibles se usan únicamente en los escenarios de Sueldos y Actividad empresarial y en deducciones personales con su límite legal `MIN(5 × UMA_anual, 15 % × ingresos)`; **nunca reducen la base RESICO** (Art. 113-E, sin deducción alguna). Sin datos reales, el libro público conserva supuestos marcados como ilustrativos; no se inventan datos si falta un mes.
- La decisión de no presentar la declaración anual 2025, basada en pagos mensuales oportunos, queda registrada como **criterio sujeto a validación** (RMF 3.13.8 y Cap. VI), no como hecho confirmado; depende de la tarea humana H1 y no se automatiza.
- Estas reglas siguen marcadas "Requiere revisión"/"Pendiente de validar" y no generan fórmula ni dictamen automático.

## Parámetros fiscales por ejercicio
- Las tarifas anuales del Art. 152/LISR para 2025 y 2026 están verificadas, separadas y no se cambian.
- Las tarifas mensuales (Art. 96 LISR) y de pagos provisionales de actividad empresarial (Art. 106 LISR) se documentan en `docs/parametros.md`, por ejercicio y por separado, con las cuatro columnas por tramo (límite inferior, límite superior, cuota fija y porcentaje marginal), fuente (Anexo 8 de cada RMF) y fecha de verificación.
- Ningún valor de 2025 se reutiliza en 2026 sin verificación documentada; `docs/parametros.md` incluye la comparación entre ambos ejercicios.
- Si el libro no utiliza una tarifa para su cálculo, esta se documenta como referencia en `docs/parametros.md` y no se parametriza en hojas nuevas; las hojas de parámetros siguen separadas por ejercicio, una por libro.

## Matriz jurídica y reglas RMF
- La matriz (`docs/matriz_juridica.md`) documenta 3.13.7, 3.13.8, 3.16.3, 3.16.6, 3.16.10, 3.16.12, 3.16.13, 3.17.1, 3.17.2 y 3.17.3, con texto clave, ejercicio, URL oficial y aplicación en Excel.
- **RMF 3.16.3**: la captura separa interés nominal, interés real, pérdida, ajuste por inflación e ISR retenido. El interés real de la constancia prevalece y no se sustituye por una resta simple de tasas. Sin cálculo automático de los puntos pendientes de validar.
- **RMF 3.17.3**: con impuesto a cargo se pueden pagar hasta seis parcialidades cuando la declaración y la primera parcialidad se presentan/pagan en plazo (RMF 2025 → ejercicio 2024; RMF 2026 → ejercicio 2025). El libro incluye una nota informativa: **las parcialidades son forma de pago del saldo y NO reducen el ISR**. No se modifica ninguna fórmula de cálculo del ISR ni la tarifa anual.

## Estados jurídicos ajustados (delta `catalogo-instituciones-y-estados`, Fase 3)
- **Agrupación por entidad legal: resuelta.** Varias cuentas o inversiones dentro de la misma SOFIPO/SOCAP se consolidan por entidad legal conforme al Art. 96 del Reglamento de la LISR (fuente secundaria; cotejar con el texto oficial del DOF si se exige fuente primaria estricta). No implica fórmulas ni controles nuevos.
- **Conversión salario mínimo → UMA: cerrada.** Tercer transitorio del decreto constitucional de desindexación del salario mínimo (DOF 27-ene-2016): las referencias al salario mínimo se entienden hechas a la UMA. Límite = 5 × UMA anual del ejercicio: $206,367.60 (2025) y $213,973.20 (2026). Valores informativos, sin dictamen automático de exención ni prorrateo.
- **SOFIPO/SOCAP jurídicamente distintas: criterio por entidad implementado.** Evaluación individual por entidad legal, sin agregación global; estado Media-Alta con nota precisada, no "pendiente". Sin gravamen proporcional ni dictamen automático.
- **Exceso del límite SOFIPO: única advertencia interpretativa.** El libro muestra "Cumple límite / No cumple límite / Requiere validación", sin fórmula de gravamen proporcional sobre el excedente. La regla bancaria 3.16.6 ("la parte que exceda", inc. a) no se traslada por analogía a SOFIPO/SOCAP.
- **LIF 2025 art. 21 (0.50 %) y LIF 2026 art. 24 (0.90 %)**: tasas de retención sobre capital documentadas con URL y ejercicio en la matriz jurídica; no cambian.
- **Nu**: etapa SOFIPO y etapa como banco desde el 6 de agosto de 2026 (fecha reportada), con estado "requiere verificación con fuente oficial"; solo nota textual, sin automatización del cambio de régimen.
- Ninguno de estos estados introduce fórmulas, controles nuevos ni dictámenes automáticos. Los puntos que siguen bajo "Pendiente de validar" en `docs/estado_validacion.md` permanecen para la tarea humana H1.

## Convenciones de celda
- Amarillo = captura editable.
- Azul = fórmula nativa (protegida).
- Gris = parámetro/fuente.
- Rojo = alerta "Requiere revisión" / "Pendiente de validar".
- Texto de la alerta siempre explícito; nunca solo color.
- Redondeo a 2 decimales únicamente en las celdas de resultado final.

## Fórmulas obligatorias (desglosadas)
- Tarifa progresiva: `fila = COINCIDIR(base, LS, 1)`; `LI = INDICE(LI, fila)`; `CF = INDICE(CF, fila)`; `PM = INDICE(PM, fila)`; `excedente = MAX(0, base-LI)`; `impuesto = CF + excedente*PM`.
- Interés real (si lo calcula el usuario): `ajuste = saldo_promedio * (INPC_final/INPC_inicial - 1)`; `real = nominal - ajuste`.
- Clasificación de exención: elegible → comparar saldo promedio con el límite → "Potencialmente exento / No cumple condición / Requiere revisión". Sin prorrateo.
- ISR incremental: `impuesto_con_intereses - impuesto_sin_intereses`.
- Saldo a cargo: `MAX(0, ISR_anual - créditos)`. Saldo a favor: `MAX(0, créditos - ISR_anual)`.
- RESICO: bloque A (actividad, tabla 113-F) y bloque B (intereses, Cap. VI) independientes; sin mezclar tasas.

## Decisiones registradas
- Columna "Diferencia constancia vs cálculo" en "Captura de constancias": **DIFERIDA**. No se agrega al libro ni se añade fórmula alguna hasta contar con una fórmula auditada que alimente la comparación sin duplicar o sobreescribir el interés real que consta en la constancia (RMF 3.16.3). Una eventual discrepancia sigue tratándose como "Requiere revisión", sin cálculo ni dictamen automático. La idea queda registrada para un delta futuro condicionado a esa fórmula auditada.

## Controles
- Ejercicio válido (2025/2026) y coherente con la hoja.
- Institución e instrumento clasificados.
- Saldo promedio disponible.
- Sin valores negativos en importes.
- Ejercicio de la constancia = ejercicio de la hoja.
- Interés real de constancia prevalece sobre el calculado.
- Reglas pendientes no se automatizan. Los puntos listados bajo "Pendiente de validar" en `docs/estado_validacion.md` **SIGUEN sin automatizarse**: permanecen como "Requiere revisión" o informativos, sin fórmula ni dictamen automático; solo pueden confirmarse por el humano (tarea H1).

## Límites consolidados (deltas integrados)
- Sin macros/VBA, sin fórmulas ocultas, sin enlaces externos y sin valores pegados en celdas calculadas.
- Sin redondeo de pasos intermedios (redondeo solo en celdas de resultado final).
- No se automatizan reglas marcadas "Pendiente de validar".
- No se modifica la lógica fiscal ya verificada (tarifa anual, RESICO, exención SOFIPO/SOCAP).
- No se sube información sensible a ningún archivo versionado.
- La clasificación por entidad + periodo del catálogo es solo referencia: no automatiza el exceso del límite SOFIPO (sin prorrateo ni gravamen proporcional) ni el cambio de Nu a banco (requiere verificación con fuente oficial).
- Los estados resueltos/cerrados (agrupación por entidad, conversión UMA y criterio por entidad para SOFIPO distintas) no introducen fórmulas ni dictámenes automáticos; H1 sigue pendiente y no se automatiza.
- Los seis deltas de la Fase 4 quedan integrados sin contradicción con los tres anteriores; la decisión anual 2025 y el resto de reglas pendientes siguen sujetas a validación humana y no se automatizan.

## Pruebas
Ver `tests/casos_prueba.csv`. Casos: por debajo / en el límite / por encima del límite, saldo a favor, saldo a cargo, pérdida por inflación, pago definitivo, RESICO con intereses, cambio de ejercicio.
Verificación de los libros: generar ambos con `scripts/build_workbook.py --year 2025` y `--year 2026` desde el CSV de ejemplo y ejecutar `.venv/bin/python scripts/verify_workbook.py <libro> --year <ejercicio>` sobre cada uno (11 hojas por libro, incluidas "Catálogo de instituciones", las celdas únicas y las fuentes D6 documentadas como pendientes). Sin argumentos, el verificador audita ambos libros publicables. `.venv/bin/pytest -q` en verde; las tarifas y reglas documentadas se cotejan contra `docs/parametros.md` y `docs/matriz_juridica.md`. El libro histórico de 15 hojas se conserva solo como referencia de compatibilidad del verificador.
