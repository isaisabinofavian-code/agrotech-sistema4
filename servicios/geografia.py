def area_hectareas(geometria):
    from pyproj import Geod
    if not isinstance(geometria,dict) or geometria.get("type") not in ("Polygon","MultiPolygon"):
        raise ValueError("Dibuja un polígono cerrado.")
    from shapely.geometry import shape
    from shapely.validation import explain_validity
    try: objeto=shape(geometria)
    except Exception: raise ValueError("El archivo contiene coordenadas inválidas.")
    if objeto.is_empty or not objeto.is_valid:
        raise ValueError("Contorno inválido: "+explain_validity(objeto))
    poligonos=[geometria["coordinates"]] if geometria["type"]=="Polygon" else geometria["coordinates"]
    geod=Geod(ellps="WGS84")
    total=0
    for anillos in poligonos:
        for i,anillo in enumerate(anillos):
            if len(anillo)<4 or anillo[0]!=anillo[-1]:
                raise ValueError("El contorno debe estar cerrado.")
            puntos=[(float(p[0]),float(p[1])) for p in anillo]
            if any(not -180<=x<=180 or not -90<=y<=90 for x,y in puntos):
                raise ValueError("Coordenadas fuera de rango.")
            area,_=geod.polygon_area_perimeter(*zip(*puntos))
            total+=abs(area)*(1 if i==0 else -1)
    if total<=0:
        raise ValueError("Área no válida.")
    return total/10000

def buscar_lugar(nombre):
    import json
    from urllib.parse import urlencode
    from urllib.request import urlopen,Request
    if len(nombre.strip())<2:
        raise ValueError("Escribe al menos dos letras.")
    url="https://geocoding-api.open-meteo.com/v1/search?"+urlencode({"name":nombre.strip(),"language":"es","count":10})
    with urlopen(Request(url,headers={"User-Agent":"AgrotechAcademic/1.0"}),timeout=12) as response:
        return json.load(response).get("results",[])

def medir_geometria(geometria):
    """Área neta y longitud geodésica de todos los contornos, incluidos huecos."""
    from pyproj import Geod
    area=area_hectareas(geometria)
    geod=Geod(ellps="WGS84")
    polygons=[geometria["coordinates"]] if geometria["type"]=="Polygon" else geometria["coordinates"]
    perimetro=0.; segmentos=[]
    for p,anillos in enumerate(polygons,1):
        for a,anillo in enumerate(anillos,1):
            for i in range(len(anillo)-1):
                x,y=anillo[i][:2]; xx,yy=anillo[i+1][:2]
                _,_,distancia=geod.inv(x,y,xx,yy)
                perimetro+=distancia
                segmentos.append({"Polígono":p,"Contorno":a,"Lado":i+1,"Distancia (m)":round(distancia,2)})
    return {"hectareas":area,"metros_cuadrados":area*10000,"perimetro_m":perimetro,"segmentos":segmentos}

def extraer_geometrias(documento):
    if not isinstance(documento,dict): raise ValueError("Se requiere un objeto GeoJSON.")
    if documento.get('type')=='FeatureCollection':
        features=documento.get('features',[])
        if not features or len(features)>100: raise ValueError("Importa entre 1 y 100 parcelas.")
        geos=[f.get('geometry') for f in features if isinstance(f,dict)]
    elif documento.get('type')=='Feature': geos=[documento.get('geometry')]
    else: geos=[documento]
    if not geos: raise ValueError("No hay polígonos para importar.")
    for g in geos: area_hectareas(g)
    return geos
