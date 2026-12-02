"""Controlador 3: reglas específicas de Gestión de Riego Automatizado."""
from controladores.base import ControladorBase

class ControladorM03(ControladorBase):
    modulo = 3
    obligatorios = ('parcela', 'agua_m3', 'duracion_min', 'metodo', 'fecha_riego')
    positivos = ('agua_m3', 'duracion_min')
    calculo = None

    def evaluar_riego(self, humedad, umbral, agua, duracion):
        humedad,umbral,agua,duracion=map(float,(humedad,umbral,agua,duracion))
        from math import isfinite
        if not all(isfinite(v) for v in (humedad,umbral,agua,duracion)):
            raise ValueError("Parámetros inválidos.")
        if not 0<=humedad<=100 or not 0<umbral<=100 or agua<=0 or duracion<=0:
            raise ValueError("Comprueba humedad, umbral, volumen y duración.")
        return {"accion":"Regar" if humedad<umbral else "Esperar","agua_m3":agua if humedad<umbral else 0,"duracion_min":duracion if humedad<umbral else 0}
