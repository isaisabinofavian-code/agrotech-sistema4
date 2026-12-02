"""Controlador 12: reglas específicas de Almacén de Insumos y Semillas."""
from controladores.base import ControladorBase

class ControladorM12(ControladorBase):
    modulo = 12
    obligatorios = ('insumo', 'lote', 'entradas', 'salidas')
    positivos = ()
    calculo = 'stock'
