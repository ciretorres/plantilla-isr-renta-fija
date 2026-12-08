# Estado de validación

## Verificado con fuente primaria

- UMA 2025 y 2026 (INEGI/DOF).
- Tasa de retención 2025 = 0.50 % (LIF 2025 art. 21) y 2026 = 0.90 % (LIF 2026 art. 24), sobre capital.
- Interés real, retención, pago definitivo de $100,000 y declaración anual (LISR arts. 134, 135 y 150).
- Exención textual de SOFIPO/SOCAP (LISR art. 93 fr. XX inc. b) y su definición de saldo promedio diario.
- Exención bancaria y su operacionalización en UMA (RMF 3.16.6, presente en RMF 2025 y 2026).
- RESICO persona física (arts. 113-E a 113-J) y determinación independiente de ingresos de los Capítulos I y VI (RMF 3.13.8, presente en ambas RMF).
- Tarifas anuales completas 2025 y 2026 (Anexo 8 de cada ejercicio).
- Regla 3.17.11: facilidad de no presentar la anual 2025 con intereses nominales ≤ $20,000.
- Regla 3.16.13 vigente solo hasta 31-12-2025.
- Reforma LISR del DOF 13-11-2026: no toca los artículos sustantivos y entra en vigor el 01-01-2027.

## Resueltos / criterio implementado (Fase 3, C1–C2)

Estos puntos salen de "Pendiente de validar": ya tienen sustento normativo documentado en `docs/matriz_juridica.md` y, en el caso de la conversión UMA, también en `docs/parametros.md`. No implican fórmulas ni controles nuevos.

