"""
video_engine.utils.animation
Helpers para animar elementos según el progreso del video (0.0 a 1.0).
"""
from __future__ import annotations


def fade(progreso: float, inicio: float, fin: float) -> float:
    """
    Devuelve la opacidad (0.0 a 1.0) de un elemento que aparece
    gradualmente entre `inicio` y `fin` del progreso del video.

    Antes de `inicio`: 0.0 (invisible)
    Entre `inicio` y `fin`: interpolado linealmente
    Después de `fin`: 1.0 (totalmente visible)

    >>> fade(0.20, 0.15, 0.40)  # progreso 20% en ventana 15%-40%
    0.2
    >>> fade(0.05, 0.15, 0.40)  # antes de aparecer
    0.0
    >>> fade(0.90, 0.15, 0.40)  # después de aparecer
    1.0
    """
    if progreso < inicio:
        return 0.0
    if progreso > fin:
        return 1.0
    return (progreso - inicio) / (fin - inicio)


def mezclar_colores(
    color_objetivo: tuple[int, int, int],
    color_fondo: tuple[int, int, int],
    alpha: float,
) -> tuple[int, int, int]:
    """
    Mezcla un color con el fondo según alpha (0.0 a 1.0).
    Simula fade-in sin necesitar canal alpha real.

    alpha=0.0 → devuelve color_fondo (elemento invisible)
    alpha=1.0 → devuelve color_objetivo (elemento visible)
    """
    return tuple(
        int(color_fondo[i] + (color_objetivo[i] - color_fondo[i]) * alpha)
        for i in range(3)
    )


def easing_suave(t: float) -> float:
    """
    Curva de easing suave (ease-in-out cuadrático).
    Entrada lineal t en [0,1] → salida suavizada.

    Útil para animaciones que arrancan y terminan suaves.
    """
    if t < 0.5:
        return 2 * t * t
    return 1 - pow(-2 * t + 2, 2) / 2


def interpolar(valor_inicio: float, valor_fin: float, t: float) -> float:
    """
    Interpolación lineal entre dos valores.
    t=0 → valor_inicio, t=1 → valor_fin.

    Útil para animar números (por ejemplo, un contador de 0 al valor final).
    """
    return valor_inicio + (valor_fin - valor_inicio) * t
