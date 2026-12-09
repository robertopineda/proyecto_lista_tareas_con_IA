"""Tests de los cinco endpoints de /api/todos."""

from sqlalchemy import create_engine, text

from app.db.database import init_db

DATES = {"start_date": "2026-12-01", "end_date": "2026-12-01"}


# ---------- GET /api/todos ----------

def test_list_todos_empty(client):
    response = client.get("/api/todos")
    assert response.status_code == 200
    assert response.json() == []


def test_list_todos_returns_all_ordered_by_start_date(client, make_todo):
    make_todo("Después", start_date="2026-12-05")
    make_todo("Antes", start_date="2026-12-02")
    response = client.get("/api/todos")
    assert response.status_code == 200
    assert [t["title"] for t in response.json()] == ["Antes", "Después"]


def test_list_todos_filter_by_status(client, make_todo):
    pending = make_todo("Pendiente")
    done = make_todo("Hecha")
    client.patch(f"/api/todos/{done['id']}", json={"status": "done"})

    r_pending = client.get("/api/todos", params={"status": "pending"})
    r_done = client.get("/api/todos", params={"status": "done"})

    assert [t["id"] for t in r_pending.json()] == [pending["id"]]
    assert [t["id"] for t in r_done.json()] == [done["id"]]


def test_list_todos_invalid_status_filter(client):
    response = client.get("/api/todos", params={"status": "whatever"})
    assert response.status_code == 422


# ---------- GET /api/todos/{id} ----------

def test_get_todo(client, make_todo):
    created = make_todo("Leer", "Capítulo 3")
    response = client.get(f"/api/todos/{created['id']}")
    assert response.status_code == 200
    assert response.json() == created


def test_get_todo_not_found(client):
    response = client.get("/api/todos/999")
    assert response.status_code == 404
    assert response.json() == {"detail": "La tarea con id 999 no existe."}


def test_get_todo_invalid_id(client):
    assert client.get("/api/todos/abc").status_code == 422
    assert client.get("/api/todos/0").status_code == 422


# ---------- POST /api/todos ----------

