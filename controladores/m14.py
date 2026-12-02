"""Controlador 14: reglas específicas de Costos Operativos por Hectárea."""
from controladores.base import ControladorBase

class ControladorM14(ControladorBase):
    modulo = 14
    obligatorios = ('parcela', 'hectareas', 'costo_soles', 'categoria', 'fecha_gasto')
    positivos = ('hectareas',)
    calculo = None

    def reglas(self, datos):
        datos=super().reglas(datos)
        datos["costo_por_hectarea"]=round(datos["costo_soles"]/datos["hectareas"],2)
        return datos
