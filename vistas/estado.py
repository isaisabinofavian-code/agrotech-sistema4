from pathlib import Path
from datetime import datetime,timezone,timedelta
import json
import streamlit as st
from vistas.tema import page_header
from vistas.ayuda_base import sql_agenda

PREGUNTAS=[
('No aparecen mis registros','Comprueba que ingresaste con la misma cuenta que creó las fichas. Pulsa Actualizar indicadores en Inicio y revisa los filtros del módulo. Una lista vacía no demuestra un error de conexión: puede que tu cuenta no tenga registros visibles.'),
('Qué significa DEMO','Son datos ficticios en memoria, separados de Supabase. Las muestras permiten explorar gráficos, tareas y reportes. No se guardan ni se mezclan con tus registros reales.'),
('La agenda o los escenarios no abren','Si falta agro_tareas o agro_escenarios, ejecuta SQL 03 desde SQL Editor. Si las tablas existen, revisa sesión, perfil activo y permisos. No desactives RLS para intentar arreglarlo.'),
('Por qué un reporte está vacío','El informe usa el módulo indicado como fuente. Registra una ficha propia allí o abre el ejemplo DEMO del documento. Preparar reporte real se habilita cuando hay filas.'),
('Cómo guardar imágenes del diseño','En Personalizar > Mis imágenes selecciona JPG/PNG de hasta 5 MB. Guarda el diseño. Se necesita el bucket privado agrotech-avatares y las políticas del SQL principal. El diagnóstico de lectura no garantiza permisos para subir.'),
('Dónde están mis datos','Las fichas, configuraciones y asignaciones están en las tablas por módulo. Agenda usa agro_tareas y escenarios agro_escenarios. El perfil, favoritos y diseño se conservan en tu usuario de Supabase; las imágenes están en Storage.'),
('Necesito Internet','Para iniciar sesión, gestionar registros de Supabase, cargar mapas y consultar clima sí. Las fotografías del catálogo están dentro de la carpeta. EJEMPLOS.cmd abre una demostración separada sin credenciales, con datos ficticios.'),
('Qué incluye el diagnóstico descargado','Solo el momento de la comprobación y los estados de tablas y componentes. No contiene claves, contraseñas, correo, identificadores de usuario ni fichas agrícolas.'),
]

def mostrar(modelo):
    page_header('Conexión y ayuda','Comprueba el estado, encuentra una solución y consulta las guías del sistema.')
    diagnostico,configuracion,faq,manuales=st.tabs(['Diagnóstico','Configurar','Preguntas frecuentes','Manuales'])
    with diagnostico:
        st.write('La comprobación solo consulta datos mínimos; no crea tablas ni modifica registros.')
        if st.button('Comprobar conexión, tablas e imágenes',type='primary'):
            with st.spinner('Revisando tu sesión y las tablas…'):
                try:
                    tablas=modelo.comprobar();componentes=modelo.componentes()
                    st.session_state['diagnostico_seguro']={'momento':datetime.now(timezone(timedelta(hours=-5))).strftime('%d/%m/%Y %H:%M:%S UTC-5'),'tablas':tablas,'componentes':componentes}
                except Exception:
                    st.error('No se pudo completar el diagnóstico. Comprueba Internet y tu sesión; no se cambiaron datos.')
        resultado=st.session_state.get('diagnostico_seguro')
        if resultado:
            st.caption('Última comprobación: '+resultado['momento'])
            tablas=resultado['tablas'];faltan=[r for r in tablas if r['Estado']=='Revisar']
            a,b=st.columns(2);a.metric('Tablas consultables',len(tablas)-len(faltan));b.metric('Tablas por revisar',len(faltan))
            st.dataframe(resultado['componentes'],hide_index=True,width='stretch')
            if faltan:
                st.warning('Hay componentes por revisar. Consulta las soluciones de cada fila y la pestaña Configurar.')
                st.dataframe(faltan,hide_index=True,width='stretch')
            else: st.success('Se pudieron consultar todas las tablas esperadas.')
            with st.expander('Ver todas las tablas'): st.dataframe(tablas,hide_index=True,width='stretch')
            st.download_button('Descargar diagnóstico sin datos privados',json.dumps(resultado,ensure_ascii=False,indent=2),'diagnostico_agrotech.json','application/json')
            st.caption('Una consulta correcta no prueba escritura. Verifica el guardado creando una ficha propia y volviendo a consultarla.')
        else:
            st.info('Todavía no hay una comprobación en esta sesión. Pulsa el botón para ver un diagnóstico actualizado.')
            for col,titulo,texto in zip(st.columns(3),['Sesión','Tablas','Imágenes'],['Comprueba tu acceso y perfil activo.','Consulta las 64 tablas previstas.','Comprueba lectura de tu carpeta privada.']):
                with col,st.container(border=True): st.subheader(titulo);st.write(texto)
    with configuracion:
        sql_agenda('ayuda')
        with st.expander('Mi base de datos es nueva'):
            st.write('En una base nueva instala primero 01_instalacion_limpia.sql y después 03_agenda_y_escenarios.sql. La base principal contiene 62 tablas; la ampliación agrega dos.')
            st.caption('No repitas la instalación limpia en una base que ya tiene tus registros. Para una base antigua, consulta 00_diagnostico y 02_actualizacion_compatible.')
        st.subheader('Ubicación de la conexión')
        st.code('.streamlit/secrets.toml\nSUPABASE_URL = "https://TU_PROYECTO.supabase.co"\nSUPABASE_KEY = "TU_CLAVE_PUBLICA"',language='toml')
        st.caption('Usa la URL base, sin /rest/v1/. La carpeta ya incluye tu conexión actual. No pongas claves administrativas en el código.')
        st.subheader('Guía rápida')
        st.write('1. Ejecuta INICIAR.cmd. 2. Inicia sesión. 3. Comprueba la conexión. 4. Crea una ficha. 5. Actualiza y verifica que reaparece.')
    with faq:
        consulta=st.text_input('Buscar ayuda',placeholder='Ejemplo: agenda, imágenes, reportes…')
        encontradas=[(p,r) for p,r in PREGUNTAS if consulta.casefold() in (p+' '+r).casefold()]
        if not encontradas: st.info('No hay coincidencias. Prueba con otro término o revisa Diagnóstico.')
        for titulo,respuesta in encontradas:
            with st.expander(titulo): st.write(respuesta)
    with manuales:
        root=Path(__file__).resolve().parents[1]
        st.subheader('Manuales y actualizaciones')
        archivos=[('Manual PDF','MANUAL_DE_USUARIO_AGROTECH.pdf','application/pdf'),('Manual Word','MANUAL_DE_USUARIO_AGROTECH.docx','application/vnd.openxmlformats-officedocument.wordprocessingml.document'),('Guía actual de esta edición','GUIA_EDICION_ESTUDIO.txt','text/plain'),('Cómo leer los reportes','COMO_LEER_LOS_REPORTES.txt','text/plain'),('Actualización NOVA','ACTUALIZACION_NOVA.txt','text/plain'),('Actualización visual PLUS','ACTUALIZACION_PLUS.txt','text/plain')]
        for etiqueta,nombre,mime in archivos:
            f=root/'manuales'/nombre
            if f.exists(): st.download_button(etiqueta,f.read_bytes(),nombre,mime,key='manual_'+nombre)
        st.caption('Lee primero la guía actual: actualiza las capturas e instrucciones de versiones anteriores del PDF y Word.')
