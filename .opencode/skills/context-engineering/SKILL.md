---
name: Context Engineering
description: Mantiene la matriz juridica y los docs como unica fuente de verdad para agentes y formulas
---

## Objetivo
Evitar que cada agente reconstruya la norma desde memoria o desde la transcripción del video.

## Reglas
1. `docs/matriz_juridica.md`, `docs/parametros.md` y `docs/estado_validacion.md` son la fuente de verdad; el código y el Excel las referencian, no las reemplazan.
2. Antes de modificar una fórmula, leer el renglón correspondiente de la matriz jurídica.
3. Toda afirmación normativa debe llevar: disposición, artículo/regla, ejercicio, URL oficial y fecha de verificación.
4. Los hallazgos nuevos se escriben primero en `docs/` y después se reflejan en el libro.
5. No mezclar el texto del decreto del 13‑11‑2026 con el texto aplicable a 2025/2026.

## Verificación
Si una fórmula no puede trazarse a un renglón de la matriz, márcala como "Pendiente de validar".
