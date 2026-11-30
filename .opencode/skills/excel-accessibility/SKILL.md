---
name: Excel Accessibility
description: Adaptación local para la accesibilidad visual y documental del libro de Excel; complementa la skill oficial "accessibility" de WCAG 2.2
---

## Objetivo
Que la plantilla pueda ser usada y auditada por cualquier persona, sin depender solo del color.

## Reglas
1. La leyenda de colores de "Inicio y guía" debe incluir siempre la etiqueta textual de cada color (amarillo = captura, azul = fórmula, gris = fuente, rojo = alerta).
2. Ninguna alerta puede comunicarse únicamente con color: usar también texto como "Requiere revisión" o "Pendiente de validar".
3. Encabezados, filtros y tablas con nombres explícitos; evitar celdas combinadas en las zonas de cálculo.
4. Fuentes legibles (mínimo 10 pt), contraste suficiente y columnas con.ancho adecuado.
5. Los mensajes de error de las validaciones de datos deben ser comprensibles y estar en español.
6. La documentación en `docs/` debe usar texto alternativo para tablas e imágenes.

## Verificación
Revisar "Inicio y guía" y las celdas de control de cada escenario antes de cerrar una entrega.
