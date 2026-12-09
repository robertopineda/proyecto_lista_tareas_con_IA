# Frontend — Panel de control (Streamlit)

Panel que consume la API REST del backend **solo mediante HTTP** (librería `requests`).
No accede a la base de datos: **la API tiene que estar corriendo** para que funcione.

## Estructura

```
frontend/
├── app.py                 # Página principal (streamlit run app.py)
├── panel/
│   ├── config.py          # API_URL, timeout y límites de validación
│   ├── api_client.py      # Cliente requests de /api/todos + ApiError + resumen
│   ├── validation.py      # Validación del formulario (fechas, máx. por día)
│   └── components.py      # Resumen, formulario, tabla y acciones (callbacks)
├── tests/                 # pytest: cliente HTTP y UI (streamlit AppTest)
├── .streamlit/config.toml
├── requirements.txt
└── requirements-dev.txt
```

## Diseño
Paleta, tipografía (Nunito), componentes y principios de usabilidad en
[DESIGN_SYSTEM.md](DESIGN_SYSTEM.md). Los tokens están en `panel/theme.py`.

## Funcionalidad
- **Resumen numérico**: total, pendientes y completadas, más una barra de progreso.
- **Formulario** de nueva tarea: título, fecha de inicio y fecha final obligatorios,
  descripción opcional. Antes de enviar valida que inicio ≤ final y que ningún día
  del rango tenga ya 5 tareas (`panel/validation.py`).
- **Tabla** de tareas con etiqueta de color por estado: naranja ⏳ *Pendiente*,
  verde ✅ *Completada* (el título de las completadas sale tachado), y filtro Todas/Pendientes/Completadas.
- Botón **Completar** junto a cada tarea pendiente y botón **Eliminar** junto a cada tarea.
- Si la API no responde, el panel lo avisa y explica cómo arrancarla.

## Ejecutar

```powershell
# Terminal 1 – API
cd backend
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --reload

# Terminal 2 – Panel
cd frontend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
streamlit run app.py              # http://localhost:8501
```

Variables de entorno: `API_URL` (por defecto `http://127.0.0.1:8000/api`) y `API_TIMEOUT` (segundos, por defecto 5).

## Tests

```powershell
cd frontend
pytest
```
