import json
import streamlit as st
from servicios.pdf import crear_pdf

def herramientas(controlador, modulo, registros):
    if modulo==1:
        mapa(controlador,registros)
    elif modulo==2:
        st.subheader("Recepción de telemetría")
        st.caption("Entrada JSON de un sensor o archivo exportado. No hay conexión física automática.")
        archivo=st.file_uploader("Lectura JSON",type=["json"],key="sensor_json")
        if archivo and st.button("Validar y guardar lectura"):
            try:
                controlador.recibir_lectura(json.loads(archivo.getvalue()))
                st.success("Lectura registrada. Actualiza la pestaña Registros.")
            except Exception as error: st.error(str(error))
        st.json({"sensor":"S-01","parcela":"P-01","temperatura_c":25,"humedad_pct":40,"fecha_lectura":"2026-11-17"})
    elif modulo==3:
        st.subheader("Regla automática de riego")
        a,b=st.columns(2)
        humedad=a.number_input("Humedad actual (%)",0.,100.,30.)
        umbral=b.number_input("Umbral de activación (%)",1.,100.,35.)
        agua=a.number_input("Volumen programado (m³)",min_value=.1,value=10.)
        duracion=b.number_input("Duración programada (min)",min_value=.1,value=20.)
        if st.button("Evaluar regla"):
            try: st.json(controlador.evaluar_riego(humedad,umbral,agua,duracion))
            except Exception as error: st.error(str(error))
        st.caption("La regla calcula la orden. No activa válvulas ni bombas sin un adaptador de hardware.")
    elif modulo==16:
        inteligencia(controlador)
    elif modulo in (18,19):
        etiquetas(controlador,registros,modulo)
    elif modulo==17:
        st.info("Abre Centro de reportes en el menú para generar los diez documentos oficiales de la actividad.")
    else:
        st.info("Los registros, configuración, asignaciones y exportaciones de este módulo se administran en sus pestañas.")
        if modulo in (8,12,14,20):
            st.caption("El controlador calcula automáticamente los indicadores al guardar una ficha válida.")

def inteligencia(controlador):
    st.subheader("Modelo supervisado de rendimiento")
    cultivo=st.text_input("Cultivo para entrenar",key="cultivo_ia")
    if st.button("Entrenar y validar temporalmente"):
        try:
            st.session_state["mvc_modelo_ia"]=controlador.entrenar(cultivo)
            st.success("Entrenamiento y validación terminados.")
        except Exception as error: st.error(str(error))
    modelo=st.session_state.get("mvc_modelo_ia")
    if modelo:
        st.write("Cultivo del modelo:",modelo["cultivo"])
        a,b=st.columns(2)
        a.metric("MAE validación (t/ha)",round(modelo["mae_validacion"],3))
        b.metric("MAE del promedio base",round(modelo["mae_promedio"],3))
        if modelo["mae_validacion"]>=modelo["mae_promedio"]:
            st.warning("El modelo no mejora al promedio de entrenamiento en esta validación.")
        st.caption(f"Entrenamiento: {modelo['entrenamiento']} · Validación: {modelo['validacion']} · Corte: {modelo['corte_temporal']}")
        with st.form("ia_pred"):
            area=st.number_input("Superficie a predecir (ha)",min_value=.1,value=2.)
            lluvia=st.number_input("Lluvia del periodo (mm)",min_value=0.,value=20.)
            temperatura=st.number_input("Temperatura media (°C)",value=25.)
            predecir=st.form_submit_button("Predecir")
        if predecir:
            try:
                resultado=controlador.predecir(modelo,area,lluvia,temperatura)
                st.metric("Rendimiento estimado",f"{resultado['rendimiento_t_ha']:.2f} t/ha")
                st.metric("Producción estimada",f"{resultado['toneladas']:.2f} t")
                if resultado["fuera_rango"]: st.warning("Entradas fuera del rango observado: extrapolación.")
                st.download_button("Predicción PDF",crear_pdf("Predicción de rendimiento",[resultado],f"Cultivo: {modelo['cultivo']} · MAE: {modelo['mae_validacion']:.3f} t/ha"),"prediccion.pdf","application/pdf")
            except Exception as error: st.error(str(error))
        st.download_button("Ficha del modelo JSON",json.dumps(modelo,ensure_ascii=False,indent=2),"modelo_rendimiento.json","application/json")
    st.caption("Regresión ridge con validación por fechas. Requiere datos reales comparables; no garantiza precisión agronómica.")

