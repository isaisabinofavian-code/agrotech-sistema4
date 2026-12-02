from importlib import import_module
from servicios.conexion import conectar
from modelos.cuenta import ModeloCuenta
from modelos.reportes import ModeloReportes
from controladores.cuenta import ControladorCuenta
from controladores.reportes import ControladorReportes
from controladores.agenda import ControladorAgenda
from modelos.agenda import ModeloAgenda
from modelos.escenarios import ModeloEscenarios
from controladores.escenarios import ControladorEscenarios
from modelos.estado import ModeloEstado

class Sesion:
    def __init__(self,url,clave):
        self.cliente=conectar(url,clave)
        self.cuenta=ControladorCuenta(ModeloCuenta(self.cliente))
        self.agenda=ControladorAgenda(ModeloAgenda(self.cliente))
        self.escenarios=ControladorEscenarios(ModeloEscenarios(self.cliente))
        self.estado=ModeloEstado(self.cliente)
        self.modelos={n:getattr(import_module(f"modelos.m{n:02}"),f"ModeloM{n:02}")(self.cliente) for n in range(1,21)}
    def controladores(self,usuario):
        return {n:getattr(import_module(f"controladores.m{n:02}"),f"ControladorM{n:02}")(self.modelos[n],usuario) for n in range(1,21)}
    def reportes(self,usuario):
        return ControladorReportes(self.modelos,ModeloReportes(self.cliente),usuario)
