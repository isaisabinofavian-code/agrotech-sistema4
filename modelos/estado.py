from concurrent.futures import ThreadPoolExecutor

class ModeloEstado:
    def __init__(self,cliente): self.cliente=cliente
    def comprobar(self):
        tablas=[f'tbl_4_m{n}_{t}' for n in range(1,21) for t in ('base','config')]
        tablas += [f'rel_4_m{n}_entidad' for n in range(1,21)]
        tablas += ['agro_perfiles','tbl_4_m17_pdf_log','agro_tareas','agro_escenarios']
        def revisar(tabla):
            try:
                self.cliente.table(tabla).select('id').limit(0).execute()
                return {'Tabla':tabla,'Estado':'Disponible para consulta','Detalle':''}
            except Exception as error:
                from servicios.errores import explicar
                mensaje,codigo=explicar(error)
                return {'Tabla':tabla,'Estado':'Revisar','Detalle':codigo+' · '+mensaje}
        with ThreadPoolExecutor(max_workers=4) as pool: return list(pool.map(revisar,tablas))

    def componentes(self):
        from servicios.errores import explicar
        filas=[]
        try:
            user=self.cliente.auth.get_user().user
            if not user: raise PermissionError('Sesión no válida')
            filas.append({'Componente':'Sesión de usuario','Estado':'Disponible','Detalle':'Sesión autenticada.'})
        except Exception as error:
            return [{'Componente':'Sesión de usuario','Estado':'Revisar','Detalle':explicar(error)[0]}]
        try:
            perfiles=self.cliente.table('agro_perfiles').select('activo').eq('id',user.id).limit(1).execute().data or []
            filas.append({'Componente':'Perfil de la cuenta','Estado':'Disponible' if perfiles and perfiles[0].get('activo') else 'Revisar','Detalle':'Se comprobó la presencia de un perfil activo.' if perfiles and perfiles[0].get('activo') else 'Falta perfil activo. Revisa la configuración con el administrador.'})
        except Exception as error: filas.append({'Componente':'Perfil de la cuenta','Estado':'Revisar','Detalle':explicar(error)[0]})
        try:
            self.cliente.storage.from_('agrotech-avatares').list(str(user.id),{'limit':1})
            filas.append({'Componente':'Almacenamiento privado de imágenes','Estado':'Disponible','Detalle':'Se pudo listar tu carpeta; esta prueba no sube ni elimina imágenes.'})
        except Exception as error: filas.append({'Componente':'Almacenamiento privado de imágenes','Estado':'Revisar','Detalle':explicar(error)[0]+' Revisa también el bucket agrotech-avatares y sus políticas.'})
        return filas
