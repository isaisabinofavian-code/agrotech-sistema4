import re
class ControladorCuenta:
    def __init__(self, modelo):
        self.modelo = modelo
    def acceso(self, correo, clave, crear=False):
        correo = correo.strip()
        if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", correo) or not clave:
            raise ValueError("Completa un correo válido y la contraseña.")
        if crear:
            if len(clave) < 8:
                raise ValueError("Utiliza al menos ocho caracteres.")
            return self.modelo.registrar(correo, clave)
        return self.modelo.ingresar(correo, clave)
    def verificar(self):
        user = self.modelo.actual()
        if not user:
            raise PermissionError("La sesión ha caducado.")
        profile = self.modelo.perfil(user.id)
        if not profile:
            raise PermissionError("Falta tu perfil en agro_perfiles. Revisa el SQL de instalación.")
        if not profile.get("activo"):
            raise PermissionError("La cuenta está desactivada.")
        return user, profile
    def perfil(self, nombre, finca, lugar, imagen=None):
        if not nombre.strip():
            raise ValueError("Escribe tu nombre.")
        data = {"full_name": nombre.strip()[:100], "agrotech_company": finca.strip()[:100], "agrotech_location": lugar.strip()[:100]}
        if imagen:
            import io
            from PIL import Image, ImageOps
            if len(imagen)>5*1024*1024:
                raise ValueError("La imagen debe pesar menos de 5 MB.")
            photo=ImageOps.fit(ImageOps.exif_transpose(Image.open(io.BytesIO(imagen))).convert("RGB"),(128,128))
            buffer=io.BytesIO()
            photo.save(buffer,format="JPEG",quality=80)
            usuario=self.modelo.actual()
            if not usuario: raise PermissionError("Sesión no válida.")
            data["agrotech_avatar_path"]=self.modelo.subir_avatar(usuario.id,buffer.getvalue())
        return self.modelo.guardar(data)
    def diseno(self, color, nombre, animaciones, portada='campo_realista'):
        from config.visual import PORTADAS
        if portada not in PORTADAS: raise ValueError('Selecciona una portada válida.')
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", color):
            raise ValueError("Color inválido.")
        return self.modelo.guardar({"agrotech_design":{"visual_color":color,"farm_name":nombre.strip()[:100],"visual_effects":bool(animaciones),'visual_portada':portada}})
    def salir(self):
        return self.modelo.salir()

    def diseno_ampliado(self,color,nombre,animaciones,portada,opciones,imagenes=None):
        from config.visual import PORTADAS
        from controladores.diseno import validar,preparar_imagen,ruta_propia
        if not isinstance(color,str) or not re.fullmatch(r'#[0-9a-fA-F]{6}',color): raise ValueError('Color inválido.')
        if not isinstance(nombre,str) or not 1<=len(nombre.strip())<=100: raise ValueError('Escribe un nombre de 1 a 100 caracteres.')
        if portada not in PORTADAS or type(animaciones) is not bool: raise ValueError('Diseño inválido.')
        datos=validar(opciones)
        user=self.modelo.actual()
        if not user: raise PermissionError('Inicia sesión para guardar tu diseño.')
        for k in ('visual_cover_path','visual_logo_path'):
            if datos[k] and not ruta_propia(datos[k],user.id):
                raise PermissionError('Esa imagen no pertenece a tu cuenta.')
        if imagenes is not None and not isinstance(imagenes,dict): raise ValueError('Selecciona imágenes válidas.')
        archivos={}
        for tipo,contenido in (imagenes or {}).items():
            archivos[tipo]=preparar_imagen(contenido,tipo)
        for tipo,contenido in archivos.items():
            datos['visual_'+tipo+'_path']=self.modelo.subir_diseno(user.id,contenido,tipo)
        datos.update(visual_color=color,farm_name=nombre.strip(),visual_effects=animaciones,visual_portada=portada)
        self.modelo.guardar({'agrotech_design':datos})
        return datos

    def imagen_diseno(self,ruta):
        from controladores.diseno import ruta_propia
        user=self.modelo.actual()
        if not user or not ruta_propia(ruta,user.id):
            raise PermissionError('Referencia de imagen no permitida.')
        return self.modelo.avatar_url(ruta)

    def avatar_url(self, metadata):
        ruta=metadata.get("agrotech_avatar_path")
        usuario=self.modelo.actual()
        if not ruta or not usuario or not ruta.startswith(str(usuario.id)+"/"):
            return None
        return self.modelo.avatar_url(ruta)

    def favoritos(self,modulos):
        if not isinstance(modulos,list) or len(modulos)>20 or any(type(n) is not int or not 1<=n<=20 for n in modulos):
            raise ValueError('Lista de favoritos inválida.')
        return self.modelo.guardar({'agrotech_favoritos':sorted(set(modulos))})
