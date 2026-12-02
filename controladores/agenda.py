"""Reglas de agenda; la persistencia por tarea corresponde al modelo."""
from datetime import date
from uuid import uuid4

class ControladorAgenda:
    ESTADOS=('Pendiente','En curso','Completada','Archivada')
    PRIORIDADES=('Alta','Media','Baja')
    def __init__(self,modelo): self.modelo=modelo
    def listar(self):
        return self.modelo.listar()
    def agregar(self,titulo,fecha,modulo,prioridad,nota=''):
        if not isinstance(titulo,str) or not 3<=len(titulo.strip())<=100:
            raise ValueError('La tarea debe tener entre 3 y 100 caracteres.')
        try: fecha=date.fromisoformat(str(fecha)).isoformat()
        except (ValueError,TypeError): raise ValueError('Selecciona una fecha válida.')
        if type(modulo) is not int or not 1<=modulo<=20: raise ValueError('Módulo inválido.')
        if prioridad not in self.PRIORIDADES: raise ValueError('Prioridad inválida.')
        if not isinstance(nota,str) or len(nota)>300: raise ValueError('La nota admite hasta 300 caracteres.')
        return self.modelo.crear({'titulo':titulo.strip(),'fecha':fecha,'modulo':modulo,
                                  'prioridad':prioridad,'estado':'Pendiente','nota':nota.strip()})
    def cambiar_estado(self,identificador,estado):
        if estado not in self.ESTADOS: raise ValueError('Estado inválido.')
        return self.modelo.cambiar_estado(identificador,estado)
    def importar_anteriores(self):
        anteriores=self.modelo.anteriores()
        if not isinstance(anteriores,list): raise ValueError('La agenda anterior no tiene formato válido.')
        resultado={'importadas':0,'omitidas':0}
        for t in anteriores:
            try:
                if not isinstance(t,dict) or not t.get('id'): raise ValueError('Falta identificador')
                titulo=t['titulo'].strip(); fecha=date.fromisoformat(str(t['fecha'])).isoformat()
                modulo=t['modulo']; prioridad=t['prioridad']; estado=t.get('estado','Pendiente'); nota=t.get('nota','')
                if not 3<=len(titulo)<=100 or type(modulo) is not int or not 1<=modulo<=20 or prioridad not in self.PRIORIDADES or estado not in self.ESTADOS or not isinstance(nota,str) or len(nota)>300 or len(str(t['id']))>200:
                    raise ValueError('Datos inválidos')
            except (KeyError,ValueError,TypeError,AttributeError):
                resultado['omitidas']+=1;continue
            filas=self.modelo.importar({'titulo':titulo,'fecha':fecha,'modulo':modulo,'prioridad':prioridad,'estado':estado,'nota':nota},str(t['id']))
            resultado['importadas']+=len(filas)
        return resultado
    @classmethod
    def resumen(cls,tareas,hoy=None):
        hoy=hoy or date.today()
        activas=[t for t in tareas if t.get('estado') in cls.ESTADOS[:2]]
        vencidas=[]
        for t in activas:
            try:
                if date.fromisoformat(t['fecha'])<hoy: vencidas.append(t)
            except (ValueError,KeyError,TypeError): pass
        return {'activas':len(activas),'vencidas':len(vencidas),
                'completadas':sum(t.get('estado')=='Completada' for t in tareas),
                'proximas':sorted(activas,key=lambda t:t.get('fecha',''))[:5]}
