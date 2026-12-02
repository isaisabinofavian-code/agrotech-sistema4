"""Controlador 19: reglas específicas de QR de Trazabilidad de Lote."""
from controladores.base import ControladorBase

class ControladorM19(ControladorBase):
    modulo = 19
    obligatorios = ('lote', 'parcela', 'origen', 'destino', 'fecha_cosecha')
    positivos = ()
    calculo = None

    def generar_etiqueta(self, identificador, ancho=100, alto=150):
        from servicios.etiquetas import etiqueta, zpl_bin
        if (ancho,alto) not in ((100,150),(80,120)):
            raise ValueError("Formato de etiqueta no permitido.")
        registro=self.modelo.obtener(identificador)
        if not registro:
            raise ValueError("Registro no disponible.")
        datos=self.validar_datos(registro.get("datos") or {})
        from config.modulos import CAMPOS
        payload={"codigo":registro["codigo"]}
        payload.update({k:datos.get(k,"") for k in CAMPOS[self.modulo]})
        png,pdf=etiqueta(payload,ancho,alto)
        return {"png":png,"pdf":pdf,"zpl":zpl_bin(payload),"datos":payload}
