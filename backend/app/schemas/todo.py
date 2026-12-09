"""Esquemas Pydantic de las tareas.

Reglas de validación ("no aceptes basura"):
- Se rechazan campos desconocidos (extra="forbid").
- El título es obligatorio al crear, se recortan espacios y no puede quedar vacío.
- Longitudes máximas: título 200, descripción 1000.
- El estado solo admite "pending" o "done".
- Fecha de inicio y fecha final obligatorias al crear, en formato ISO (AAAA-MM-DD),
  y la de inicio no puede ser posterior a la final.
- Un PATCH debe incluir al menos un campo y no puede poner a null título, estado ni fechas.

El límite de tareas por día depende de los datos guardados, así que no se valida aquí
sino en el controlador (devuelve 409).
"""

from datetime import date, datetime
from typing import Annotated, Any

from pydantic import (
    BaseModel,
    BeforeValidator,
    ConfigDict,
    Field,
    StringConstraints,
    model_validator,
)

from app.models.todo import TodoStatus

TITLE_MAX = 200
DESCRIPTION_MAX = 1000
DATE_ORDER_ERROR = "La fecha de inicio no puede ser posterior a la fecha final."

Title = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=TITLE_MAX)
]
Description = Annotated[
    str, StringConstraints(strip_whitespace=True, max_length=DESCRIPTION_MAX)
]


def _iso_date_only(value: Any) -> Any:
    """Solo acepta fechas como texto AAAA-MM-DD (Pydantic aceptaría también números)."""
    if isinstance(value, date) and not isinstance(value, datetime):
        return value
    if not isinstance(value, str) or len(value) != 10:
        raise ValueError("Debe ser una fecha con formato AAAA-MM-DD.")
    return value


IsoDate = Annotated[date, BeforeValidator(_iso_date_only)]


class TodoCreate(BaseModel):
    """Cuerpo para crear una tarea."""

    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [
                {
                    "title": "Comprar leche",
                    "description": "Desnatada, 2 litros",
                    "start_date": "2026-12-08",
                    "end_date": "2026-12-09",
                }
            ]
        },
    )

    title: Title = Field(description="Título de la tarea (obligatorio).")
    description: Description | None = Field(
        default=None, description="Descripción opcional de la tarea."
    )
    start_date: IsoDate = Field(description="Fecha de inicio (obligatoria), AAAA-MM-DD.")
    end_date: IsoDate = Field(description="Fecha final (obligatoria), AAAA-MM-DD.")

    @model_validator(mode="after")
    def _check_dates(self) -> "TodoCreate":
        if self.start_date > self.end_date:
            raise ValueError(DATE_ORDER_ERROR)
        return self


class TodoUpdate(BaseModel):
    """Cuerpo para actualizar parcialmente una tarea."""

    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={"examples": [{"status": "done"}]},
    )

    title: Title | None = Field(default=None, description="Nuevo título.")
    description: Description | None = Field(
        default=None, description="Nueva descripción (null para borrarla)."
    )
    status: TodoStatus | None = Field(default=None, description="Nuevo estado.")
    start_date: IsoDate | None = Field(default=None, description="Nueva fecha de inicio.")
    end_date: IsoDate | None = Field(default=None, description="Nueva fecha final.")

    @model_validator(mode="after")
    def _check_fields(self) -> "TodoUpdate":
        if not self.model_fields_set:
            raise ValueError(
                "Debe enviar al menos un campo: title, description, status, "
                "start_date o end_date."
            )
        for name in ("title", "status", "start_date", "end_date"):
            if name in self.model_fields_set and getattr(self, name) is None:
                raise ValueError(f"El campo {name} no puede ser null.")
        if self.start_date and self.end_date and self.start_date > self.end_date:
            raise ValueError(DATE_ORDER_ERROR)
        return self


class TodoRead(BaseModel):
    """Representación de una tarea devuelta por la API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str | None
    status: TodoStatus
    start_date: date
    end_date: date
    created_at: datetime
    updated_at: datetime


class ErrorResponse(BaseModel):
    """Formato de error devuelto por HTTPException."""

    model_config = ConfigDict(
        json_schema_extra={"examples": [{"detail": "La tarea con id 42 no existe."}]}
    )

    detail: str
