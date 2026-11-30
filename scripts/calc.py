"""Funciones de referencia para las pruebas.

Espejo de la logica que se escribe como formulas nativas en el libro.
No se usa para generar el xlsx: el libro debe ser autocontenido.
"""

TARIFAS = {
    2025: [
        (0.01, 8952.49, 0.00, 0.0192),
        (8952.50, 75984.55, 171.88, 0.0640),
        (75984.56, 133536.07, 4461.94, 0.1088),
        (133536.08, 155229.80, 10723.55, 0.1600),
        (155229.81, 185852.57, 14194.54, 0.1792),
        (185852.58, 374837.88, 19682.13, 0.2136),
        (374837.89, 590795.99, 60049.40, 0.2352),
        (590796.00, 1127926.84, 110842.74, 0.3000),
        (1127926.85, 1503902.46, 271981.99, 0.3200),
        (1503902.47, 4511707.37, 392294.17, 0.3400),
        (4511707.38, float("inf"), 1414947.85, 0.3500),
    ],
    2026: [
        (0.01, 10135.11, 0.00, 0.0192),
        (10135.12, 86022.11, 194.59, 0.0640),
        (86022.12, 151176.19, 5051.37, 0.1088),
        (151176.20, 175735.66, 12140.13, 0.1600),
        (175735.67, 210403.69, 16069.64, 0.1792),
        (210403.70, 424353.97, 22282.14, 0.2136),
        (424353.98, 668840.14, 67981.92, 0.2352),
        (668840.15, 1276925.98, 125485.07, 0.3000),
        (1276925.99, 1702567.97, 307910.81, 0.3200),
        (1702567.98, 5107703.92, 444116.23, 0.3400),
        (5107703.93, float("inf"), 1601862.46, 0.3500),
    ],
}

TASA_RETENCION = {2025: 0.0050, 2026: 0.0090}
UMA_ANUAL = {2025: 41273.52, 2026: 42794.64}
RESICO_ANUAL = [(300000, 0.0100), (600000, 0.0110), (1000000, 0.0150),
                (2500000, 0.0200), (3500000, 0.0250)]


def tarifa(base, ejercicio):
    """Cuota fija + porcentaje sobre el excedente del limite inferior."""
    if base <= 0:
        return 0.0
    for li, ls, cf, pm in TARIFAS[ejercicio]:
        if li <= base <= ls:
            return round(cf + (base - li) * pm, 2)
    raise ValueError("base fuera de la tarifa")


def interes_real(nominal, saldo_promedio, ipc_inicial, ipc_final):
    """Art. 134 LISR. Devuelve (real, ajuste)."""
    ajuste = saldo_promedio * (ipc_final / ipc_inicial - 1)
    return round(nominal - ajuste, 2), round(ajuste, 2)


def clasificar_exencion(elegible, saldo_promedio, limite, falta_dato=False):
    """Art. 93 XX. Sin prorrateo del excedente."""
    if falta_dato or not elegible or saldo_promedio is None:
        return "Requiere revisión"
    if saldo_promedio <= limite:
        return "Potencialmente exento"
    return "No cumple condición de exención"


def saldos(isr_anual, creditos):
    """Devuelve (saldo a cargo, saldo a favor)."""
    return (round(max(0.0, isr_anual - creditos), 2),
            round(max(0.0, creditos - isr_anual), 2))


def tasa_resico(ingresos):
    for limite, tasa in RESICO_ANUAL:
        if ingresos <= limite:
            return tasa
    raise ValueError("ingresos RESICO por encima del techo")
