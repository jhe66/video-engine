"""
video_engine.utils.drawing
Helpers de dibujo sobre un canvas Pillow.
"""
from __future__ import annotations

from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache


@lru_cache(maxsize=64)
def cargar_fuente(path: str, tamanio: int) -> ImageFont.FreeTypeFont:
    """
    Carga una fuente TTF con cache.
    El cache es importante — cargar fuentes es lento y se repite en cada frame.
    """
    return ImageFont.truetype(path, tamanio)


def texto_centrado(
    draw: ImageDraw.ImageDraw,
    texto: str,
    y: int,
    fuente: ImageFont.FreeTypeFont,
    color: tuple[int, int, int],
    ancho_canvas: int,
) -> None:
    """Dibuja texto centrado horizontalmente en y."""
    bbox = draw.textbbox((0, 0), texto, font=fuente)
    w = bbox[2] - bbox[0]
    x = (ancho_canvas - w) // 2
    draw.text((x, y), texto, font=fuente, fill=color)


def separador_horizontal(
    draw: ImageDraw.ImageDraw,
    y: int,
    ancho_canvas: int,
    color: tuple[int, int, int],
    ancho_linea: int = 200,
    alto: int = 3,
) -> None:
    """Dibuja una línea horizontal centrada."""
    x_ini = (ancho_canvas - ancho_linea) // 2
    draw.rectangle([x_ini, y, x_ini + ancho_linea, y + alto], fill=color)


def crear_canvas(
    ancho: int,
    alto: int,
    color_fondo: tuple[int, int, int],
) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    """Crea un canvas nuevo y devuelve (imagen, draw)."""
    img = Image.new("RGB", (ancho, alto), color_fondo)
    draw = ImageDraw.Draw(img)
    return img, draw
