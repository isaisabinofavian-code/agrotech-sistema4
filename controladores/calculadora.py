"""Escenarios aritméticos con unidades explícitas; no ordenan operaciones físicas."""
from math import isfinite

class ControladorCalculadora:
    @staticmethod
    def numero(valor,nombre,cero=False):
        try: valor=float(valor)
        except (ValueError,TypeError): raise ValueError(nombre+': escribe un número.')
        if not isfinite(valor) or valor<0 or (not cero and valor==0):
            raise ValueError(nombre+': valor fuera de rango.')
        return valor
    @classmethod
    def riego(cls,area,lamina,eficiencia):
        area=cls.numero(area,'Área'); lamina=cls.numero(lamina,'Lámina',True)
        eficiencia=cls.numero(eficiencia,'Eficiencia')
        if eficiencia>100: raise ValueError('La eficiencia no puede superar 100%.')
        neto=area*lamina*10
        return {'Área (ha)':area,'Lámina (mm)':lamina,'Eficiencia (%)':eficiencia,
                'Agua neta (m³)':round(neto,3),'Agua bruta (m³)':round(neto/(eficiencia/100),3)}
    @classmethod
    def cosecha(cls,area,rendimiento):
        area=cls.numero(area,'Área'); rendimiento=cls.numero(rendimiento,'Rendimiento',True)
        return {'Área (ha)':area,'Rendimiento (t/ha)':rendimiento,'Producción (t)':round(area*rendimiento,3),
                'Producción (kg)':round(area*rendimiento*1000,2)}
    @classmethod
    def costos(cls,area,costo):
        area=cls.numero(area,'Área'); costo=cls.numero(costo,'Costo',True)
        return {'Área (ha)':area,'Costo total (S/)':costo,'Costo por ha (S/)':round(costo/area,2)}
