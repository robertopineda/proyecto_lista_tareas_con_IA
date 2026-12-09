"""Configuración central de la aplicación (leída de variables de entorno)."""

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    app_name: str = "To-Do List API"
    app_version: str = "1.0.0"
    api_prefix: str = "/api"
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./todos.db")
    # Máximo de tareas que pueden coincidir (estar programadas) en un mismo día.
    max_todos_per_day: int = int(os.getenv("MAX_TODOS_PER_DAY", "5"))
    # Orígenes permitidos para el panel de control (frontend), separados por coma.
    cors_origins: tuple[str, ...] = tuple(
        o.strip()
        for o in os.getenv(
            "CORS_ORIGINS", "http://localhost:5500,http://127.0.0.1:5500"
        ).split(",")
        if o.strip()
    )


settings = Settings()
