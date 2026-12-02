import streamlit as st
from config.modulos import MODULOS,GUIAS
from controladores.demostracion import preparar_demostracion
from vistas.modulo import mostrar_modulo

def mostrar():
    st.title("Recorrido para el profesor")
    st.info("DEMOSTRACIÓN · Datos ficticios en memoria. No se guardan en Supabase y se reinician al cerrar la sesión.")
    if "demo_controladores" not in st.session_state:
        from vistas.ejemplos import controladores
        st.session_state["demo_controladores"]=controladores()
    st.caption("1. Selecciona un módulo → 2. Revisa sus registros → 3. Abre Herramientas → 4. Exporta el PDF.")
    seccion=st.radio("Contenido de la presentación",["20 módulos","10 reportes PDF"],horizontal=True)
    if seccion=="10 reportes PDF":
        from controladores.reportes import ControladorReportes
        from modelos.demostracion import AuditoriaDemostracion
        from vistas.aplicacion import reportes
        st.caption("Los PDF contienen registros DEMO. La auditoría de estos ejemplos permanece en memoria.")
        if "demo_auditoria" not in st.session_state:
            st.session_state["demo_auditoria"]=AuditoriaDemostracion()
        modelos={n:c.modelo for n,c in st.session_state["demo_controladores"].items()}
        reportes(ControladorReportes(modelos,st.session_state["demo_auditoria"],"demostracion"))
        return
    n=st.selectbox("Ejemplos en orden académico",range(1,21),format_func=lambda n:f"{n:02d} · {MODULOS[n-1]}",key="demo_modulo")
    with st.expander("Qué explicar en este módulo",expanded=True):
        st.write(GUIAS[n]["summary"])
        for i,paso in enumerate(GUIAS[n]["steps"],1): st.write(f"{i}. {paso}")
        if n==1: st.caption("En Herramientas: selecciona una parcela, mide área/perímetro y descarga el informe.")
        if n==16: st.caption("Entrena con el cultivo Palta. Los 24 registros son sintéticos y solo demuestran el flujo.")
    mostrar_modulo(st.session_state["demo_controladores"][n],n)
