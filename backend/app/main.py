"""Punto de entrada de la API: crea la app FastAPI y registra las rutas.

Ejecutar desde la carpeta backend/:
    uvicorn app.main:app --reload
Documentación OpenAPI:
    http://127.0.0.1:8000/docs   (Swagger UI)
    http://127.0.0.1:8000/redoc  (ReDoc)
    http://127.0.0.1:8000/openapi.json
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.db.database import init_db
from app.routes import todos


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description="API REST para gestionar una lista de tareas (to-do list).",
        openapi_tags=[{"name": "todos", "description": "Operaciones CRUD sobre tareas."}],
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=list(settings.cors_origins),
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(todos.router, prefix=settings.api_prefix)

    @app.get("/health", tags=["health"], summary="Estado del servicio")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()
