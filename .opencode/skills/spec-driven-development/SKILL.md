---
name: Spec Driven Development
description: Exige una spec aprobada antes de escribir codigo o generar el Excel
---

## Objetivo
Que el `.xlsx` sea consecuencia de una especificación, no de decisiones improvisadas durante la escritura de fórmulas.

## Flujo
1. El `planner` escribe `specs/spec-isr-intereses.md` con: alcance, hojas, columnas, tipos de celda, fórmulas nativas, nombres de rango, validaciones, semáforos y pruebas.
2. El `coordinator` aprueba la spec (o devuelve observaciones).
3. El `implementer` solo implementa lo que está en la spec.
4. Si durante la implementación aparece una regla nueva, se agrega primero a la spec y a `docs/matriz_juridica.md`.
5. El `reviewer` compara el libro contra la spec, no contra la intención del autor.

## Criterio de salida
Toda hoja del libro existe en la spec y toda fórmula declarada en la spec existe en el libro.
