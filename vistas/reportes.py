"""Una sola vista previa para la fuente elegida: ejemplos o registros propios."""
import streamlit as st
from config.modulos import REPORTES
from vistas.tema import page_header

DEMO = 'Ejemplos guiados (DEMO)'
REAL = 'Mis registros de Supabase'


def controlador_ejemplos():
    from vistas.ejemplos import controladores
    from controladores.reportes import ControladorReportes
    from modelos.demostracion import AuditoriaDemostracion
    st.session_state.setdefault('reportes_demo_auditoria', AuditoriaDemostracion())
    return ControladorReportes(
        {n:c.modelo for n,c in controladores().items()},
        st.session_state['reportes_demo_auditoria'], 'demostracion')


def ver_ejemplos():
    st.session_state['reportes_fuente'] = DEMO


def mostrar(controlador):
    page_header('Centro de reportes', 'Ejemplos completos, detalle ordenado y descarga del documento que estás revisando.', '📄')
    st.caption('01 · Elige la fuente   /   02 · Selecciona el reporte   /   03 · Revisa y descarga')
    solo_demo = getattr(controlador, 'usuario', None) == 'demostracion'
    if solo_demo:
        fuente = DEMO
    else:
        fuente = st.radio('1. ¿Qué datos quieres ver?', [DEMO, REAL], horizontal=True, key='reportes_fuente')
    es_demo = fuente == DEMO
    if es_demo:
        st.info('EJEMPLOS DEMO · Datos ficticios para presentar y practicar. No se guardan en Supabase.')
        activo = controlador if solo_demo else controlador_ejemplos()
    else:
        st.info('DATOS REALES · Solo se muestran los registros visibles para tu cuenta de Supabase.')
        activo = controlador
    numero = st.selectbox('2. Reporte en orden académico', range(1, 11),
                         format_func=lambda n:f'{n:02d} · {REPORTES[n-1][0]}', key='reportes_documento')
    try:
        previa = activo.vista_previa(numero)
    except Exception as error:
        from servicios.errores import explicar
        st.error('No se pudo consultar esta fuente. ' + explicar(error)[0])
        st.button('Ver ejemplos completos', on_click=ver_ejemplos)
        return

    with st.container(border=True):
        st.subheader(f"{numero:02d} · {previa['titulo']}")
        st.write(f"**Fuente:** módulo {numero:02d} · {previa['origen']}.")
        st.write(previa['alcance'])
        st.caption('Se conserva el título y el mapeo académico del profesor. La fuente indicada determina qué información aparece.')

    resumen = previa['resumen']
    for col, titulo, valor in zip(st.columns(4),
            ['Fichas consultadas', 'Con asignación', 'Sin asignación', 'Filas del detalle'],
            [resumen['fichas'], resumen['con_asignacion'], resumen['sin_asignacion'], resumen['filas']]):
        col.metric(titulo, valor)

    with st.container(border=True):
        st.subheader('Vista previa del documento')
        st.caption(('EJEMPLO DEMO · ' if es_demo else 'TUS REGISTROS · ') +
                   'Orden por código y después por fecha de asignación, de la más antigua a la más reciente. Las fechas sin dato van al final.')
        if previa['filas']:
            st.dataframe(previa['filas'], hide_index=True, width='stretch',
                         column_config={'Descripción':st.column_config.TextColumn(width='large')},
                         alt='Detalle ordenado del reporte seleccionado')
            st.write('**Estados de las fichas**')
            st.dataframe([{'Estado':k, 'Fichas':v} for k,v in sorted(resumen['estados'].items())],
                         hide_index=True, width='stretch', alt='Cantidad de fichas por estado')
        else:
            st.info('Esta fuente aún no tiene fichas. Registra una en el módulo indicado para generar tu reporte real.')
            st.button('Ver ejemplos completos', on_click=ver_ejemplos)

    if es_demo and previa['filas']:
        with st.expander('Ejemplo explicado paso a paso', expanded=True):
            fila = previa['filas'][0]
            st.write(f"**1. Identifica la ficha:** {fila['Código']}.")
            st.write(f"**2. Lee la actividad:** {fila['Descripción']}.")
            st.write(f"**3. Comprueba su estado:** {fila['Estado']}. Es el valor registrado, no una evaluación automática.")
            st.write(f"**4. Revisa el vínculo:** {fila['Fecha de asignación']}. Esta fecha corresponde a la asignación al usuario.")
            st.write('**5. Descarga:** prepara el PDF de ejemplo; incluirá el resumen y todas las filas de esta vista previa.')

    with st.expander('Cómo interpretar las columnas y los totales'):
        st.write('**Código:** identifica la ficha. **Descripción:** indica la actividad. **Estado:** valor guardado. '
                 '**Fecha de asignación:** fecha del vínculo con el usuario, no de cosecha ni de medición.')
        st.write('Una ficha con varias asignaciones ocupa varias filas. El total de fichas y los estados cuentan cada ficha una vez.')
        st.write('**Sin asignación:** no hay vínculo. **Sin fecha:** existe el vínculo pero falta su fecha. **Sin registrar:** falta el dato.')
    with st.expander('Fuente académica y comprobación del archivo'):
        st.code(f'tbl_4_m{numero}_base + rel_4_m{numero}_entidad + tbl_4_m17_pdf_log', language='text')
        st.write('La vista previa no crea auditoría. Preparar un PDF real registra su auditoría en Supabase; la del ejemplo queda en memoria.')
        st.caption('La huella de datos identifica las filas. El comprobante SHA-256 identifica el archivo PDF terminado.')

    etiqueta = 'Preparar PDF de ejemplo' if es_demo else 'Preparar reporte'
    if st.button(etiqueta, type='primary', disabled=not previa['filas'], width='stretch'):
        try:
            st.session_state['reportes_archivo'] = (fuente, numero, activo.preparar(numero))
        except Exception as error:
            from servicios.errores import explicar
            st.error('No se pudo preparar el PDF. ' + explicar(error)[0])
    preparado = st.session_state.get('reportes_archivo')
    if preparado and preparado[:2] == (fuente, numero):
        datos = preparado[2]
        st.success('PDF de ejemplo listo para descargar.' if es_demo else 'PDF real preparado y auditado.')
        a,b = st.columns([2,1])
        nombre = ('ejemplo_DEMO' if es_demo else 'reporte') + f'_{numero:02d}'
        a.download_button('Descargar ejemplo DEMO PDF' if es_demo else 'Descargar PDF', datos['pdf'],
                          nombre+'.pdf', 'application/pdf', width='stretch')
        b.download_button('Comprobante SHA-256', datos['hash_archivo'], nombre+'.sha256', 'text/plain', width='stretch')
        st.caption('El archivo corresponde a los datos del momento en que pulsaste Preparar. Vuelve a prepararlo si cambiaste registros.')
    st.caption('Documento académico operativo; no sustituye certificados oficiales.')
