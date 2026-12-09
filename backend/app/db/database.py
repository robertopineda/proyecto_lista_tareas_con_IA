"""Capa de base de datos: motor SQLite, sesiones y clase base del ORM."""

from collections.abc import Generator

from sqlalchemy import Connection, Engine, create_engine, inspect, text
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import settings

engine = create_engine(
    settings.database_url,
    # SQLite solo permite el uso de una conexión en el hilo que la creó;
    # FastAPI atiende peticiones en varios hilos, por eso se desactiva la comprobación.
    connect_args={"check_same_thread": False},
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    """Clase base de la que heredan todos los modelos ORM."""


def init_db(bind: Engine | None = None) -> None:
    """Crea las tablas si no existen y aplica las migraciones pendientes."""
    # Importar los modelos registra sus tablas en Base.metadata.
    from app import models  # noqa: F401

    bind = bind or engine
    Base.metadata.create_all(bind=bind)
    with bind.begin() as conn:
        _add_date_columns(conn)


def _add_date_columns(conn: Connection) -> None:
    """Migración: añade start_date/end_date a bases creadas antes de existir esas columnas.

    A las tareas antiguas se les asigna como inicio y fin el día en que se crearon.
    """
    columns = {c["name"] for c in inspect(conn).get_columns("todos")}
    for column in ("start_date", "end_date"):
        if column not in columns:
            conn.execute(text(f"ALTER TABLE todos ADD COLUMN {column} DATE"))
            conn.execute(
                text(f"UPDATE todos SET {column} = date(created_at) WHERE {column} IS NULL")
            )


def get_db() -> Generator[Session, None, None]:
    """Dependencia de FastAPI: abre una sesión por petición y la cierra al terminar."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
