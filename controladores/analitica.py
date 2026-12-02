"""Calidad de datos y distribuciones: no sustituye un diagnóstico agronómico."""
from math import isfinite
from collections import Counter
from config.modulos import CAMPOS,NUMERICOS

def analizar(registros,modulo):
    campos=CAMPOS[modulo]
    completos=0; faltantes=[]; completos_celdas=0
    for r in registros:
        datos=r.get('datos') or {}
        falta=[k for k in campos if datos.get(k) in (None,'')]
        completos_celdas+=len(campos)-len(falta)
        if falta: faltantes.append({'Código':r['codigo'],'Campos pendientes':', '.join(falta)})
        else: completos+=1
    estados=Counter(r.get('estatus_id','Sin estado') for r in registros)
    series={}
    for campo in campos:
        if campo not in NUMERICOS: continue
        puntos=[]
        for r in sorted(registros,key=lambda r:(str(r.get('fecha','')),str(r.get('codigo','')))):
            try: valor=float((r.get('datos') or {})[campo])
            except (ValueError,TypeError,KeyError): continue
            if isfinite(valor): puntos.append({'Código':r['codigo'],'Fecha':r.get('fecha',''),'Valor':valor})
        if puntos: series[campo]=puntos
    return {'total':len(registros),'completos':completos,
            'calidad':completos_celdas/(len(registros)*len(campos)) if registros else None,
            'faltantes':faltantes,'estados':[{'Estado':k,'Registros':v} for k,v in estados.items()],
            'series':series,
            'recientes':[{'Código':r['codigo'],'Fecha':r.get('fecha',''),'Actividad':r.get('descripcion',''),'Estado':r.get('estatus_id','')} for r in sorted(registros,key=lambda r:str(r.get('fecha','')),reverse=True)[:5]]}
