"""Vista CRUD compartida: solicita acciones al controlador, nunca consulta tablas."""
import uuid
from datetime import date
import pandas as pd
import streamlit as st
from config.modulos import MODULOS, CAMPOS, NUMERICOS, GUIAS
from controladores.base import ESTADOS
from servicios.pdf import crear_pdf
from vistas.tema import page_header

DERIVADOS = {8: {"rendimiento_t_ha"}, 12: {"stock"}, 20: {"eficiencia_kg_m3"}}

def presentar(filas, modulo):
    salida=[]
    for registro in filas:
        row={"Código":registro.get("codigo"),"Descripción":registro.get("descripcion"),
             "Estado":registro.get("estatus_id"),"Fecha":registro.get("fecha")}
        data=registro.get("datos") or {}
        row.update({campo.replace("_"," ").capitalize():data.get(campo,"Sin registrar") for campo in CAMPOS[modulo]})
        salida.append(row)
    return salida

def campos(modulo, datos, clave):
    valores=dict(datos or {})
    columnas=st.columns(2)
    for indice,campo in enumerate(CAMPOS[modulo]):
        if campo in DERIVADOS.get(modulo,set()):
            continue
        with columnas[indice%2]:
            etiqueta=campo.replace("_"," ").capitalize()
            valor=valores.get(campo)
            if campo in NUMERICOS:
                try: valor=float(valor) if valor not in (None,"") else None
                except (ValueError,TypeError): valor=None
                valores[campo]=st.number_input(etiqueta,value=valor,step=1.0,key=clave+campo)
            elif campo.startswith("fecha") or campo=="fecha":
                try: valor=date.fromisoformat(str(valor)[:10])
                except (ValueError,TypeError): valor=None
                seleccionado=st.date_input(etiqueta,value=valor,key=clave+campo)
                valores[campo]=seleccionado.isoformat() if seleccionado else None
            else:
                valores[campo]=st.text_input(etiqueta,value=str(valor or ""),key=clave+campo)
    return valores

def mensaje_guardado(texto):
    st.session_state["mvc_notice"]=texto
    st.rerun()

def formulario(controlador, modulo, registro=None):
    rid=str(registro["id"]) if registro else "nuevo"
    registro=registro or {}
    with st.form(f"form_{modulo}_{rid}"):
        a,b=st.columns(2)
        codigo=a.text_input("Código",value=registro.get("codigo") or f"M{modulo:02}-{uuid.uuid4().hex[:8].upper()}")
        descripcion=b.text_input("Descripción",value=registro.get("descripcion") or "")
        actual=registro.get("estatus_id","Activo")
        estado=a.selectbox("Estado",ESTADOS,index=ESTADOS.index(actual) if actual in ESTADOS else 0)
        try: fecha=date.fromisoformat(str(registro.get("fecha"))[:10])
        except (ValueError,TypeError): fecha=date.today()
        fecha=b.date_input("Fecha del registro",value=fecha)
        st.caption("Obligatorios: "+", ".join(x.replace("_"," ") for x in controlador.obligatorios))
        datos=campos(modulo,registro.get("datos"),f"{modulo}_{rid}_")
        enviar=st.form_submit_button("Guardar registro",type="primary")
    if enviar:
        try:
            if registro:
                controlador.editar(registro["id"],codigo,descripcion,estado,fecha,datos)
            else:
                controlador.crear(codigo,descripcion,estado,fecha,datos)
        except Exception as error:
            st.error(str(error))
        else:
            mensaje_guardado("Registro guardado.")

