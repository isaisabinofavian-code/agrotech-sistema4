"""Indicadores basados en datos visibles; las unidades se mantienen separadas."""
from math import isfinite
from config.modulos import CAMPOS

def resumen(controladores):
    filas={n:controladores[n].listar() for n in (1,8,12)}
    def numero(row,campo):
        try:
            valor=float((row.get('datos') or {})[campo])
            return valor if isfinite(valor) and valor>=0 else None
        except (TypeError,ValueError,KeyError): return None
    area=[numero(r,'hectareas') for r in filas[1]]
    cosecha=[numero(r,'toneladas') for r in filas[8]]
    pendientes=[]
    for n,rows in filas.items():
        for r in rows:
            faltan=[k for k in CAMPOS[n] if (r.get('datos') or {}).get(k) in (None,'')]
            if faltan: pendientes.append({'Módulo':n,'Código':r['codigo'],'Completar':', '.join(faltan)})
    return {'parcelas':len(filas[1]),'area':sum(x for x in area if x is not None),
            'areas_con_dato':sum(x is not None for x in area),
            'toneladas':sum(x for x in cosecha if x is not None),
            'cosechas_con_dato':sum(x is not None for x in cosecha),
            'inventario':len(filas[12]),'pendientes':pendientes,
            'recientes':sorted([{'Módulo':n,'Código':row['codigo'],'Descripción':row.get('descripcion',''),'Fecha':row.get('fecha',''),'Estado':row.get('estatus_id','')} for n,rows in filas.items() for row in rows],key=lambda x:str(x['Fecha']),reverse=True)[:8],
            'cultivos':[{'Parcela':r['codigo'],'Cultivo':(r.get('datos') or {}).get('cultivo','Pendiente'),
                         'Superficie (ha)':numero(r,'hectareas')} for r in filas[1]]}
