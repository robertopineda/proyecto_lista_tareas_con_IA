"""Tests de las validaciones del formulario (fechas y límite por día)."""

from datetime import date

from panel.validation import busiest_day, validate_new_todo

D = lambda day: date(2026, 12, day)  # noqa: E731


def todo(start, end=None):
    return {"start_date": D(start).isoformat(), "end_date": D(end or start).isoformat()}


def test_valid_todo_has_no_errors():
    assert validate_new_todo("Tarea", D(8), D(10), []) == []


def test_title_required():
    assert validate_new_todo("   ", D(8), D(8), []) == ["El título es obligatorio."]


def test_dates_required():
    errors = validate_new_todo("Tarea", None, None, [])
    assert "La fecha de inicio es obligatoria." in errors
    assert "La fecha final es obligatoria." in errors


def test_start_after_end():
    assert validate_new_todo("Tarea", D(10), D(9), []) == [
        "La fecha de inicio no puede ser posterior a la fecha final."
    ]


def test_sixth_todo_same_day_rejected():
    todos = [todo(8) for _ in range(5)]
    errors = validate_new_todo("Sexta", D(8), D(8), todos)
    assert errors == ["El día 08/12/2026 ya tiene 5 tareas programadas; el máximo es 5 por día."]
    assert validate_new_todo("Otro día", D(9), D(9), todos) == []


def test_multi_day_tasks_count_on_every_day():
    todos = [todo(1, 10), todo(5, 12), todo(10), todo(9, 15), todo(10, 20)]
    assert busiest_day(todos, D(2), D(11)) == (D(10), 5)
    assert validate_new_todo("X", D(2), D(11), todos)  # toca el 10 → error
    assert validate_new_todo("Y", D(11), D(12), todos) == []


def test_busiest_day_without_overlap():
    assert busiest_day([todo(1)], D(5), D(6)) is None