def etiquetas(controlador,registros,modulo):
    st.subheader("Etiqueta imprimible")
    if not registros:
        st.info("Registra un bin o lote para generar su etiqueta.")
        return
    elegido=st.selectbox("Registro para etiquetar",registros,format_func=lambda r:r["codigo"],key=f"etiqueta_{modulo}")
    formato=st.radio("Tamaño",["100 × 150 mm","80 × 120 mm"],horizontal=True,key=f"tam_{modulo}")
    if st.button("Preparar etiqueta",key=f"label_{modulo}"):
        try:
            ancho,alto=(100,150) if formato.startswith("100") else (80,120)
            st.session_state[f"label_result_{modulo}"]=(elegido["id"],formato,controlador.generar_etiqueta(elegido["id"],ancho,alto))
        except Exception as error: st.error(str(error))
    resultado=st.session_state.get(f"label_result_{modulo}")
    if resultado and resultado[:2]==(elegido["id"],formato):
        data=resultado[2]
        st.image(data["png"],width=230)
        st.write(data["datos"])
        st.download_button("PNG",data["png"],"etiqueta.png","image/png",key=f"png_{modulo}")
        st.download_button("PDF",data["pdf"],"etiqueta.pdf","application/pdf",key=f"pdf_{modulo}")
        if modulo==18:
            st.download_button("ZPL · 100 × 150 mm / 203 dpi",data["zpl"],"bin.zpl","text/plain")
        st.caption("Imprime el PDF al 100%. ZPL requiere impresora compatible; el archivo no se envía automáticamente.")

