from controladores.calculadora import ControladorCalculadora as C

class ControladorEscenarios:
    def __init__(self,modelo): self.modelo=modelo
    def guardar(self,escenarios):
        if not isinstance(escenarios,list) or len(escenarios)!=3: raise ValueError('Se requieren los tres escenarios.')
        filas=[]
        for row in escenarios:
            if not isinstance(row,dict): raise ValueError('Cada escenario debe ser un objeto válido.')
            tipo=row.get('Escenario')
            if tipo=='Riego': datos=C.riego(row.get('Área (ha)'),row.get('Lámina (mm)'),row.get('Eficiencia (%)'))
            elif tipo=='Cosecha': datos=C.cosecha(row.get('Área (ha)'),row.get('Rendimiento (t/ha)'))
            elif tipo=='Costos': datos=C.costos(row.get('Área (ha)'),row.get('Costo total (S/)'))
            else: raise ValueError('Tipo de escenario inválido.')
            filas.append({'tipo':tipo,'datos':datos})
        if len({r['tipo'] for r in filas})!=3: raise ValueError('No repitas tipos de escenario.')
        return self.modelo.guardar(filas)
    def listar(self): return self.modelo.listar()