def mostrar_modulo(controlador, modulo):
    from vistas.imagenes import modulo as banner_modulo
    banner_modulo(modulo)
    try: registros=controlador.listar()
    except Exception as error:
        st.error(f"No se pudo cargar este módulo: {error}")
        return
    propios=[r for r in registros if str(r.get("creado_por"))==str(controlador.usuario)]
    a,b=st.columns(2)
    a.metric("Registros visibles",len(registros))
    b.metric("Registros propios",len(propios))
    tabs=st.tabs(["Panorama","Registros","Nuevo","Editar / eliminar","Configuración","Asignaciones","Herramientas"])
    with tabs[0]:
        from vistas.analitica import mostrar
        mostrar(registros,modulo)
    with tabs[1]:
        busqueda=st.text_input("Buscar",key=f"search_{modulo}")
        a,b=st.columns(2)
        estado=a.selectbox("Filtrar estado",["Todos"]+list(ESTADOS),key=f"filtro_estado_{modulo}")
        orden=b.selectbox("Orden de lectura",["Código A–Z","Más recientes","Más antiguos"],key=f"orden_{modulo}")
        seleccion=[r for r in registros if busqueda.casefold() in (str(r.get("codigo",""))+" "+str(r.get("descripcion",""))).casefold()]
        if estado!="Todos": seleccion=[r for r in seleccion if r.get("estatus_id")==estado]
        seleccion.sort(key=lambda r:str(r.get("codigo","")).casefold() if orden=="Código A–Z" else str(r.get("fecha","")),reverse=orden=="Más recientes")
        st.caption(f"{len(seleccion)} registros · La exportación conserva este filtro y este orden.")
        filas=presentar(seleccion,modulo)
        if filas: st.dataframe(pd.DataFrame(filas),hide_index=True,width="stretch")
        else: st.info("No hay registros para esta búsqueda.")
        a,b=st.columns(2)
        a.download_button("Descargar PDF",crear_pdf(MODULOS[modulo-1],filas),f"modulo_{modulo}.pdf","application/pdf")
        b.download_button("Descargar CSV",pd.DataFrame(filas).to_csv(index=False).encode("utf-8-sig"),f"modulo_{modulo}.csv","text/csv")
    with tabs[2]:
        formulario(controlador,modulo)
    with tabs[3]:
        if propios:
            elegido=st.selectbox("Registro propio",propios,format_func=lambda r:r["codigo"]+" · "+r["descripcion"],key=f"edit_{modulo}")
            formulario(controlador,modulo,elegido)
            confirma=st.checkbox("Confirmo la eliminación",key=f"delete_{elegido['id']}")
            if st.button("Eliminar registro",disabled=not confirma,key=f"del_btn_{modulo}"):
                try: controlador.eliminar(elegido["id"],confirma)
                except Exception as error: st.error(str(error))
                else: mensaje_guardado("Registro eliminado.")
        else: st.info("Crea un registro propio para editarlo.")
    with tabs[4]:
        mostrar_configuracion(controlador,modulo,propios)
    with tabs[5]:
        mostrar_asignaciones(controlador,modulo,propios)
    with tabs[6]:
        from vistas.especiales import herramientas
        herramientas(controlador,modulo,registros)

def mostrar_configuracion(controlador,modulo,propios):
    try: configuraciones=controlador.listar("config")
    except Exception as error:
        st.error(str(error)); return
    st.dataframe(pd.DataFrame(configuraciones),hide_index=True,width="stretch")
    if not propios:
        st.info("Crea una ficha propia para vincular parámetros.")
        return
    mis=[c for c in configuraciones if str(c.get("creado_por"))==str(controlador.usuario)]
    opcion=st.selectbox("Parámetro",["Nuevo"]+[r["id"] for r in mis],key=f"config_sel_{modulo}")
    actual=next((r for r in mis if r["id"]==opcion),{})
    with st.form(f"config_form_{modulo}_{opcion}"):
        ids=[r["id"] for r in propios]
        id_actual=actual.get(f"m{modulo}_id")
        elegido=st.selectbox("Ficha",ids,index=ids.index(id_actual) if id_actual in ids else 0,format_func=lambda x:next(r["codigo"] for r in propios if r["id"]==x))
        parametro=st.text_input("Parámetro",value=actual.get("parametro",""))
        valor=st.text_input("Valor",value=str(actual.get("valor","")))
        version=st.number_input("Versión",min_value=1,value=int(actual.get("version",1)))
        guardar=st.form_submit_button("Guardar configuración")
    if guardar:
        try: controlador.configurar(elegido,parametro,valor,version,actual.get("id"))
        except Exception as error: st.error(str(error))
        else: mensaje_guardado("Configuración guardada.")
    if actual:
        confirma=st.checkbox("Eliminar este parámetro",key=f"del_config_{actual['id']}")
        if st.button("Confirmar eliminación de parámetro",disabled=not confirma):
            try: controlador.eliminar(actual["id"],confirma,"config")
            except Exception as error: st.error(str(error))
            else: mensaje_guardado("Parámetro eliminado.")

def mostrar_asignaciones(controlador,modulo,propios):
    try: relaciones=controlador.listar("rel")
    except Exception as error:
        st.error(str(error)); return
    st.dataframe(pd.DataFrame(relaciones),hide_index=True,width="stretch")
    if propios:
        registro=st.selectbox("Ficha que deseas asignarte",propios,format_func=lambda r:r["codigo"],key=f"assign_{modulo}")
        if st.button("Asignarme la ficha",key=f"assign_btn_{modulo}"):
            try: controlador.asignar(registro["id"])
            except Exception as error: st.error(str(error))
            else: mensaje_guardado("Asignación creada.")
    mis=[r for r in relaciones if str(r.get("creado_por"))==str(controlador.usuario)]
    if mis:
        relacion=st.selectbox("Mi asignación",mis,format_func=lambda r:str(r["id"]),key=f"rel_{modulo}")
        estado=st.selectbox("Estado de asignación",ESTADOS,key=f"rel_estado_{modulo}")
        if st.button("Actualizar asignación",key=f"rel_up_{modulo}"):
            try: controlador.estado_asignacion(relacion["id"],estado)
            except Exception as error: st.error(str(error))
            else: mensaje_guardado("Asignación actualizada.")
        confirma=st.checkbox("Eliminar asignación",key=f"rel_del_{relacion['id']}")
        if st.button("Confirmar eliminación de asignación",disabled=not confirma):
            try: controlador.eliminar(relacion["id"],confirma,"rel")
            except Exception as error: st.error(str(error))
            else: mensaje_guardado("Asignación eliminada.")
