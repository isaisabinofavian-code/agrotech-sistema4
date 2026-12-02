"""Pronóstico externo; no representa lecturas de un sensor de la finca."""
from urllib.parse import urlencode
from urllib.request import Request,urlopen
import json

def consultar(latitud,longitud):
    latitud,longitud=float(latitud),float(longitud)
    if not -90<=latitud<=90 or not -180<=longitud<=180:
        raise ValueError('Coordenadas fuera de rango.')
    parametros={'latitude':latitud,'longitude':longitud,'timezone':'America/Lima',
        'current':'temperature_2m,relative_humidity_2m,wind_speed_10m',
        'daily':'temperature_2m_max,temperature_2m_min,precipitation_sum','forecast_days':7}
    url='https://api.open-meteo.com/v1/forecast?'+urlencode(parametros)
    with urlopen(Request(url,headers={'User-Agent':'AgrotechAcademic/2.0'}),timeout=15) as r:
        return json.load(r)
