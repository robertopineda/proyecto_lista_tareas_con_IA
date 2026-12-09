"""Modelos (la "M" de MVC): entidades persistidas en la base de datos."""

from app.models.todo import Todo, TodoStatus

__all__ = ["Todo", "TodoStatus"]
