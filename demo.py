"""Demostración autónoma: ningún acceso a Supabase ni credenciales."""
import streamlit as st
from vistas.tema import render_visual_system
from vistas.ejemplos import controladores,agenda

st.set_page_config(page_title='AGROTECH · DEMO',page_icon='🌱',layout='wide')
render_visual_system()
st.info('DEMOSTRACIÓN · Datos ficticios en memoria. Ninguna acción de esta aplicación escribe en Supabase.')
secciones=['Inicio','Módulos','Mapa de parcelas','Agenda de campo','Calculadoras','Centro de reportes']
st.session_state.setdefault('demo_seccion','Inicio')
def navegar(destino):
    st.session_state['demo_seccion']={'Ejemplos para el profesor':'Módulos'}.get(destino,destino)
with st.sidebar:
    st.title('AGROTECH · DEMO')
    for destino in secciones:
        st.button(destino,key='demo_nav_'+destino,on_click=navegar,args=(destino,),width='stretch',type='primary' if st.session_state['demo_seccion']==destino else 'secondary')
    st.caption('Cierra y vuelve a iniciar para reiniciar la práctica. Para tu cuenta y datos reales utiliza INICIAR.cmd.')
c=controladores();destino=st.session_state['demo_seccion']
if destino=='Inicio':
    from vistas.panel import mostrar
    mostrar(c,navegar,agenda(),solo_demo=True)
elif destino=='Módulos':
    from vistas.demostracion import mostrar
    mostrar()
elif destino=='Mapa de parcelas':
    from vistas.especiales import mapa
    mapa(c[1],c[1].listar())
elif destino=='Agenda de campo':
    from vistas.agenda import mostrar
    mostrar(agenda(),solo_demo=True)
elif destino=='Calculadoras':
    from vistas.calculadora import mostrar
    mostrar()
else:
    from controladores.reportes import ControladorReportes
    from modelos.demostracion import AuditoriaDemostracion
    from vistas.aplicacion import reportes
    st.session_state.setdefault('demo_pdf_auditoria',AuditoriaDemostracion())
    reportes(ControladorReportes({n:v.modelo for n,v in c.items()},st.session_state['demo_pdf_auditoria'],'demostracion'))
