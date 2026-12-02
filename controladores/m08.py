"""Controlador 8: reglas específicas de Cosecha y Rendimiento por Parcela."""
from controladores.base import ControladorBase

class ControladorM08(ControladorBase):
    modulo = 8
    obligatorios = ('parcela', 'cultivo', 'hectareas', 'toneladas')
    positivos = ('hectareas',)
    calculo = 'rendimiento'
