from html import escape
import streamlit as st
from controladores.diseno import DEFAULTS,OPCIONES
from config.visual import PORTADAS
from vistas.tema import page_header
from vistas.imagenes import portada_archivo

def aplicar(datos):
    st.session_state.update(datos)
    st.session_state.pop('visual_extra_cargado',None)
    st.session_state['visual_imagenes_hora']=0
    st.session_state['pref_revision']=st.session_state.get('pref_revision',0)+1
    st.session_state['mvc_notice']='Diseño guardado en tu cuenta.'
    st.rerun()

def mostrar(controlador):
    page_header('Personalizar','Elige tu identidad, composición y movimiento. Revisa la vista previa y guarda en tu cuenta.')
    st.caption('Los cambios de esta vista son una previsualización hasta pulsar Guardar diseño. No se modifican tus fichas.')
    revision=st.session_state.get('pref_revision',0)
    d={k:st.session_state.get(k,v) for k,v in DEFAULTS.items()}
    izquierda,derecha=st.columns([1.05,1],gap='large')
    with izquierda:
        identidad,aspecto,movimiento,imagenes=st.tabs(['Identidad','Apariencia','Movimiento','Mis imágenes'])
        with identidad:
            nombre=st.text_input('Nombre de tu finca',value=st.session_state.get('farm_name','Mi centro agrícola'),max_chars=100,key=f'pref_nombre_{revision}')
            paletas={'Actual':st.session_state.get('visual_color','#41d6af'),'Jade':'#41d6af','Océano':'#77bafa','Oro':'#dfbd77','Lavanda':'#b39af0','Terracota':'#dc9476','Bosque':'#137c66'}
            paleta=st.selectbox('Paleta sugerida',list(paletas),key=f'pref_paleta_{revision}')
            color=st.color_picker('Color principal',value=paletas[paleta],key=f'pref_color_{paleta}_{revision}')
            opciones=list(PORTADAS);actual=st.session_state.get('visual_portada','campo_realista')
            portada=st.selectbox('Portada del inicio',opciones,index=opciones.index(actual) if actual in opciones else 0,format_func=lambda k:PORTADAS[k],key=f'pref_portada_{revision}')
        with aspecto:
            for key,label in [('visual_font','Estilo de letra'),('visual_background','Ambiente del fondo'),('visual_density','Espaciado de los controles')]:
                vals=OPCIONES[key];d[key]=st.selectbox(label,vals,index=vals.index(d[key]),key=f'pref_{key}_{revision}')
            d['visual_size']=st.slider('Tamaño de letra base',14,20,d['visual_size'],key=f'pref_size_{revision}')
            d['visual_radius']=st.slider('Redondeado de tarjetas',8,28,d['visual_radius'],key=f'pref_radius_{revision}')
            d['visual_columns']=st.slider('Columnas de módulos en escritorio',2,4,d['visual_columns'],key=f'pref_cols_{revision}')
            d['visual_photo_height']=st.slider('Altura de imágenes en tarjetas',120,240,d['visual_photo_height'],key=f'pref_height_{revision}')
            d['visual_shadow']=st.toggle('Sombras en las tarjetas',d['visual_shadow'],key=f'pref_shadow_{revision}')
        with movimiento:
            anim=st.toggle('Animaciones',st.session_state.get('visual_effects',True),key=f'pref_anim_{revision}')
            velocidades=OPCIONES['visual_speed'];d['visual_speed']=st.selectbox('Velocidad de entrada',velocidades,index=velocidades.index(d['visual_speed']),key=f'pref_speed_{revision}')
            d['visual_hover']=st.toggle('Efectos al pasar el cursor',d['visual_hover'],key=f'pref_hover_{revision}')
            st.info('El sistema respeta la opción de movimiento reducido de tu dispositivo. No reproduce sonidos ni animaciones continuas.')
        with imagenes:
            st.caption('JPG o PNG, hasta 5 MB y 16 millones de píxeles. Se guardan en el almacenamiento privado de tu cuenta al guardar el diseño.')
            cover=st.file_uploader('Mi imagen de portada',type=['jpg','jpeg','png'],key=f'pref_cover_{revision}')
            logo=st.file_uploader('Mi logotipo',type=['jpg','jpeg','png'],key=f'pref_logo_{revision}')
            if st.checkbox('Volver a portada del catálogo',key=f'pref_clear_cover_{revision}'): d['visual_cover_path']=None
            if st.checkbox('Quitar mi logotipo del diseño',key=f'pref_clear_logo_{revision}'): d['visual_logo_path']=None
        a,b=st.columns(2)
        guardar=a.button('Guardar diseño',type='primary',width='stretch')
        restaurar=b.button('Restaurar diseño original',width='stretch')
        if guardar or restaurar:
            try:
                if restaurar: datos=controlador.diseno_ampliado('#41d6af','Mi centro agrícola',True,'campo_realista',DEFAULTS)
                else:
                    archivos={tipo:f.getvalue() for tipo,f in [('cover',cover),('logo',logo)] if f is not None}
                    datos=controlador.diseno_ampliado(color,nombre,anim,portada,d,archivos)
            except Exception as error: st.error('No se guardó el diseño: '+str(error))
            else: aplicar(datos)
        st.caption('Restaurar cambia las preferencias de diseño; conserva tus registros y no elimina archivos de Storage.')
    with derecha,st.container(border=True,key='preview_diseno'):
        st.subheader('Vista previa de identidad')
        foto=st.session_state.get('visual_cover_url') if d['visual_cover_path'] else None
        from controladores.diseno import preparar_imagen
        if cover is not None:
            try: foto=preparar_imagen(cover.getvalue(),'cover')
            except ValueError as error: st.error(str(error))
        st.image(foto or str(portada_archivo(portada)),width='stretch',alt='Vista previa de tu portada')
        if cover is not None and cover.size>5*1024*1024: st.error('La portada supera 5 MB.')
        if logo is not None:
            try: st.image(preparar_imagen(logo.getvalue(),'logo'),width=90,alt='Vista previa del logotipo')
            except ValueError as error: st.error(str(error))
        fonts={'Elegante':'Georgia,serif','Moderna':'Segoe UI,Arial,sans-serif','Clásica':'Cambria,Georgia,serif'}
        fondos={'Bosque':'#0e3436','Océano':'#102f48','Medianoche':'#20283f'}
        rgb=[int(color[i:i+2],16)/255 for i in (1,3,5)]
        ink='#07242b' if sum(v*w for v,w in zip(rgb,[.2126,.7152,.0722]))>.5 else '#ffffff'
        st.html(f'<section style="padding:24px;border-radius:{d["visual_radius"]}px;background:{fondos[d["visual_background"]]};font-size:{d["visual_size"]}px"><span class="nova-eyebrow">TU IDENTIDAD AGRÍCOLA</span><h2 style="font-family:{fonts[d["visual_font"]]}!important;color:#f0fff8">{escape(nombre or "Mi centro agrícola")}</h2><p>Tu campaña, tu equipo y tus decisiones en un solo lugar.</p><span style="display:inline-block;padding:9px 18px;border-radius:12px;background:{color};color:{ink}">Color de tus acciones</span></section>')
        st.caption('Las imágenes del catálogo son ilustrativas. Las tuyas se muestran únicamente en tu espacio de usuario.')
        st.write(f"Composición: {d['visual_columns']} columnas · {d['visual_density']} · Letra {d['visual_font']}")
        st.write('Efectos: '+('activados' if anim else 'desactivados')+' · '+d['visual_speed'])
