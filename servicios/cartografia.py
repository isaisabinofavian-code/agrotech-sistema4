"""Capas cartográficas con atribución visible y límites de las geometrías."""
import folium
from folium.plugins import Draw,Fullscreen,MeasureControl,MousePosition
from html import escape

CAPAS={
    'Calles':('https://tile.openstreetmap.org/{z}/{x}/{y}.png','© OpenStreetMap contributors'),
    'Satélite':('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}','Esri, Vantor, Earthstar Geographics, GIS User Community'),
    'Relieve':('https://server.arcgisonline.com/ArcGIS/rest/services/World_Topo_Map/MapServer/tile/{z}/{y}/{x}','Esri, HERE, Garmin, USGS, OpenStreetMap contributors'),
}

def construir(centro,registros,capa='Satélite',seleccion=None):
    mapa=folium.Map(location=centro,zoom_start=14,tiles=None,control_scale=True)
    for nombre,(url,creditos) in CAPAS.items():
        folium.TileLayer(url,name=nombre,attr=creditos,show=nombre==capa,max_zoom=19,
                         max_native_zoom=16 if nombre=='Satélite' else 18).add_to(mapa)
    for registro in registros:
        geo=(registro.get('datos') or {}).get('geojson')
        if geo:
            try:
                folium.GeoJson(geo,name=escape(str(registro['codigo'])),
                    tooltip=escape(str(registro['codigo'])+' · '+str(registro['descripcion'])),
                    style_function=lambda f:{'color':'#d9ed8b','weight':3,'fillColor':'#31ad83','fillOpacity':.24}).add_to(mapa)
            except (ValueError,TypeError,KeyError): pass
    if seleccion:
        layer=folium.GeoJson(seleccion,name='Medición seleccionada',style_function=lambda f:{'color':'#ffdb7a','weight':4,'fillOpacity':.12}).add_to(mapa)
        mapa.fit_bounds(layer.get_bounds(),padding=(30,30),max_zoom=18)
    Draw(export=False,draw_options={'polyline':False,'circle':False,'circlemarker':False,'marker':False,
         'polygon':{'allowIntersection':False,'showArea':True},'rectangle':True}).add_to(mapa)
    Fullscreen().add_to(mapa)
    MeasureControl(primary_length_unit='meters',primary_area_unit='sqmeters').add_to(mapa)
    MousePosition(position='bottomleft',separator=' · ',prefix='Lat / Lon',num_digits=5).add_to(mapa)
    folium.LayerControl(collapsed=False).add_to(mapa)
    return mapa
