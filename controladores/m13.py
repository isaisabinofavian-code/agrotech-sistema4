"""Controlador 13: reglas específicas de Certificaciones GlobalGAP y Orgánico."""
from controladores.base import ControladorBase

class ControladorM13(ControladorBase):
    modulo = 13
    obligatorios = ('certificacion', 'organismo', 'fecha_vencimiento', 'estado', 'parcela')
    positivos = ()
    calculo = None
