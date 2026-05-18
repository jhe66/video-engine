"""
video_engine.config
Configuración y tipos de datos del motor.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


# =============================================================================
# CONSTANTES
# =============================================================================

# Resoluciones estándar según formato
RESOLUCIONES = {
    "vertical":   (1080, 1920),   # 9:16 — TikTok, Reels, Shorts, Stories
    "cuadrado":   (1080, 1080),   # 1:1 — Feed IG, LinkedIn, X
    "horizontal": (1920, 1080),   # 16:9 — YouTube, LinkedIn, X
}

# Fuentes por defecto del sistema (Rocky Linux con liberation-fonts)
FUENTE_BOLD_DEFAULT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FUENTE_REGULAR_DEFAULT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


# =============================================================================
# PALETAS DE COLOR
# =============================================================================

@dataclass
class Paleta:
    """Paleta de colores reutilizable. Todos los colores en formato RGB (tuplas)."""
    fondo: tuple[int, int, int]
    acento: tuple[int, int, int]
    texto: tuple[int, int, int]
    subtexto: tuple[int, int, int]
    positivo: tuple[int, int, int]
    negativo: tuple[int, int, int]


# Paletas pre-definidas — se pueden agregar más sin tocar el motor
PALETAS: dict[str, Paleta] = {
    "caf_oscuro": Paleta(
        fondo=(18, 24, 38),         # #121826 azul oscuro
        acento=(255, 200, 50),      # amarillo CAF
        texto=(240, 240, 240),
        subtexto=(160, 160, 170),
        positivo=(50, 200, 120),    # verde suba
        negativo=(230, 80, 80),     # rojo baja
    ),
    "minimal_negro": Paleta(
        fondo=(0, 0, 0),
        acento=(255, 215, 0),
        texto=(255, 255, 255),
        subtexto=(180, 180, 180),
        positivo=(0, 230, 118),
        negativo=(255, 82, 82),
    ),
    "claro_premium": Paleta(
        fondo=(245, 245, 247),
        acento=(0, 122, 255),
        texto=(28, 28, 30),
        subtexto=(99, 99, 102),
        positivo=(52, 168, 83),
        negativo=(234, 67, 53),
    ),
}


# =============================================================================
# VIDEOCONFIG
# =============================================================================

@dataclass
class VideoConfig:
    """
    Configuración completa para generar un video.
    Todos los valores son parametrizables — el motor no asume defaults rígidos.
    """
    # === Formato y duración ===
    duracion: int = 12                  # segundos
    formato: str = "vertical"           # vertical | cuadrado | horizontal
    fps: int = 30

    # === Identidad visual ===
    paleta: str = "caf_oscuro"          # clave de PALETAS
    fuente_bold: str = FUENTE_BOLD_DEFAULT
    fuente_regular: str = FUENTE_REGULAR_DEFAULT

    # === Audio (opcional, aún no implementado) ===
    musica_path: str | None = None
    volumen_musica: float = 0.3

    # === Codificación ===
    codec: str = "libx264"
    bitrate: str = "4000k"
    preset: str = "medium"

    # === Datos dinámicos específicos del video ===
    # Cada template consume los datos según su schema propio
    datos: dict[str, Any] = field(default_factory=dict)

    # === Extras (para que templates específicos puedan leer configuración custom) ===
    extras: dict[str, Any] = field(default_factory=dict)

    # -------------------------------------------------------------------------
    # Helpers
    # -------------------------------------------------------------------------
    @property
    def resolucion(self) -> tuple[int, int]:
        """Devuelve (ancho, alto) según el formato elegido."""
        if self.formato not in RESOLUCIONES:
            raise ValueError(
                f"Formato desconocido: {self.formato}. "
                f"Opciones: {list(RESOLUCIONES.keys())}"
            )
        return RESOLUCIONES[self.formato]

    @property
    def paleta_activa(self) -> Paleta:
        """Devuelve el objeto Paleta según la clave configurada."""
        if self.paleta not in PALETAS:
            raise ValueError(
                f"Paleta desconocida: {self.paleta}. "
                f"Opciones: {list(PALETAS.keys())}"
            )
        return PALETAS[self.paleta]

    @property
    def total_frames(self) -> int:
        return self.duracion * self.fps

    def validar(self) -> None:
        """Validaciones básicas antes de renderizar."""
        if self.duracion < 1 or self.duracion > 120:
            raise ValueError(f"Duración fuera de rango razonable: {self.duracion}s")
        if self.fps not in (24, 30, 60):
            raise ValueError(f"FPS recomendado: 24, 30 o 60. Recibido: {self.fps}")
        # Fuerza evaluación de formato y paleta
        _ = self.resolucion
        _ = self.paleta_activa
