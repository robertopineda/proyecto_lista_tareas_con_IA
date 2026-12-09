# ✅ Lista de tareas desarrollada con IA

Sistema de gestión de tareas (*to-do list*) con arquitectura **MVC**. Tiene una **API REST** en
[FastAPI](https://fastapi.tiangolo.com/) con SQLite y un **panel de control** en
[Streamlit](https://streamlit.io/) que consume esa API por HTTP. Lo desarrollé con
**[Claude Code](https://claude.com/claude-code)**, el asistente de programación de Anthropic
que trabaja desde la terminal.

> **Propósito del proyecto:** aprender a trabajar con IA **con criterio y veracidad**, desde la
> mirada de un arquitecto de software. Es un proyecto básico a propósito, pero aplica decisiones
> de arquitectura reales: separación de capas, contrato OpenAPI, validación en el borde, reglas de
> negocio en un solo sitio, pruebas automatizadas y un *design system* documentado. La meta es
> llevar este método a **arquitecturas robustas** donde la IA acelera el trabajo y la persona
> define, revisa y verifica.

---

## ✨ Funcionalidades

**API REST (backend)**
- Cinco endpoints CRUD sobre `/api/todos`, con filtro opcional `?status=pending|done`.
- Validación estricta con **Pydantic**: rechaza campos desconocidos, textos vacíos, tipos incorrectos y fechas mal formadas.
- Cada tarea tiene **fecha de inicio y fecha final obligatorias**, y la de inicio no puede ser posterior a la final.
- **Máximo 5 tareas por día.** Una tarea ocupa todos los días entre su inicio y su fin. Si algún día ya está lleno, la API responde `409 Conflict` indicando qué día es.
- Errores claros con `HTTPException`. Por ejemplo, una tarea inexistente devuelve `404` con `{"detail": "La tarea con id 42 no existe."}`.
- Documentación interactiva con **Swagger UI** (`/docs`, también al abrir `/`) y **ReDoc** (`/redoc`), sobre una especificación **OpenAPI 3.1** que se exporta a `docs/openapi.json`. Ver [Documentación de la API](#-documentación-de-la-api-swagger).

**Panel de control (frontend)**
- **Resumen**: tarjeta de progreso con un mensaje que cambia según tu avance, más los totales de tareas, pendientes, completadas y "para hoy".
- **Lista de tareas** con etiquetas de color e icono: ⏳ Pendiente, ✓ Completada, ⚠ Vencida y ★ Para hoy. Muestra primero lo urgente.
- **Formulario** de nueva tarea (título, descripción, fechas). Valida las reglas antes de llamar a la API.
- Botón **Completar** en cada tarea pendiente y botón **Eliminar** en todas.
- El panel **nunca accede a la base de datos**: todo pasa por la API con `requests`.

## 🏛️ Arquitectura

```
[Streamlit: frontend/]  ──HTTP (requests)──▶  [FastAPI: backend/]  ──SQLAlchemy──▶  [SQLite]
        Vista                                    Controlador                          Modelo
```

Dentro del backend, cada capa tiene una sola responsabilidad:

```
routes  →  controllers  →  repositories  →  models / db
  │            │                │
  │            │                └─ única capa que habla con SQLAlchemy
  │            └─ reglas de negocio (límite por día, orden de fechas) y errores HTTP
  └─ endpoints, códigos de estado y documentación OpenAPI
schemas (Pydantic): contrato de entrada/salida y validación
```

**Decisiones de arquitectura destacadas**
- **Reglas en el lugar correcto.** Lo que se puede validar con los datos de la petición (formato, longitudes, inicio ≤ final) vive en los `schemas`. Lo que depende de los datos guardados (máximo 5 por día) vive en el `controller` y devuelve `409`.
- **Doble validación.** El panel valida antes de enviar para responder al instante, pero **la API es la fuente de verdad** y vuelve a validarlo todo.
- **Inyección de dependencias.** La sesión de base de datos llega por `Depends(get_db)`, así que los tests la sustituyen por una SQLite en memoria sin tocar el código.
- **Migración incluida.** Las bases creadas antes de que existieran las fechas se actualizan solas al arrancar, sin perder datos.

## 📁 Estructura del proyecto

```
.
├── backend/                       # API REST
│   ├── app/
│   │   ├── main.py                # Crea la app FastAPI, CORS y rutas
│   │   ├── core/config.py         # Configuración por variables de entorno
│   │   ├── core/openapi.py        # Textos, ejemplos y ajustes de Swagger
│   │   ├── db/database.py         # Motor SQLite, sesiones, migración
│   │   ├── models/todo.py         # M: modelo ORM Todo + estados
│   │   ├── schemas/todo.py        # Contratos Pydantic (validación + OpenAPI)
│   │   ├── repositories/          # Acceso a datos
│   │   ├── controllers/           # C: lógica de negocio
│   │   └── routes/todos.py        # Endpoints /api/todos
│   ├── tests/                     # 36 pruebas (pytest + TestClient)
│   └── scripts/export_openapi.py  # Genera docs/openapi.json
├── frontend/                      # V: panel Streamlit
│   ├── app.py                     # Página principal
│   ├── panel/
│   │   ├── api_client.py          # Cliente HTTP (requests)
│   │   ├── validation.py          # Validación del formulario
│   │   ├── components.py          # Resumen, lista, formulario, acciones
│   │   └── theme.py               # Design system: tokens y estilos
│   ├── tests/                     # 33 pruebas (cliente, validación, UI con AppTest)
│   ├── .streamlit/config.toml     # Tema base
│   └── DESIGN_SYSTEM.md           # Paleta, tipografía, principios de usabilidad
└── docs/openapi.json              # Especificación OpenAPI generada
```

## 🧰 Tecnologías

Por requisito del proyecto se usa la **versión inmediatamente anterior a la última** de cada paquete. Se comprobó en PyPI el 8 de diciembre de 2026.

| Paquete | Versión | Uso |
|---|---|---|
| FastAPI | 0.165.2 | API REST y OpenAPI |
| Uvicorn | 0.55.0 | Servidor ASGI |
| Pydantic | 2.14.3 | Validación de datos |
| SQLAlchemy | 2.1.9 | ORM sobre SQLite |
| Streamlit | 1.67.0 | Panel de control |
| requests | 2.34.1 | Llamadas HTTP del panel a la API |
| pytest | 9.1.1 | Pruebas |
| httpx | 0.28.1 | Cliente del `TestClient` de FastAPI |

SQLite es el que incluye Python (`sqlite3` 3.50.4), así que su versión depende de la de Python y no se fija aparte.

## 🚀 Cómo ejecutarlo

Requisitos: **Python 3.10 o superior**. Se probó con Python 3.14.3 en Windows 11.
Se necesitan **dos terminales**, porque el panel necesita que la API esté corriendo.

```powershell
# 1. Clonar el repositorio
git clone https://github.com/robertopineda/proyecto_lista_tareas_con_IA.git
cd proyecto_lista_tareas_con_IA

# 2. Terminal 1: API
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1          # macOS/Linux: source .venv/bin/activate
pip install -r requirements-dev.txt
python -m pytest                       # 36 pruebas
uvicorn app.main:app --reload          # http://127.0.0.1:8000/docs

# 3. Terminal 2: panel
cd frontend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
python -m pytest                       # 33 pruebas
streamlit run app.py                   # http://localhost:8501
```

Variables de entorno opcionales:

| Variable | Dónde se usa | Valor por defecto | Para qué sirve |
|---|---|---|---|
| `DATABASE_URL` | Backend | `sqlite:///./todos.db` | Base de datos |
| `MAX_TODOS_PER_DAY` | Backend y panel | `5` | Límite de tareas por día |
| `CORS_ORIGINS` | Backend | `http://localhost:5500,http://127.0.0.1:5500` | Orígenes que pueden llamar a la API desde el navegador. El panel de Streamlit no lo necesita, porque hace las peticiones desde el servidor. |
| `API_URL` | Panel | `http://127.0.0.1:8000/api` | Dónde está la API |

## 📖 Documentación de la API (Swagger)

Con la API en marcha:

| URL | Qué es |
|---|---|
| <http://127.0.0.1:8000/> | Redirige a Swagger UI |
| <http://127.0.0.1:8000/docs> | **Swagger UI**: documentación interactiva para probar cada endpoint desde el navegador |
| <http://127.0.0.1:8000/redoc> | **ReDoc**: la misma documentación en formato de lectura |
| <http://127.0.0.1:8000/openapi.json> | Especificación OpenAPI 3.1 (también en [`docs/openapi.json`](docs/openapi.json)) |

Qué incluye:
- **Descripción con las reglas de negocio** y el error que devuelve cada una (`404`, `409`, `422`).
- **Ejemplos listos para ejecutar** en *Try it out*. Para crear: tarea de un día, de varios días, y dos inválidos (fechas invertidas o sin fechas) para ver el `422`. Para actualizar: completar, reabrir, renombrar, mover fechas o quitar la descripción.
- **Ejemplos de las respuestas de error** (`404`, `409`) con su mensaje real.
- Interfaz configurada con *Try it out* activado, buscador de endpoints y duración de cada petición.
- El panel enlaza a Swagger desde su pie de página.

Los textos y ejemplos están en `backend/app/core/openapi.py`, separados de las rutas.

> ⚠️ Swagger UI y ReDoc cargan sus archivos JavaScript y CSS desde un CDN (jsDelivr), como hace FastAPI por defecto. **Sin internet, `/docs` y `/redoc` se ven en blanco**, aunque la API y `/openapi.json` siguen funcionando.

## 🔌 Endpoints

| Método | Ruta | Descripción | Respuestas |
|---|---|---|---|
| GET | `/api/todos` | Lista tareas; filtro `?status=pending\|done` | 200, 422 |
| GET | `/api/todos/{id}` | Detalle de una tarea | 200, 404, 422 |
| POST | `/api/todos` | Crea una tarea: `title`, `start_date` y `end_date` obligatorios, `description` opcional | 201, 409, 422 |
| PATCH | `/api/todos/{id}` | Actualiza título, descripción, estado o fechas | 200, 404, 409, 422 |
| DELETE | `/api/todos/{id}` | Elimina una tarea | 204, 404, 422 |

Ejemplo de creación:

```json
POST /api/todos
{ "title": "Preparar presentación", "description": "Diapositivas", "start_date": "2026-12-08", "end_date": "2026-12-11" }
```

## ✅ Verificación realizada

Estas comprobaciones se ejecutaron de verdad durante el desarrollo:

- **Backend:** `python -m pytest` → **36 pruebas superadas**. Cubren los cinco endpoints, los errores 404, 409 y 422, la validación de fechas, el límite por día (incluidas tareas de varios días), la migración de una base antigua y la documentación: que `/docs`, `/redoc` y `/openapi.json` se sirven, que la raíz redirige, y que **los ejemplos documentados devuelven de verdad el código que anuncian**.
- **Frontend:** `python -m pytest` → **33 pruebas superadas**. Cubren el cliente HTTP con sesión simulada, las validaciones y la interfaz con `streamlit.testing.v1.AppTest` (crear, completar, eliminar, filtros, orden, escapado de HTML y API caída).
- **Prueba de punta a punta** con la API real: desde el panel se crearon, completaron y eliminaron tareas, y el resumen pasó de 2/2/0 a 2/1/1 y luego a 1/0/1 (total/pendientes/completadas).
- **Swagger UI probado en el navegador** (Edge con Playwright) contra una API temporal: la raíz redirige a `/docs`, se ven las 6 operaciones y se ejecutaron peticiones desde *Try it out*: crear con el ejemplo válido → `201`, con fechas invertidas → `422`, listar → `200` con la tarea creada, y consultar el id 999 → `404`. ReDoc también cargó.
- **Revisión visual:** capturas del panel en Edge con Playwright. Sirvieron para detectar y corregir tres detalles: un título duplicado, el peso de letra de los botones y el espaciado de las filas.
- **Contraste de color:** calculado con la fórmula WCAG. Todos los textos superan 4.5:1 (nivel AA).

## 🤖 Cómo se construyó con Claude Code

Todo se hizo conversando con Claude Code (modelo **Claude Opus 5.5**) desde la terminal, en Windows 11, por fases:

1. **Parte I, API REST:** definí los requisitos: MVC, cinco endpoints, Pydantic, `HTTPException`, pytest con httpx y versiones anteriores a la última. Claude Code consultó en PyPI qué versiones había, generó la estructura en capas, los tests y el OpenAPI, y probó el servidor real con uvicorn.
2. **Parte II, panel Streamlit:** tabla con colores por estado, formulario, botones de completar y eliminar, y resumen numérico, siempre a través de la API con `requests`.
3. **Nuevas reglas de negocio:** fechas obligatorias, inicio ≤ final y máximo 5 tareas por día, **en backend y frontend**. Incluyó una migración para no perder las tareas ya creadas.
4. **Corrección de un error real:** el panel en ejecución falló con `TypeError: render_create_form() takes 1 positional argument but 2 were given`. Claude Code comprobó que el código en disco era correcto y que la causa era que **Streamlit no había recargado un módulo modificado**. No era un problema de datos, así que no se borró nada; bastó con reiniciar el panel.
5. **Design system:** tomando como referencia los principios del [blog de diseño de Duolingo](https://blog.duolingo.com/hub/design/), se rediseñó el panel. El blog no publica paleta ni fuentes, así que **los colores y la tipografía (Nunito) son propios**, con el contraste verificado. Detalles en [`frontend/DESIGN_SYSTEM.md`](frontend/DESIGN_SYSTEM.md).
6. **Publicación:** este README y el repositorio en GitHub.
7. **Documentación Swagger:** descripción de las reglas, ejemplos ejecutables, ejemplos de errores, redirección de `/` a `/docs`, enlace desde el panel y pruebas en el navegador. Durante la prueba se vio que el `--reload` de uvicorn detectó el cambio pero siguió sirviendo la versión anterior. Se reinició la API y se comprobó otra vez.

### Qué hizo la IA y qué hizo la persona

- **La persona (arquitecto)** definió la arquitectura, las tecnologías, los requisitos y las reglas de negocio. También eligió la referencia de diseño, detectó el error en ejecución, revisó cada entrega y decidió publicarla.
- **Claude Code** escribió el código y las pruebas, ejecutó los comandos, verificó contra servidores reales y documentó. También señaló las decisiones de interpretación que tomó, por ejemplo cómo contar las tareas de varios días en el límite diario.

## ⚠️ Limitaciones conocidas

Se documentan a propósito, porque la veracidad también consiste en decir qué falta:

- **Concurrencia del límite diario:** el máximo de 5 por día se comprueba en la aplicación, no con un bloqueo en la base de datos. Dos peticiones simultáneas podrían dejar un día con 6 tareas. En producción se resolvería con una transacción serializable o con un bloqueo.
- **Migración manual:** la migración de las fechas está escrita a mano. Para un esquema que evoluciona habría que usar **Alembic**.
- **Sin autenticación:** cualquiera que llegue a la API puede leer y modificar las tareas.
- **Fechas y zona horaria:** `created_at` se guarda en UTC. A las tareas migradas se les asignó la fecha UTC de creación, que puede ser un día después de la fecha local.
- **Las tareas completadas cuentan para el límite diario.** Es una decisión, no un error, y se puede cambiar.
- **Aviso en las pruebas del backend:** Starlette avisa de que usar `httpx` con su `TestClient` está obsoleto y recomienda `httpx2`. Se mantuvo `httpx` porque era un requisito.
- **Fuente web:** Nunito se carga desde Google Fonts. Sin internet, el panel usa la fuente del sistema.
- **Recarga de Streamlit:** si cambias módulos de `frontend/panel/` con el panel en marcha, puede hacer falta reiniciar Streamlit.
- `docs/openapi.json` se regenera a mano con `python scripts/export_openapi.py`.
- **Swagger y ReDoc dependen de un CDN:** sin internet, `/docs` y `/redoc` se ven en blanco.
- **El `--reload` de uvicorn puede quedarse a medias en Windows:** si la API no refleja un cambio, reiníciala.

## 🛣️ Próximos pasos

- [ ] Garantizar el límite diario a nivel de base de datos (transacciones o bloqueo).
- [ ] Migraciones con Alembic.
- [ ] Autenticación (por ejemplo, OAuth2 con JWT) y tareas por usuario.
- [ ] Integración continua con GitHub Actions para ejecutar las 69 pruebas en cada *push*.
- [ ] Servir los archivos de Swagger UI desde el propio servidor para que la documentación funcione sin internet.
- [ ] Contenedores (Docker Compose) para levantar API y panel con un solo comando.
- [ ] Pasar de SQLite a PostgreSQL para uso multiusuario.

---

Hecho con 🤖 [Claude Code](https://claude.com/claude-code) y criterio de arquitecto.
