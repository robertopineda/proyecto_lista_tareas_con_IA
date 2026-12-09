"""Endpoints REST de /api/todos."""

from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query, Response, status
from sqlalchemy.orm import Session

from app.controllers.todo_controller import TodoController
from app.db.database import get_db
from app.models.todo import TodoStatus
from app.schemas.todo import ErrorResponse, TodoCreate, TodoRead, TodoUpdate

router = APIRouter(prefix="/todos", tags=["todos"])

NOT_FOUND = {
    status.HTTP_404_NOT_FOUND: {
        "model": ErrorResponse,
        "description": "La tarea no existe.",
    }
}

DAY_FULL = {
    status.HTTP_409_CONFLICT: {
        "model": ErrorResponse,
        "description": "Algún día del rango ya tiene el máximo de tareas (5).",
    }
}

TodoId =Annotated[int, Path(gt=0, description="Identificador de la tarea.")]


def get_controller(db: Annotated[Session, Depends(get_db)]) -> TodoController:
    return TodoController(db)


Controller = Annotated[TodoController, Depends(get_controller)]


@router.get(
    "",
    response_model=list[TodoRead],
    summary="Listar tareas",
    description="Devuelve todas las tareas. Admite filtro opcional por estado.",
    operation_id="listTodos",
)
def list_todos(
    controller: Controller,
    status_filter: Annotated[
        TodoStatus | None,
        Query(alias="status", description="Filtra por estado: pending o done."),
    ] = None,
):
    return controller.list_todos(status_filter)


@router.get(
    "/{todo_id}",
    response_model=TodoRead,
    summary="Obtener una tarea",
    responses=NOT_FOUND,
    operation_id="getTodo",
)
def get_todo(todo_id: TodoId, controller: Controller):
    return controller.get_todo(todo_id)


@router.post(
    "",
    response_model=TodoRead,
    status_code=status.HTTP_201_CREATED,
    summary="Crear una tarea",
    description=(
        "Crea una tarea nueva en estado `pending`. Requiere fecha de inicio y fecha "
        "final (inicio ≤ final). Un mismo día no puede tener más de 5 tareas."
    ),
    responses=DAY_FULL,
    operation_id="createTodo",
)
def create_todo(payload: TodoCreate, controller: Controller):
    return controller.create_todo(payload)


@router.patch(
    "/{todo_id}",
    response_model=TodoRead,
    summary="Actualizar una tarea",
    description=(
        "Actualiza parcialmente el título, la descripción, el estado o las fechas. "
        "Las fechas siguen las mismas reglas que al crear."
    ),
    responses={**NOT_FOUND, **DAY_FULL},
    operation_id="updateTodo",
)
def update_todo(todo_id: TodoId, payload: TodoUpdate, controller: Controller):
    return controller.update_todo(todo_id, payload)


@router.delete(
    "/{todo_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Eliminar una tarea",
    responses=NOT_FOUND,
    operation_id="deleteTodo",
)
def delete_todo(todo_id: TodoId, controller: Controller) -> Response:
    controller.delete_todo(todo_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
