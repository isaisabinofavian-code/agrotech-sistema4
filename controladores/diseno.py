"""Opciones permitidas de diseño; nunca se acepta CSS o rutas arbitrarias."""
DEFAULTS={'visual_font':'Elegante','visual_size':16,'visual_density':'Cómoda','visual_background':'Bosque',
          'visual_radius':20,'visual_shadow':True,'visual_hover':True,'visual_speed':'Suave',
          'visual_columns':3,'visual_photo_height':160,'visual_cover_path':None,'visual_logo_path':None}
OPCIONES={'visual_font':('Elegante','Moderna','Clásica'),'visual_density':('Cómoda','Compacta'),
          'visual_background':('Bosque','Océano','Medianoche'),'visual_speed':('Suave','Ágil')}
def validar(opciones):
    if not isinstance(opciones,dict): raise ValueError('Formato de diseño inválido.')
    if set(opciones)-set(DEFAULTS): raise ValueError('El diseño contiene opciones desconocidas.')
    datos={**DEFAULTS,**opciones}
    for k,valores in OPCIONES.items():
        if datos[k] not in valores: raise ValueError('Opción de diseño inválida: '+k)
    for k,lo,hi in [('visual_size',14,20),('visual_radius',8,28),('visual_columns',2,4),('visual_photo_height',120,240)]:
        if type(datos[k]) is not int or not lo<=datos[k]<=hi: raise ValueError('Valor de diseño fuera de rango: '+k)
    for k in ('visual_shadow','visual_hover'):
        if type(datos[k]) is not bool: raise ValueError('Selecciona activar o desactivar.')
    for k in ('visual_cover_path','visual_logo_path'):
        if datos[k] is not None and not isinstance(datos[k],str): raise ValueError('Referencia de imagen inválida.')
    return datos

def preparar_imagen(contenido,tipo):
    import io
    from PIL import Image,ImageOps,UnidentifiedImageError
    if tipo not in ('cover','logo') or not isinstance(contenido,bytes) or not contenido or len(contenido)>5*1024*1024:
        raise ValueError('Usa una imagen JPG o PNG de hasta 5 MB.')
    try:
        with Image.open(io.BytesIO(contenido)) as original:
            if original.format not in ('JPEG','PNG') or original.width*original.height>16_000_000:
                raise ValueError('Usa JPG/PNG con un máximo de 16 millones de píxeles.')
            imagen=ImageOps.exif_transpose(original).convert('RGBA' if tipo=='logo' else 'RGB')
            imagen.thumbnail((1600,800) if tipo=='cover' else (512,512))
            output=io.BytesIO();imagen.save(output,format='PNG' if tipo=='logo' else 'JPEG',**({} if tipo=='logo' else {'quality':85}))
            return output.getvalue()
    except (UnidentifiedImageError,OSError,Image.DecompressionBombError) as error:
        raise ValueError('No se pudo leer la imagen. Selecciona un JPG o PNG válido.') from error

def ruta_propia(ruta,usuario):
    import re
    return isinstance(ruta,str) and bool(re.fullmatch(re.escape(str(usuario))+r'/diseno/(?:cover_[0-9a-f]{32}\.jpg|logo_[0-9a-f]{32}\.png)',ruta))
