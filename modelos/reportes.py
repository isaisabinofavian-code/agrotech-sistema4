class ModeloReportes:
    def __init__(self, cliente):
        self.cliente = cliente

    def registrar(self, payload):
        rows = self.cliente.table("tbl_4_m17_pdf_log").insert(payload).execute().data
        if not rows:
            raise RuntimeError("No se pudo confirmar el registro de auditoría.")
        return rows[0]

    def completar(self, identificador, usuario, archivo_hash):
        filas = self.cliente.table("tbl_4_m17_pdf_log").update(
            {"archivo_sha256": archivo_hash}
        ).eq("id", identificador).eq("usuario_id", usuario).execute().data

        if not filas:
            raise RuntimeError("No se pudo confirmar el hash del PDF en el log.")
        return filas
