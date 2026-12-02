"""Controlador 17: reglas específicas de Reportes PDF Agronómicos."""
from controladores.base import ControladorBase

class ControladorM17(ControladorBase):
    modulo = 17
    obligatorios = ('tipo_reporte', 'periodo', 'responsable', 'estado')
    positivos = ()
    calculo = None
