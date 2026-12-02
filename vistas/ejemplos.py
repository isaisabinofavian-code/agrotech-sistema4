import streamlit as st
from controladores.demostracion import preparar_demostracion
from controladores.agenda_demo import preparar_agenda

def controladores():
    if 'muestras_controladores' not in st.session_state: st.session_state['muestras_controladores']=preparar_demostracion()
    return st.session_state['muestras_controladores']

def agenda():
    if 'muestras_agenda' not in st.session_state: st.session_state['muestras_agenda']=preparar_agenda()
    return st.session_state['muestras_agenda']

def tabla_modulo(numero):
    from vistas.modulo import presentar
    st.info('EJEMPLO DEMO · Datos ficticios para entender este módulo. No se guardan ni se suman a tus registros.')
    filas=controladores()[numero].listar()
    st.dataframe(presentar(filas,numero),hide_index=True,width='stretch')
    from controladores.analitica import analizar
    import pandas as pd
    analisis=analizar(filas,numero)
    if analisis['series']:
        campo=next(iter(analisis['series']))
        st.bar_chart(pd.DataFrame(analisis['series'][campo]).set_index('Código')[['Valor']],height=170)
        st.caption('Comparación DEMO de '+campo.replace('_',' ')+'. Registra tus propias fichas en la pestaña Nuevo.')
