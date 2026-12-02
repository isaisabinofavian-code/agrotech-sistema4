from pathlib import Path
from functools import lru_cache
from html import escape
import base64
import streamlit as st
from config.modulos import MODULOS,GUIAS
GRUPOS={1:'campo_realista',2:'sensores',3:'agua',4:'nutricion',5:'nutricion',6:'sensores',7:'equipo',8:'cosecha',9:'maquinaria',10:'equipo',11:'sensores',12:'cosecha',13:'trazabilidad',14:'gestion',15:'trazabilidad',16:'gestion',17:'gestion',18:'trazabilidad',19:'trazabilidad',20:'agua'}

def portada_archivo(nombre):
    from config.visual import PORTADAS
    root=Path(__file__).resolve().parents[1]/'assets'
    p=root/((nombre if nombre in PORTADAS else 'campo_realista')+'.png')
    return p if p.exists() else root/'campo_realista.png'
def archivo(modulo=None):
    root=Path(__file__).resolve().parents[1]/'assets'
    p=root/(GRUPOS.get(modulo,'gestion')+'.png')
    return p if p.exists() else root/'campo_realista.png'
@lru_cache(maxsize=24)
def fondo(ruta,mtime): return base64.b64encode(Path(ruta).read_bytes()).decode()
def encabezado(titulo,descripcion,modulo=None,eyebrow='AGROTECH / OPERACIONES',portada=None):
    p=portada_archivo(portada) if portada else archivo(modulo);uri=fondo(str(p),p.stat().st_mtime_ns)
    st.html('<section class="nova-banner" style="background-image:linear-gradient(90deg,#051e27f5,#06282ba0),url(data:image/png;base64,'+uri+')"><span class="nova-eyebrow">'+escape(eyebrow)+'</span><h1>'+escape(titulo)+'</h1><p>'+escape(descripcion)+'</p></section>')
def modulo(numero):
    encabezado(MODULOS[numero-1],GUIAS[numero]['summary'],numero,f'MÓDULO {numero:02d} / '+GUIAS[numero]['category'].upper())
