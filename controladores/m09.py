"""Controlador 9: reglas específicas de Gestión de Maquinaria Agrícola."""
from controladores.base import ControladorBase

class ControladorM09(ControladorBase):
    modulo = 9
    obligatorios = ('maquina', 'codigo_equipo', 'horas_uso', 'fecha_mantenimiento', 'estado')
    positivos = ()
    calculo = None
