"""Documentación OpenAPI / Swagger UI: textos, etiquetas, ejemplos y configuración.

Se mantiene aparte de las rutas para que estas solo describan comportamiento.
Swagger UI: /docs · ReDoc: /redoc · Especificación: /openapi.json
"""

from typing import Any

from fastapi import status
from fastapi.openapi.models import Example

from app.core.config import settings
from app.schemas.todo import ErrorResponse

REPO_URL = "https://github.com/robertopineda/proyecto_lista_tareas_con_IA"

DESCRIPTION = f"""
API REST para gestionar una **lista de tareas** (*to-do list*). Es el backend
(Modelo + Controlador) de una arquitectura MVC cuyo panel de control en Streamlit
consume esta API por HTTP.

## Reglas de negocio
| Regla | Error si no se cumple |
|---|---|
| `title` obligatorio, de 1 a 200 caracteres (se recortan espacios) | `422` |
| `start_date` y `end_date` obligatorias, formato `AAAA-MM-DD` | `422` |
| `start_date` ≤ `end_date` | `422` |
| Máximo **{settings.max_todos_per_day} tareas por día**: una tarea ocupa todos los días de su rango | `409` |
| No se admiten campos desconocidos | `422` |
| La tarea debe existir | `404` |

## Formato de error
Los errores de negocio devuelven `{{"detail": "mensaje legible"}}`.
Los de validación (`422`) devuelven la lista de campos con problemas.

## Cómo probarla aquí
Abre un endpoint, pulsa **Try it out**, elige un ejemplo y pulsa **Execute**.
"""

TAGS: list[dict[str, Any]] = [
    {
        "name": "todos",
        "description": "Operaciones CRUD sobre tareas: listar, consultar, crear, actualizar y eliminar.",
    },
    {"name": "health", "description": "Comprobación de que el servicio está en marcha."},
]

# Opciones de la interfaz de Swagger UI.
SWAGGER_UI_PARAMETERS: dict[str, Any] = {
    "docExpansion": "list",            # endpoints visibles, sin desplegar
    "defaultModelsExpandDepth": 1,     # esquemas visibles al final
    "displayRequestDuration": True,    # muestra cuánto tardó cada petición
    "filter": True,                    # buscador de endpoints
    "tryItOutEnabled": True,           # "Try it out" activado por defecto
    "syntaxHighlight": {"theme": "obsidian"},
}

APP_INFO: dict[str, Any] = {
    "title": settings.app_name,
    "version": settings.app_version,
    "summary": "CRUD de tareas con fechas y límite diario. FastAPI + SQLite.",
    "description": DESCRIPTION,
    "openapi_tags": TAGS,
    "contact": {"name": "Repositorio del proyecto", "url": REPO_URL},
    "swagger_ui_parameters": SWAGGER_UI_PARAMETERS,
    "docs_url": "/docs",
    "redoc_url": "/redoc",
    "openapi_url": "/openapi.json",
}


# ---------- Respuestas de error documentadas ----------

def _error(description: str, detail: str) -> dict[str, Any]:
    return {
        "model": ErrorResponse,
        "description": description,
        "content": {"application/json": {"example": {"detail": detail}}},
    }


NOT_FOUND = {
    status.HTTP_404_NOT_FOUND: _error("La tarea no existe.", "La tarea con id 42 no existe.")
}
DAY_FULL = {
    status.HTTP_409_CONFLICT: _error(
        f"Algún día del rango ya tiene el máximo de tareas ({settings.max_todos_per_day}).",
        "El día 08/12/2026 ya tiene 5 tareas programadas; el máximo es 5 por día.",
    )
}


# ---------- Ejemplos de petición (seleccionables en "Try it out") ----------

CREATE_EXAMPLES: dict[str, Example] = {
    "un_dia": Example(
        summary="Tarea de un solo día",
        value={"title": "Llamar al dentista", "start_date": "2026-12-08", "end_date": "2026-12-08"},
    ),
    "varios_dias": Example(
        summary="Tarea de varios días con descripción",
        value={
            "title": "Preparar presentación",
            "description": "Diapositivas para la reunión del lunes",
            "start_date": "2026-12-08",
            "end_date": "2026-12-11",
        },
    ),
    "fechas_invertidas": Example(
        summary="❌ Inicio posterior al final (422)",
        value={"title": "Mal fechada", "start_date": "2026-12-10", "end_date": "2026-12-01"},
    ),
    "sin_fechas": Example(
        summary="❌ Faltan las fechas (422)",
        value={"title": "Sin fechas"},
    ),
}

UPDATE_EXAMPLES: dict[str, Example] = {
    "completar": Example(summary="Marcar como completada", value={"status": "done"}),
    "reabrir": Example(summary="Volver a pendiente", value={"status": "pending"}),
    "renombrar": Example(
        summary="Cambiar título y descripción",
        value={"title": "Nuevo título", "description": "Nueva descripción"},
    ),
    "mover_fechas": Example(
        summary="Cambiar las fechas",
        value={"start_date": "2026-12-15", "end_date": "2026-12-16"},
    ),
    "borrar_descripcion": Example(summary="Quitar la descripción", value={"description": None}),
}
