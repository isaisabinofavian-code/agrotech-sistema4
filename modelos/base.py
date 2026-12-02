"""Persistencia exclusivamente: aquí no hay componentes Streamlit."""
class ModeloBase:
    modulo = 0

    def __init__(self, cliente):
        self.cliente = cliente

    @property
    def tabla(self):
        return f"tbl_4_m{self.modulo}_base"

    def nombre_tabla(self, tipo):
        if tipo == "base":
            return self.tabla
        if tipo == "config":
            return f"tbl_4_m{self.modulo}_config"
        if tipo == "rel":
            return f"rel_4_m{self.modulo}_entidad"
        raise ValueError("Tipo de tabla desconocido")

    def listar(self, tipo="base"):
        datos, inicio = [], 0
        while True:
            pagina = self.cliente.table(self.nombre_tabla(tipo)).select("*").order("id").range(inicio, inicio + 499).execute().data or []
            if not pagina:
                return datos
            datos.extend(pagina)
            inicio += len(pagina)

    def obtener(self, identificador, tipo="base"):
        datos = self.cliente.table(self.nombre_tabla(tipo)).select("*").eq("id", identificador).limit(1).execute().data
        return datos[0] if datos else None

    def crear(self, valores, tipo="base"):
        respuesta = self.cliente.table(self.nombre_tabla(tipo)).insert(valores).execute()
        if not respuesta.data:
            raise RuntimeError("La base no confirmó la operación. Revisa permisos y existencia del registro.")
        return respuesta.data

    def actualizar(self, identificador, propietario, valores, tipo="base"):
        respuesta = self.cliente.table(self.nombre_tabla(tipo)).update(valores).eq("id", identificador).eq("creado_por", propietario).execute()
        if not respuesta.data:
            raise RuntimeError("La base no confirmó la operación. Revisa permisos y existencia del registro.")
        return respuesta.data

    def eliminar(self, identificador, propietario, tipo="base"):
        respuesta = self.cliente.table(self.nombre_tabla(tipo)).delete().eq("id", identificador).eq("creado_por", propietario).execute()
        if not respuesta.data:
            raise RuntimeError("La base no confirmó la operación. Revisa permisos y existencia del registro.")
        return respuesta.data
