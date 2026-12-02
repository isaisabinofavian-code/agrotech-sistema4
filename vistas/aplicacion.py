import os
import base64
from importlib import import_module
import streamlit as st
from config.modulos import MODULOS, REPORTES
from servicios.contenedor import Sesion
from vistas.tema import render_visual_system,page_header

def secreto(nombre):
    try: return str(st.secrets.get(nombre,os.environ.get(nombre,""))).strip()
    except Exception: return os.environ.get(nombre,"").strip()

def navegar(destino):
    st.session_state["mvc_destino"]=destino

def iniciar():
    st.set_page_config(page_title="AGROTECH · MVC",page_icon="🌱",layout="wide")
    render_visual_system()
    url,clave=secreto("SUPABASE_URL"),secreto("SUPABASE_KEY")
    if not url or not clave:
        st.error("Configura SUPABASE_URL y SUPABASE_KEY en .streamlit/secrets.toml.")
        return
    if "mvc_sesion" not in st.session_state:
        try: st.session_state["mvc_sesion"]=Sesion(url,clave)
        except Exception as error:
            st.error(f"No se pudo iniciar la conexión: {error}"); return
    sesion=st.session_state["mvc_sesion"]
    if not st.session_state.get("mvc_usuario"):
        acceso(sesion.cuenta)
        return
    try: user,perfil=sesion.cuenta.verificar()
    except Exception as error:
        st.error(str(error))
        if st.button("Volver al acceso"):
            st.session_state.clear(); st.rerun()
        return
    controladores=sesion.controladores(user.id)
    if not st.session_state.get("mvc_diseno_cargado"):
        preferencias=(user.user_metadata or {}).get("agrotech_design",{})
        if isinstance(preferencias,dict):
            import re
            color=preferencias.get("visual_color","")
            if re.fullmatch(r"#[0-9a-fA-F]{6}",str(color)):
                st.session_state["visual_color"]=color
            st.session_state["visual_effects"]=bool(preferencias.get("visual_effects",True))
            st.session_state["farm_name"]=str(preferencias.get("farm_name","Mi centro agrícola"))[:100]
            from config.visual import PORTADAS
            p=preferencias.get('visual_portada','campo_realista')
            st.session_state['visual_portada']=p if p in PORTADAS else 'campo_realista'
        fav=(user.user_metadata or {}).get('agrotech_favoritos',[])
        st.session_state['modulos_favoritos']=[n for n in fav if type(n) is int and 1<=n<=20] if isinstance(fav,list) else []
        st.session_state["mvc_diseno_cargado"]=True
        st.rerun()
    from controladores.diseno import DEFAULTS,validar
    preferencias=(user.user_metadata or {}).get('agrotech_design',{})
    if 'visual_extra_cargado' not in st.session_state:
        try: extras=validar({k:v for k,v in preferencias.items() if k in DEFAULTS}) if isinstance(preferencias,dict) else DEFAULTS
        except ValueError: extras=DEFAULTS
        st.session_state.update(extras)
        st.session_state['visual_extra_cargado']=True
        st.rerun()
    from time import time
    if time()-st.session_state.get('visual_imagenes_hora',0)>230:
        for tipo in ('cover','logo'):
            ruta=st.session_state.get('visual_'+tipo+'_path')
            try: st.session_state['visual_'+tipo+'_url']=sesion.cuenta.imagen_diseno(ruta) if ruta else None
            except Exception: st.session_state['visual_'+tipo+'_url']=None
        st.session_state['visual_imagenes_hora']=time()
    if st.session_state.get("mvc_notice"):
        st.success(st.session_state.pop("mvc_notice"))
    with st.sidebar:
        if st.session_state.get('visual_logo_url'): st.image(st.session_state['visual_logo_url'],width=100,alt='Logotipo de tu finca')
        st.title("AGROTECH")
        st.caption("20 módulos · Arquitectura MVC")
        st.write((user.user_metadata or {}).get("full_name") or user.email)
        opciones=["Inicio","Agenda de campo","Mapa de parcelas","Calculadoras","Ejemplos para el profesor","Módulos","Centro de reportes","Mi perfil","Personalizar","Conexión y ayuda"]
        st.session_state.setdefault("mvc_destino","Inicio")
        for opcion in opciones:
            st.button(opcion,key="nav_"+opcion,on_click=navegar,args=(opcion,),type="primary" if st.session_state["mvc_destino"]==opcion else "secondary",width="stretch")
        if st.button("Cerrar sesión",width="stretch"):
            try: sesion.cuenta.salir()
            finally: st.session_state.clear()
            st.rerun()
    destino=st.session_state["mvc_destino"]
    demo=destino=="Ejemplos para el profesor"
    if st.session_state.get("mvc_demo_anterior",False)!=demo:
        conservar={"mvc_sesion","mvc_usuario","mvc_diseno_cargado","mvc_destino","demo_controladores","demo_modulo","visual_color","visual_effects","visual_portada","farm_name","modulos_favoritos","panel_datos","panel_hora"}
        conservar.update(k for k in st.session_state if k.startswith(('visual_','muestras_','favoritos_demo')))
        for k in list(st.session_state):
            if k not in conservar: del st.session_state[k]
    st.session_state["mvc_demo_anterior"]=demo
    if destino=="Inicio":
        from vistas.panel import mostrar
        mostrar(controladores,navegar,sesion.agenda,sesion.cuenta)
    elif destino=="Agenda de campo":
        from vistas.agenda import mostrar
        mostrar(sesion.agenda)
    elif destino=="Calculadoras":
        from vistas.calculadora import mostrar
        mostrar(sesion.escenarios)
    elif destino=="Mapa de parcelas":
        from vistas.especiales import mapa
        try: mapa(controladores[1],controladores[1].listar())
        except Exception as error: st.error(str(error))
    elif destino=="Ejemplos para el profesor":
        from vistas.demostracion import mostrar
        mostrar()
    elif destino=="Módulos":
        modulo=st.selectbox("Módulo",range(1,21),format_func=lambda n:f"{n:02d} · {MODULOS[n-1]}",key="mvc_modulo")
        import_module(f"vistas.m{modulo:02}").mostrar(controladores[modulo])
    elif destino=="Centro de reportes":
        reportes(sesion.reportes(user.id))
    elif destino=="Mi perfil":
        perfil_vista(sesion.cuenta,user)
    elif destino=="Personalizar":
        personalizar(sesion.cuenta)
    elif destino=="Conexión y ayuda":
        from vistas.estado import mostrar
        mostrar(sesion.estado)

