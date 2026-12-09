"""Fixtures de pytest: cada test usa una base SQLite en memoria, aislada y limpia."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.database import Base, get_db
from app.main import create_app


@pytest.fixture()
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,  # una sola conexión compartida: la BD en memoria persiste
    )
    TestingSession = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app = create_app()
    app.dependency_overrides[get_db] = override_get_db
    # Sin "with": no se ejecuta el lifespan, así no se toca la BD real del proyecto.
    yield TestClient(app)

    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture()
def make_todo(client):
    """Crea una tarea vía API y devuelve su JSON."""

    def _make(
        title: str = "Tarea de prueba",
        description: str | None = None,
        start_date: str = "2026-12-01",
        end_date: str | None = None,
    ):
        body = {"title": title, "start_date": start_date, "end_date": end_date or start_date}
        if description is not None:
            body["description"] = description
        response = client.post("/api/todos", json=body)
        assert response.status_code == 201, response.text
        return response.json()

    return _make
