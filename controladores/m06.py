"""Controlador 6: reglas específicas de Monitoreo de Plagas y Enfermedades."""
from controladores.base import ControladorBase

class ControladorM06(ControladorBase):
    modulo = 6
    obligatorios = ('parcela', 'plaga', 'nivel_dano', 'fecha_revision')
    positivos = ()
    calculo = None
