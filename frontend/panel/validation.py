"""Validaciones del formulario, hechas en el panel antes de llamar a la API.

Replican las reglas del backend para dar respuesta inmediata al usuario. La API
vuelve a validarlo todo, así que si algo se escapa aquí el backend lo rechaza igual.
"""

from datetime import date

from panel.config import MAX_TODOS_PER_DAY, TITLE_MAX


def _as_date(value: date | str) -> date:
    return value if isinstance(value, date) else date.fromisoformat(value)


def busiest_day(
    todos: list[dict], start: date, end: date
) -> tuple[date, int] | None:
    """Día de [start, end] con más tareas existentes y cuántas tiene.

    Una tarea ocupa todos los días entre su inicio y su fin (ambos incluidos).
    """
    ranges = [
        (_as_date(t["start_date"]), _as_date(t["end_date"]))
        for t in todos
        if t.get("start_date") and t.get("end_date")
    ]
    overlapping = [(s, e) for s, e in ranges if s <= end and e >= start]
    if not overlapping:
        return None
    # El día más cargado es el inicio del rango o el inicio de alguna tarea dentro de él.
    candidates = {start} | {s for s, _ in overlapping if s > start}
    counts = {d: sum(1 for s, e in overlapping if s <= d <= e) for d in candidates}
    day = max(sorted(counts), key=counts.get)
    return day, counts[day]


def validate_new_todo(
    title: str,
    start: date | None,
    end: date | None,
    todos: list[dict],
    max_per_day: int = MAX_TODOS_PER_DAY,
) -> list[str]:
    """Devuelve la lista de errores (vacía si todo es válido)."""
    errors = []
    if not title.strip():
        errors.append("El título es obligatorio.")
    elif len(title.strip()) > TITLE_MAX:
        errors.append(f"El título no puede superar {TITLE_MAX} caracteres.")

    if start is None:
        errors.append("La fecha de inicio es obligatoria.")
    if end is None:
        errors.append("La fecha final es obligatoria.")
    if start and end:
        if start > end:
            errors.append("La fecha de inicio no puede ser posterior a la fecha final.")
        else:
            busiest = busiest_day(todos, start, end)
            if busiest and busiest[1] >= max_per_day:
                day, count = busiest
                errors.append(
                    f"El día {day:%d/%m/%Y} ya tiene {count} tareas programadas; "
                    f"el máximo es {max_per_day} por día."
                )
    return errors
