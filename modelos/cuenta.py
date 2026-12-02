class ModeloCuenta:
    def __init__(self, cliente):
        self.cliente = cliente
    def ingresar(self, correo, clave):
        return self.cliente.auth.sign_in_with_password({"email": correo, "password": clave}).user
    def registrar(self, correo, clave):
        return self.cliente.auth.sign_up({"email": correo, "password": clave})
    def actual(self):
        return self.cliente.auth.get_user().user
    def perfil(self, usuario):
        rows = self.cliente.table("agro_perfiles").select("*").eq("id", usuario).limit(1).execute().data
        return rows[0] if rows else None
    def guardar(self, datos):
        respuesta=self.cliente.auth.update_user({"data": datos})
        if not getattr(respuesta,'user',None): raise RuntimeError('Supabase no confirmó el cambio de tu cuenta.')
        return respuesta
    def salir(self):
        return self.cliente.auth.sign_out()

    def subir_avatar(self, usuario, contenido):
        ruta=str(usuario)+"/avatar.jpg"
        self.cliente.storage.from_("agrotech-avatares").upload(
            ruta,contenido,{"content-type":"image/jpeg","upsert":"true"}
        )
        return ruta
    def avatar_url(self, ruta):
        resultado=self.cliente.storage.from_("agrotech-avatares").create_signed_url(ruta,300)
        return resultado.get("signedURL") or resultado.get("signedUrl")

    def subir_diseno(self,usuario,contenido,tipo):
        from uuid import uuid4
        extension='png' if tipo=='logo' else 'jpg'
        ruta=f'{usuario}/diseno/{tipo}_{uuid4().hex}.{extension}'
        self.cliente.storage.from_('agrotech-avatares').upload(ruta,contenido,{'content-type':'image/png' if tipo=='logo' else 'image/jpeg'})
        return ruta
