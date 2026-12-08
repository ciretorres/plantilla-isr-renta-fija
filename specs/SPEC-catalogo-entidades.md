# Spec Delta: Catálogo de entidades desde XML

Status: implemented

Módulo: `catalogo-entidades` (ver `specs/capability-map.md`)

## Objective
Llenar el catálogo de instituciones con la entidad legal y el RFC emisor que aparecen en los XML de las constancias, dejando “Pendiente de completar” lo que no se pueda confirmar.

## Current Behavior
- La hoja “Catálogo de instituciones” solo tiene la marca “Nu” y campos en blanco.
- Los XML de constancias contienen el atributo `RfcE` y `NomDenRazSocE` del emisor.

## New Behavior
1. Leer los XML de `entradas/constancias/2025/` y extraer `RfcE` y `NomDenRazSocE` como entidad legal/RFC de la entidad.
2. Mantener la marca comercial y el periodo por separado, sin usar la marca para decidir el régimen.
3. Escribir “Pendiente de completar” cuando el dato no exista o no se pueda confirmar.
4. Generar el catálogo solo en los libros locales con datos reales; la versión pública sigue con placeholders.
5. La nota de Nu (6 de agosto de 2026) sigue como “requiere verificación con fuente oficial”, sin lógica que cambie el régimen.

## Success Criteria
- El catálogo del libro con datos reales muestra entidad/RFC para las constancias que lo traen.
- No se inventa ningún RFC ni razón social.
- El catálogo sigue siendo solo referencia: no calcula ni dictamina.
- Ningún dato se sube al repo.

## Boundaries
- No tratar el RFC de la entidad como dato del contribuyente.
- No automatizar el cambio de Nu a banco.
- No modificar la lógica fiscal.

## Open Questions
- ¿Se conserva la marca “Nu” aunque cambie la entidad legal? (Recomendación: sí, como columna separada.)
Cierre (2026-12-03): implementado y verificado en la Fase 4 (tarea D5); integrado en `specs/spec-isr-intereses.md`. Registro histórico: se conserva íntegro el contenido original.
