"""Punto de entrada de la API: crea la app FastAPI y registra las rutas.

Ejecutar desde la carpeta backend/:
    uvicorn app.main:app --reload
Documentación:
    http://127.0.0.1:8000/       → redirige a Swagger UI
    http://127.0.0.1:8000/docs   (Swagger UI, interactiva)
    http://127.0.0.1:8000/redoc  (ReDoc, solo lectura)
    http://127.0.0.1:8000/openapi.json
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse

from app.core.config import settings
from app.core.openapi import APP_INFO
from app.db.database import init_db
from app.routes import todos


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


def create_app() -> FastAPI:
    app = FastAPI(**APP_INFO, lifespan=lifespan)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=list(settings.cors_origins),
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(todos.router, prefix=settings.api_prefix)

    @app.get("/", include_in_schema=False)
    def root() -> RedirectResponse:
        """La raíz lleva a la documentación interactiva."""
        return RedirectResponse(url=app.docs_url)

    @app.get(
        "/health",
        tags=["health"],
        summary="Estado del servicio",
        response_description="`ok` si la API responde.",
        operation_id="health",
    )
    def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()
