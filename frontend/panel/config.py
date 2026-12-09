"""Configuración del panel (leída de variables de entorno)."""

import os

# URL base de la API REST del backend.
API_URL: str = os.getenv("API_URL", "http://127.0.0.1:8000/api").rstrip("/")

# Segundos máximos de espera por petición HTTP.
REQUEST_TIMEOUT: float = float(os.getenv("API_TIMEOUT", "5"))

# Mismos límites que valida el backend (app/schemas/todo.py).
TITLE_MAX = 200
DESCRIPTION_MAX = 1000
MAX_TODOS_PER_DAY = int(os.getenv("MAX_TODOS_PER_DAY", "5"))
