"""Controlador 7: reglas específicas de Aplicación de Agroquímicos."""
from controladores.base import ControladorBase

class ControladorM07(ControladorBase):
    modulo = 7
    obligatorios = ('parcela', 'producto', 'dosis_l', 'operario', 'fecha_aplicacion')
    positivos = ('dosis_l',)
    calculo = None
