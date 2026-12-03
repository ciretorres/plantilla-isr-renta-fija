# Arquitectura del libro

| # | Hoja | Entradas | Cálculos principales | Salidas |
|---|---|---|---|---|
| 1 | Inicio y guía | — | — | Instrucciones, glosario, leyenda, advertencias |
| 2 | Matriz jurídica y criterios | — | — | Tema, artículo, ejercicio, texto clave, URL, riesgo |
| 3 | Parámetros fiscales 2025 | — | — | UMA, tasa 0.50 %, tarifa 11 tramos, RESICO, límites |
| 4 | Parámetros fiscales 2026 | — | — | UMA, tasa 0.90 %, tarifa 11 tramos, RESICO, límites |
| 5 | Captura de constancias | Ejercicio, institución, tipo, instrumento, saldo diario, intereses, retención, documento | Clasificación por fila, faltantes | Datos listos para los escenarios |
| 6 | Clasificación de inversiones | Tipo de institución/instrumento | Elegibilidad, límite, comparación | Resultado visible + criterio |
| 7–12 | Escenarios | Supuestos editables y datos de constancias | Sin intereses / con intereses, tarifa, créditos | ISR anual, incremental, saldos |
| 13 | Comparador de escenarios | Resultados de las seis hojas | Diferencias | Tabla comparativa 2025 vs 2026 |
| 14 | Pruebas y validación | Casos de prueba | Resultados esperados vs obtenidos | Semáforo y notas |
| 15 | Catálogo de instituciones | Referencia de entidad legal + periodo: `Marca`, `Tipo`, `Entidad legal`, `RFC de la entidad`, `Vigencia desde`, `Vigencia hasta`, `Notas` | — | Referencia para clasificar por entidad pagadora + periodo; dato sin verificar = "Pendiente de completar"; sin cálculo ni dictamen automático |

## Flujo de datos
`Parámetros` → `Captura` → `Clasificación` → `Escenarios` → `Comparador` y `Pruebas`.

La hoja 15 "Catálogo de instituciones" participa como **referencia de entidad legal + periodo** en la etapa de `Clasificación` de este flujo: identifica a la entidad pagadora y su vigencia para clasificar, en lugar de hacerlo por marca comercial. No es fuente de cálculo automático: no calcula ISR, no dictamina exenciones ni cambia la clasificación por sí sola. Los datos no confirmados se marcan "Pendiente de completar" y la nota de Nu queda como "requiere verificación con fuente oficial", sin lógica que altere el régimen.

## Nombres de rango
`UMA2025_Anual`, `UMA2026_Anual`, `TasaRet2025`, `TasaRet2026`, `Tarifa2025_LS/LI/CF/PM`, `Tarifa2026_LS/LI/CF/PM`, `LimitePagoDefinitivo`, `LimiteNoDeclarar`.
