"""
video_engine.template_base
Clase base abstracta que define el contrato de toda plantilla de video.

Cada plantilla concreta (CierreMercadoTemplate, FraseCelebreTemplate, etc.)
hereda de esta y solo implementa `renderizar_frame()`.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from PIL import Image

from video_engine.config import VideoConfig


class TemplateBase(ABC):
    """
    Contrato base para plantillas de video.

    Cada plantilla define:
    - schema_datos: qué campos espera en config.datos (para validación)
    - renderizar_frame: cómo dibujar un frame según el progreso 0.0-1.0

    El motor (VideoEngine) llama a renderizar_frame N veces (N = total_frames)
    y ensambla el video.
    """

    # Nombre identificador de la plantilla — cada subclase lo define
    nombre: str = "base"

    # Schema esperado en config.datos — cada subclase lo define
    # Ejemplo: {"merval": dict, "sp500": dict, "fecha": str}
    schema_datos: dict[str, type] = {}

    def validar_datos(self, config: VideoConfig) -> None:
        """
        Valida que config.datos tenga los campos esperados por la plantilla.
        Cada plantilla puede override para validaciones más específicas.
        """
        for campo, tipo_esperado in self.schema_datos.items():
            if campo not in config.datos:
                raise ValueError(
                    f"Plantilla '{self.nombre}' requiere el campo '{campo}' en datos"
                )
            valor = config.datos[campo]
            if not isinstance(valor, tipo_esperado):
                raise TypeError(
                    f"Plantilla '{self.nombre}': campo '{campo}' "
                    f"debe ser {tipo_esperado.__name__}, recibido {type(valor).__name__}"
                )

    @abstractmethod
    def renderizar_frame(self, config: VideoConfig, progreso: float) -> Image.Image:
        """
        Renderiza un frame del video.

        Args:
            config: Configuración del video (resolución, paleta, datos, etc.)
            progreso: Valor 0.0 a 1.0 indicando qué porcentaje del video se está renderizando.
                      0.0 = primer frame, 1.0 = último frame.

        Returns:
            PIL Image del frame.
        """
        ...
