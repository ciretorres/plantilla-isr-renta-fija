# Parámetros fiscales verificados

Fecha de verificación: 29/11/2026. Ningún valor de 2025 se copia a 2026 sin su propia fuente.

## Generales

| Parámetro | 2025 | 2026 | Fuente |
|---|---|---|---|
| UMA diaria | $113.14 | $117.31 | INEGI boletines [1/25](https://www.inegi.org.mx/contenidos/saladeprensa/boletines/2025/uma/uma2025.pdf) y [1/26](https://www.inegi.org.mx/contenidos/saladeprensa/boletines/2026/uma/uma2026.pdf); DOF 10-01-2025 y 09-01-2026 |
| UMA mensual | $3,439.46 | $3,566.22 | Ídem |
| UMA anual | $41,273.52 | $42,794.64 | Ídem |
| 5 × UMA anual | $206,367.60 | $213,973.20 | Cálculo; ver nota de alcance en `estado_validacion.md` |
| Tasa retención anual | 0.50 % (LIF 2025 art. 21) | 0.90 % (LIF 2026 art. 24) | [LIF 2025](https://www.diputados.gob.mx/LeyesBiblio/abro/lif_2025/Ley_de_Ingresos_2025-Abro.pdf), [LIF 2026](https://www.diputados.gob.mx/LeyesBiblio/pdf/LIF_2026.pdf) |
| Base de retención | Capital | Capital | LISR art. 135 |
| Retención especial | 20 % sobre intereses nominales (art. 134-II) | Igual | LISR |
| Pago definitivo / no declarar | $100,000 / $400,000 | $100,000 / $400,000 | LISR arts. 135-II y 150-II |
| Declarar todos los ingresos si totales > | $500,000 | $500,000 | LISR art. 150-III |
| Facilidad anual asalariados | Intereses nominales ≤ $20,000 (RMF 3.17.11) | No asumir; revisar RMF 2027 | RMF 2026 |
| Límite RESICO | $3,500,000 | $3,500,000 | LISR art. 113-E (el techo de $5,000,000 de la reforma 13-11-2026 aplica desde 2027) |

## Sustento de la conversión salario mínimo → UMA (tercer transitorio, DOF 27-ene-2016)

El tercer transitorio del decreto de desindexación del salario mínimo (DOF 27-ene-2016) establece que las referencias normativas al salario mínimo se entienden hechas a la Unidad de Medida y Actualización (UMA). Es el sustento de la conversión salario mínimo → UMA aplicada al límite de la exención de intereses de SOFIPO, que en la tabla «Generales» se expresa como 5 × UMA anual del ejercicio correspondiente. Esta sección solo añade el sustento normativo: no modifica la UMA diaria, mensual ni anual, el límite de 5 × UMA anual, las tasas, la base «capital» ni ninguna tarifa anual, mensual o de pagos provisionales ya verificada.

- Fuente normativa: tercer transitorio del decreto de desindexación del salario mínimo, **DOF 27-ene-2016**.
- URL del DOF: **por verificar**. No se confirma desde este entorno un código de nota, por lo que no se inventa uno; la URL propuesta quedó registrada con la misma cautela en `docs/matriz_juridica.md` (tarea C1).
- Fecha de verificación registrada: **29/11/2026** (la misma asentada en `docs/matriz_juridica.md` para esta referencia). El cotejo de la URL del DOF permanece **por verificar**.
- Estado del criterio: conversión salario mínimo → UMA **cerrada** (C1). Sin prorrateo ni gravamen proporcional automático del excedente del límite SOFIPO; ver `docs/estado_validacion.md`. No se automatiza ninguna regla pendiente.

Las tasas de retención de la tabla «Generales» — 0.50 % (2025) y 0.90 % (2026), sobre capital — conservan como fuente las URLs de [LIF 2025 art. 21](https://www.diputados.gob.mx/LeyesBiblio/abro/lif_2025/Ley_de_Ingresos_2025-Abro.pdf) y [LIF 2026 art. 24](https://www.diputados.gob.mx/LeyesBiblio/pdf/LIF_2026.pdf), ya verificadas. Esta sección no las sustituye ni altera.

## Tarifa anual 2025 (Art. 152 / Anexo 8)

| Límite inferior | Límite superior | Cuota fija | % marginal |
|---|---|---|---|
| 0.01 | 8,952.49 | 0.00 | 1.92 |
| 8,952.50 | 75,984.55 | 171.88 | 6.40 |
| 75,984.56 | 133,536.07 | 4,461.94 | 10.88 |
| 133,536.08 | 155,229.80 | 10,723.55 | 16.00 |
| 155,229.81 | 185,852.57 | 14,194.54 | 17.92 |
| 185,852.58 | 374,837.88 | 19,682.13 | 21.36 |
| 374,837.89 | 590,795.99 | 60,049.40 | 23.52 |
| 590,796.00 | 1,127,926.84 | 110,842.74 | 30.00 |
| 1,127,926.85 | 1,503,902.46 | 271,981.99 | 32.00 |
| 1,503,902.47 | 4,511,707.37 | 392,294.17 | 34.00 |
| 4,511,707.38 | En adelante | 1,414,947.85 | 35.00 |

## Tarifa anual 2026 (Art. 152 / Anexo 8)

| Límite inferior | Límite superior | Cuota fija | % marginal |
|---|---|---|---|
| 0.01 | 10,135.11 | 0.00 | 1.92 |
| 10,135.12 | 86,022.11 | 194.59 | 6.40 |
| 86,022.12 | 151,176.19 | 5,051.37 | 10.88 |
| 151,176.20 | 175,735.66 | 12,140.13 | 16.00 |
| 175,735.67 | 210,403.69 | 16,069.64 | 17.92 |
| 210,403.70 | 424,353.97 | 22,282.14 | 21.36 |
| 424,353.98 | 668,840.14 | 67,981.92 | 23.52 |
| 668,840.15 | 1,276,925.98 | 125,485.07 | 30.00 |
| 1,276,925.99 | 1,702,567.97 | 307,910.81 | 32.00 |
| 1,702,567.98 | 5,107,703.92 | 444,116.23 | 34.00 |
| 5,107,703.93 | En adelante | 1,601,862.46 | 35.00 |

## Tarifa mensual 2025 (Art. 96 LISR / regla 3.12.2)

Fuente: Anexo 8 de la RMF 2025, sección B "Tarifas aplicables a retenciones", apartado V — "Tarifa aplicable durante 2025 para el cálculo de los pagos provisionales mensuales a que se refieren los artículos 96 de la Ley del ISR y 175 de su Reglamento, así como la regla 3.12.2". Archivo local: `fuentes/oficiales/Anexo8_RMF2025-30122024.pdf` (Anexo 8 de la RMF publicada en DOF 30-12-2024). Fecha de verificación: 29/11/2026. 11 tramos, cuatro columnas por tramo.

| Límite inferior | Límite superior | Cuota fija | % marginal |
|---|---|---|---|
| 0.01 | 746.04 | 0.00 | 1.92 |
| 746.05 | 6,332.05 | 14.32 | 6.40 |
| 6,332.06 | 11,128.01 | 371.83 | 10.88 |
| 11,128.02 | 12,935.82 | 893.63 | 16.00 |
| 12,935.83 | 15,487.71 | 1,182.88 | 17.92 |
| 15,487.72 | 31,236.49 | 1,640.18 | 21.36 |
| 31,236.50 | 49,233.00 | 5,004.12 | 23.52 |
| 49,233.01 | 93,993.90 | 9,236.89 | 30.00 |
| 93,993.91 | 125,325.20 | 22,665.17 | 32.00 |
| 125,325.21 | 375,975.61 | 32,691.18 | 34.00 |
| 375,975.62 | En adelante | 117,912.32 | 35.00 |

## Pagos provisionales mensuales de actividad empresarial 2025 (Art. 106 LISR)

Fuente: Anexo 8 de la RMF 2025, sección B, apartado VI — "Tarifa del mes de enero de 2025, para efectuar los pagos provisionales mensuales a que se refiere el artículo 106 de la Ley del ISR, aplicable a los ingresos que perciban los contribuyentes a que se refiere el Título IV, Capítulo II, Sección I de la Ley del ISR" y las tablas sucesivas de febrero a diciembre. Archivo local: `fuentes/oficiales/Anexo8_RMF2025-30122024.pdf` (Anexo 8 de la RMF publicada en DOF 30-12-2024). Fecha de verificación: 29/11/2026. Cada mes trae 11 tramos y cuatro columnas por tramo.

Nota de extracción: la tabla de enero está partida entre las páginas 6 y 7 del PDF; se comprobó que el conjunto de límites inferiores, límites superiores y cuotas fijas que aparece en ese tramo coincide exactamente con la tarifa mensual del apartado V, por lo que se documenta con esos mismos valores (no se inventó ningún dato). La tarifa de diciembre reproduce la tarifa anual de 2025 ya verificada, que NO se modifica.

### Enero 2025

Fuente: Anexo 8 de la RMF 2025, apartado VI, tarifa del mes de enero de 2025 (Art. 106 LISR, actividad empresarial); verificado el 29/11/2026.

| Límite inferior | Límite superior | Cuota fija | % marginal |
|---|---|---|---|
| 0.01 | 746.04 | 0.00 | 1.92 |
| 746.05 | 6,332.05 | 14.32 | 6.40 |
| 6,332.06 | 11,128.01 | 371.83 | 10.88 |
| 11,128.02 | 12,935.82 | 893.63 | 16.00 |
| 12,935.83 | 15,487.71 | 1,182.88 | 17.92 |
| 15,487.72 | 31,236.49 | 1,640.18 | 21.36 |
| 31,236.50 | 49,233.00 | 5,004.12 | 23.52 |
| 49,233.01 | 93,993.90 | 9,236.89 | 30.00 |
| 93,993.91 | 125,325.20 | 22,665.17 | 32.00 |
| 125,325.21 | 375,975.61 | 32,691.18 | 34.00 |
| 375,975.62 | En adelante | 117,912.32 | 35.00 |

### Febrero 2025

Fuente: Anexo 8 de la RMF 2025, apartado VI, tarifa del mes de febrero de 2025 (Art. 106 LISR, actividad empresarial); verificado el 29/11/2026.

| Límite inferior | Límite superior | Cuota fija | % marginal |
|---|---|---|---|
| 0.01 | 1,492.08 | 0.00 | 1.92 |
| 1,492.09 | 12,664.10 | 28.64 | 6.40 |
| 12,664.11 | 22,256.02 | 743.66 | 10.88 |
| 22,256.03 | 25,871.64 | 1,787.26 | 16.00 |
| 25,871.65 | 30,975.42 | 2,365.76 | 17.92 |
| 30,975.43 | 62,472.98 | 3,280.36 | 21.36 |
| 62,472.99 | 98,466.00 | 10,008.24 | 23.52 |
| 98,466.01 | 187,987.80 | 18,473.78 | 30.00 |
| 187,987.81 | 250,650.40 | 45,330.34 | 32.00 |
| 250,650.41 | 751,951.22 | 65,382.36 | 34.00 |
| 751,951.23 | En adelante | 235,824.64 | 35.00 |

### Marzo 2025

Fuente: Anexo 8 de la RMF 2025, apartado VI, tarifa del mes de marzo de 2025 (Art. 106 LISR, actividad empresarial); verificado el 29/11/2026.

| Límite inferior | Límite superior | Cuota fija | % marginal |
|---|---|---|---|
| 0.01 | 2,238.12 | 0.00 | 1.92 |
| 2,238.13 | 18,996.15 | 42.96 | 6.40 |
| 18,996.16 | 33,384.03 | 1,115.49 | 10.88 |
| 33,384.04 | 38,807.46 | 2,680.89 | 16.00 |
| 38,807.47 | 46,463.13 | 3,548.64 | 17.92 |
| 46,463.14 | 93,709.47 | 4,920.54 | 21.36 |
| 93,709.48 | 147,699.00 | 15,012.36 | 23.52 |
| 147,699.01 | 281,981.70 | 27,710.67 | 30.00 |
| 281,981.71 | 375,975.60 | 67,995.51 | 32.00 |
| 375,975.61 | 1,127,926.83 | 98,073.54 | 34.00 |
| 1,127,926.84 | En adelante | 353,736.96 | 35.00 |

### Abril 2025

Fuente: Anexo 8 de la RMF 2025, apartado VI, tarifa del mes de abril de 2025 (Art. 106 LISR, actividad empresarial); verificado el 29/11/2026.

| Límite inferior | Límite superior | Cuota fija | % marginal |
|---|---|---|---|
| 0.01 | 2,984.16 | 0.00 | 1.92 |
| 2,984.17 | 25,328.20 | 57.28 | 6.40 |
| 25,328.21 | 44,512.04 | 1,487.32 | 10.88 |
| 44,512.05 | 51,743.28 | 3,574.52 | 16.00 |
| 51,743.29 | 61,950.84 | 4,731.52 | 17.92 |
| 61,950.85 | 124,945.96 | 6,560.72 | 21.36 |
| 124,945.97 | 196,932.00 | 20,016.48 | 23.52 |
| 196,932.01 | 375,975.60 | 36,947.56 | 30.00 |
| 375,975.61 | 501,300.80 | 90,660.68 | 32.00 |
| 501,300.81 | 1,503,902.44 | 130,764.72 | 34.00 |
| 1,503,902.45 | En adelante | 471,649.28 | 35.00 |

### Mayo 2025

Fuente: Anexo 8 de la RMF 2025, apartado VI, tarifa del mes de mayo de 2025 (Art. 106 LISR, actividad empresarial); verificado el 29/11/2026.

| Límite inferior | Límite superior | Cuota fija | % marginal |
|---|---|---|---|
| 0.01 | 3,730.20 | 0.00 | 1.92 |
| 3,730.21 | 31,660.25 | 71.60 | 6.40 |
| 31,660.26 | 55,640.05 | 1,859.15 | 10.88 |
| 55,640.06 | 64,679.10 | 4,468.15 | 16.00 |
| 64,679.11 | 77,438.55 | 5,914.40 | 17.92 |
| 77,438.56 | 156,182.45 | 8,200.90 | 21.36 |
| 156,182.46 | 246,165.00 | 25,020.60 | 23.52 |
| 246,165.01 | 469,969.50 | 46,184.45 | 30.00 |
| 469,969.51 | 626,626.00 | 113,325.85 | 32.00 |
| 626,626.01 | 1,879,878.05 | 163,455.90 | 34.00 |
| 1,879,878.06 | En adelante | 589,561.60 | 35.00 |

### Junio 2025

Fuente: Anexo 8 de la RMF 2025, apartado VI, tarifa del mes de junio de 2025 (Art. 106 LISR, actividad empresarial); verificado el 29/11/2026.

| Límite inferior | Límite superior | Cuota fija | % marginal |
|---|---|---|---|
| 0.01 | 4,476.24 | 0.00 | 1.92 |
| 4,476.25 | 37,992.30 | 85.92 | 6.40 |
| 37,992.31 | 66,768.06 | 2,230.98 | 10.88 |
| 66,768.07 | 77,614.92 | 5,361.78 | 16.00 |
| 77,614.93 | 92,926.26 | 7,097.28 | 17.92 |
| 92,926.27 | 187,418.94 | 9,841.08 | 21.36 |
| 187,418.95 | 295,398.00 | 30,024.72 | 23.52 |
| 295,398.01 | 563,963.40 | 55,421.34 | 30.00 |
| 563,963.41 | 751,951.20 | 135,991.02 | 32.00 |
| 751,951.21 | 2,255,853.66 | 196,147.08 | 34.00 |
| 2,255,853.67 | En adelante | 707,473.92 | 35.00 |

### Julio 2025

Fuente: Anexo 8 de la RMF 2025, apartado VI, tarifa del mes de julio de 2025 (Art. 106 LISR, actividad empresarial); verificado el 29/11/2026.

| Límite inferior | Límite superior | Cuota fija | % marginal |
|---|---|---|---|
| 0.01 | 5,222.28 | 0.00 | 1.92 |
| 5,222.29 | 44,324.35 | 100.24 | 6.40 |
| 44,324.36 | 77,896.07 | 2,602.81 | 10.88 |
| 77,896.08 | 90,550.74 | 6,255.41 | 16.00 |
| 90,550.75 | 108,413.97 | 8,280.16 | 17.92 |
| 108,413.98 | 218,655.43 | 11,481.26 | 21.36 |
| 218,655.44 | 344,631.00 | 35,028.84 | 23.52 |
| 344,631.01 | 657,957.30 | 64,658.23 | 30.00 |
| 657,957.31 | 877,276.40 | 158,656.19 | 32.00 |
| 877,276.41 | 2,631,829.27 | 228,838.26 | 34.00 |
| 2,631,829.28 | En adelante | 825,386.24 | 35.00 |

### Agosto 2025

Fuente: Anexo 8 de la RMF 2025, apartado VI, tarifa del mes de agosto de 2025 (Art. 106 LISR, actividad empresarial); verificado el 29/11/2026.

| Límite inferior | Límite superior | Cuota fija | % marginal |
|---|---|---|---|
| 0.01 | 5,968.32 | 0.00 | 1.92 |
| 5,968.33 | 50,656.40 | 114.56 | 6.40 |
| 50,656.41 | 89,024.08 | 2,974.64 | 10.88 |
| 89,024.09 | 103,486.56 | 7,149.04 | 16.00 |
| 103,486.57 | 123,901.68 | 9,463.04 | 17.92 |
| 123,901.69 | 249,891.92 | 13,121.44 | 21.36 |
| 249,891.93 | 393,864.00 | 40,032.96 | 23.52 |
| 393,864.01 | 751,951.20 | 73,895.12 | 30.00 |
| 751,951.21 | 1,002,601.60 | 181,321.36 | 32.00 |
| 1,002,601.61 | 3,007,804.88 | 261,529.44 | 34.00 |
| 3,007,804.89 | En adelante | 943,298.56 | 35.00 |

### Septiembre 2025

Fuente: Anexo 8 de la RMF 2025, apartado VI, tarifa del mes de septiembre de 2025 (Art. 106 LISR, actividad empresarial); verificado el 29/11/2026.

| Límite inferior | Límite superior | Cuota fija | % marginal |
|---|---|---|---|
| 0.01 | 6,714.36 | 0.00 | 1.92 |
| 6,714.37 | 56,988.45 | 128.88 | 6.40 |
| 56,988.46 | 100,152.09 | 3,346.47 | 10.88 |
| 100,152.10 | 116,422.38 | 8,042.67 | 16.00 |
| 116,422.39 | 139,389.39 | 10,645.92 | 17.92 |
| 139,389.40 | 281,128.41 | 14,761.62 | 21.36 |
| 281,128.42 | 443,097.00 | 45,037.08 | 23.52 |
| 443,097.01 | 845,945.10 | 83,132.01 | 30.00 |
| 845,945.11 | 1,127,926.80 | 203,986.53 | 32.00 |
| 1,127,926.81 | 3,383,780.49 | 294,220.62 | 34.00 |
| 3,383,780.50 | En adelante | 1,061,210.88 | 35.00 |

### Octubre 2025

Fuente: Anexo 8 de la RMF 2025, apartado VI, tarifa del mes de octubre de 2025 (Art. 106 LISR, actividad empresarial); verificado el 29/11/2026.

| Límite inferior | Límite superior | Cuota fija | % marginal |
|---|---|---|---|
| 0.01 | 7,460.40 | 0.00 | 1.92 |
| 7,460.41 | 63,320.50 | 143.20 | 6.40 |
| 63,320.51 | 111,280.10 | 3,718.30 | 10.88 |
| 111,280.11 | 129,358.20 | 8,936.30 | 16.00 |
| 129,358.21 | 154,877.10 | 11,828.80 | 17.92 |
| 154,877.11 | 312,364.90 | 16,401.80 | 21.36 |
| 312,364.91 | 492,330.00 | 50,041.20 | 23.52 |
| 492,330.01 | 939,939.00 | 92,368.90 | 30.00 |
| 939,939.01 | 1,253,252.00 | 226,651.70 | 32.00 |
| 1,253,252.01 | 3,759,756.10 | 326,911.80 | 34.00 |
| 3,759,756.11 | En adelante | 1,179,123.20 | 35.00 |

### Noviembre 2025

Fuente: Anexo 8 de la RMF 2025, apartado VI, tarifa del mes de noviembre de 2025 (Art. 106 LISR, actividad empresarial); verificado el 29/11/2026.

| Límite inferior | Límite superior | Cuota fija | % marginal |
|---|---|---|---|
| 0.01 | 8,206.44 | 0.00 | 1.92 |
| 8,206.45 | 69,652.55 | 157.52 | 6.40 |
| 69,652.56 | 122,408.11 | 4,090.13 | 10.88 |
| 122,408.12 | 142,294.02 | 9,829.93 | 16.00 |
| 142,294.03 | 170,364.81 | 13,011.68 | 17.92 |
| 170,364.82 | 343,601.39 | 18,041.98 | 21.36 |
| 343,601.40 | 541,563.00 | 55,045.32 | 23.52 |
| 541,563.01 | 1,033,932.90 | 101,605.79 | 30.00 |
| 1,033,932.91 | 1,378,577.20 | 249,316.87 | 32.00 |
| 1,378,577.21 | 4,135,731.71 | 359,602.98 | 34.00 |
| 4,135,731.72 | En adelante | 1,297,035.52 | 35.00 |

### Diciembre 2025

Fuente: Anexo 8 de la RMF 2025, apartado VI, tarifa del mes de diciembre de 2025 (Art. 106 LISR, actividad empresarial); verificado el 29/11/2026.

| Límite inferior | Límite superior | Cuota fija | % marginal |
|---|---|---|---|
| 0.01 | 8,952.49 | 0.00 | 1.92 |
| 8,952.50 | 75,984.55 | 171.88 | 6.40 |
| 75,984.56 | 133,536.07 | 4,461.94 | 10.88 |
| 133,536.08 | 155,229.80 | 10,723.55 | 16.00 |
| 155,229.81 | 185,852.57 | 14,194.54 | 17.92 |
| 185,852.58 | 374,837.88 | 19,682.13 | 21.36 |
| 374,837.89 | 590,795.99 | 60,049.40 | 23.52 |
| 590,796.00 | 1,127,926.84 | 110,842.74 | 30.00 |
| 1,127,926.85 | 1,503,902.46 | 271,981.99 | 32.00 |
| 1,503,902.47 | 4,511,707.37 | 392,294.17 | 34.00 |
| 4,511,707.38 | En adelante | 1,414,947.85 | 35.00 |

## Tarifa mensual 2026 (Art. 96 LISR / regla 3.12.2)

Fuente: Anexo 8 de la RMF 2026, sección B "Tarifas aplicables a retenciones", apartado V — "Tarifa aplicable durante 2026 para el cálculo de los pagos provisionales mensuales a que se refieren los artículos 96 de la Ley del ISR y 175 de su Reglamento, así como la regla 3.12.2". Archivo local: `fuentes/oficiales/Anexo-8-RMF-2026_DOF-28122025.pdf` (Anexo 8 de la RMF publicada en DOF 28-12-2025). Fecha de verificación: 29/11/2026. 11 tramos, cuatro columnas por tramo.

| Límite inferior | Límite superior | Cuota fija | % marginal |
|---|---|---|---|
| 0.01 | 844.59 | 0.00 | 1.92 |
| 844.60 | 7,168.51 | 16.22 | 6.40 |
| 7,168.52 | 12,598.02 | 420.95 | 10.88 |
| 12,598.03 | 14,644.64 | 1,011.68 | 16.00 |
| 14,644.65 | 17,533.64 | 1,339.14 | 17.92 |
| 17,533.65 | 35,362.83 | 1,856.84 | 21.36 |
| 35,362.84 | 55,736.68 | 5,665.16 | 23.52 |
| 55,736.69 | 106,410.50 | 10,457.09 | 30.00 |
| 106,410.51 | 141,880.66 | 25,659.23 | 32.00 |
| 141,880.67 | 425,641.99 | 37,009.69 | 34.00 |
| 425,642.00 | En adelante | 133,488.54 | 35.00 |

## Pagos provisionales mensuales de actividad empresarial 2026 (Art. 106 LISR)

Fuente: Anexo 8 de la RMF 2026, sección B, apartado VI — "Tarifa del mes de enero de 2026, para efectuar los pagos provisionales mensuales a que se refiere el artículo 106 de la Ley del ISR, aplicable a los ingresos que perciban los contribuyentes a que se refiere el Título IV, Capítulo II, Sección I de la Ley del ISR" y las tablas sucesivas de febrero a diciembre. Archivo local: `fuentes/oficiales/Anexo-8-RMF-2026_DOF-28122025.pdf` (Anexo 8 de la RMF publicada en DOF 28-12-2025). Fecha de verificación: 29/11/2026. Cada mes trae 11 tramos y cuatro columnas por tramo.

Nota de extracción: al igual que en 2025, la tabla de enero está partida entre páginas; se comprobó que el conjunto de límites y cuotas coincide exactamente con la tarifa mensual del apartado V de 2026. La tarifa de diciembre reproduce la tarifa anual de 2026 ya verificada, que NO se modifica.

### Enero 2026

Fuente: Anexo 8 de la RMF 2026, apartado VI, tarifa del mes de enero de 2026 (Art. 106 LISR, actividad empresarial); verificado el 29/11/2026.

| Límite inferior | Límite superior | Cuota fija | % marginal |
|---|---|---|---|
| 0.01 | 844.59 | 0.00 | 1.92 |
| 844.60 | 7,168.51 | 16.22 | 6.40 |
| 7,168.52 | 12,598.02 | 420.95 | 10.88 |
| 12,598.03 | 14,644.64 | 1,011.68 | 16.00 |
| 14,644.65 | 17,533.64 | 1,339.14 | 17.92 |
| 17,533.65 | 35,362.83 | 1,856.84 | 21.36 |
| 35,362.84 | 55,736.68 | 5,665.16 | 23.52 |
| 55,736.69 | 106,410.50 | 10,457.09 | 30.00 |
| 106,410.51 | 141,880.66 | 25,659.23 | 32.00 |
| 141,880.67 | 425,641.99 | 37,009.69 | 34.00 |
| 425,642.00 | En adelante | 133,488.54 | 35.00 |

### Febrero 2026

Fuente: Anexo 8 de la RMF 2026, apartado VI, tarifa del mes de febrero de 2026 (Art. 106 LISR, actividad empresarial); verificado el 29/11/2026.

| Límite inferior | Límite superior | Cuota fija | % marginal |
|---|---|---|---|
| 0.01 | 1,689.18 | 0.00 | 1.92 |
| 1,689.19 | 14,337.02 | 32.44 | 6.40 |
| 14,337.03 | 25,196.04 | 841.90 | 10.88 |
| 25,196.05 | 29,289.28 | 2,023.36 | 16.00 |
| 29,289.29 | 35,067.28 | 2,678.28 | 17.92 |
| 35,067.29 | 70,725.66 | 3,713.68 | 21.36 |
| 70,725.67 | 111,473.36 | 11,330.32 | 23.52 |
| 111,473.37 | 212,821.00 | 20,914.18 | 30.00 |
| 212,821.01 | 283,761.32 | 51,318.46 | 32.00 |
| 283,761.33 | 851,283.98 | 74,019.38 | 34.00 |
| 851,283.99 | En adelante | 266,977.08 | 35.00 |

### Marzo 2026

Fuente: Anexo 8 de la RMF 2026, apartado VI, tarifa del mes de marzo de 2026 (Art. 106 LISR, actividad empresarial); verificado el 29/11/2026.

| Límite inferior | Límite superior | Cuota fija | % marginal |
|---|---|---|---|
| 0.01 | 2,533.77 | 0.00 | 1.92 |
| 2,533.78 | 21,505.53 | 48.66 | 6.40 |
| 21,505.54 | 37,794.06 | 1,262.85 | 10.88 |
| 37,794.07 | 43,933.92 | 3,035.04 | 16.00 |
| 43,933.93 | 52,600.92 | 4,017.42 | 17.92 |
| 52,600.93 | 106,088.49 | 5,570.52 | 21.36 |
| 106,088.50 | 167,210.04 | 16,995.48 | 23.52 |
| 167,210.05 | 319,231.50 | 31,371.27 | 30.00 |
| 319,231.51 | 425,641.98 | 76,977.69 | 32.00 |
| 425,641.99 | 1,276,925.97 | 111,029.07 | 34.00 |
| 1,276,925.98 | En adelante | 400,465.62 | 35.00 |

### Abril 2026

Fuente: Anexo 8 de la RMF 2026, apartado VI, tarifa del mes de abril de 2026 (Art. 106 LISR, actividad empresarial); verificado el 29/11/2026.

| Límite inferior | Límite superior | Cuota fija | % marginal |
|---|---|---|---|
| 0.01 | 3,378.36 | 0.00 | 1.92 |
| 3,378.37 | 28,674.04 | 64.88 | 6.40 |
| 28,674.05 | 50,392.08 | 1,683.80 | 10.88 |
| 50,392.09 | 58,578.56 | 4,046.72 | 16.00 |
| 58,578.57 | 70,134.56 | 5,356.56 | 17.92 |
| 70,134.57 | 141,451.32 | 7,427.36 | 21.36 |
| 141,451.33 | 222,946.72 | 22,660.64 | 23.52 |
| 222,946.73 | 425,642.00 | 41,828.36 | 30.00 |
| 425,642.01 | 567,522.64 | 102,636.92 | 32.00 |
| 567,522.65 | 1,702,567.96 | 148,038.76 | 34.00 |
| 1,702,567.97 | En adelante | 533,954.16 | 35.00 |

### Mayo 2026

Fuente: Anexo 8 de la RMF 2026, apartado VI, tarifa del mes de mayo de 2026 (Art. 106 LISR, actividad empresarial); verificado el 29/11/2026.

| Límite inferior | Límite superior | Cuota fija | % marginal |
|---|---|---|---|
| 0.01 | 4,222.95 | 0.00 | 1.92 |
| 4,222.96 | 35,842.55 | 81.10 | 6.40 |
| 35,842.56 | 62,990.10 | 2,104.75 | 10.88 |
| 62,990.11 | 73,223.20 | 5,058.40 | 16.00 |
| 73,223.21 | 87,668.20 | 6,695.70 | 17.92 |
| 87,668.21 | 176,814.15 | 9,284.20 | 21.36 |
| 176,814.16 | 278,683.40 | 28,325.80 | 23.52 |
| 278,683.41 | 532,052.50 | 52,285.45 | 30.00 |
| 532,052.51 | 709,403.30 | 128,296.15 | 32.00 |
| 709,403.31 | 2,128,209.95 | 185,048.45 | 34.00 |
| 2,128,209.96 | En adelante | 667,442.70 | 35.00 |

### Junio 2026

Fuente: Anexo 8 de la RMF 2026, apartado VI, tarifa del mes de junio de 2026 (Art. 106 LISR, actividad empresarial); verificado el 29/11/2026.

| Límite inferior | Límite superior | Cuota fija | % marginal |
|---|---|---|---|
| 0.01 | 5,067.54 | 0.00 | 1.92 |
| 5,067.55 | 43,011.06 | 97.32 | 6.40 |
| 43,011.07 | 75,588.12 | 2,525.70 | 10.88 |
| 75,588.13 | 87,867.84 | 6,070.08 | 16.00 |
| 87,867.85 | 105,201.84 | 8,034.84 | 17.92 |
| 105,201.85 | 212,176.98 | 11,141.04 | 21.36 |
| 212,176.99 | 334,420.08 | 33,990.96 | 23.52 |
| 334,420.09 | 638,463.00 | 62,742.54 | 30.00 |
| 638,463.01 | 851,283.96 | 153,955.38 | 32.00 |
| 851,283.97 | 2,553,851.94 | 222,058.14 | 34.00 |
| 2,553,851.95 | En adelante | 800,931.24 | 35.00 |

### Julio 2026

Fuente: Anexo 8 de la RMF 2026, apartado VI, tarifa del mes de julio de 2026 (Art. 106 LISR, actividad empresarial); verificado el 29/11/2026.

| Límite inferior | Límite superior | Cuota fija | % marginal |
|---|---|---|---|
| 0.01 | 5,912.13 | 0.00 | 1.92 |
| 5,912.14 | 50,179.57 | 113.54 | 6.40 |
| 50,179.58 | 88,186.14 | 2,946.65 | 10.88 |
| 88,186.15 | 102,512.48 | 7,081.76 | 16.00 |
| 102,512.49 | 122,735.48 | 9,373.98 | 17.92 |
| 122,735.49 | 247,539.81 | 12,997.88 | 21.36 |
| 247,539.82 | 390,156.76 | 39,656.12 | 23.52 |
| 390,156.77 | 744,873.50 | 73,199.63 | 30.00 |
| 744,873.51 | 993,164.62 | 179,614.61 | 32.00 |
| 993,164.63 | 2,979,493.93 | 259,067.83 | 34.00 |
| 2,979,493.94 | En adelante | 934,419.78 | 35.00 |

### Agosto 2026

Fuente: Anexo 8 de la RMF 2026, apartado VI, tarifa del mes de agosto de 2026 (Art. 106 LISR, actividad empresarial); verificado el 29/11/2026.

| Límite inferior | Límite superior | Cuota fija | % marginal |
|---|---|---|---|
| 0.01 | 6,756.72 | 0.00 | 1.92 |
| 6,756.73 | 57,348.08 | 129.76 | 6.40 |
| 57,348.09 | 100,784.16 | 3,367.60 | 10.88 |
| 100,784.17 | 117,157.12 | 8,093.44 | 16.00 |
| 117,157.13 | 140,269.12 | 10,713.12 | 17.92 |
| 140,269.13 | 282,902.64 | 14,854.72 | 21.36 |
| 282,902.65 | 445,893.44 | 45,321.28 | 23.52 |
| 445,893.45 | 851,284.00 | 83,656.72 | 30.00 |
| 851,284.01 | 1,135,045.28 | 205,273.84 | 32.00 |
| 1,135,045.29 | 3,405,135.92 | 296,077.52 | 34.00 |
| 3,405,135.93 | En adelante | 1,067,908.32 | 35.00 |

### Septiembre 2026

Fuente: Anexo 8 de la RMF 2026, apartado VI, tarifa del mes de septiembre de 2026 (Art. 106 LISR, actividad empresarial); verificado el 29/11/2026.

| Límite inferior | Límite superior | Cuota fija | % marginal |
|---|---|---|---|
| 0.01 | 7,601.31 | 0.00 | 1.92 |
| 7,601.32 | 64,516.59 | 145.98 | 6.40 |
| 64,516.60 | 113,382.18 | 3,788.55 | 10.88 |
| 113,382.19 | 131,801.76 | 9,105.12 | 16.00 |
| 131,801.77 | 157,802.76 | 12,052.26 | 17.92 |
| 157,802.77 | 318,265.47 | 16,711.56 | 21.36 |
| 318,265.48 | 501,630.12 | 50,986.44 | 23.52 |
| 501,630.13 | 957,694.50 | 94,113.81 | 30.00 |
| 957,694.51 | 1,276,925.94 | 230,933.07 | 32.00 |
| 1,276,925.95 | 3,830,777.91 | 333,087.21 | 34.00 |
| 3,830,777.92 | En adelante | 1,201,396.86 | 35.00 |

### Octubre 2026

Fuente: Anexo 8 de la RMF 2026, apartado VI, tarifa del mes de octubre de 2026 (Art. 106 LISR, actividad empresarial); verificado el 29/11/2026.

| Límite inferior | Límite superior | Cuota fija | % marginal |
|---|---|---|---|
| 0.01 | 8,445.90 | 0.00 | 1.92 |
| 8,445.91 | 71,685.10 | 162.20 | 6.40 |
| 71,685.11 | 125,980.20 | 4,209.50 | 10.88 |
| 125,980.21 | 146,446.40 | 10,116.80 | 16.00 |
| 146,446.41 | 175,336.40 | 13,391.40 | 17.92 |
| 175,336.41 | 353,628.30 | 18,568.40 | 21.36 |
| 353,628.31 | 557,366.80 | 56,651.60 | 23.52 |
| 557,366.81 | 1,064,105.00 | 104,570.90 | 30.00 |
| 1,064,105.01 | 1,418,806.60 | 256,592.30 | 32.00 |
| 1,418,806.61 | 4,256,419.90 | 370,096.90 | 34.00 |
| 4,256,419.91 | En adelante | 1,334,885.40 | 35.00 |

### Noviembre 2026

Fuente: Anexo 8 de la RMF 2026, apartado VI, tarifa del mes de noviembre de 2026 (Art. 106 LISR, actividad empresarial); verificado el 29/11/2026.

| Límite inferior | Límite superior | Cuota fija | % marginal |
|---|---|---|---|
| 0.01 | 9,290.49 | 0.00 | 1.92 |
| 9,290.50 | 78,853.61 | 178.42 | 6.40 |
| 78,853.62 | 138,578.22 | 4,630.45 | 10.88 |
| 138,578.23 | 161,091.04 | 11,128.48 | 16.00 |
| 161,091.05 | 192,870.04 | 14,730.54 | 17.92 |
| 192,870.05 | 388,991.13 | 20,425.24 | 21.36 |
| 388,991.14 | 613,103.48 | 62,316.76 | 23.52 |
| 613,103.49 | 1,170,515.50 | 115,027.99 | 30.00 |
| 1,170,515.51 | 1,560,687.26 | 282,251.53 | 32.00 |
| 1,560,687.27 | 4,682,061.89 | 407,106.59 | 34.00 |
| 4,682,061.90 | En adelante | 1,468,373.94 | 35.00 |

### Diciembre 2026

Fuente: Anexo 8 de la RMF 2026, apartado VI, tarifa del mes de diciembre de 2026 (Art. 106 LISR, actividad empresarial); verificado el 29/11/2026.

| Límite inferior | Límite superior | Cuota fija | % marginal |
|---|---|---|---|
| 0.01 | 10,135.11 | 0.00 | 1.92 |
| 10,135.12 | 86,022.11 | 194.59 | 6.40 |
| 86,022.12 | 151,176.19 | 5,051.37 | 10.88 |
| 151,176.20 | 175,735.66 | 12,140.13 | 16.00 |
| 175,735.67 | 210,403.69 | 16,069.64 | 17.92 |
| 210,403.70 | 424,353.97 | 22,282.14 | 21.36 |
| 424,353.98 | 668,840.14 | 67,981.92 | 23.52 |
| 668,840.15 | 1,276,925.98 | 125,485.07 | 30.00 |
| 1,276,925.99 | 1,702,567.97 | 307,910.81 | 32.00 |
| 1,702,567.98 | 5,107,703.92 | 444,116.23 | 34.00 |
| 5,107,703.93 | En adelante | 1,601,862.46 | 35.00 |

## Comparación 2025 vs 2026 — no reutilización sin verificación

Las tarifas de 2025 y 2026 se obtuvieron por separado de su Anexo 8 correspondiente y se verificaron el 29/11/2026. Ningún valor de 2025 se reutiliza para 2026 sin su propia fuente y verificación. Ejemplos de las diferencias (varios tramos):

| Concepto | 2025 | 2026 | Fuente |
|---|---|---|---|
| Tarifa mensual, primer tramo: límite superior | 746.04 | 844.59 | Anexo 8 RMF 2025 / RMF 2026 (apdo. V) |
| Tarifa mensual, segundo tramo: límite superior | 6,332.05 | 7,168.51 | Ídem |
| Tarifa mensual, segundo tramo: cuota fija | 14.32 | 16.22 | Ídem |
| Tarifa mensual, último tramo: límite inferior | 375,975.62 | 425,642.00 | Ídem |
| Tarifa mensual, último tramo: cuota fija | 117,912.32 | 133,488.54 | Ídem |
| Actividad empresarial, enero: límite superior del primer tramo | 746.04 | 844.59 | Anexo 8 RMF 2025 / RMF 2026 (apdo. VI) |
| Actividad empresarial, febrero: límite superior del primer tramo | 1,492.08 | 1,689.18 | Ídem |
| Actividad empresarial, diciembre: límite superior del primer tramo | 8,952.49 | 10,135.11 | Ídem |

Los porcentajes marginales (1.92 % a 35.00 %) y el número de tramos (11) coinciden en ambos ejercicios, pero los límites y las cuotas cambian: 2026 no copia los valores de 2025. Las tarifas anuales de 2025 y 2026 documentadas arriba ya están verificadas y permanecen sin cambio; esta sección solo añade las tarifas mensuales y de pagos provisionales de actividad empresarial.

## Alcance de la extracción (A1)

Se extrajeron íntegramente, para cada ejercicio, el apartado V (tarifa mensual del Art. 96) y las doce tablas del apartado VI (pagos provisionales mensuales del Art. 106, actividad empresarial), siempre con sus cuatro columnas. Otras tablas del Anexo 8 (retenciones por periodos de 7, 10 y 15 días, pagos provisionales de arrendamiento del Art. 116, opcionales del Art. 74 y tablas del RIF) quedan fuera del alcance de A1: no se transcriben aquí y, si llegaran a utilizarse, requieren su propia verificación.

## Tablas RESICO (vigentes 2025 y 2026)

Mensual: hasta 25,000 → 1.00 %; 50,000 → 1.10 %; 83,333.33 → 1.50 %; 208,333.33 → 2.00 %; 3,500,000 → 2.50 %.
Anual: hasta 300,000 → 1.00 %; 600,000 → 1.10 %; 1,000,000 → 1.50 %; 2,500,000 → 2.00 %; 3,500,000 → 2.50 %.
Aplican solo a ingresos propios de la actividad con CFDI cobrado. No se aplican a intereses.
