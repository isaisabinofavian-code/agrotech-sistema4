"""Controlador 4: reglas específicas de Fertirrigación y Nutrición Vegetal."""
from controladores.base import ControladorBase

class ControladorM04(ControladorBase):
    modulo = 4
    obligatorios = ('parcela', 'fertilizante', 'dosis_kg', 'agua_m3', 'fecha_aplicacion')
    positivos = ('agua_m3', 'dosis_kg')
    calculo = None
