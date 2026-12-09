"""Panel de control de tareas (Streamlit).

Requiere que la API esté corriendo. Desde la carpeta frontend/:
    streamlit run app.py
"""

import streamlit as st

from panel import api_client, components, theme
from panel.api_client import ApiError

st.set_page_config(page_title="Mis tareas", page_icon="✅", layout="wide")
theme.apply_theme()

client = api_client.get_client()

st.title("Mis tareas")

components.show_flash()

try:
    todos = client.list_todos()
except ApiError as exc:
    st.error(exc.message, icon="🔌")
    st.markdown(
        "El panel necesita la API para funcionar. Arráncala en otra terminal "
        "y pulsa **Reintentar**:\n\n"
        "```powershell\ncd backend\n.\\.venv\\Scripts\\Activate.ps1\n"
        "uvicorn app.main:app --reload\n```"
    )
    st.button("Reintentar", type="primary")
    st.stop()

components.render_summary(todos)
st.write("")

list_col, form_col = st.columns([2.2, 1], gap="large")
with list_col:
    components.render_table(client, todos)
with form_col:
    components.render_create_form(client, todos)

st.caption(
    f"API: `{client.base_url}` · [Documentación de la API (Swagger)]({client.docs_url})"
)
