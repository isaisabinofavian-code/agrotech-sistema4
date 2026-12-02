from pathlib import Path
import streamlit as st

def sql_agenda(clave):
    root=Path(__file__).resolve().parents[1]
    st.write('**Habilitar agenda y escenarios**')
    st.write('1. Descarga SQL 03. Abre tu proyecto en Supabase y entra a SQL Editor.')
    st.write('2. Crea una consulta, pega el archivo completo y pulsa Run. Agrega dos tablas sin borrar las anteriores.')
    st.write('3. Regresa al sistema, comprueba las tablas y vuelve a abrir Agenda.')
    st.download_button('Descargar SQL 03 para agenda y escenarios',(root/'sql/03_agenda_y_escenarios.sql').read_text(encoding='utf-8'),'03_agenda_y_escenarios.sql','text/plain',key='sql_03_'+clave)
    st.caption('La clave pública de la aplicación no permite ejecutar SQL administrativo. La aplicación no ejecuta cambios de esquema por su cuenta.')
