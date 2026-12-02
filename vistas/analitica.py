import pandas as pd
import streamlit as st
from config.modulos import GUIAS
from controladores.analitica import analizar

def mostrar(registros,modulo):
    datos=analizar(registros,modulo)
    izquierda,derecha=st.columns([1.5,1],gap='large')
    with izquierda:
        a,b,c=st.columns(3)
        a.metric('Fichas',datos['total'])
        b.metric('Fichas completas',datos['completos'])
        c.metric('Campos completados',f"{datos['calidad']*100:.0f}%" if datos['calidad'] is not None else 'Sin datos')
        st.caption('Completitud de los campos del módulo; no certifica la validez agronómica de los valores.')
        if datos['calidad'] is not None: st.progress(datos['calidad'])
        if datos['series']:
            campo=st.selectbox('Indicador para comparar',list(datos['series']),format_func=lambda k:k.replace('_',' ').capitalize(),key=f'analisis_{modulo}')
            st.bar_chart(pd.DataFrame(datos['series'][campo]).set_index('Código')[['Valor']],height=230)
            st.caption('Cada barra representa una ficha. Las unidades son las indicadas en el nombre del indicador.')
        elif registros:
            st.bar_chart(pd.DataFrame(datos['estados']).set_index('Estado'),height=230)
        else:
            st.info('Todavía no hay fichas reales en este módulo. Abre Nuevo para registrar la primera. Abajo tienes una muestra para practicar.')
            from vistas.ejemplos import tabla_modulo
            with st.expander('Ver cómo se verá con datos de ejemplo',expanded=True): tabla_modulo(modulo)
        if datos['recientes']:
            st.subheader('Últimos registros por fecha')
            st.dataframe(datos['recientes'],hide_index=True,width='stretch')
        if datos['faltantes']:
            with st.expander('Campos que conviene completar'):
                st.dataframe(datos['faltantes'],hide_index=True,width='stretch')
    with derecha,st.container(border=True,key=f'guia_visual_{modulo}'):
        from vistas.imagenes import archivo
        st.image(str(archivo(modulo)),width='stretch',alt='Ilustración de la actividad del módulo')
        st.caption(GUIAS[modulo]['category'].upper())
        st.subheader('Guía de trabajo')
        st.write(GUIAS[modulo]['summary'])
        for i,paso in enumerate(GUIAS[modulo]['steps'],1):
            st.markdown(f'**{i:02d} · {paso}**')
        st.info(GUIAS[modulo]['caution'])
        st.caption('Ruta: Panorama → Registros → Nuevo → Configuración → Asignaciones → Herramientas.')
