# Design system del panel

Inspirado en los principios de diseño del blog de diseño de Duolingo
(<https://blog.duolingo.com/hub/design/>). El blog explica **principios** (claridad,
consistencia con propósito, motivación, cuidado del detalle), pero **no publica
paleta, fuentes ni especificaciones de componentes**. Por eso los tokens de abajo
son propios: no se usan logotipos, mascota ni fuentes de esa marca.

Implementación: `panel/theme.py` (tokens + CSS) y `.streamlit/config.toml` (tema base).

## Principios aplicados

| Principio del blog | Cómo se aplica en el panel |
|---|---|
| *"Simplicity is good but not at the expense of clarity"* | Una sola columna de tareas con título, descripción, estado y fechas; el formulario al lado. Se quitó la columna ID. |
| Sistema tipográfico *"consistent and intentional with a minimal number of styles"* | Una familia (Nunito) y 4 estilos: título de página, título de sección, texto y etiqueta en mayúsculas. |
| Títulos *"consistently positioned"* y alineados a la izquierda | Todos los títulos van a la izquierda y en el mismo orden visual. |
| Usar el espacio en blanco *"instead of forcing containers"* | Las filas de tareas no van en cajas: solo espacio y una línea divisoria. Las tarjetas se reservan para resumen y formulario. |
| Recordar lo que está *"at risk"* motiva a actuar | Etiqueta **Vencida** (roja) y aviso en la tarjeta de progreso; las vencidas salen primero. Métrica **Para hoy**. |
| La personalidad está en *"micro-interactions, copy"* | Mensajes cercanos y en segunda persona ("¡Bien hecho! Te quedan 2."), mensaje de progreso que cambia según tu avance, globos al completar todo. |
| Cuidar la sensación de uso (*craft*) | Botones con relieve que se "hunden" al pulsar, esquinas redondeadas y barra de progreso gruesa. |
| Accesibilidad como objetivo | Contraste AA en todos los textos, estado con icono + texto (no solo color), foco visible, respeto a `prefers-reduced-motion` y texto del usuario escapado. |

## Tokens

### Color
| Token | Hex | Uso | Contraste |
|---|---|---|---|
| `text` | `#3C3C3C` | Texto principal | 11.0:1 sobre blanco |
| `text_muted` | `#6B6B6B` | Texto secundario, etiquetas | 5.3:1 |
| `bg` / `surface` | `#FFFFFF` / `#F7F7F7` | Fondo / tarjeta del formulario | — |
| `border` | `#E5E5E5` | Bordes y divisorias | — |
| `primary` | `#287A09` | Acción principal, progreso | 5.4:1 con blanco |
| `primary_edge` | `#1D5C06` | Borde inferior de botones | — |
| `pending` / `pending_bg` | `#A34700` / `#FFF2E0` | Pendiente | 5.5:1 |
| `done` / `done_bg` | `#2D7309` / `#E7F6DA` | Completada | 5.2:1 |
| `overdue` / `overdue_bg` | `#B4232C` / `#FDE7E8` | Vencida | 5.5:1 |
| `danger` | `#C9302C` | Eliminar | 5.3:1 |
| `info` / `info_bg` | `#155FB0` / `#E3F0FD` | Para hoy, foco | 5.5:1 |

### Tipografía
- **Nunito** (Google Fonts, licencia SIL OFL): redondeada y muy legible. Fallback: `system-ui, sans-serif`.
- Pesos: 900 título de página, 800 secciones, botones y etiquetas, 600 metadatos y 400 texto.
- Botones y etiquetas de métricas van en MAYÚSCULAS con un poco de espaciado entre letras.

### Forma y espacio
- Radios: `sm` 8px, `md` 12px (botones y campos), `lg` 16px (tarjetas), `pill` (etiquetas y progreso).
- Espaciado: 4, 8, 16, 24 y 32 px.
- Botones: borde de 2px y borde inferior de 4px; al pulsar bajan 2px.

## Componentes
- **Tarjeta de progreso**: emoji de estado, título, mensaje, barra y porcentaje.
  Mensajes: vacía → "Empieza con buen pie", con vencidas → "Tienes N tareas vencidas",
  sin completar → "¡A por ello!", en curso → "Vas por buen camino", todo hecho → "¡Todo completado!".
- **Métricas**: Total, Pendientes, Completadas y Para hoy.
- **Etiquetas de estado**: ⏳ Pendiente (naranja), ✓ Completada (verde), ⚠ Vencida (rojo), ★ Para hoy (azul).
- **Fila de tarea**: título (tachado si está completada), descripción, etiquetas y fechas, y los botones
  **Completar** (verde, solo en pendientes) y **Eliminar** (contorno rojo).
- **Orden**: vencidas → pendientes → completadas; dentro de cada grupo, por fecha de inicio.
- **Filtro** con contador: Todas (n) · Pendientes (n) · Completadas (n).
