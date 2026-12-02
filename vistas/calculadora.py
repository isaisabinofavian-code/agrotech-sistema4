import json
import streamlit as st
from controladores.calculadora import ControladorCalculadora as C
from servicios.pdf import crear_pdf
from vistas.tema import page_header

def mostrar(controlador=None):
    page_header('Calculadoras de campo','Explora escenarios de agua, cosecha y costos con unidades claras.','∑')
    st.info('Simulador: los valores iniciales son de práctica. Cambia los datos para evaluar tu escenario; puedes guardar el escenario en tu cuenta para consultarlo después.')
    tabs=st.tabs(['Agua de riego','Producción de cosecha','Costo por hectárea'])
    escenarios=[]
    with tabs[0]:
        a,b=st.columns([1.1,1])
        with a,st.container(border=True):
            area=st.number_input('Superficie (ha)',min_value=.01,value=2.,key='calc_r_area')
            lamina=st.number_input('Lámina neta elegida (mm)',min_value=0.,value=10.,key='calc_r_mm')
            eficiencia=st.slider('Eficiencia de aplicación (%)',1,100,85,key='calc_r_eff')
        r=C.riego(area,lamina,eficiencia); escenarios.append({'Escenario':'Riego',**r})
        with b,st.container(border=True):
            st.metric('Volumen neto',f"{r['Agua neta (m³)']:,.2f} m³")
            st.metric('Volumen bruto estimado',f"{r['Agua bruta (m³)']:,.2f} m³")
            st.caption('Neto = ha × mm × 10. Bruto = neto ÷ eficiencia decimal.')
            st.write('La lámina se introduce manualmente. El sistema no determina la necesidad hídrica ni activa equipos.')
    with tabs[1]:
        a,b=st.columns([1.1,1])
        with a,st.container(border=True):
            area=st.number_input('Superficie (ha)',min_value=.01,value=2.,key='calc_c_area')
            rendimiento=st.number_input('Rendimiento supuesto (t/ha)',min_value=0.,value=3.5,key='calc_c_rend')
        r=C.cosecha(area,rendimiento); escenarios.append({'Escenario':'Cosecha',**r})
        with b,st.container(border=True):
            st.metric('Producción del escenario',f"{r['Producción (t)']:,.2f} t")
            st.metric('Equivalente',f"{r['Producción (kg)']:,.0f} kg")
            st.caption('Producción = área × rendimiento supuesto.')
            st.write('Para una estimación basada en registros de entrenamiento, consulta el módulo 16.')
    with tabs[2]:
        a,b=st.columns([1.1,1])
        with a,st.container(border=True):
            area=st.number_input('Superficie (ha)',min_value=.01,value=2.,key='calc_cost_area')
            costo=st.number_input('Costo total considerado (S/)',min_value=0.,value=1500.,key='calc_cost_total')
        r=C.costos(area,costo); escenarios.append({'Escenario':'Costos',**r})
        with b,st.container(border=True):
            st.metric('Costo por hectárea',f"S/ {r['Costo por ha (S/)']:,.2f}")
            st.caption('Costo por hectárea = costo total ÷ superficie.')
            st.write('Incluye los conceptos que necesites comparar y utiliza la misma campaña y moneda.')
    st.divider()
    a,b=st.columns(2)
    a.download_button('Descargar escenarios PDF',crear_pdf('Escenarios de campo',escenarios,'SIMULACIÓN. Valores introducidos por el usuario; no mediciones ni registros de Supabase.'),'escenarios.pdf','application/pdf')
    b.download_button('Descargar escenarios JSON',json.dumps(escenarios,ensure_ascii=False,indent=2),'escenarios.json','application/json')

    if controlador:
        with st.container(border=True):
            st.subheader('Escenarios guardados en Supabase')
            if st.button('Guardar estos tres escenarios en mi cuenta',type='primary'):
                try:
                    controlador.guardar(escenarios)
                    st.success('Los tres escenarios fueron confirmados por Supabase.')
                except Exception as error: st.error('No se pudo guardar. Comprueba la actualización SQL 03 y tu sesión. '+str(error))
            if st.button('Consultar mis últimos 100 escenarios'):
                try: st.session_state['nova_escenarios']=controlador.listar()
                except Exception as error: st.error(str(error))
            for row in st.session_state.get('nova_escenarios',[]):
                with st.expander(str(row['tipo'])+' · '+str(row['creado_en'])):
                    st.write(row['datos'])
            st.caption('Son simulaciones almacenadas; no representan mediciones ni modifican los registros de riego o cosecha.')
