"""Controlador 2: reglas específicas de IoT de Telemetría de Sensores."""
from controladores.base import ControladorBase

class ControladorM02(ControladorBase):
    modulo = 2
    obligatorios = ('sensor', 'parcela', 'temperatura_c', 'humedad_pct', 'fecha_lectura')
    positivos = ()
    calculo = None

    def recibir_lectura(self, lectura):
        import uuid
        from datetime import date
        datos=self.validar_datos(lectura)
        return self.crear("IOT-"+uuid.uuid4().hex[:10],"Lectura de "+str(datos["sensor"]),"Activo",date.today(),datos)
