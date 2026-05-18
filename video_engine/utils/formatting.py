"""
video_engine.utils.formatting
Helpers de formateo numérico estilo argentino.
"""
from __future__ import annotations


def formatear_numero(n: float, decimales: int = 0) -> str:
    """
    Formato argentino: punto de miles, coma decimal.

    >>> formatear_numero(1847523)
    '1.847.523'
    >>> formatear_numero(5812.45, decimales=2)
    '5.812,45'
    """
    if decimales == 0:
        s = f"{int(n):,}"
        return s.replace(",", ".")

    s = f"{n:,.{decimales}f}"
    entero, dec = s.split(".")
    entero = entero.replace(",", ".")
    return f"{entero},{dec}"


def formatear_variacion(pct: float) -> str:
    """
    Variación con signo explícito y coma decimal.

    >>> formatear_variacion(2.34)
    '+2,34%'
    >>> formatear_variacion(-0.42)
    '-0,42%'
    """
    signo = "+" if pct >= 0 else ""
    return f"{signo}{pct:.2f}%".replace(".", ",")
