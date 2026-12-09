"""Endpoints REST de /api/todos.

Los textos largos, ejemplos y respuestas de error de la documentación
(Swagger UI) están en app/core/openapi.py.
"""

from typing import Annotated

from fastapi import APIRouter, Body, Depends, Path, Query, Response, status
from sqlalchemy.orm import Session

from app.controllers.todo_controller import TodoController
from app.core.openapi import CREATE_EXAMPLES, DAY_FULL, NOT_FOUND, UPDATE_EXAMPLES
from app.db.database import get_db
from app.models.todo import TodoStatus
from app.schemas.todo import TodoCreate, TodoRead, TodoUpdate

router = APIRouter(prefix="/todos", tags=["todos"])

TodoId = Annotated[int, Path(gt=0, description="Identificador de la tarea.", examples=[1])]


def get_controller(db: Annotated[Session, Depends(get_db)]) -> TodoController:
    return TodoController(db)


Controller = Annotated[TodoController, Depends(get_controller)]


@router.get(
    "",
    response_model=list[TodoRead],
    summary="Listar tareas",
    description=(
        "Devuelve todas las tareas ordenadas por fecha de inicio. "
        "Con `?status=pending` o `?status=done` filtra por estado."
    ),
    response_description="Lista de tareas (puede estar vacía).",
    operation_id="listTodos",
)
def list_todos(
    controller: Controller,
    status_filter: Annotated[
        TodoStatus | None,
        Query(alias="status", description="Filtra por estado: `pending` o `done`."),
    ] = None,
):
    return controller.list_todos(status_filter)


@router.get(
    "/{todo_id}",
    response_model=TodoRead,
    summary="Obtener una tarea",
    description="Devuelve el detalle de una tarea concreta.",
    response_description="La tarea solicitada.",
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
        "Crea una tarea nueva en estado `pending`.\n\n"
        "- `title`, `start_date` y `end_date` son obligatorios; `description` es opcional.\n"
        "- `start_date` no puede ser posterior a `end_date`.\n"
        "- Ningún día del rango puede superar el máximo de tareas por día."
    ),
    response_description="La tarea creada, con su `id`.",
    responses=DAY_FULL,
    operation_id="createTodo",
)
def create_todo(
    payload: Annotated[TodoCreate, Body(openapi_examples=CREATE_EXAMPLES)],
    controller: Controller,
):
    return controller.create_todo(payload)


@router.patch(
    "/{todo_id}",
    response_model=TodoRead,
    summary="Actualizar una tarea",
    description=(
        "Actualiza parcialmente una tarea: solo cambian los campos enviados.\n\n"
        "- Debe enviarse al menos un campo.\n"
        "- `description: null` borra la descripción.\n"
        "- Las fechas siguen las mismas reglas que al crear; si solo se envía una, "
        "se compara con la que ya tenía la tarea."
    ),
    response_description="La tarea actualizada.",
    responses={**NOT_FOUND, **DAY_FULL},
    operation_id="updateTodo",
)
def update_todo(
    todo_id: TodoId,
    payload: Annotated[TodoUpdate, Body(openapi_examples=UPDATE_EXAMPLES)],
    controller: Controller,
):
    return controller.update_todo(todo_id, payload)


@router.delete(
    "/{todo_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Eliminar una tarea",
    description="Elimina la tarea de forma permanente. No devuelve contenido.",
    response_description="Tarea eliminada (sin contenido).",
    responses=NOT_FOUND,
    operation_id="deleteTodo",
)
def delete_todo(todo_id: TodoId, controller: Controller) -> Response:
    controller.delete_todo(todo_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
