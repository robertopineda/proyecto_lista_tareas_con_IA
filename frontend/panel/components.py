"""Componentes de la interfaz Streamlit.

Las acciones (crear, completar, eliminar) se ejecutan en callbacks `on_click`,
que Streamlit corre antes de volver a dibujar la página; así la lista y el
resumen siempre reflejan el estado actual de la API.

Los estilos y colores vienen de panel/theme.py (design system).
"""

from datetime import date

import streamlit as st

from panel import theme
from panel.api_client import ApiError, TodoApiClient, summarize
from panel.config import DESCRIPTION_MAX, MAX_TODOS_PER_DAY, TITLE_MAX
from panel.validation import validate_new_todo

FLASH_KEY = "flash"
CELEBRATE_KEY = "celebrate"
FILTERS = {"all": "Todas", "pending": "Pendientes", "done": "Completadas"}


# ---------- Estado derivado de una tarea ----------

def _d(value: str) -> date:
    return date.fromisoformat(value)


def task_state(todo: dict, today: date | None = None) -> str:
    """'done', 'overdue' (pendiente con fecha final pasada) o 'pending'."""
    today = today or date.today()
    if todo["status"] == "done":
        return "done"
    return "overdue" if _d(todo["end_date"]) < today else "pending"


def is_for_today(todo: dict, today: date | None = None) -> bool:
    today = today or date.today()
    return todo["status"] == "pending" and _d(todo["start_date"]) <= today <= _d(todo["end_date"])


def date_range_text(todo: dict) -> str:
    start, end = _d(todo["start_date"]), _d(todo["end_date"])
    if start == end:
        return f"📅 {start:%d/%m/%Y}"
    return f"📅 {start:%d/%m/%Y} → {end:%d/%m/%Y}"


# ---------- Mensajes entre recargas ----------

def _flash(kind: str, message: str) -> None:
    st.session_state[FLASH_KEY] = (kind, message)


def show_flash() -> None:
    kind, message = st.session_state.pop(FLASH_KEY, (None, None))
    if kind == "success":
        st.success(message, icon="✅")
    elif kind == "error":
        st.error(message, icon="⚠️")
    if st.session_state.pop(CELEBRATE_KEY, False):
        st.balloons()


# ---------- Acciones (callbacks) ----------

def _create(client: TodoApiClient, todos: list[dict]) -> None:
    title = st.session_state.get("new_title", "").strip()
    description = st.session_state.get("new_description", "").strip()
    start = st.session_state.get("new_start")
    end = st.session_state.get("new_end")

    errors = validate_new_todo(title, start, end, todos)
    if errors:
        _flash("error", "Revisa estos datos:\n\n" + "\n".join(f"- {e}" for e in errors))
        return
    try:
        todo = client.create_todo(title, description or None, start, end)
    except ApiError as exc:
        _flash("error", f"No se pudo crear la tarea: {exc.message}")
        return
    st.session_state["new_title"] = ""
    st.session_state["new_description"] = ""
    st.session_state["new_start"] = st.session_state["new_end"] = date.today()
    _flash("success", f"¡Listo! Tarea «{todo['title']}» creada.")


def _complete(client: TodoApiClient, todo: dict, todos: list[dict]) -> None:
    try:
        client.complete_todo(todo["id"])
    except ApiError as exc:
        _flash("error", f"No se pudo completar la tarea: {exc.message}")
        return
    remaining = sum(1 for t in todos if t["status"] == "pending" and t["id"] != todo["id"])
    if remaining == 0:
        st.session_state[CELEBRATE_KEY] = True
        _flash("success", f"¡Tarea «{todo['title']}» completada! No te queda nada pendiente 🎉")
    else:
        _flash("success", f"¡Bien hecho! Tarea «{todo['title']}» completada. Te quedan {remaining}.")


def _delete(client: TodoApiClient, todo: dict) -> None:
    try:
        client.delete_todo(todo["id"])
    except ApiError as exc:
        _flash("error", f"No se pudo eliminar la tarea: {exc.message}")
        return
    _flash("success", f"Tarea «{todo['title']}» eliminada.")


# ---------- Secciones de la página ----------

def _mood(counts: dict[str, int], overdue: int) -> tuple[str, str, str]:
    """Emoji, título y mensaje según el progreso: recuerda lo que está en riesgo."""
    total, done = counts["total"], counts["done"]
    if total == 0:
        return "🌱", "Empieza con buen pie", "Añade tu primera tarea con el formulario."
    if done == total:
        return "🏆", "¡Todo completado!", "No te queda nada pendiente. ¡Buen trabajo!"
    if overdue:
        plural = "s" if overdue > 1 else ""
        return ("⏰", f"Tienes {overdue} tarea{plural} vencida{plural}",
                "Aún estás a tiempo: complétala o ajusta su fecha.")
    if done == 0:
        return "🚀", "¡A por ello!", f"Tienes {total} tarea{'s' if total > 1 else ''} por delante."
    return "💪", "Vas por buen camino", f"Llevas {done} de {total} tareas completadas."


