"""Controlador 1: reglas específicas de Catastro de Parcelas y Suelos."""
from controladores.base import ControladorBase

class ControladorM01(ControladorBase):
    modulo = 1
    obligatorios = ('parcela', 'hectareas')
    positivos = ('hectareas',)
    calculo = None

    def guardar_geometria(self, identificador, geometria):
        from servicios.geografia import medir_geometria
        registro=self.propietario(identificador)
        medicion=medir_geometria(geometria)
        area=medicion["hectareas"]
        datos=dict(registro.get("datos") or {})
        datos.update({"geojson":geometria,"hectareas":area,"fuente_area":"WGS84","perimetro_m":medicion["perimetro_m"]})
        self.modelo.actualizar(identificador,self.usuario,{"datos":datos})
        return area

    def importar_geojson(self,contenido):
        import json
        from servicios.geografia import extraer_geometrias
        if len(contenido)>2*1024*1024: raise ValueError("El GeoJSON debe pesar menos de 2 MB.")
        try: documento=json.loads(contenido)
        except (ValueError,UnicodeError): raise ValueError("El archivo no contiene JSON válido.")
        return extraer_geometrias(documento)

    def consultar_clima(self,latitud,longitud):
        from servicios.clima import consultar
        return consultar(latitud,longitud)

    def comparar_parcelas(self,registros):
        from servicios.geografia import medir_geometria
        filas=[]; pendientes=[]
        for r in sorted(registros,key=lambda r:str(r.get('codigo',''))):
            datos=r.get('datos') or {}
            if not datos.get('geojson'):
                pendientes.append({'Código':r['codigo'],'Revisar':'Falta dibujar o importar un contorno'})
                continue
            try: medida=medir_geometria(datos['geojson'])
            except (ValueError,TypeError,KeyError) as error:
                pendientes.append({'Código':r['codigo'],'Revisar':str(error)}); continue
            filas.append({'Código':r['codigo'],'Cultivo':datos.get('cultivo') or 'Pendiente',
                          'Área (ha)':round(medida['hectareas'],4),'Perímetro (m)':round(medida['perimetro_m'],2)})
        return {'filas':filas,'pendientes':pendientes}
