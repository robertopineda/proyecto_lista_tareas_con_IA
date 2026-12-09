"""Tests del cliente HTTP (requests), con una sesión simulada."""

from datetime import date

import pytest
import requests

from panel.api_client import ApiError, TodoApiClient, summarize


class FakeResponse:
    def __init__(self, status_code=200, body=None):
        self.status_code = status_code
        self._body = body

    @property
    def ok(self):
        return self.status_code < 400

    def json(self):
        if self._body is None:
            raise ValueError("sin cuerpo")
        return self._body


class FakeSession:
    def __init__(self, response=None, exc=None):
        self.response = response or FakeResponse()
        self.exc = exc
        self.calls = []

    def request(self, method, url, **kwargs):
        self.calls.append((method, url, kwargs))
        if self.exc:
            raise self.exc
        return self.response


def make_client(**kwargs):
    session = FakeSession(**kwargs)
    return TodoApiClient("http://api/api", timeout=1, session=session), session


def test_list_todos_sends_get():
    client, session = make_client(response=FakeResponse(body=[{"id": 1}]))
    assert client.list_todos() == [{"id": 1}]
    method, url, kwargs = session.calls[0]
    assert (method, url, kwargs["params"]) == ("GET", "http://api/api/todos", None)


def test_list_todos_with_status_filter():
    client, session = make_client(response=FakeResponse(body=[]))
    client.list_todos("done")
    assert session.calls[0][2]["params"] == {"status": "done"}


def test_create_todo_sends_dates_and_skips_empty_description():
    client, session = make_client(response=FakeResponse(201, {"id": 1}))
    client.create_todo("Título", "", date(2026, 12, 8), date(2026, 12, 10))
    assert session.calls[0][:2] == ("POST", "http://api/api/todos")
    assert session.calls[0][2]["json"] == {
        "title": "Título", "start_date": "2026-12-08", "end_date": "2026-12-10",
    }


def test_conflict_409_becomes_api_error():
    detail = "El día 08/12/2026 ya tiene 5 tareas programadas; el máximo es 5 por día."
    client, _ = make_client(response=FakeResponse(409, {"detail": detail}))
    with pytest.raises(ApiError) as info:
        client.create_todo("x", None, date(2026, 12, 8), date(2026, 12, 8))
    assert (info.value.status_code, info.value.message) == (409, detail)


def test_complete_todo_sends_patch_done():
    client, session = make_client(response=FakeResponse(body={"id": 3, "status": "done"}))
    client.complete_todo(3)
    method, url, kwargs = session.calls[0]
    assert (method, url, kwargs["json"]) == ("PATCH", "http://api/api/todos/3", {"status": "done"})


def test_delete_todo_sends_delete():
    client, session = make_client(response=FakeResponse(204))
    client.delete_todo(7)
    assert session.calls[0][:2] == ("DELETE", "http://api/api/todos/7")


def test_http_404_becomes_api_error_with_detail():
    client, _ = make_client(
        response=FakeResponse(404, {"detail": "La tarea con id 9 no existe."})
    )
    with pytest.raises(ApiError) as info:
        client.delete_todo(9)
    assert info.value.status_code == 404
    assert info.value.message == "La tarea con id 9 no existe."


def test_validation_error_is_readable():
    body = {"detail": [{"loc": ["body", "title"], "msg": "String should have at least 1 character"}]}
    client, _ = make_client(response=FakeResponse(422, body))
    with pytest.raises(ApiError, match="title: String should have at least 1 character"):
        client.create_todo("x", None, date(2026, 12, 8), date(2026, 12, 8))


def test_connection_error_is_friendly():
    client, _ = make_client(exc=requests.ConnectionError("refused"))
    with pytest.raises(ApiError, match="No se puede conectar con la API"):
        client.list_todos()


def test_timeout_is_friendly():
    client, _ = make_client(exc=requests.Timeout())
    with pytest.raises(ApiError, match="no respondió"):
        client.list_todos()


def test_docs_url_points_to_swagger():
    assert TodoApiClient("http://127.0.0.1:8000/api").docs_url == "http://127.0.0.1:8000/docs"


def test_summarize():
    todos = [{"status": "pending"}, {"status": "done"}, {"status": "pending"}]
    assert summarize(todos) == {"total": 3, "pending": 2, "done": 1}
    assert summarize([]) == {"total": 0, "pending": 0, "done": 0}
