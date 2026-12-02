"""Controlador 16: reglas específicas de Predicción de Rendimiento con IA."""
from controladores.base import ControladorBase

class ControladorM16(ControladorBase):
    modulo = 16
    obligatorios = ('parcela', 'cultivo', 'hectareas', 'lluvia_mm', 'temperatura_c', 'rendimiento_t_ha')
    positivos = ('hectareas',)
    calculo = None

    def entrenar(self, cultivo):
        import numpy as np
        datos=[]
        for row in self.listar():
            if str(row.get("creado_por"))!=str(self.usuario):
                continue
            values=row.get("datos") or {}
            if str(values.get("cultivo","")).casefold()!=cultivo.strip().casefold():
                continue
            try:
                values=self.validar_datos(values)
                fecha=self.fecha(row.get("fecha"))
            except (ValueError,TypeError):
                continue
            datos.append((fecha,values))
        datos.sort(key=lambda item:item[0])
        fechas=sorted(set(item[0] for item in datos))
        if len(datos)<20 or len(fechas)<5:
            raise ValueError("Se necesitan 20 registros propios válidos del mismo cultivo en al menos 5 fechas.")
        corte=fechas[max(1,int(len(fechas)*.8))]
        train=[d for fecha,d in datos if fecha<corte]
        test=[d for fecha,d in datos if fecha>=corte]
        if len(train)<10 or len(test)<3:
            raise ValueError("No hay suficientes datos para una validación temporal independiente.")
        campos=["hectareas","lluvia_mm","temperatura_c"]
        def matriz(rows): return np.array([[d[k] for k in campos] for d in rows],dtype=float)
        x=matriz(train); y=np.array([d["rendimiento_t_ha"] for d in train])
        media=x.mean(axis=0); escala=x.std(axis=0); escala[escala==0]=1
        z=np.column_stack([np.ones(len(x)),(x-media)/escala])
        penalidad=np.eye(4); penalidad[0,0]=0
        coef=np.linalg.solve(z.T@z+penalidad,z.T@y)
        xt=np.column_stack([np.ones(len(test)),(matriz(test)-media)/escala])
        esperado=np.array([d["rendimiento_t_ha"] for d in test])
        estimado=xt@coef
        mae=float(np.abs(estimado-esperado).mean())
        base=float(np.abs(esperado-y.mean()).mean())
        return {"cultivo":cultivo,"campos":campos,"media":media.tolist(),"escala":escala.tolist(),
                "coeficientes":coef.tolist(),"mae_validacion":mae,"mae_promedio":base,
                "entrenamiento":len(train),"validacion":len(test),"corte_temporal":corte,
                "minimos":x.min(axis=0).tolist(),"maximos":x.max(axis=0).tolist()}

    def predecir(self, modelo, hectareas, lluvia, temperatura):
        import numpy as np
        valores=np.array([float(hectareas),float(lluvia),float(temperatura)])
        if not np.isfinite(valores).all() or valores[0]<=0 or valores[1]<0:
            raise ValueError("Entradas de predicción inválidas.")
        z=np.r_[1.,(valores-np.array(modelo["media"]))/np.array(modelo["escala"])]
        pred=float(z@np.array(modelo["coeficientes"]))
        if pred<0:
            raise ValueError("El modelo produce un rendimiento negativo: necesita mejores datos.")
        fuera=bool(np.any(valores<np.array(modelo["minimos"])) or np.any(valores>np.array(modelo["maximos"])))
        return {"rendimiento_t_ha":pred,"toneladas":pred*valores[0],"fuera_rango":fuera}
