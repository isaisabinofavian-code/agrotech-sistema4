"""Datos de práctica aislados: ninguna llamada a Supabase."""
from copy import deepcopy
from uuid import uuid4

class ModeloDemostracion:
    def __init__(self):
        self.filas={"base":[],"config":[],"rel":[]}
    def listar(self,tipo="base"):
        return deepcopy(self.filas[tipo])
    def obtener(self,identificador,tipo="base"):
        return next((r for r in self.listar(tipo) if r["id"]==identificador),None)
    def crear(self,valores,tipo="base"):
        fila={**deepcopy(valores),"id":str(uuid4())}
        self.filas[tipo].append(fila)
        return [deepcopy(fila)]
    def actualizar(self,identificador,propietario,valores,tipo="base"):
        for fila in self.filas[tipo]:
            if fila["id"]==identificador and fila.get("creado_por")==propietario:
                fila.update(deepcopy(valores)); return [deepcopy(fila)]
        raise PermissionError("Registro de demostración no disponible.")
    def eliminar(self,identificador,propietario,tipo="base"):
        fila=self.obtener(identificador,tipo)
        if not fila or fila.get("creado_por")!=propietario:
            raise PermissionError("Registro de demostración no disponible.")
        self.filas[tipo]=[r for r in self.filas[tipo] if r["id"]!=identificador]
        return [fila]

class AuditoriaDemostracion:
    def __init__(self):
        self.filas={}
    def registrar(self,payload):
        fila={**deepcopy(payload),"id":str(uuid4())}
        self.filas[fila["id"]]=fila
        return deepcopy(fila)
    def completar(self,identificador,usuario,archivo_hash):
        fila=self.filas[identificador]
        if fila["usuario_id"]!=usuario:
            raise PermissionError("Usuario de demostración incorrecto.")
        fila["archivo_sha256"]=archivo_hash
        return [deepcopy(fila)]
