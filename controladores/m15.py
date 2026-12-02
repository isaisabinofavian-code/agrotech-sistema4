"""Controlador 15: reglas específicas de Despacho de Fruta a Planta."""
from controladores.base import ControladorBase

class ControladorM15(ControladorBase):
    modulo = 15
    obligatorios = ('lote', 'producto', 'peso_kg', 'destino', 'fecha_salida')
    positivos = ('peso_kg',)
    calculo = None
