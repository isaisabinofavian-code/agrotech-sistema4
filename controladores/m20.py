"""Controlador 20: reglas específicas de Analytics de Eficiencia Hídrica."""
from controladores.base import ControladorBase

class ControladorM20(ControladorBase):
    modulo = 20
    obligatorios = ('parcela', 'agua_m3', 'toneladas')
    positivos = ('agua_m3',)
    calculo = 'agua'
