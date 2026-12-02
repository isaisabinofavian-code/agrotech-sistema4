from datetime import date
import pandas as pd
import streamlit as st
from config.modulos import MODULOS
from servicios.pdf import crear_pdf
from vistas.tema import page_header
from servicios.errores import explicar

def mostrar(controlador,solo_demo=False):
    page_header('Agenda de campo','Organiza el trabajo de tu cuenta por fecha, prioridad y módulo.','◷')
    demo=True if solo_demo else st.toggle('Practicar con agenda DEMO',key='agenda_practica')
    if demo:
        from vistas.ejemplos import agenda
        controlador=agenda()
        st.info('AGENDA DEMO · Las tareas y los cambios de esta pantalla son ficticios y permanecen solo en esta sesión.')
    try: tareas=controlador.listar()
    except Exception as error:
        mensaje,codigo=explicar(error)
        st.warning(mensaje)
        from vistas.ayuda_base import sql_agenda
        if codigo=='TABLA_FALTANTE': sql_agenda('agenda')
        else: st.write('Abre Conexión y ayuda para comprobar sesión, perfil y tablas. Reintenta después de revisar la conexión.')
        if st.button('Volver a consultar la agenda'): st.rerun()
        st.subheader('Puedes practicar mientras configuras tu agenda')
        from vistas.ejemplos import agenda
        st.dataframe([{'Actividad':t['titulo'],'Fecha':t['fecha'],'Prioridad':t['prioridad']} for t in agenda().listar()],hide_index=True,width='stretch')
        def abrir_practica(): st.session_state['agenda_practica']=True
        st.button('Abrir agenda de ejemplo',on_click=abrir_practica,type='primary')
        st.caption('No se han guardado tareas reales ni se ha sustituido tu agenda por estos ejemplos.')
        return
    resumen=controlador.resumen(tareas)
    columnas=st.columns(3)
    for col,k,label in zip(columnas,['activas','vencidas','completadas'],['Por realizar','Vencidas','Completadas']): col.metric(label,resumen[k])
    with st.expander('Recuperar mi agenda de la versión anterior'):
        st.caption('Importa las tareas que guardaste antes en tu cuenta. Repetir la importación no reemplaza los estados ya migrados.')
        if st.button('Importar mi agenda anterior',disabled=demo):
            try:
                resultado=controlador.importar_anteriores()
                st.session_state['mvc_notice']=f"Importadas: {resultado['importadas']}. Omitidas por datos inválidos: {resultado['omitidas']}. Las existentes se conservan."
                st.rerun()
            except Exception as error: st.error(explicar(error)[0])
    izquierda,derecha=st.columns([1,1.35],gap='large')
    with izquierda,st.container(border=True):
        st.subheader('Programar una tarea')
        with st.form('agenda_nueva',clear_on_submit=True):
            titulo=st.text_input('Actividad',max_chars=100,placeholder='Ejemplo: revisar el sistema de goteo')
            fecha=st.date_input('Fecha prevista',value=date.today())
            modulo=st.selectbox('Módulo relacionado',range(1,21),format_func=lambda n:f'{n:02d} · {MODULOS[n-1]}')
            prioridad=st.selectbox('Prioridad',controlador.PRIORIDADES,index=1)
            nota=st.text_area('Indicaciones',max_chars=300)
            guardar=st.form_submit_button('Guardar solo en DEMO' if demo else 'Guardar en mi cuenta',type='primary',width='stretch')
        if guardar:
            try: controlador.agregar(titulo,fecha,modulo,prioridad,nota)
            except Exception as error: st.error(explicar(error)[0])
            else: st.session_state['mvc_notice']='Tarea de práctica guardada solo en esta sesión.' if demo else 'Tarea guardada en tu cuenta.'; st.rerun()
        st.caption('Modo DEMO: sin escrituras en Supabase.' if demo else 'Las tareas se guardan por separado en Supabase y pertenecen a tu cuenta.')
    with derecha,st.container(border=True):
        st.subheader('Plan de trabajo')
        estado=st.selectbox('Mostrar tareas',['Todas']+list(controlador.ESTADOS))
        filas=[t for t in tareas if estado=='Todas' or t.get('estado')==estado]
        filas=sorted(filas,key=lambda t:t.get('fecha',''))
        visibles=[{'Actividad':t['titulo'],'Fecha':t['fecha'],'Módulo':MODULOS[t['modulo']-1],
                   'Prioridad':t['prioridad'],'Estado':t['estado'],'Nota':t.get('nota','')} for t in filas]
        if visibles: st.dataframe(visibles,hide_index=True,width='stretch')
        else:
            st.info('Tu próxima campaña empieza con una tarea. Programa una revisión, un registro o una visita de campo.')
            st.write('Sugerencias para planificar: inspección de parcelas, lectura de sensores y revisión del inventario.')
        if filas:
            elegida=st.selectbox('Actualizar tarea',filas,format_func=lambda t:t['fecha']+' · '+t['titulo'])
            nuevo=st.selectbox('Nuevo estado',controlador.ESTADOS,index=controlador.ESTADOS.index(elegida['estado']))
            if st.button('Aplicar estado'):
                try: controlador.cambiar_estado(elegida['id'],nuevo)
                except Exception as error: st.error(explicar(error)[0])
                else: st.rerun()
        a,b=st.columns(2)
        a.download_button('Agenda PDF',crear_pdf('Agenda de campo',visibles,'DEMOSTRACIÓN. Datos ficticios en memoria.' if demo else 'Tareas de la cuenta autenticada.'), 'agenda.pdf','application/pdf')
        b.download_button('Agenda CSV',pd.DataFrame(visibles).to_csv(index=False).encode('utf-8-sig'),'agenda.csv','text/csv')
        st.caption('Las tareas archivadas se conservan y se pueden restaurar cambiando su estado. La agenda no envía notificaciones automáticas.')
