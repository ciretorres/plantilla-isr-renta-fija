# Constancias 2025 — extracción y trazabilidad

> **Ejemplo ilustrativo:** los datos de esta tabla son ficticios y documentan la estructura del archivo real.

Fuente: CFDI de retenciones e información de pagos (complemento de intereses) en `entradas/constancias/2025/`. Los archivos de esa carpeta **no se versionan** (`.gitignore`).

| Institución | Tipo | Producto | Institución fuente | Interés nominal | Interés real (constancia) | Ajuste inflación derivado | Exento reportado | Gravado reportado | ISR retenido | Base ret. | Saldo promedio diario | Documento fuente |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Ejemplo ilustrativo - SOFIPO A | SOFIPO | Inversión SOFIPO (ejemplo ilustrativo) | EJEMPLO ILUSTRATIVO A | 1,000.00 | 600.00 | 400.00 | 1,000.00 | 0.00 | 0.00 | 0.00 | 10,000.00 | `ejemplo_2025_institucion_A.xml` |
| Ejemplo ilustrativo - Banco B | Banco | Depósito de ahorro (ejemplo ilustrativo) | EJEMPLO ILUSTRATIVO B | 2,000.00 | 2,000.00 | 0.00 | 2,000.00 | 0.00 | 0.00 | 0.00 | 20,000.00 | `ejemplo_2025_institucion_B.xml` |
| Ejemplo ilustrativo - Casa de bolsa C | Casa de bolsa | Otro (ejemplo ilustrativo) | EJEMPLO ILUSTRATIVO C | 3,000.00 | 1,500.00 | 1,500.00 | 0.00 | 3,000.00 | 300.00 | 3,000.00 | 30,000.00 | `ejemplo_2025_institucion_C.pdf` |

## Observaciones

- El "ajuste inflación derivado" se calcula como `interés nominal − interés real`; la constancia no trae un campo separado de ajuste.
- Los importes se muestran con dos decimales y separador de miles; no se redondean pasos intermedios del cálculo.
- Los campos sin dato se muestran como "No reportado" y requieren revisión manual.
- Las reglas marcadas "Pendiente de validar" no se automatizan.

## Trazabilidad

- Versión legible por máquina (local, ignorada por Git): `entradas/constancias/2025/comparativa.csv`.
- Contrato sanitizado versionado: `entradas/constancias/2025/comparativa.example.csv`.
- Índice documental (local): `entradas/constancias/2025/indice.csv`.
- Este archivo se regenera en local con `scripts/render_constancias.py` y no se versiona.
