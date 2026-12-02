from pathlib import Path
from datetime import datetime
from html import escape
import base64
import streamlit as st
from config.modulos import MODULOS,GUIAS
from controladores.panel import resumen

def portada(titulo,subtitulo):
    from vistas.imagenes import portada_archivo
    imagen=portada_archivo(st.session_state.get('visual_portada','campo_realista'))
    if imagen.exists():
        fondo='background-image:linear-gradient(90deg,#062b27ed,#062b2740),url(data:image/png;base64,'+base64.b64encode(imagen.read_bytes()).decode()+');'
    else: fondo='background:linear-gradient(120deg,#062b27,#387c55);'
    remoto=st.session_state.get('visual_cover_url')
    if isinstance(remoto,str) and remoto.startswith('https://'):
        fondo='background-image:linear-gradient(90deg,#062b27ed,#062b2740),url('+escape(remoto,quote=True)+');'
    st.html('<section class="agro-hero" style="'+fondo+'"><div class="agro-overline">AGROTECH · AGRICULTURA CON VISIÓN</div><h1>'+escape(titulo)+'</h1><p>'+escape(subtitulo)+'</p><span class="agro-badge">Territorio · Producción · Trazabilidad</span></section>')

def mostrar(controladores,navegar,agenda=None,cuenta=None,solo_demo=False):
    portada(st.session_state.get('farm_name','Mi centro agrícola'),'Todo el campo, conectado. Revisa tu operación y continúa donde lo dejaste.')
    st.html('<span class="estudio-chip">Tu centro de operaciones agrícolas</span>')
    modo=st.segmented_control('Datos del panel',['Ejemplos DEMO'] if solo_demo else ['Mis registros','Ejemplos DEMO'],default='Ejemplos DEMO' if solo_demo else 'Mis registros',key='home_mode')
    es_demo=modo=='Ejemplos DEMO'
    if es_demo:
        from vistas.ejemplos import controladores as muestras,agenda as agenda_muestra
        controladores=muestras();agenda=agenda_muestra()
        st.info('PANEL DEMO · Todos los indicadores y tareas de este panel son ejemplos ficticios. No se guardan en Supabase.')
    clave_datos='panel_datos_demo' if es_demo else 'panel_datos'
    clave_hora='panel_hora_demo' if es_demo else 'panel_hora'
    a,b,c=st.columns(3)
    if a.button('Abrir mapa de parcelas',width='stretch',type='primary'):
        navegar('Mapa de parcelas'); st.rerun()
    if b.button('Preparar un reporte',width='stretch'):
        navegar('Centro de reportes'); st.rerun()
    if c.button('Recorrido para el profesor',width='stretch'):
        navegar('Ejemplos para el profesor'); st.rerun()
    st.subheader('Tu operación de un vistazo')
    st.caption('Resumen de parcelas, cosechas e inventario visibles para tu cuenta. Pulsa actualizar después de modificar registros.')
    actualizar=st.button('Actualizar indicadores')
    if actualizar or clave_datos not in st.session_state:
        try:
            st.session_state[clave_datos]=resumen(controladores)
            st.session_state[clave_hora]=datetime.now().strftime('%H:%M:%S')
        except Exception as error: st.error(f'No se pudo actualizar: {error}')
    datos=st.session_state.get(clave_datos)
    if datos:
        cols=st.columns(4)
        for col,label,value in zip(cols,['Parcelas','Superficie registrada','Cosecha registrada','Fichas de inventario'],[datos['parcelas'],f"{datos['area']:,.2f} ha",f"{datos['toneladas']:,.2f} t",datos['inventario']]): col.metric(label,value)
        st.caption(f"Actualizado a las {st.session_state[clave_hora]} · Área con dato: {datos['areas_con_dato']} parcelas · Cosecha con dato: {datos['cosechas_con_dato']} registros. Los totales pueden reunir varias campañas.")
        principal,lateral=st.columns([1.5,1],gap='large')
        with principal,st.container(border=True):
            st.subheader('Actividad reciente')
            st.caption('Últimos registros por fecha en parcelas, cosechas e inventario.')
            if datos['recientes']: st.dataframe(datos['recientes'],hide_index=True,width='stretch')
            else:
                st.info('Aún no tienes registros reales. Esta muestra te ayuda a empezar:')
                from vistas.ejemplos import controladores as muestras
                ejemplos=muestras()
                for col,n,titulo in zip(st.columns(3),[1,8,12],['Parcela de muestra','Cosecha de muestra','Insumo de muestra']):
                    with col,st.container(border=True,key='paso_'+str(n)):
                        from vistas.imagenes import archivo
                        st.image(str(archivo(n)),width='stretch',alt=titulo)
                        st.markdown('**'+titulo+' · DEMO**')
                        st.caption(ejemplos[n].listar()[0]['descripcion'])
                def abrir_demo(): st.session_state['home_mode']='Ejemplos DEMO'
                st.button('Ver indicadores y actividad de ejemplo',on_click=abrir_demo,width='stretch')
            if datos['cultivos']:
                with st.expander('Distribución de las parcelas'):
                    st.dataframe(datos['cultivos'],hide_index=True,width='stretch')
            if datos['pendientes']:
                with st.expander(f"Completar información · {len(datos['pendientes'])} fichas"):
                    st.dataframe(datos['pendientes'],hide_index=True,width='stretch')
        with lateral,st.container(border=True):
            st.subheader('Tu plan de campo')
            if agenda:
                try:
                    tareas=agenda.resumen(agenda.listar())
                    st.metric('Tareas por realizar',tareas['activas'])
                    if tareas['vencidas']: st.warning(f"{tareas['vencidas']} tareas están vencidas.")
                    for t in tareas['proximas'][:3]:
                        st.write(t['fecha']+' · '+t['titulo'])
                    if not tareas['proximas']: st.write('Planifica la próxima visita, revisión de riego o actualización de inventario.')
                except Exception as error:
                    from servicios.errores import explicar
                    mensaje,codigo=explicar(error)
                    st.info(mensaje)
                    st.caption('Puedes revisar los pasos y descargar SQL 03 desde Conexión y ayuda.')
            if st.button('Abrir mi agenda',width='stretch'):
                navegar('Agenda de campo'); st.rerun()
            st.divider()
            st.caption('PRIMEROS PASOS')
            pasos=[('Registrar una parcela',datos['parcelas']>0),('Registrar una cosecha',datos['cosechas_con_dato']>0),('Registrar inventario',datos['inventario']>0)]
            st.progress(sum(ok for _,ok in pasos)/len(pasos))
            for titulo,ok in pasos: st.write(('✓ ' if ok else '○ ')+titulo)
    else: st.info('Actualiza los indicadores para consultar los datos actuales de Supabase.')
    with st.expander('Cómo trabajar en AGROTECH',expanded=True):
        cols=st.columns(3)
        for col,titulo,texto in zip(cols,['01 / Conoce tu territorio','02 / Organiza la operación','03 / Comparte resultados'],['Registra la parcela y mide su contorno en el mapa.','Programa tareas y registra sensores, riego, cosecha e insumos.','Revisa la calidad de los datos y descarga tus reportes.']):
            with col: st.markdown('**'+titulo+'**'); st.write(texto)
    st.subheader('Explora tus módulos')
    consulta=st.text_input('Buscar actividad',placeholder='Ejemplo: riego, suelo, cosecha…')
    categorias=['Todas']+sorted({g['category'] for g in GUIAS.values()})
    cat=st.selectbox('Área de trabajo',categorias)
    clave_favoritos='favoritos_demo' if es_demo else 'modulos_favoritos'
    favoritos=st.session_state.setdefault(clave_favoritos,[])
    solo=st.toggle('Solo mis favoritos')
    encontrados=[n for n in range(1,21) if consulta.casefold() in MODULOS[n-1].casefold() and (cat=='Todas' or GUIAS[n]['category']==cat) and (not solo or n in favoritos)]
    if not encontrados: st.info('No hay módulos con esos filtros.')
    columnas=st.session_state.get('visual_columns',3)
    for inicio in range(0,len(encontrados),columnas):
        for col,n in zip(st.columns(columnas),encontrados[inicio:inicio+columnas]):
            with col,st.container(border=True,key=f'module_card_{n}'):
                from vistas.imagenes import archivo
                st.image(str(archivo(n)),width='stretch',alt='Imagen ilustrativa de '+MODULOS[n-1])
                st.caption(f"{n:02d} / {GUIAS[n]['category'].upper()}")
                st.subheader(MODULOS[n-1])
                st.write(GUIAS[n]['summary'])
                if st.button('Abrir actividad',key=f'card_{n}',width='stretch'):
                    if es_demo:
                        st.session_state['demo_modulo']=n; navegar('Ejemplos para el profesor')
                    else: st.session_state['mvc_modulo']=n; navegar('Módulos')
                    st.rerun()
                if st.button('Quitar favorito' if n in favoritos else 'Guardar favorito',key=f'fav_{n}'):
                    nuevos=[x for x in favoritos if x!=n] if n in favoritos else favoritos+[n]
                    try:
                        if cuenta and not es_demo: cuenta.favoritos(nuevos)
                    except Exception as error: st.error('No se guardó el favorito: '+str(error))
                    else:
                        st.session_state[clave_favoritos]=nuevos
                        st.rerun()
    st.caption('Los favoritos DEMO son temporales.' if es_demo else 'Los favoritos se guardan en tu cuenta al usar el sistema real.')
