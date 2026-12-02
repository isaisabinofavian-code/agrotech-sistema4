"""Construye ejemplos válidos pasando por los controladores de cada módulo."""
from importlib import import_module
from datetime import date,timedelta
from modelos.demostracion import ModeloDemostracion
from config.modulos import MODULOS,CAMPOS

DESCRIPCIONES = {
    1: 'Parcela {p}: catastro de palta y suelo franco',
    2: 'Sensor {p}: lectura ilustrativa de temperatura y humedad',
    3: 'Parcela {p}: registro de riego por goteo',
    4: 'Parcela {p}: registro ficticio de nutrición vegetal',
    5: 'Parcela {p}: observación de la etapa de floración',
    6: 'Parcela {p}: inspección visual de plagas y enfermedades',
    7: 'Parcela {p}: ficha ilustrativa de aplicación, sin recomendación técnica',
    8: 'Parcela {p}: registro de cosecha de palta',
    9: 'Equipo {p}: control de uso de tractor',
    10: 'Cuadrilla {p}: registro de jornada de cosecha',
    11: 'Estación {p}: registro ilustrativo de temperatura y lluvia',
    12: 'Lote {p}: entradas y salidas de semillas de ejemplo',
    13: 'Expediente {p}: simulación de seguimiento de certificación',
    14: 'Parcela {p}: registro de costo de mano de obra',
    15: 'Lote {p}: despacho ficticio a planta de proceso',
    16: 'Observación {p}: histórico sintético para practicar predicción',
    17: 'Documento {p}: ficha de reporte agronómico de ejemplo',
    18: 'Bin {p}: identificación ilustrativa para etiqueta',
    19: 'Lote {p}: origen y destino ficticios de trazabilidad',
    20: 'Parcela {p}: registro ilustrativo de uso de agua y producción',
}

def preparar_demostracion():
    controladores={}
    for n in range(1,21):
        modelo=ModeloDemostracion()
        controlador=getattr(import_module(f"controladores.m{n:02}"),f"ControladorM{n:02}")(modelo,"demostracion")
        for i in range(1,25 if n==16 else 4):
            j=(i-1)%3+1
            fecha=(date(2026,10,1)+timedelta(days=i)).isoformat()
            valores={
                "parcela":f"DEMO-P{j:02}","ubicacion":"Huánuco · ubicación ilustrativa",
                "hectareas":1.5+j*.5,"tipo_suelo":"Franco","cultivo":"Palta",
                "sensor":f"DEMO-S{j:02}","temperatura_c":22+j,"humedad_pct":38+j*3,
                "agua_m3":120+j*20,"duracion_min":45,"metodo":"Goteo",
                "fertilizante":"Producto de ejemplo (sin recomendación)","dosis_kg":2,
                "etapa":"Floración","dias_desde_siembra":90+j,
                "observacion":"Ejemplo académico ficticio", "plaga":"Observación de prueba",
                "nivel_dano":"Bajo","tratamiento":"Seguimiento técnico", "producto":"Palta",
                "dosis_l":1,"operario":"Operario de demostración", "toneladas":7+j,
                "rendimiento_t_ha":3+.03*i+.1*j,"maquina":"Tractor de ejemplo",
                "codigo_equipo":f"DEMO-EQ{j:02}","horas_uso":100+j*20,"estado":"Activo",
                "trabajador":f"Personal de ejemplo {j}","actividad":"Cosecha",
                "jornales":3,"pago_soles":180,"estacion":"Estación de demostración",
                "lluvia_mm":15+i*2,"grados_dia":8,"insumo":"Semilla de ejemplo",
                "lote":f"DEMO-L{j:02}","entradas":100,"salidas":20+j*5,"stock":0,
                "certificacion":"Simulación académica, no certificado",
                "organismo":"Entidad ficticia","costo_soles":500+j*100,"categoria":"Mano de obra",
                "peso_kg":400+j*50,"destino":"Planta de demostración",
                "tipo_reporte":"Reporte académico","periodo":"Octubre 2026",
                "responsable":"Equipo de demostración","bin":f"DEMO-B{j:02}",
                "origen":"Finca de demostración","eficiencia_kg_m3":0,
            }
            datos={k:fecha if k.startswith("fecha") or k=="fecha" else valores[k] for k in CAMPOS[n]}
            if n==1:
                x=-76.245+j*.004; y=-9.934+j*.002
                geo={"type":"Polygon","coordinates":[[[x,y],[x+.002,y],[x+.002,y+.001],[x,y+.001],[x,y]]]}
                from servicios.geografia import area_hectareas
                datos.update(geojson=geo,hectareas=area_hectareas(geo))
            fila=controlador.crear(f"DEMO-M{n:02}-{i:03}",f"DEMO {i:02} · "+DESCRIPCIONES[n].format(p=f"{i:02}"),"Activo",fecha,datos)[0]
            controlador.configurar(fila["id"],"origen","Demostración académica",1)
            controlador.asignar(fila["id"])
        controladores[n]=controlador
    return controladores