def acceso(controlador):
    izquierda,centro=st.columns([1.25,1],gap="large")
    with izquierda:
        from vistas.panel import portada
        portada("Cultiva una visión más grande.","Tu territorio, tus datos y tu equipo en un espacio diseñado para avanzar.")
        st.caption("20 módulos conectados · Mediciones WGS84 · Reportes PDF")
    with centro:
        st.html('<div><span class="nova-eyebrow">TU CENTRO DE OPERACIONES</span><h1 class="nova-typing">Bienvenido a AGROTECH</h1><p class="nova-subtitle">Ingresa para organizar tu campo y conservar tu trabajo en Supabase.</p></div>')
        crear=st.toggle("Crear cuenta")
        with st.form("login_form"):
            correo=st.text_input("Correo electrónico",placeholder="tu.correo@ejemplo.com")
            clave=st.text_input("Contraseña",type="password",help="Al crear una cuenta utiliza al menos ocho caracteres.")
            entrar=st.form_submit_button("Crear cuenta" if crear else "Entrar",type="primary",width="stretch")
        st.caption("Si acabas de registrarte, confirma tu correo cuando Supabase lo solicite.")
        if entrar:
            try:
                with st.spinner("Verificando acceso…"):
                    resultado=controlador.acceso(correo,clave,crear)
            except Exception as error: st.error(str(error))
            else:
                if crear: st.success("Registro solicitado. Confirma tu correo si Supabase lo requiere.")
                else:
                    st.session_state["mvc_usuario"]=str(resultado.id)
                    st.session_state["mvc_notice"]="Bienvenido a tu espacio."
                    st.rerun()
    st.divider()
    cols=st.columns(3)
    for col,titulo,texto in zip(cols,['Tu campo en un mapa','Una operación organizada','Informes para compartir'],['Busca localidades, delimita parcelas y compara medidas.','Agenda tareas y consulta los 20 módulos de gestión agrícola.','Genera documentos PDF y recorre ejemplos ordenados para presentar.']):
        with col,st.container(border=True,key='acceso_tarjeta_'+str(titulo)):
            from vistas.imagenes import portada_archivo
            tema={'Tu campo en un mapa':'campo_realista','Una operación organizada':'equipo','Informes para compartir':'trazabilidad'}[titulo]
            st.image(str(portada_archivo(tema)),width='stretch',alt='Imagen ilustrativa: '+titulo)
            st.subheader(titulo)
            st.write(texto)
    st.caption('AGROTECH · Python y Supabase · Ingreso con tu cuenta personal')

def reportes(controlador):
    from vistas.reportes import mostrar
    mostrar(controlador)


def perfil_vista(controlador,user):
    page_header("Mi perfil","Completa tu identidad para trabajar y presentar tus actividades.","👤")
    metadata=user.user_metadata or {}
    izquierda,derecha=st.columns([1,1.7],gap='large')
    with izquierda,st.container(border=True):
        try:
            avatar=controlador.avatar_url(metadata)
            if avatar: st.image(avatar,width=128)
            else: st.header((metadata.get('full_name') or 'Mi perfil')[:1].upper())
        except Exception: st.caption('No se pudo cargar el avatar.')
        st.subheader(metadata.get('full_name') or 'Completa tu nombre')
        st.write(user.email)
        st.caption('Cuenta autenticada con Supabase')
        completados=sum(bool(metadata.get(k)) for k in ['full_name','agrotech_company','agrotech_location'])
        st.progress(completados/3)
        st.caption(f'Perfil: {completados} de 3 datos completados')
        st.divider()
        st.write('Una foto ayuda a identificar tu espacio de trabajo.')
        st.write('Los datos de perfil se conservan en tu cuenta. Cambiar el nombre no modifica tus permisos.')
    with derecha:
        with st.form("perfil"):
            st.subheader('Datos de presentación')
            nombre=st.text_input("Nombre completo",value=metadata.get("full_name",""))
            finca=st.text_input("Finca o empresa",value=metadata.get("agrotech_company",""))
            lugar=st.text_input("Localidad",value=metadata.get("agrotech_location",""))
            foto=st.file_uploader("Avatar JPG o PNG",type=["jpg","jpeg","png"],help='Máximo 5 MB. Se ajusta a una imagen cuadrada.')
            guardar=st.form_submit_button("Guardar perfil",type='primary',width='stretch')
        if guardar:
            try: controlador.perfil(nombre,finca,lugar,foto.getvalue() if foto else None)
            except Exception as error: st.error(str(error))
            else: st.session_state['mvc_notice']='Perfil actualizado.'; st.rerun()

def personalizar(controlador):
    from vistas.personalizacion import mostrar
    mostrar(controlador)
