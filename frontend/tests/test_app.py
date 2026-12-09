"""Tests de la interfaz con streamlit.testing (AppTest), usando un cliente falso."""

from datetime import date
from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parents[1] / "app.py")

TODOS = [
    {"id": 1, "title": "Pendiente", "description": "algo", "status": "pending",
     "start_date": "2026-12-08", "end_date": "2026-12-10"},
    {"id": 2, "title": "Hecha", "description": None, "status": "done",
     "start_date": "2026-12-09", "end_date": "2026-12-09"},
]


def run_app():
    at = AppTest.from_file(APP, default_timeout=10)
    at.run()
    assert not at.exception, at.exception
    return at


def submit_button(at):
    return next(b for b in at.button if b.label == "Añadir tarea")


def metrics(at):
    return {m.label: m.value for m in at.metric}


def fill_form(at, title, start=date(2026, 12, 8), end=date(2026, 12, 8), description=""):
    at.text_input(key="new_title").input(title)
    at.text_area(key="new_description").input(description)
    at.date_input(key="new_start").set_value(start)
    at.date_input(key="new_end").set_value(end)
    submit_button(at).click().run()


def test_summary_counts(fake_client):
    fake_client(todos=TODOS)
    at = run_app()
    assert {k: v for k, v in metrics(at).items() if k != "Para hoy"} == {"Total": "2", "Pendientes": "1", "Completadas": "1"}


def test_table_shows_dates(fake_client):
    fake_client(todos=TODOS)
    at = run_app()
    texts = " ".join(m.value for m in at.markdown)
    assert "📅 08/12/2026 → 10/12/2026" in texts
    assert "📅 09/12/2026<" in texts  # tarea de un solo día: sin flecha


def test_complete_button_only_for_pending(fake_client):
    fake_client(todos=TODOS)
    at = run_app()
    keys = {b.key for b in at.button}
    assert "done-1" in keys and "done-2" not in keys
    assert {"del-1", "del-2"} <= keys


def test_create_todo(fake_client):
    client = fake_client()
    at = run_app()
    fill_form(at, "Nueva tarea", date(2026, 12, 8), date(2026, 12, 10), "Detalle")
    [created] = client.todos.values()
    assert (created["title"], created["start_date"], created["end_date"]) == (
        "Nueva tarea", "2026-12-08", "2026-12-10",
    )
    assert metrics(at)["Total"] == "1"
    assert at.success and "creada" in at.success[0].value


def test_create_requires_title(fake_client):
    client = fake_client()
    at = run_app()
    fill_form(at, "   ")
    assert client.todos == {}
    assert "obligatorio" in at.error[0].value


def test_create_rejects_start_after_end(fake_client):
    client = fake_client()
    at = run_app()
    fill_form(at, "Al revés", date(2026, 12, 10), date(2026, 12, 9))
    assert client.todos == {}
    assert "no puede ser posterior" in at.error[0].value


def test_create_rejects_sixth_todo_same_day(fake_client):
    full_day = [
        {"id": i, "title": f"T{i}", "description": None, "status": "pending",
         "start_date": "2026-12-08", "end_date": "2026-12-08"}
        for i in range(1, 6)
    ]
    client = fake_client(todos=full_day)
    at = run_app()
    fill_form(at, "Sexta", date(2026, 12, 8), date(2026, 12, 8))
    assert len(client.todos) == 5  # no se llamó a la API
    assert "08/12/2026 ya tiene 5 tareas" in at.error[0].value


def test_complete_todo(fake_client):
    client = fake_client(todos=TODOS)
    at = run_app()
    at.button(key="done-1").click().run()
    assert client.todos[1]["status"] == "done"
    assert metrics(at)["Completadas"] == "2"


def test_delete_todo(fake_client):
    client = fake_client(todos=TODOS)
    at = run_app()
    at.button(key="del-2").click().run()
    assert 2 not in client.todos
    assert metrics(at)["Total"] == "1"


def test_api_down_shows_error(fake_client):
    fake_client(fail=True)
    at = run_app()
    assert "No se puede conectar" in at.error[0].value
    assert not at.metric


# ---------- Design system: estado, orden y motivación ----------

from panel.components import _mood, task_state  # noqa: E402


def test_task_state():
    today = date(2026, 12, 10)
    assert task_state({"status": "done", "end_date": "2026-12-01"}, today) == "done"
    assert task_state({"status": "pending", "end_date": "2026-12-09"}, today) == "overdue"
    assert task_state({"status": "pending", "end_date": "2026-12-10"}, today) == "pending"


def test_list_puts_overdue_first_and_done_last(fake_client):
    fake_client(todos=[
        {"id": 1, "title": "Hecha", "description": None, "status": "done",
         "start_date": "2000-01-01", "end_date": "2000-01-01"},
        {"id": 2, "title": "Futura", "description": None, "status": "pending",
         "start_date": "2999-01-01", "end_date": "2999-01-01"},
        {"id": 3, "title": "Vencida", "description": None, "status": "pending",
         "start_date": "2000-01-02", "end_date": "2000-01-02"},
    ])
    at = run_app()
    order = [b.key for b in at.button if b.key and b.key.startswith("del-")]
    assert order == ["del-3", "del-2", "del-1"]
    assert "Vencida</span>" in " ".join(m.value for m in at.markdown)


def test_user_text_is_escaped(fake_client):
    fake_client(todos=[{"id": 1, "title": "<b>hola</b>", "description": None,
                        "status": "pending", "start_date": "2999-01-01",
                        "end_date": "2999-01-01"}])
    at = run_app()
    html = " ".join(m.value for m in at.markdown)
    assert "&lt;b&gt;hola&lt;/b&gt;" in html and "<b>hola</b>" not in html


def test_mood_messages():
    assert _mood({"total": 0, "done": 0}, 0)[1] == "Empieza con buen pie"
    assert _mood({"total": 3, "done": 3}, 0)[1] == "¡Todo completado!"
    assert _mood({"total": 3, "done": 1}, 2)[1] == "Tienes 2 tareas vencidas"
    assert _mood({"total": 3, "done": 1}, 0)[1] == "Vas por buen camino"