def render_summary(todos: list[dict]) -> None:
    counts = summarize(todos)
    today = date.today()
    overdue = sum(1 for t in todos if task_state(t, today) == "overdue")
    for_today = sum(1 for t in todos if is_for_today(t, today))

    emoji, title, message = _mood(counts, overdue)
    pct = round(100 * counts["done"] / counts["total"]) if counts["total"] else 0
    st.html(
        f"""
        <div class="ds-hero" role="status">
          <div class="ds-hero__emoji" aria-hidden="true">{emoji}</div>
          <div class="ds-hero__body">
            <p class="ds-hero__title">{title}</p>
            <p class="ds-hero__text">{message}</p>
            <div class="ds-progress" role="progressbar" aria-valuenow="{pct}"
                 aria-valuemin="0" aria-valuemax="100" aria-label="Progreso">
              <div class="ds-progress__bar" style="width:{pct}%"></div>
            </div>
          </div>
          <div class="ds-hero__pct">{pct}%</div>
        </div>
        """
    )

    total, pending, done, today_col = st.columns(4)
    total.metric("Total", counts["total"])
    pending.metric("Pendientes", counts["pending"])
    done.metric("Completadas", counts["done"])
    today_col.metric("Para hoy", for_today)


def render_create_form(client: TodoApiClient, todos: list[dict]) -> None:
    # Valor inicial de las fechas vía session_state (no con value=) para poder
    # reiniciarlas tras crear una tarea sin avisos de Streamlit.
    st.session_state.setdefault("new_start", date.today())
    st.session_state.setdefault("new_end", date.today())
    with st.form("create_todo", border=False):
        st.subheader("Nueva tarea")
        st.text_input(
            "Título", key="new_title", max_chars=TITLE_MAX,
            placeholder="¿Qué quieres hacer?",
        )
        st.text_area(
            "Descripción (opcional)", key="new_description", max_chars=DESCRIPTION_MAX,
            placeholder="Añade detalles si te ayudan", height=90,
        )
        c_start, c_end = st.columns(2)
        c_start.date_input("Empieza", key="new_start", format="DD/MM/YYYY")
        c_end.date_input("Termina", key="new_end", format="DD/MM/YYYY")
        st.caption(f"Máximo {MAX_TODOS_PER_DAY} tareas por día.")
        st.form_submit_button(
            "Añadir tarea", type="primary",
            on_click=_create, args=(client, todos), width="stretch",
        )


def _task_html(todo: dict, state: str, for_today: bool) -> str:
    title_cls = "ds-task-title ds-task-title--done" if state == "done" else "ds-task-title"
    desc = todo.get("description")
    desc_html = f'<p class="ds-task-desc">{theme.text(desc)}</p>' if desc else ""
    badges = theme.badge_html(state) + (theme.badge_html("today") if for_today else "")
    return (
        f'<p class="{title_cls}">{theme.text(todo["title"])}</p>'
        f"{desc_html}"
        f'<div class="ds-task-meta">{badges}<span>{date_range_text(todo)}</span></div>'
    )


_STATE_ORDER = {"overdue": 0, "pending": 1, "done": 2}


def render_table(client: TodoApiClient, todos: list[dict]) -> None:
    st.subheader("Tu lista")
    counts = summarize(todos)
    count_for = {"all": counts["total"], "pending": counts["pending"], "done": counts["done"]}
    choice = st.segmented_control(
        "Filtrar por estado", list(FILTERS), default="all", key="filter",
        format_func=lambda k: f"{FILTERS[k]} ({count_for[k]})",
        label_visibility="collapsed",
    )
    wanted = None if choice in (None, "all") else choice

    today = date.today()
    rows = [t for t in todos if wanted is None or t["status"] == wanted]
    # Lo urgente primero: vencidas, luego pendientes, luego completadas.
    rows.sort(key=lambda t: (_STATE_ORDER[task_state(t, today)], t["start_date"], t["id"]))

    if not rows:
        emoji, msg = ("📝", "Aún no hay tareas. ¡Crea la primera!") if not todos else (
            "🔍", "No hay tareas en este filtro.")
        st.html(f'<div class="ds-empty"><span class="ds-empty__emoji">{emoji}</span>{msg}</div>')
        return

    for todo in rows:
        state = task_state(todo, today)
        with st.container(key=f"row-{todo['id']}"):
            c_info, c_done, c_del = st.columns([6, 1.5, 1.5], vertical_alignment="center")
            c_info.markdown(
                _task_html(todo, state, is_for_today(todo, today)), unsafe_allow_html=True
            )
            if state != "done":
                c_done.button(
                    "Completar", key=f"done-{todo['id']}",
                    on_click=_complete, args=(client, todo, todos), width="stretch",
                )
            c_del.button(
                "Eliminar", key=f"del-{todo['id']}",
                on_click=_delete, args=(client, todo), width="stretch",
            )
