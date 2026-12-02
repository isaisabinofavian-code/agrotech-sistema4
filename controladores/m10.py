"""Controlador 10: reglas específicas de Cuadrillas y Mano de Obra Agrícola."""
from controladores.base import ControladorBase

class ControladorM10(ControladorBase):
    modulo = 10
    obligatorios = ('trabajador', 'actividad', 'jornales', 'pago_soles', 'parcela')
    positivos = ('jornales',)
    calculo = None
