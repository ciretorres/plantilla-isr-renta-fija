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

## Pendiente de validar (no se automatiza)

| Punto | Situación | Tratamiento en el libro |
|---|---|---|
| Equivalencia "5 salarios mínimos del DF elevados al año = 5 UMA anuales" para SOFIPO/SOCAP | La regla 3.16.6 de 5 UMA es literal solo para el inciso a) bancos | Valores informativos, sin dictamen automático de "Exento"; control editable "Aceptar interpretación UMA" en NO por defecto |
| Agrupación de saldos | Art. 96 del Reglamento citado por fuente secundaria; no cotejado en fuente primaria | Agrupar por entidad legal; nunca sumar globalmente SOFIPO jurídicamente distintas; nota visible |
| Sociedades financieras comunitarias | No figuran en el Art. 93 XX | Clasificación = "Requiere revisión" |
| Facilidad $20,000 para 2026 | No publicada aún (dependería de RMF 2027) | No trasladar de 2025 |
| Criterios SAT específicos sobre acreditamiento | No localizados en fuente primaria | Retención como pago provisional conforme al Art. 152; discrepancy se marca "Requiere revisión" |
| Constancia única de Stori (Cuenta+ e Inversión+) | El contribuyente considera que la constancia incluye ambos productos; el PDF solo menciona Cuenta+ y el XML de Inversión+ es idéntico al de Cuenta+ | Un sola fila de intereses; saldo promedio agrupado por entidad legal; nota de "requiere confirmación con la institución" |
| Saldo promedio diario calculado de estados mensuales | NU: 12 promedios ponderados por días (365); Didi: 7 meses activos (214 días); Stori: reconstrucción de movimientos diarios (365); UALA: solo 8 meses extraíbles (243 días) | Se captura con nota del método y días; UALA se marca como parcial |
| Saldo promedio de Crediclub y Mercado Pago | No se pudo extraer de forma confiable / no reportado | Se deja vacío y la clasificación queda "Requiere revisión" |
