"""Controlador 11: reglas específicas de Climatología y Estación Agrometeorológica."""
from controladores.base import ControladorBase

class ControladorM11(ControladorBase):
    modulo = 11
    obligatorios = ('estacion', 'temperatura_c', 'humedad_pct', 'lluvia_mm')
    positivos = ()
    calculo = None
