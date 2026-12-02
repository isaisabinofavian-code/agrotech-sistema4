"""Controlador 5: reglas específicas de Control Fenológico de Cultivo."""
from controladores.base import ControladorBase

class ControladorM05(ControladorBase):
    modulo = 5
    obligatorios = ('parcela', 'cultivo', 'etapa', 'dias_desde_siembra')
    positivos = ()
    calculo = None
