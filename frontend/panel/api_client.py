"""Cliente HTTP de la API de tareas, basado en `requests`.

Es la única pieza del panel que conoce la API: el resto de la interfaz trabaja
con diccionarios de tareas y captura `ApiError` para mostrar mensajes claros.
"""

from datetime import date
from typing import Any

import requests

from panel.config import API_URL, REQUEST_TIMEOUT


class ApiError(Exception):
    """Error de comunicación con la API, con un mensaje apto para el usuario."""

    def __init__(self, message: str, status_code: int | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code


def _error_detail(response: requests.Response) -> str:
    """Extrae un mensaje legible del cuerpo de error de FastAPI."""
    try:
        detail = response.json().get("detail")
    except ValueError:
        return f"Error {response.status_code} de la API."
    if isinstance(detail, str):
        return detail
    if isinstance(detail, list):  # errores de validación (422)
        msgs = []
        for err in detail:
            field = ".".join(str(p) for p in err.get("loc", [])[1:]) or "petición"
            msgs.append(f"{field}: {err.get('msg', 'valor no válido')}")
        return "; ".join(msgs)
    return f"Error {response.status_code} de la API."


class TodoApiClient:
    def __init__(
        self,
        base_url: str = API_URL,
        timeout: float = REQUEST_TIMEOUT,
        session: requests.Session | None = None,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = session or requests.Session()

    @property
    def docs_url(self) -> str:
        """URL de Swagger UI: la raíz del servidor de la API + /docs."""
        root = self.base_url.removesuffix("/api")
        return f"{root}/docs"

    def _request(self, method: str, path: str, **kwargs: Any) -> requests.Response:
        url = f"{self.base_url}{path}"
        try:
            response = self.session.request(method, url, timeout=self.timeout, **kwargs)
        except requests.ConnectionError as exc:
            raise ApiError(
                f"No se puede conectar con la API en {self.base_url}. "
                "¿Está el backend en ejecución?"
            ) from exc
        except requests.Timeout as exc:
            raise ApiError(f"La API no respondió en {self.timeout} s.") from exc
        except requests.RequestException as exc:
            raise ApiError(f"Error de red al llamar a la API: {exc}") from exc

        if not response.ok:
            raise ApiError(_error_detail(response), response.status_code)
        return response

    # --- Operaciones ---

    def list_todos(self, status: str | None = None) -> list[dict]:
        params = {"status": status} if status else None
        return self._request("GET", "/todos", params=params).json()

    def get_todo(self, todo_id: int) -> dict:
        return self._request("GET", f"/todos/{todo_id}").json()

    def create_todo(
        self,
        title: str,
        description: str | None,
        start_date: date,
        end_date: date,
    ) -> dict:
        body: dict[str, Any] = {
            "title": title,
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
        }
        if description:
            body["description"] = description
        return self._request("POST", "/todos", json=body).json()

    def complete_todo(self, todo_id: int) -> dict:
        return self._request("PATCH", f"/todos/{todo_id}", json={"status": "done"}).json()

    def delete_todo(self, todo_id: int) -> None:
        self._request("DELETE", f"/todos/{todo_id}")


def summarize(todos: list[dict]) -> dict[str, int]:
    """Cuenta total, pendientes y completadas."""
    done = sum(1 for t in todos if t.get("status") == "done")
    return {"total": len(todos), "pending": len(todos) - done, "done": done}


def get_client() -> TodoApiClient:
    """Punto único de creación del cliente (permite sustituirlo en los tests)."""
    return TodoApiClient()