def test_create_todo(client):
    response = client.post(
        "/api/todos",
        json={
            "title": "  Comprar pan  ",
            "description": "Integral",
            "start_date": "2026-12-08",
            "end_date": "2026-12-10",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["id"] > 0
    assert data["title"] == "Comprar pan"  # se recortan espacios
    assert data["description"] == "Integral"
    assert data["status"] == "pending"
    assert data["start_date"] == "2026-12-08"
    assert data["end_date"] == "2026-12-10"
    assert "created_at" in data and "updated_at" in data


def test_create_todo_without_description(client):
    response = client.post("/api/todos", json={"title": "Solo título", **DATES})
    assert response.status_code == 201
    assert response.json()["description"] is None


def test_create_todo_same_start_and_end_date(client):
    response = client.post(
        "/api/todos", json={"title": "Un día", "start_date": "2026-12-08", "end_date": "2026-12-08"}
    )
    assert response.status_code == 201


def test_create_todo_rejects_garbage(client):
    bad_bodies = [
        {**DATES},                                   # falta título
        {"title": "", **DATES},                      # vacío
        {"title": "   ", **DATES},                   # solo espacios
        {"title": None, **DATES},                    # null
        {"title": 123, **DATES},                     # tipo incorrecto
        {"title": "x" * 201, **DATES},               # demasiado largo
        {"title": "ok", "description": "y" * 1001, **DATES},
        {"title": "ok", "extra": "no permitido", **DATES},
        {"title": "ok", "status": "done", **DATES},  # el estado no se fija al crear
    ]
    for body in bad_bodies:
        response = client.post("/api/todos", json=body)
        assert response.status_code == 422, body


def test_create_todo_requires_valid_dates(client):
    bad_bodies = [
        {"title": "ok"},                                             # sin fechas
        {"title": "ok", "start_date": "2026-12-01"},                 # falta final
        {"title": "ok", "end_date": "2026-12-01"},                   # falta inicio
        {"title": "ok", "start_date": None, "end_date": "2026-12-01"},
        {"title": "ok", "start_date": "2026-13-01", "end_date": "2026-12-01"},  # mes 13
        {"title": "ok", "start_date": "01/12/2026", "end_date": "2026-12-01"},  # otro formato
        {"title": "ok", "start_date": 1764547200, "end_date": "2026-12-01"},    # número
        {"title": "ok", "start_date": "2026-12-01T10:00:00", "end_date": "2026-12-01"},
    ]
    for body in bad_bodies:
        response = client.post("/api/todos", json=body)
        assert response.status_code == 422, body


def test_create_todo_rejects_start_after_end(client):
    response = client.post(
        "/api/todos", json={"title": "ok", "start_date": "2026-12-10", "end_date": "2026-12-09"}
    )
    assert response.status_code == 422
    assert "fecha de inicio no puede ser posterior" in response.text


def test_create_todo_max_five_per_day(client, make_todo):
    for i in range(5):
        make_todo(f"Tarea {i}", start_date="2026-12-08")
    response = client.post(
        "/api/todos", json={"title": "Sexta", "start_date": "2026-12-08", "end_date": "2026-12-08"}
    )
    assert response.status_code == 409
    assert response.json()["detail"] == (
        "El día 08/12/2026 ya tiene 5 tareas programadas; el máximo es 5 por día."
    )
    # Otro día sigue libre.
    make_todo("Otro día", start_date="2026-12-09")


def test_create_todo_max_counts_multi_day_tasks(client, make_todo):
    # 5 tareas de varios días que coinciden el 10/12; ningún otro día llega a 5.
    make_todo("A", start_date="2026-12-01", end_date="2026-12-10")
    make_todo("B", start_date="2026-12-05", end_date="2026-12-12")
    make_todo("C", start_date="2026-12-10", end_date="2026-12-10")
    make_todo("D", start_date="2026-12-09", end_date="2026-12-15")
    make_todo("E", start_date="2026-12-10", end_date="2026-12-20")

    # Rango que toca el 10/12 → rechazado, aunque empiece y termine en días libres.
    response = client.post(
        "/api/todos", json={"title": "X", "start_date": "2026-12-02", "end_date": "2026-12-11"}
    )
    assert response.status_code == 409
    assert "10/12/2026" in response.json()["detail"]

    # Rango que no toca el 10/12 → aceptado.
    make_todo("Y", start_date="2026-12-11", end_date="2026-12-12")


# ---------- PATCH /api/todos/{id} ----------

def test_update_todo(client, make_todo):
    created = make_todo("Original", "Desc")
    response = client.patch(
        f"/api/todos/{created['id']}",
        json={"title": "Editada", "status": "done"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Editada"
    assert data["status"] == "done"
    assert data["description"] == "Desc"  # no enviado → no cambia
    assert data["start_date"] == created["start_date"]


def test_update_todo_dates(client, make_todo):
    created = make_todo(start_date="2026-12-01")
    response = client.patch(
        f"/api/todos/{created['id']}", json={"start_date": "2026-12-03", "end_date": "2026-12-04"}
    )
    assert response.status_code == 200
    assert (response.json()["start_date"], response.json()["end_date"]) == ("2026-12-03", "2026-12-04")


def test_update_todo_start_after_existing_end(client, make_todo):
    created = make_todo(start_date="2026-12-01", end_date="2026-12-05")
    response = client.patch(f"/api/todos/{created['id']}", json={"start_date": "2026-12-06"})
    assert response.status_code == 422
    assert "fecha de inicio no puede ser posterior" in response.json()["detail"]


def test_update_todo_respects_day_limit(client, make_todo):
    for i in range(5):
        make_todo(f"Lleno {i}", start_date="2026-12-08")
    other = make_todo("Otra", start_date="2026-12-09")
    response = client.patch(f"/api/todos/{other['id']}", json={"start_date": "2026-12-08"})
    assert response.status_code == 409


def test_update_todo_same_day_does_not_count_itself(client, make_todo):
    todos = [make_todo(f"Lleno {i}", start_date="2026-12-08") for i in range(5)]
    # Ampliar una tarea ya existente del día lleno no la cuenta dos veces.
    response = client.patch(f"/api/todos/{todos[0]['id']}", json={"end_date": "2026-12-09"})
    assert response.status_code == 200


def test_update_todo_clear_description(client, make_todo):
    created = make_todo("Con desc", "Algo")
    response = client.patch(f"/api/todos/{created['id']}", json={"description": None})
    assert response.status_code == 200
    assert response.json()["description"] is None


def test_update_todo_not_found(client):
    response = client.patch("/api/todos/999", json={"status": "done"})
    assert response.status_code == 404
    assert response.json()["detail"] == "La tarea con id 999 no existe."


def test_update_todo_rejects_garbage(client, make_todo):
    created = make_todo()
    bad_bodies = [
        {},                         # sin campos
        {"title": None},            # título null
        {"title": "   "},           # título vacío
        {"status": "archived"},     # estado inválido
        {"status": None},
        {"start_date": None},
        {"end_date": "mañana"},
        {"start_date": "2026-12-10", "end_date": "2026-12-01"},
        {"foo": "bar"},             # campo desconocido
    ]
    for body in bad_bodies:
        response = client.patch(f"/api/todos/{created['id']}", json=body)
        assert response.status_code == 422, body


# ---------- DELETE /api/todos/{id} ----------

def test_delete_todo(client, make_todo):
    created = make_todo()
    response = client.delete(f"/api/todos/{created['id']}")
    assert response.status_code == 204
    assert response.content == b""
    assert client.get(f"/api/todos/{created['id']}").status_code == 404


def test_delete_frees_a_slot_in_the_day(client, make_todo):
    todos = [make_todo(f"Lleno {i}", start_date="2026-12-08") for i in range(5)]
    client.delete(f"/api/todos/{todos[0]['id']}")
    make_todo("Ahora sí cabe", start_date="2026-12-08")


def test_delete_todo_not_found(client):
    response = client.delete("/api/todos/999")
    assert response.status_code == 404
    assert response.json()["detail"] == "La tarea con id 999 no existe."


# ---------- Migración de bases antiguas ----------

def test_init_db_adds_date_columns_to_old_database(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'old.db'}")
    with engine.begin() as conn:
        conn.execute(text(
            "CREATE TABLE todos (id INTEGER PRIMARY KEY, title VARCHAR(200) NOT NULL, "
            "description TEXT, status VARCHAR(20) NOT NULL, "
            "created_at DATETIME NOT NULL, updated_at DATETIME NOT NULL)"
        ))
        conn.execute(text(
            "INSERT INTO todos VALUES (1, 'Vieja', NULL, 'pending', "
            "'2026-11-30 10:00:00.000000', '2026-11-30 10:00:00.000000')"
        ))

    init_db(engine)

    with engine.connect() as conn:
        row = conn.execute(text("SELECT start_date, end_date FROM todos")).one()
    engine.dispose()
    assert tuple(row) == ("2026-11-30", "2026-11-30")


# ---------- OpenAPI ----------

def test_openapi_documents_endpoints(client):
    spec = client.get("/openapi.json").json()
    assert spec["openapi"].startswith("3.")
    paths = spec["paths"]
    assert set(paths["/api/todos"]) == {"get", "post"}
    assert set(paths["/api/todos/{todo_id}"]) == {"get", "patch", "delete"}
    assert "404" in paths["/api/todos/{todo_id}"]["get"]["responses"]
    assert "409" in paths["/api/todos"]["post"]["responses"]
    required = spec["components"]["schemas"]["TodoCreate"]["required"]
    assert {"title", "start_date", "end_date"} <= set(required)
