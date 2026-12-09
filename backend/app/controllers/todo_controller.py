"""Controlador de tareas: aplica las reglas de negocio y traduce fallos a HTTPException."""

from collections.abc import Sequence
from datetime import date

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.todo import Todo, TodoStatus
from app.repositories.todo_repository import TodoRepository
from app.schemas.todo import DATE_ORDER_ERROR, TodoCreate, TodoUpdate


class TodoController:
    def __init__(self, db: Session, max_per_day: int | None = None) -> None:
        self.repo = TodoRepository(db)
        self.max_per_day = max_per_day or settings.max_todos_per_day

    def list_todos(self, status_filter: TodoStatus | None = None) -> Sequence[Todo]:
        return self.repo.list(status_filter)

    def get_todo(self, todo_id: int) -> Todo:
        todo = self.repo.get(todo_id)
        if todo is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"La tarea con id {todo_id} no existe.",
            )
        return todo

    def create_todo(self, data: TodoCreate) -> Todo:
        self._check_day_capacity(data.start_date, data.end_date)
        return self.repo.create(
            title=data.title,
            description=data.description or None,
            status=TodoStatus.pending,
            start_date=data.start_date,
            end_date=data.end_date,
        )

    def update_todo(self, todo_id: int, data: TodoUpdate) -> Todo:
        todo = self.get_todo(todo_id)
        # Solo se modifican los campos enviados explícitamente en el cuerpo.
        changes = data.model_dump(exclude_unset=True)
        if "description" in changes and changes["description"] == "":
            changes["description"] = None

        if "start_date" in changes or "end_date" in changes:
            start = changes.get("start_date", todo.start_date)
            end = changes.get("end_date", todo.end_date)
            # Si solo llega una fecha, se compara con la que ya tenía la tarea.
            if start > end:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                    detail=DATE_ORDER_ERROR,
                )
            self._check_day_capacity(start, end, exclude_id=todo.id)

        return self.repo.update(todo, **changes)

    def delete_todo(self, todo_id: int) -> None:
        todo = self.get_todo(todo_id)
        self.repo.delete(todo)

    # ---------- Reglas de negocio ----------

    def _check_day_capacity(
        self, start: date, end: date, exclude_id: int | None = None
    ) -> None:
        """Impide que algún día de [start, end] supere el máximo de tareas.

        Una tarea ocupa todos los días entre su inicio y su fin (ambos incluidos).
        El día más cargado del rango siempre es el inicio del rango o el inicio de
        alguna de las tareas que se cruzan con él, así que basta con revisar esos días.
        """
        overlapping = self.repo.list_overlapping(start, end, exclude_id)
        candidates = {start} | {t.start_date for t in overlapping if t.start_date > start}
        for day in sorted(candidates):
            busy = sum(1 for t in overlapping if t.start_date <= day <= t.end_date)
            if busy >= self.max_per_day:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=(
                        f"El día {day:%d/%m/%Y} ya tiene {busy} tareas programadas; "
                        f"el máximo es {self.max_per_day} por día."
                    ),
                )
