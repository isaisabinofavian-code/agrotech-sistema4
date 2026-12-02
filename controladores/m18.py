"""Controlador 18: reglas específicas de Impresión de Etiquetas de Bins."""
from controladores.base import ControladorBase

class ControladorM18(ControladorBase):
    modulo = 18
    obligatorios = ('bin', 'lote', 'producto', 'peso_kg', 'fecha')
    positivos = ('peso_kg',)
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
