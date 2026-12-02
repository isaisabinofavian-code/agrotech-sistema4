class ModeloEscenarios:
    def __init__(self,cliente): self.cliente=cliente
    def _usuario(self):
        user=self.cliente.auth.get_user().user
        if not user: raise PermissionError('Inicia sesión para guardar escenarios.')
        return user.id
    def guardar(self,filas):
        user=self._usuario()
        result=self.cliente.table('agro_escenarios').insert([{**r,'usuario_id':user} for r in filas]).execute().data
        if not result: raise RuntimeError('No se confirmó el guardado en Supabase.')
        return result
    def listar(self):
        return self.cliente.table('agro_escenarios').select('*').eq('usuario_id',self._usuario()).order('creado_en',desc=True).limit(100).execute().data or []
