from datetime import date,timedelta
from controladores.agenda import ControladorAgenda
from modelos.demostracion import ModeloDemostracion

class AgendaMemoria:
    def __init__(self): self.modelo=ModeloDemostracion()
    def listar(self): return self.modelo.listar()
    def crear(self,datos): return self.modelo.crear({**datos,'creado_por':'demostracion'})
    def cambiar_estado(self,identificador,estado): return self.modelo.actualizar(identificador,'demostracion',{'estado':estado})
    def anteriores(self): return []
    def importar(self,*args): return []

def preparar_agenda():
    c=ControladorAgenda(AgendaMemoria())
    for titulo,dias,modulo,prioridad in [('DEMO · Revisar riego',0,3,'Alta'),('DEMO · Inspeccionar parcelas',1,1,'Media'),('DEMO · Revisar almacén',2,12,'Baja')]:
        c.agregar(titulo,date.today()+timedelta(days=dias),modulo,prioridad,'Actividad ficticia de práctica.')
    return c