def mapa(controlador,registros):
    import folium
    from folium.plugins import Draw,Fullscreen,MeasureControl
    from streamlit_folium import st_folium
    from servicios.geografia import buscar_lugar,medir_geometria
    st.subheader("Centro geoespacial")
    st.caption("Satélite · Calles · Relieve / Busca, dibuja, importa y compara tus parcelas.")
    comparacion=controlador.comparar_parcelas(registros)
    with st.expander("Comparar parcelas y revisar contornos"):
        if comparacion['filas']:
            st.dataframe(comparacion['filas'],hide_index=True,width="stretch")
            st.download_button("Comparación PDF",crear_pdf("Comparación de parcelas",comparacion['filas'],"Geometría WGS84. Mediciones aproximadas."),"comparacion_parcelas.pdf","application/pdf")
        else: st.info("Al dibujar o importar contornos podrás comparar las superficies y los perímetros aquí.")
        if comparacion['pendientes']:
            st.caption("Parcelas que necesitan revisión")
            st.dataframe(comparacion['pendientes'],hide_index=True,width="stretch")
    from servicios.cartografia import construir
    capa=st.radio("Vista del mapa",["Satélite","Calles","Relieve"],horizontal=True,key="mapa_capa")
    with st.expander("Importar parcelas GeoJSON"):
        from pathlib import Path
        ejemplo=Path(__file__).resolve().parents[1]/"ejemplos"/"parcelas_demo.geojson"
        if ejemplo.exists(): st.download_button("Descargar archivo de práctica",ejemplo.read_bytes(),"parcelas_demo.geojson","application/geo+json")
        archivo=st.file_uploader("Polígonos WGS84 · máximo 2 MB",type=["json","geojson"],key="mapa_importar")
        if archivo and st.button("Validar archivo"):
            try:
                st.session_state["mapa_importados"]=controlador.importar_geojson(archivo.getvalue())
                st.success("Archivo válido. Selecciona el contorno para medirlo; guardar es una acción aparte.")
            except Exception as error: st.error(str(error))
        importados=st.session_state.get("mapa_importados",[])
        if importados:
            indice=st.selectbox("Contorno importado",range(len(importados)),format_func=lambda i:f"Parcela importada {i+1}")
            if st.button("Medir contorno importado"):
                st.session_state["mvc_geometria"]=importados[indice]
                st.session_state["mvc_mapa_rev"]=st.session_state.get("mvc_mapa_rev",0)+1
    with st.expander("Ir a coordenadas"):
        a,b=st.columns(2)
        lat=a.number_input("Latitud",min_value=-90.,max_value=90.,value=-9.93,format="%.6f")
        lon=b.number_input("Longitud",min_value=-180.,max_value=180.,value=-76.24,format="%.6f")
        if st.button("Centrar coordenadas"):
            st.session_state["mvc_centro"]=[lat,lon]
            st.session_state.pop("mvc_geometria",None)
            st.session_state["mvc_mapa_rev"]=st.session_state.get("mvc_mapa_rev",0)+1
    if st.button("Limpiar medición actual"):
        st.session_state.pop("mvc_geometria",None)
        st.session_state.pop("mvc_dibujo_activo",None)
        st.session_state["mvc_mapa_rev"]=st.session_state.get("mvc_mapa_rev",0)+1
    st.caption("Las imágenes satelitales son mosaicos del proveedor: su fecha y resolución varían por zona.")
    st.caption("1. Busca un lugar o parcela · 2. Dibuja el contorno · 3. Revisa las medidas · 4. Guarda o descarga.")
    with st.form("buscar_lugar"):
        nombre=st.text_input("Nombre del lugar",placeholder="Huánuco")
        buscar=st.form_submit_button("Buscar")
    if buscar:
        try:
            st.session_state["mvc_lugares"]=buscar_lugar(nombre)
            if not st.session_state["mvc_lugares"]: st.info("No se encontraron lugares. Prueba con una ciudad o distrito cercano.")
        except Exception as error: st.error(str(error))
    lugares=st.session_state.get("mvc_lugares",[])
    if lugares:
        lugar=st.selectbox("Resultados",lugares,format_func=lambda r:", ".join(str(r[k]) for k in ("name","admin1","country") if r.get(k)))
        if st.button("Centrar lugar"):
            st.session_state["mvc_centro"]=[lugar["latitude"],lugar["longitude"]]
            st.session_state.pop("mvc_geometria",None)
            st.session_state["mvc_mapa_rev"]=st.session_state.get("mvc_mapa_rev",0)+1
    consulta=st.text_input("Buscar parcela por nombre o código")
    parcelas=[r for r in registros if (r.get("datos") or {}).get("geojson") and consulta.casefold() in (r["codigo"]+" "+r["descripcion"]).casefold()]
    if parcelas:
        parcela=st.selectbox("Parcelas ubicadas",parcelas,format_func=lambda r:r["codigo"]+" · "+r["descripcion"])
        if st.button("Centrar parcela"):
            geo=parcela["datos"]["geojson"]
            st.session_state["mvc_geometria"]=geo
            ring=geo["coordinates"][0] if geo["type"]=="Polygon" else geo["coordinates"][0][0]
            st.session_state["mvc_centro"]=[sum(p[1] for p in ring)/len(ring),sum(p[0] for p in ring)/len(ring)]
            st.session_state["mvc_mapa_rev"]=st.session_state.get("mvc_mapa_rev",0)+1
    mapa=construir(st.session_state.get("mvc_centro",[-9.93,-76.24]),registros,capa,st.session_state.get("mvc_geometria"))
    estado=st_folium(mapa,height=570,use_container_width=True,key="mvc_map_"+capa+str(st.session_state.get("mvc_mapa_rev",0)),returned_objects=["all_drawings"])
    dibujos=(estado or {}).get("all_drawings")
    if dibujos:
        st.session_state["mvc_geometria"]=dibujos[-1].get("geometry")
        st.session_state["mvc_dibujo_activo"]=True
    elif dibujos==[] and st.session_state.pop("mvc_dibujo_activo",False):
        st.session_state.pop("mvc_geometria",None)
    geometria=st.session_state.get("mvc_geometria")
    if geometria:
        try:
            medidas=medir_geometria(geometria)
            a,b,c=st.columns(3)
            a.metric("Superficie",f"{medidas['hectareas']:.4f} ha")
            b.metric("Área",f"{medidas['metros_cuadrados']:,.2f} m²")
            c.metric("Perímetro",f"{medidas['perimetro_m']:,.2f} m")
            st.dataframe(medidas["segmentos"],hide_index=True,width="stretch")
            resumen=f"Área: {medidas['hectareas']:.4f} ha / {medidas['metros_cuadrados']:.2f} m². Perímetro: {medidas['perimetro_m']:.2f} m. WGS84; medición aproximada."
            if str(controlador.usuario)=="demostracion": resumen="DEMOSTRACIÓN FICTICIA. "+resumen
            st.download_button("Descargar medición PDF",crear_pdf("Medición de parcela",medidas["segmentos"],resumen),"medicion_parcela.pdf","application/pdf")
            st.download_button("Descargar contorno GeoJSON",json.dumps({"type":"Feature","geometry":geometria,"properties":{"fuente":"WGS84","demostracion":str(controlador.usuario)=="demostracion"}},ensure_ascii=False),"parcela.geojson","application/geo+json")
        except Exception as error:
            st.warning(str(error)); return
        propios=[r for r in registros if str(r.get("creado_por"))==str(controlador.usuario)]
        if propios:
            objetivo=st.selectbox("Guardar medición en mi parcela",propios,format_func=lambda r:r["codigo"])
            if st.button("Guardar geometría"):
                try: controlador.guardar_geometria(objetivo["id"],geometria)
                except Exception as error: st.error(str(error))
                else:
                    st.session_state.pop("mvc_geometria",None)
                    st.session_state["mvc_mapa_rev"]=st.session_state.get("mvc_mapa_rev",0)+1
                    st.rerun()
        else: st.info("Crea primero tu ficha de parcela en Nuevo.")
    with st.expander("Pronóstico meteorológico · 7 días"):
        centro=st.session_state.get("mvc_centro",[-9.93,-76.24])
        st.caption(f"Punto de consulta: {centro[0]:.5f}, {centro[1]:.5f}. Datos de un modelo meteorológico, no del sensor de tu parcela.")
        if st.button("Consultar pronóstico en este punto"):
            try: st.session_state["mapa_clima"]=(tuple(centro),controlador.consultar_clima(*centro))
            except Exception as error: st.error(f"No se pudo consultar el clima: {error}")
        clima=st.session_state.get("mapa_clima")
        if clima and clima[0]==tuple(centro):
            datos=clima[1]; actual=datos.get("current",{}); unidades=datos.get("current_units",{})
            st.caption("Hora del modelo: "+str(actual.get("time","Sin fecha"))+" · America/Lima")
            cols=st.columns(3)
            for col,variable,label in zip(cols,["temperature_2m","relative_humidity_2m","wind_speed_10m"],["Temperatura","Humedad relativa","Viento"]):
                col.metric(label,str(actual.get(variable,"Sin dato"))+" "+unidades.get(variable,""))
            daily=datos["daily"]
            filas=[{"Fecha":t,"Mínima (°C)":daily["temperature_2m_min"][i],"Máxima (°C)":daily["temperature_2m_max"][i],"Precipitación (mm)":daily["precipitation_sum"][i]} for i,t in enumerate(daily["time"])]
            st.dataframe(filas,hide_index=True,width="stretch")
            st.download_button("Pronóstico JSON",json.dumps(datos,ensure_ascii=False,indent=2),"pronostico.json","application/json")
        st.caption("Fuente: Open-Meteo · https://open-meteo.com/ · Pronóstico orientativo; no programa el riego automáticamente.")
    st.caption("Búsqueda: Open-Meteo / GeoNames. Área geodésica aproximada, no levantamiento topográfico oficial.")
