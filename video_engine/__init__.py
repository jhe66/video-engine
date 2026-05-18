"""
video_engine — Motor de generación de videos para redes sociales.

Uso básico:
    from video_engine import VideoConfig, VideoEngine
    from video_engine.templates import CierreMercadoTemplate

    config = VideoConfig(
        duracion=12,
        formato="vertical",
        datos={"merval": {...}, "sp500": {...}, "fecha": "..."},
    )
    engine = VideoEngine(template=CierreMercadoTemplate())
    engine.generar(config, output_path="/ruta/al/video.mp4")
"""
from video_engine.config import VideoConfig, Paleta, PALETAS, RESOLUCIONES
from video_engine.engine import VideoEngine
from video_engine.template_base import TemplateBase

__all__ = [
    "VideoConfig",
    "Paleta",
    "PALETAS",
    "RESOLUCIONES",
    "VideoEngine",
    "TemplateBase",
]

__version__ = "0.1.0"
