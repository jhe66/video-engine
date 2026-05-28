"""
video_engine.engine
Motor principal que toma una plantilla y una config, y produce un video.
"""
from __future__ import annotations

import logging
import numpy as np
from pathlib import Path
from moviepy import ImageSequenceClip, AudioFileClip, afx

from video_engine.config import VideoConfig
from video_engine.template_base import TemplateBase


logger = logging.getLogger(__name__)

# Duración fija del fade-out al final del audio (segundos).
# Hardcoded a propósito: 1.5s es el valor que mejor funciona en redes cortas
# (TikTok/Reels/Shorts). Si alguna plantilla necesita otra cosa, subir a VideoConfig.
FADE_OUT_AUDIO_SEG = 1.5


class VideoEngine:
    """
    Motor de renderizado de videos.

    Flujo:
    1. Validar config y datos contra el schema de la plantilla
    2. Renderizar cada frame (plantilla.renderizar_frame)
    3. Ensamblar frames como video con MoviePy
    4. Agregar audio si se especificó (con fade-out al final)
    5. Exportar a MP4
    """

    def __init__(self, template: TemplateBase):
        self.template = template

    def generar(self, config: VideoConfig, output_path: str | Path) -> Path:
        """
        Genera el video y lo guarda en output_path.

        Returns:
            Path al video generado.
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        # 1. Validar
        config.validar()
        self.template.validar_datos(config)

        logger.info(
            "Generando video — plantilla=%s, formato=%s, duracion=%ds, fps=%d, frames=%d",
            self.template.nombre,
            config.formato,
            config.duracion,
            config.fps,
            config.total_frames,
        )

        # 2. Renderizar frames
        frames = self._renderizar_frames(config)

        # 3. Ensamblar video
        clip = ImageSequenceClip(frames, fps=config.fps)

        # 4. Audio opcional
        if config.musica_path:
            clip = self._agregar_audio(clip, config)

        # 5. Exportar
        logger.info("Codificando video a %s", output_path)

        # El archivo temporal de audio de MoviePy se escribe junto al output final
        # (mismo directorio), NO en el cwd. Esto evita "Permission denied" cuando
        # el job corre desde un cwd no escribible (ej: cron desde /home/caf).
        temp_audiofile = output_path.parent / f".{output_path.stem}_TEMP_audio.mp3"

        clip.write_videofile(
            str(output_path),
            fps=config.fps,
            codec=config.codec,
            audio=bool(config.musica_path),
            preset=config.preset,
            bitrate=config.bitrate,
            temp_audiofile=str(temp_audiofile),
            logger=None,  # silencia MoviePy, usamos el nuestro
        )

        logger.info("Video generado: %s", output_path)
        return output_path

    # -------------------------------------------------------------------------
    # Privados
    # -------------------------------------------------------------------------
    def _renderizar_frames(self, config: VideoConfig) -> list:
        """Renderiza todos los frames del video y los devuelve como list[np.ndarray]."""
        total = config.total_frames
        frames = []

        log_every = max(total // 10, 1)  # log cada ~10%

        for i in range(total):
            progreso = i / total
            frame_img = self.template.renderizar_frame(config, progreso)
            frames.append(np.array(frame_img))

            if (i + 1) % log_every == 0 or (i + 1) == total:
                logger.info("  Frames renderizados: %d/%d", i + 1, total)

        return frames

    def _agregar_audio(self, clip, config: VideoConfig):
        """
        Agrega música de fondo al clip, ajustando volumen, duración
        y aplicando un fade-out de 1.5s al final.

        Si el audio dura menos que el video, se respeta su duración
        (no se loopea por ahora — si hace falta, se suma como Fase posterior).
        """
        audio = AudioFileClip(config.musica_path)

        # Ajustar duración del audio al del video
        if audio.duration > config.duracion:
            audio = audio.subclipped(0, config.duracion)

        # Ajustar volumen
        audio = audio.with_volume_scaled(config.volumen_musica)

        # Fade-out al final del audio (hardcoded 1.5s).
        # Solo aplica si el audio dura más que el fade — si no, se omite
        # para no convertir un audio de 0.5s en silencio total.
        if audio.duration > FADE_OUT_AUDIO_SEG:
            audio = audio.with_effects([afx.AudioFadeOut(FADE_OUT_AUDIO_SEG)])
            logger.info("Fade-out de %.1fs aplicado al audio", FADE_OUT_AUDIO_SEG)

        return clip.with_audio(audio)
