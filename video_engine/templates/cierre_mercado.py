"""
video_engine.templates.cierre_mercado
Plantilla: tarjeta animada de cierre de mercado (Merval + SP500).

Schema esperado en config.datos:
    {
        "fecha": "23 / 04 / 2026",         # str
        "merval": {                         # dict
            "precio": 1847523,              # float o int
            "var_pct": 2.34,                # float
        },
        "sp500": {
            "precio": 5812.45,
            "var_pct": -0.42,
        },
    }

Extras opcionales en config.extras:
    {
        "handle": "@javierexpoar",         # handle del pie
        "tagline": "Información financiera diaria",
    }
"""
from __future__ import annotations

from PIL import Image

from video_engine.config import VideoConfig
from video_engine.template_base import TemplateBase
from video_engine.utils import (
    formatear_numero,
    formatear_variacion,
    fade,
    mezclar_colores,
    cargar_fuente,
    texto_centrado,
    separador_horizontal,
    crear_canvas,
)


class CierreMercadoTemplate(TemplateBase):
    nombre = "cierre_mercado"

    schema_datos = {
        "fecha": str,
        "merval": dict,
        "sp500": dict,
    }

    # Configuración visual por defecto (solo para formato vertical 1080x1920)
    # En una v2 se puede hacer responsive según el formato elegido.
    _layout_vertical = {
        # Header
        "linea_sup_y": 220,
        "titulo_y": 270,
        "fecha_y": 360,
        # Bloque Merval
        "merval_label_y": 580,
        "merval_precio_y": 650,
        "merval_var_y": 800,
        # Separador central
        "separador_y": 950,
        # Bloque SP500
        "sp500_label_y": 1050,
        "sp500_precio_y": 1120,
        "sp500_var_y": 1270,
        # Footer
        "linea_inf_y": 1620,
        "handle_y": 1680,
        "tagline_y": 1750,
    }

    # Tamaños de fuente para formato vertical
    _fuentes_vertical = {
        "titulo": 58,
        "fecha": 36,
        "label": 42,
        "precio": 120,
        "variacion": 60,
        "handle": 46,
        "tagline": 32,
    }

    # Ventanas de aparición de cada bloque (en % del video 0.0-1.0)
    _animaciones = {
        "header": (0.00, 0.15),
        "merval": (0.15, 0.40),
        "separador": (0.30, 0.45),
        "sp500": (0.40, 0.65),
        "footer": (0.65, 0.85),
    }

    def validar_datos(self, config: VideoConfig) -> None:
        super().validar_datos(config)

        for nombre in ("merval", "sp500"):
            bloque = config.datos[nombre]
            if "precio" not in bloque or "var_pct" not in bloque:
                raise ValueError(
                    f"Plantilla cierre_mercado: datos['{nombre}'] "
                    f"requiere claves 'precio' y 'var_pct'"
                )

    # -------------------------------------------------------------------------
    # Renderizado
    # -------------------------------------------------------------------------
    def renderizar_frame(self, config: VideoConfig, progreso: float) -> Image.Image:
        # Solo soporte vertical en esta primera versión
        if config.formato != "vertical":
            raise NotImplementedError(
                f"CierreMercadoTemplate aún solo soporta formato 'vertical'. "
                f"Próxima versión sumará {config.formato}."
            )

        w, h = config.resolucion
        paleta = config.paleta_activa
        img, draw = crear_canvas(w, h, paleta.fondo)

        # Helper para atenuar color según progreso de fade-in
        def color_con_fade(color_objetivo, alpha):
            return mezclar_colores(color_objetivo, paleta.fondo, alpha)

        L = self._layout_vertical
        F = self._fuentes_vertical
        extras = config.extras or {}

        # ----- HEADER -----
        ini, fin = self._animaciones["header"]
        alpha = fade(progreso, ini, fin)
        if alpha > 0:
            separador_horizontal(
                draw, L["linea_sup_y"], w,
                color_con_fade(paleta.acento, alpha),
                ancho_linea=120, alto=6,
            )
            fuente_titulo = cargar_fuente(config.fuente_bold, F["titulo"])
            texto_centrado(
                draw, "CIERRE DE MERCADO", L["titulo_y"],
                fuente_titulo, color_con_fade(paleta.texto, alpha), w,
            )
            fuente_fecha = cargar_fuente(config.fuente_regular, F["fecha"])
            texto_centrado(
                draw, config.datos["fecha"], L["fecha_y"],
                fuente_fecha, color_con_fade(paleta.subtexto, alpha), w,
            )

        # ----- MERVAL -----
        ini, fin = self._animaciones["merval"]
        alpha = fade(progreso, ini, fin)
        if alpha > 0:
            merval = config.datos["merval"]
            self._dibujar_bloque_indice(
                draw=draw, config=config, paleta=paleta, alpha=alpha, ancho=w,
                etiqueta="MERVAL",
                precio=merval["precio"],
                var_pct=merval["var_pct"],
                decimales=0,
                y_label=L["merval_label_y"],
                y_precio=L["merval_precio_y"],
                y_var=L["merval_var_y"],
            )

        # ----- SEPARADOR CENTRAL -----
        ini, fin = self._animaciones["separador"]
        alpha = fade(progreso, ini, fin)
        if alpha > 0:
            separador_horizontal(
                draw, L["separador_y"], w,
                color_con_fade(paleta.acento, alpha * 0.6),
                ancho_linea=300, alto=2,
            )

        # ----- SP500 -----
        ini, fin = self._animaciones["sp500"]
        alpha = fade(progreso, ini, fin)
        if alpha > 0:
            sp = config.datos["sp500"]
            self._dibujar_bloque_indice(
                draw=draw, config=config, paleta=paleta, alpha=alpha, ancho=w,
                etiqueta="S&P 500",
                precio=sp["precio"],
                var_pct=sp["var_pct"],
                decimales=2,
                y_label=L["sp500_label_y"],
                y_precio=L["sp500_precio_y"],
                y_var=L["sp500_var_y"],
            )

        # ----- FOOTER -----
        ini, fin = self._animaciones["footer"]
        alpha = fade(progreso, ini, fin)
        if alpha > 0:
            separador_horizontal(
                draw, L["linea_inf_y"], w,
                color_con_fade(paleta.acento, alpha),
                ancho_linea=120, alto=6,
            )
            handle = extras.get("handle", "@javierexpoar")
            tagline = extras.get("tagline", "Información financiera diaria")

            fuente_handle = cargar_fuente(config.fuente_bold, F["handle"])
            texto_centrado(
                draw, handle, L["handle_y"],
                fuente_handle, color_con_fade(paleta.acento, alpha), w,
            )
            fuente_tagline = cargar_fuente(config.fuente_regular, F["tagline"])
            texto_centrado(
                draw, tagline, L["tagline_y"],
                fuente_tagline, color_con_fade(paleta.subtexto, alpha), w,
            )

        return img

    # -------------------------------------------------------------------------
    # Helper interno
    # -------------------------------------------------------------------------
    def _dibujar_bloque_indice(
        self, draw, config, paleta, alpha, ancho,
        etiqueta, precio, var_pct, decimales,
        y_label, y_precio, y_var,
    ):
        """Dibuja un bloque estándar de índice: etiqueta + precio + variación."""
        F = self._fuentes_vertical

        # Etiqueta
        fuente_label = cargar_fuente(config.fuente_regular, F["label"])
        texto_centrado(
            draw, etiqueta, y_label, fuente_label,
            mezclar_colores(paleta.subtexto, paleta.fondo, alpha), ancho,
        )

        # Precio
        fuente_precio = cargar_fuente(config.fuente_bold, F["precio"])
        texto_centrado(
            draw, formatear_numero(precio, decimales), y_precio, fuente_precio,
            mezclar_colores(paleta.texto, paleta.fondo, alpha), ancho,
        )

        # Variación
        fuente_var = cargar_fuente(config.fuente_bold, F["variacion"])
        color_var_base = paleta.positivo if var_pct >= 0 else paleta.negativo
        texto_centrado(
            draw, formatear_variacion(var_pct), y_var, fuente_var,
            mezclar_colores(color_var_base, paleta.fondo, alpha), ancho,
        )
