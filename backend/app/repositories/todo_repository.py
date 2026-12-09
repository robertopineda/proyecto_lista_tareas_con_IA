"""Acceso a datos de tareas: única capa que habla con SQLAlchemy."""

from collections.abc import Sequence
from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.todo import Todo, TodoStatus


class TodoRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list(self, status: TodoStatus | None = None) -> Sequence[Todo]:
        stmt = select(Todo).order_by(Todo.start_date, Todo.id)
        if status is not None:
            stmt = stmt.where(Todo.status == status)
        return self.db.scalars(stmt).all()

    def list_overlapping(
        self, start: date, end: date, exclude_id: int | None = None
    ) -> Sequence[Todo]:
        """Tareas cuyo rango [start_date, end_date] se cruza con [start, end]."""
        stmt = select(Todo).where(Todo.start_date <= end, Todo.end_date >= start)
        if exclude_id is not None:
            stmt = stmt.where(Todo.id != exclude_id)
        return self.db.scalars(stmt).all()

    def get(self, todo_id: int) -> Todo | None:
        return self.db.get(Todo, todo_id)

    def create(self, **fields) -> Todo:
        todo = Todo(**fields)
        self.db.add(todo)
        self.db.commit()
        self.db.refresh(todo)
        return todo

    def update(self, todo: Todo, **fields) -> Todo:
        for key, value in fields.items():
            setattr(todo, key, value)
        self.db.commit()
        self.db.refresh(todo)
        return todo

    def delete(self, todo: Todo) -> None:
        self.db.delete(todo)
        self.db.commit()
