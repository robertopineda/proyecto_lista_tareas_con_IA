"""Design system del panel: tokens (color, tipografía, forma, espacio) y estilos.

Todos los valores visuales viven aquí; los componentes solo usan los nombres de
token o las clases CSS definidas abajo. Ver DESIGN_SYSTEM.md para el porqué.
Los colores de texto cumplen contraste WCAG AA (≥ 4.5:1) sobre su fondo.
"""

from html import escape

import streamlit as st

# ---------- Tokens ----------

COLORS = {
    # Neutros
    "text": "#3C3C3C",          # 11.0:1 sobre blanco
    "text_muted": "#6B6B6B",    # 5.3:1 sobre blanco
    "bg": "#FFFFFF",
    "surface": "#F7F7F7",
    "border": "#E5E5E5",
    # Marca / acción principal
    "primary": "#287A09",       # 5.4:1 con texto blanco
    "primary_edge": "#1D5C06",  # borde inferior "pulsable"
    "primary_soft": "#E7F6DA",
    # Semánticos (texto, fondo)
    "pending": "#A34700", "pending_bg": "#FFF2E0",   # 5.5:1
    "done": "#2D7309", "done_bg": "#E7F6DA",         # 5.2:1
    "overdue": "#B4232C", "overdue_bg": "#FDE7E8",   # 5.5:1
    "danger": "#C9302C", "danger_edge": "#962220",   # 5.3:1 con blanco
    "info": "#155FB0", "info_bg": "#E3F0FD",         # 5.5:1
}

FONT_FAMILY = "Nunito"  # Google Fonts, licencia SIL Open Font License
RADIUS = {"sm": "8px", "md": "12px", "lg": "16px", "pill": "999px"}
SPACE = {"xs": "4px", "sm": "8px", "md": "16px", "lg": "24px", "xl": "32px"}

# Tipos de etiqueta de estado: (clase, icono, texto). Nunca solo color: icono + texto.
BADGES = {
    "pending": ("pending", "⏳", "Pendiente"),
    "done": ("done", "✓", "Completada"),
    "overdue": ("overdue", "⚠", "Vencida"),
    "today": ("info", "★", "Para hoy"),
}


def badge_html(kind: str) -> str:
    css, icon, label = BADGES[kind]
    return f'<span class="ds-badge ds-badge--{css}"><span aria-hidden="true">{icon}</span> {label}</span>'


def text(value: str) -> str:
    """Escapa texto del usuario antes de meterlo en HTML."""
    return escape(value, quote=True)


# ---------- Estilos ----------

