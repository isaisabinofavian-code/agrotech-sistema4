"""Persistencia por fila en Supabase, protegida además por RLS."""
class ModeloAgenda:
    def __init__(self,cliente): self.cliente=cliente
    def _usuario(self):
        usuario=self.cliente.auth.get_user().user
        if not usuario: raise PermissionError('Inicia sesión para utilizar tu agenda.')
        return usuario
    def listar(self):
        usuario=self._usuario(); filas=[]; inicio=0
        while True:
            pagina=self.cliente.table('agro_tareas').select('*').eq('usuario_id',usuario.id).order('fecha').order('id').range(inicio,inicio+499).execute().data or []
            filas.extend(pagina)
            if len(pagina)<500: return filas
            inicio+=len(pagina)
    def crear(self,datos):
        usuario=self._usuario()
        return self._confirmar(self.cliente.table('agro_tareas').insert({**datos,'usuario_id':usuario.id}).execute())
    def cambiar_estado(self,identificador,estado):
        from datetime import datetime,timezone
        usuario=self._usuario()
        return self._confirmar(self.cliente.table('agro_tareas').update({'estado':estado,'actualizado_en':datetime.now(timezone.utc).isoformat()}).eq('id',identificador).eq('usuario_id',usuario.id).execute())
    def anteriores(self):
        return (self._usuario().user_metadata or {}).get('agrotech_agenda',[])
    def importar(self,datos,legacy_id):
        usuario=self._usuario()
        # Ignore existing legacy ids so importing twice never resets task states.
        return self.cliente.table('agro_tareas').upsert({**datos,'usuario_id':usuario.id,'legacy_id':legacy_id},on_conflict='usuario_id,legacy_id',ignore_duplicates=True).execute().data or []
    @staticmethod
    def _confirmar(respuesta):
        if not respuesta.data: raise RuntimeError('Supabase no confirmó la tarea. Revisa tu sesión y la actualización SQL 03.')
        return respuesta.data
