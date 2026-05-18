# video-engine

Motor de generación de videos cortos para redes sociales — stack CAF.

Genera videos MP4 a partir de una combinación de **plantilla** + **configuración** + **datos**. Pensado para producir tarjetas animadas verticales/cuadradas/horizontales que se publican en TikTok, Reels, Shorts, LinkedIn, X.

## Instalación

```bash
pip install -e /srv/shared/video-engine
```

Requisitos del sistema:
- Python 3.9+
- FFmpeg instalado
- liberation-fonts o dejavu-fonts

## Uso básico

```python
from video_engine import VideoConfig
from video_engine.engine import VideoEngine
from video_engine.templates import CierreMercadoTemplate

config = VideoConfig(
    duracion=12,                    # segundos
    formato="vertical",             # vertical | cuadrado | horizontal
    fps=30,
    paleta="caf_oscuro",            # paleta pre-definida
    datos={
        "fecha": "23 / 04 / 2026",
        "merval": {"precio": 1_847_523, "var_pct": 2.34},
        "sp500":  {"precio": 5_812.45,  "var_pct": -0.42},
    },
)

engine = VideoEngine(template=CierreMercadoTemplate())
engine.generar(config, output_path="/ruta/al/video.mp4")
```

## Arquitectura

```
video_engine/
├── config.py           ← VideoConfig, Paleta, PALETAS, RESOLUCIONES
├── engine.py           ← VideoEngine (orquestador)
├── template_base.py    ← TemplateBase (contrato abstracto)
├── templates/          ← plantillas concretas
│   └── cierre_mercado.py
└── utils/              ← formateo, animación, dibujo
```

## Crear una plantilla nueva

1. Heredar de `TemplateBase`
2. Definir `nombre` y `schema_datos`
3. Implementar `renderizar_frame(config, progreso)` que devuelva una `PIL.Image`

```python
from video_engine.template_base import TemplateBase

class FraseCelebreTemplate(TemplateBase):
    nombre = "frase_celebre"
    schema_datos = {"frase": str, "autor": str}

    def renderizar_frame(self, config, progreso):
        # dibujar el frame según el progreso (0.0 a 1.0)
        ...
```

## Paletas disponibles

| Paleta | Uso |
|---|---|
| `caf_oscuro` | Default — azul oscuro CAF + amarillo |
| `minimal_negro` | Negro puro estilo premium |
| `claro_premium` | Fondo claro estilo Apple/Bloomberg |

Agregar nuevas: editar `PALETAS` en `config.py`.

## Formatos soportados

| Formato | Resolución | Uso |
|---|---|---|
| `vertical` | 1080×1920 (9:16) | TikTok, Reels, Shorts, Stories |
| `cuadrado` | 1080×1080 (1:1) | Feed IG, LinkedIn, X |
| `horizontal` | 1920×1080 (16:9) | YouTube, LinkedIn, X |

Nota: la plantilla `cierre_mercado` solo soporta `vertical` en v0.1. Las otras se implementan gradualmente.

## Versión

0.1.0 — MVP con plantilla `cierre_mercado` vertical.
