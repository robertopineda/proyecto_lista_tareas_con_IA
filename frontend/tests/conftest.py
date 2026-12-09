"""Fixtures: un cliente falso en memoria para probar la interfaz sin backend."""

import pytest

from panel import api_client
from panel.api_client import ApiError


class FakeClient:
    """Imita a TodoApiClient guardando las tareas en memoria."""

    base_url = "http://fake/api"
    docs_url = "http://fake/docs"

    def __init__(self, todos=None, fail=False):
        self.todos = {t["id"]: dict(t) for t in (todos or [])}
        self.next_id = max(self.todos, default=0) + 1
        self.fail = fail

    def _check(self):
        if self.fail:
            raise ApiError("No se puede conectar con la API en http://fake/api.")

    def list_todos(self, status=None):
        self._check()
        return [t for t in self.todos.values() if status in (None, t["status"])]

    def create_todo(self, title, description, start_date, end_date):
        self._check()
        todo = {"id": self.next_id, "title": title, "description": description,
                "status": "pending", "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat()}
        self.todos[self.next_id] = todo
        self.next_id += 1
        return todo

    def complete_todo(self, todo_id):
        self._check()
        self.todos[todo_id]["status"] = "done"
        return self.todos[todo_id]

    def delete_todo(self, todo_id):
        self._check()
        del self.todos[todo_id]


@pytest.fixture()
def fake_client(monkeypatch):
    """Sustituye get_client() para que app.py use el cliente falso."""

    def _install(**kwargs):
        client = FakeClient(**kwargs)
        monkeypatch.setattr(api_client, "get_client", lambda: client)
        return client

    return _install
