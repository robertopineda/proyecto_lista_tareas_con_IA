"""Tests de la documentación: Swagger UI, ReDoc y la especificación OpenAPI."""


def test_root_redirects_to_swagger(client):
    response = client.get("/", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/docs"


def test_swagger_ui_is_served(client):
    response = client.get("/docs")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    html = response.text
    assert "swagger-ui" in html
    assert "/openapi.json" in html
    # Configuración propia aplicada a la interfaz.
    assert '"tryItOutEnabled": true' in html
    assert '"filter": true' in html


def test_redoc_is_served(client):
    response = client.get("/redoc")
    assert response.status_code == 200
    assert "redoc" in response.text.lower()


def test_openapi_metadata(client):
    spec = client.get("/openapi.json").json()
    info = spec["info"]
    assert info["title"] == "To-Do List API"
    assert info["version"] == "1.0.0"
    assert "Reglas de negocio" in info["description"]
    assert info["contact"]["url"].startswith("https://github.com/")
    assert [t["name"] for t in spec["tags"]] == ["todos", "health"]


def test_openapi_operations_are_documented(client):
    paths = client.get("/openapi.json").json()["paths"]
    operations = [op for path in paths.values() for op in path.values()]
    assert {op["operationId"] for op in operations} == {
        "listTodos", "getTodo", "createTodo", "updateTodo", "deleteTodo", "health",
    }
    for op in operations:
        assert op.get("summary"), op["operationId"]


def test_openapi_has_request_examples(client):
    paths = client.get("/openapi.json").json()["paths"]
    create = paths["/api/todos"]["post"]["requestBody"]["content"]["application/json"]
    update = paths["/api/todos/{todo_id}"]["patch"]["requestBody"]["content"]["application/json"]
    assert {"un_dia", "varios_dias", "fechas_invertidas", "sin_fechas"} <= set(create["examples"])
    assert {"completar", "mover_fechas"} <= set(update["examples"])


def test_openapi_documents_error_examples(client):
    paths = client.get("/openapi.json").json()["paths"]
    post = paths["/api/todos"]["post"]["responses"]
    get = paths["/api/todos/{todo_id}"]["get"]["responses"]
    assert "máximo es 5" in post["409"]["content"]["application/json"]["example"]["detail"]
    assert "no existe" in get["404"]["content"]["application/json"]["example"]["detail"]
    assert "422" in post  # validación automática de FastAPI


def test_documented_examples_really_work(client):
    """Los ejemplos de Swagger deben comportarse como dicen al ejecutarlos."""
    paths = client.get("/openapi.json").json()["paths"]
    examples = paths["/api/todos"]["post"]["requestBody"]["content"]["application/json"]["examples"]
    expected = {"un_dia": 201, "varios_dias": 201, "fechas_invertidas": 422, "sin_fechas": 422}
    for name, code in expected.items():
        response = client.post("/api/todos", json=examples[name]["value"])
        assert response.status_code == code, name
