# Spec: plantilla ISR por intereses (2025–2026)

## Objetivo
Estimar, de forma auditable y sin macros ni enlaces externos, el ISR anual de una persona física, el ISR incremental atribuible a intereses de inversión, las retenciones acreditables y el saldo a cargo o a favor.

## Alcance
- Ejercicios 2025 y 2026 con parámetros independientes.
- Regímenes: RESICO, sueldos y salarios, actividad empresarial.
- Instrumentos: SOFIPO/SOCAP, cuentas bancarias, valores gubernamentales, bonos, fondos de deuda y otros.
- No constituye declaración oficial ni asesoría fiscal.

## Hojas (14)
1. Inicio y guía
2. Matriz jurídica y criterios
3. Parámetros fiscales 2025
4. Parámetros fiscales 2026
5. Captura de constancias
6. Clasificación de inversiones
7. 2025 RESICO
8. 2025 Sueldos
9. 2025 Actividad empresarial
10. 2026 RESICO
11. 2026 Sueldos
12. 2026 Actividad empresarial
13. Comparador de escenarios
14. Pruebas y validación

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

## Controles
- Ejercicio válido (2025/2026) y coherente con la hoja.
- Institución e instrumento clasificados.
- Saldo promedio disponible.
- Sin valores negativos en importes.
- Ejercicio de la constancia = ejercicio de la hoja.
- Interés real de constancia prevalece sobre el calculado.
- Reglas pendientes no se automatizan.

## Pruebas
Ver `tests/casos_prueba.csv`. Casos: por debajo / en el límite / por encima del límite, saldo a favor, saldo a cargo, pérdida por inflación, pago definitivo, RESICO con intereses, cambio de ejercicio.