| Punto | Estado y nota de fuente | Tratamiento en el libro |
|---|---|---|
| Equivalencia "5 salarios mínimos del DF elevados al año = 5 UMA anuales" para SOFIPO/SOCAP | **Cerrada.** Tercer transitorio del decreto de desindexación del salario mínimo (DOF 27-ene-2016): las referencias al salario mínimo se entienden hechas a la UMA. Límite = 5 × UMA anual: $206,367.60 (2025) y $213,973.20 (2026). [URL propuesta — **por verificar**](https://www.dof.gob.mx/nota_detalle.php?codigo=5432518&fecha=27/01/2016); código de nota no confirmado desde este entorno, no se inventa uno. Fecha de verificación registrada en C1/C2: 29/11/2026 | Valores informativos conforme al límite verificado; sin dictamen automático de "Exento" y sin prorrateo del excedente. No se agregó ninguna fórmula ni control nuevo |
| Agrupación de saldos por entidad legal | **Resuelta.** Art. 96 del Reglamento de la LISR, citado por **fuente secundaria**; cotejar con el texto oficial del DOF si se exige fuente primaria estricta | Agrupar por entidad legal; nunca sumar globalmente SOFIPO jurídicamente distintas; nota visible |
| SOFIPO jurídicamente distintas | **Criterio implementado:** evaluación por entidad legal, sin agregación global entre sociedades distintas. Misma nota de fuente secundaria del Art. 96 del Reglamento de la LISR, sujeta a cotejo con el texto oficial del DOF si se exige fuente primaria estricta | Sin agregación global; sin gravamen proporcional; sin dictamen automático |

## Advertencias acordadas (sin fórmula ni dictamen automático)

- **Exceso del límite SOFIPO — única advertencia interpretativa.** Cuando el saldo promedio diario de una entidad supera 5 × UMA anual, no se aplica gravamen proporcional sobre el excedente ni prorrateo: la regla bancaria de la RMF 3.16.6 ("la parte que exceda", inc. a) no se traslada por analogía a SOFIPO/SOCAP. Solo nota/advertencia; sin fórmula nueva, sin control nuevo y sin dictamen automático.
- **Nu — etapa SOFIPO y etapa como banco desde el 6 de agosto de 2026.** La fecha es la reportada y está marcada como **requiere verificación con fuente oficial**. Solo nota textual: ninguna lógica altera el régimen ni automatiza el cambio de clasificación. Esta es una advertencia de verificación documental; la única zona interpretativa sigue siendo el exceso del límite SOFIPO.

## Pendiente de validar (no se automatiza)

| Punto | Situación | Tratamiento en el libro |
|---|---|---|
| Sociedades financieras comunitarias | No figuran en el Art. 93 XX | Clasificación = "Requiere revisión" |
| Facilidad $20,000 para 2026 | No publicada aún (dependería de RMF 2027) | No trasladar de 2025 |
| Criterios SAT específicos sobre acreditamiento | No localizados en fuente primaria | Retención como pago provisional conforme al Art. 152; discrepancy se marca "Requiere revisión" |
| Constancia única de una casa de bolsa con dos productos (cuenta e inversión) | El contribuyente considera que la constancia incluye ambos productos; el PDF solo menciona el producto de cuenta y el XML del producto de inversión es idéntico al del producto de cuenta | Una sola fila de intereses; saldo promedio agrupado por entidad legal; nota de "requiere confirmación con la institución" |
| Saldo promedio diario calculado de estados mensuales | Una entidad con 12 promedios ponderados por días (365); otra con 7 meses activos (214 días); una casa de bolsa con reconstrucción de movimientos diarios (365); una SOFIPO con estados PDF no extraíbles: solo 8 meses extraíbles (243 días) | Se captura con nota del método y días; el caso de 8 meses se marca como parcial |
| Saldo promedio de dos entidades sin datos extraíbles de forma confiable | No se pudo extraer de forma confiable / no reportado | Se deja vacío y la clasificación queda "Requiere revisión" |

Los puntos de esta tabla siguen pendientes de validación profesional (H1); no se automatiza ninguno.

## Valoración de la columna "Diferencia constancia vs cálculo" (A4)

- Decisión del coordinador: **DIFERIDA**. No se implementa en este delta (Fase 2, `parametros-anexo8`).
- Motivo: no hay una fórmula auditada que alimente la comparación sin duplicar o sobreescribir el interés real que consta en la constancia (RMF 3.16.3).
- Efecto: no se agrega la columna a `plantilla/plantilla_isr_intereses.xlsx`; no se agrega ninguna fórmula nueva. La idea queda registrada para un delta futuro, condicionada a contar con una fórmula auditada.
- Una eventual discrepancia entre constancia y cálculo sigue tratándose como "Requiere revisión" conforme a la fila "Criterios SAT específicos sobre acreditamiento" de la tabla anterior; no se calcula ni se dictamina automáticamente.
- De la extracción de esta Fase 2 no surge ningún criterio adicional no confirmado: los puntos no confirmados son los ya listados bajo "Pendiente de validar" y ninguno se automatiza. Si apareciera uno, se documenta primero en esa tabla, sin automatizarlo.

## Cierre de la Fase 2 (`parametros-anexo8`)

- A1: tarifas mensuales y de pagos provisionales 2025 y 2026 documentadas en `docs/parametros.md`, con fuente del Anexo 8 y fecha de verificación; sin reutilizar un ejercicio en otro sin verificación y sin cambiar la tarifa anual.
- A2: reglas RMF 3.16.3 y 3.17.3 registradas en `docs/matriz_juridica.md`, sin aplicación automática de puntos pendientes.
- A3: nota informativa en el libro: las parcialidades son forma de pago del saldo y no reducen el ISR; no se modificó ninguna fórmula de cálculo ni la tarifa anual.
- A4: decisión registrada arriba; sin columna nueva, sin fórmulas nuevas y sin datos sensibles de constancias.

## Fase 4, D6 — declaraciones, CFDI y deducibles 2025

### Decisión de no presentar la declaración anual 2025 — criterio sujeto a validación (H1)

- La decisión de no presentar la declaración anual 2025, apoyada en pagos mensuales oportunos, queda registrada como **criterio sujeto a validación**, **no como hecho confirmado**.
- Fundamento de la advertencia: existen ingresos del **Capítulo VI** y su determinación es independiente de la actividad RESICO conforme a la **RMF 3.13.8**; la facilidad documentada de la RMF 3.17.11 se refiere a intereses nominales y no sustituye una revisión de la obligación anual con fuente primaria.
- Vinculación: queda ligada a la tarea humana **H1** (validación profesional de los puntos pendientes). Mientras H1 siga `[ ]`, no se automatiza ninguna conclusión sobre la obligación de declarar ni se afirma que la decisión sea correcta.
- Tratamiento en el libro: nota textual en "Inicio y guía" y control informativo en "Pruebas y validación"; no cambia la lógica fiscal auditada, no agrega una prueba de obligación anual y no escribe datos personales en este documento.

### Límites de la información usada

- El ingreso anual de la celda única `IngresoAnual` se consolida solo cuando las ocho declaraciones mensuales (mayo–diciembre) son extraíbles de forma confiable; si falta un mes, se mantiene el supuesto marcado como ilustrativo y no se inventa dato.
- El ISR pagado de esas declaraciones queda documentado como control; no modifica el cálculo de los tres escenarios.
- El total de CFDI se contrasta con el ingreso declarado solo como control informativo: manda el dato declarado.
- Los deducibles solo se usan en los escenarios de Sueldos y Actividad empresarial y en deducciones personales con el límite legal `MIN(5 × UMA_anual, 15 % × ingresos)`. Nunca se restan de la base RESICO (Art. 113-E, sin deducción alguna).