_C = COLORS
_CSS = f"""
<style>
/* Tipografía: una sola familia, pocos estilos y jerarquía clara */
html, body, [class*="st-"], button, input, textarea {{
  font-family: "{FONT_FAMILY}", system-ui, sans-serif;
}}
h1 {{ font-weight: 900 !important; letter-spacing: -0.5px; }}
h2, h3 {{ font-weight: 800 !important; }}

/* Botones "pulsables": esquinas redondeadas y borde inferior que se hunde al pulsar */
.stButton button, .stFormSubmitButton button {{
  border-radius: {RADIUS["md"]};
  border: 2px solid {_C["border"]};
  border-bottom-width: 4px;
  font-weight: 800;
  text-transform: uppercase;
  letter-spacing: 0.6px;
  font-size: 0.85rem;
  transition: transform .05s ease, border-bottom-width .05s ease, filter .15s ease;
}}
.stButton button p, .stFormSubmitButton button p {{ font-weight: 800; }}
.stButton button:active, .stFormSubmitButton button:active {{
  transform: translateY(2px);
  border-bottom-width: 2px;
}}
.stButton button:hover, .stFormSubmitButton button:hover {{ filter: brightness(0.97); }}
.stButton button:focus-visible, .stFormSubmitButton button:focus-visible {{
  outline: 3px solid {_C["info"]};
  outline-offset: 2px;
}}
[data-testid^="stBaseButton-primary"] {{
  background: {_C["primary"]} !important;
  border-color: {_C["primary_edge"]} !important;
  color: #FFFFFF !important;
}}
/* Completar = acción positiva (verde); Eliminar = acción destructiva (rojo, contorno) */
[class*="st-key-done-"] button {{
  background: {_C["primary"]};
  border-color: {_C["primary_edge"]};
  color: #FFFFFF;
}}
[class*="st-key-del-"] button {{
  background: {_C["bg"]};
  border-color: {_C["border"]};
  color: {_C["danger"]};
}}
[class*="st-key-del-"] button:hover {{
  border-color: {_C["danger"]};
  color: {_C["danger_edge"]};
}}

/* Tarjetas de resumen */
[data-testid="stMetric"] {{
  background: {_C["bg"]};
  border: 2px solid {_C["border"]};
  border-radius: {RADIUS["lg"]};
  padding: {SPACE["md"]} {SPACE["lg"]};
}}
[data-testid="stMetricLabel"] p {{
  font-weight: 800; color: {_C["text_muted"]};
  text-transform: uppercase; letter-spacing: .6px; font-size: .8rem;
}}
[data-testid="stMetricValue"] {{ font-weight: 900; color: {_C["text"]}; }}

/* Formulario como tarjeta suave */
[data-testid="stForm"] {{
  border: 2px solid {_C["border"]};
  border-radius: {RADIUS["lg"]};
  background: {_C["surface"]};
  padding: {SPACE["lg"]};
}}
input, textarea, [data-baseweb="input"], [data-baseweb="textarea"] {{
  border-radius: {RADIUS["md"]} !important;
}}

/* Filas de tareas: espacio en blanco y una línea divisoria, sin cajas alrededor */
[class*="st-key-row-"] {{
  padding: {SPACE["md"]} 0 {SPACE["lg"]};
  border-bottom: 2px solid {_C["border"]};
}}
.ds-task-title {{ font-weight: 800; font-size: 1.05rem; color: {_C["text"]}; margin: 0; }}
.ds-task-title--done {{ color: {_C["text_muted"]}; text-decoration: line-through; }}
.ds-task-desc {{ color: {_C["text_muted"]}; font-size: .9rem; margin: 2px 0 6px; }}
.ds-task-meta {{ display: flex; gap: {SPACE["sm"]}; align-items: center; flex-wrap: wrap;
  color: {_C["text_muted"]}; font-size: .85rem; font-weight: 600; }}

/* Etiquetas de estado */
.ds-badge {{
  display: inline-flex; align-items: center; gap: 4px;
  padding: 2px 10px; border-radius: {RADIUS["pill"]};
  font-weight: 800; font-size: .78rem; letter-spacing: .3px;
}}
.ds-badge--pending {{ color: {_C["pending"]}; background: {_C["pending_bg"]}; }}
.ds-badge--done    {{ color: {_C["done"]};    background: {_C["done_bg"]}; }}
.ds-badge--overdue {{ color: {_C["overdue"]}; background: {_C["overdue_bg"]}; }}
.ds-badge--info    {{ color: {_C["info"]};    background: {_C["info_bg"]}; }}

/* Tarjeta de progreso (motivación) */
.ds-hero {{
  border: 2px solid {_C["border"]}; border-radius: {RADIUS["lg"]};
  padding: {SPACE["lg"]}; background: {_C["bg"]};
  display: flex; gap: {SPACE["lg"]}; align-items: center;
}}
.ds-hero__emoji {{ font-size: 2.6rem; line-height: 1; }}
.ds-hero__body {{ flex: 1; }}
.ds-hero__title {{ font-weight: 900; font-size: 1.25rem; color: {_C["text"]}; margin: 0 0 4px; }}
.ds-hero__text {{ color: {_C["text_muted"]}; margin: 0 0 {SPACE["sm"]}; font-weight: 600; }}
.ds-progress {{ height: 16px; background: {_C["border"]}; border-radius: {RADIUS["pill"]}; overflow: hidden; }}
.ds-progress__bar {{ height: 100%; background: {_C["primary"]}; border-radius: {RADIUS["pill"]};
  box-shadow: inset 0 -4px 0 rgba(0,0,0,.12); transition: width .4s ease; }}
.ds-hero__pct {{ font-weight: 900; font-size: 1.6rem; color: {_C["primary"]}; min-width: 72px; text-align: right; }}

.ds-empty {{ text-align: center; padding: {SPACE["xl"]}; color: {_C["text_muted"]}; font-weight: 600; }}
.ds-empty__emoji {{ font-size: 2.4rem; display: block; margin-bottom: {SPACE["sm"]}; }}

@media (prefers-reduced-motion: reduce) {{
  * {{ transition: none !important; }}
}}
</style>
"""


def apply_theme() -> None:
    """Inyecta los estilos globales. Llamar una vez al inicio de la página."""
    st.html(_CSS)
