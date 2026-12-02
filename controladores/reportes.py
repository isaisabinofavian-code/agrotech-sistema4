import hashlib
import json
from collections import Counter
from config.modulos import REPORTES,MODULOS
from servicios.pdf import crear_pdf

class ControladorReportes:
    def __init__(self, modelos, auditoria, usuario):
        self.modelos, self.auditoria, self.usuario = modelos, auditoria, usuario

    def vista_previa(self, numero):
        if type(numero) is not int or not 1 <= numero <= 10:
            raise ValueError("Reporte inexistente.")
        titulo = REPORTES[numero - 1][0]
        modelo = self.modelos[numero]
        relaciones = modelo.listar("rel")
        registros=modelo.listar()
        con_asignacion=0
        filas = []
        for registro in sorted(registros,key=lambda r:str(r.get('codigo',''))):
            relacionadas = [r for r in relaciones if str(r.get(f"m{numero}_id")) == str(registro["id"])]
            con_asignacion+=bool(relacionadas)
            relacionadas.sort(key=lambda r:(not bool(r.get('fecha_asignacion')), str(r.get('fecha_asignacion') or ''), str(r.get('id') or '')))
            for relacion in relacionadas or [{}]:
                filas.append({
                    "Código": registro.get("codigo"),
                    "Descripción": registro.get("descripcion"),
                    "Estado": registro.get("estatus_id"),
                    "Fecha de asignación": relacion.get("fecha_asignacion") or ("Sin fecha" if relacion else "Sin asignación"),
                })
        resumen={'fichas':len(registros),'filas':len(filas),'con_asignacion':con_asignacion,
                 'sin_asignacion':len(registros)-con_asignacion,
                 'estados':dict(Counter(str(r.get('estatus_id') or 'Sin registrar') for r in registros))}
        return {'titulo':titulo,'filas':filas,'resumen':resumen,'origen':MODULOS[numero-1],
                'alcance':'Listado académico de identificación, estado y asignación. No calcula por sí solo consumo de agua, rendimiento, costos ni certifica cumplimiento.'}

    def preparar(self, numero):
        previa=self.vista_previa(numero)
        titulo,filas=previa['titulo'],previa['filas']
        canonico = json.dumps({"reporte": numero, "filas": filas}, ensure_ascii=False, sort_keys=True, default=str)
        huella = hashlib.sha256(canonico.encode("utf-8")).hexdigest()
        log = self.auditoria.registrar({
            "tipo_reporte": titulo, "modulo_origen": numero,
            "hash_sha256": huella, "usuario_id": self.usuario,
            "snapshot": json.loads(canonico),
        })
        for fila in filas:
            fila["Hash de datos SHA-256"] = log["hash_sha256"]
        r=previa['resumen']
        estado='; '.join(f'{k}: {v}' for k,v in sorted(r['estados'].items())) or 'Sin registros'
        secciones=[
            ('Origen y alcance',f"Módulo {numero:02d}: {previa['origen']}. {previa['alcance']} El título conserva la plantilla del profesor."),
            ('Resumen de los registros',f"Fichas: {r['fichas']}. Con asignación: {r['con_asignacion']}. Sin asignación: {r['sin_asignacion']}. Filas de detalle: {r['filas']}. Estados: {estado}."),
            ('Cómo leer la tabla','Orden por código y fecha de asignación ascendente, con fechas sin dato al final. Código identifica la ficha; descripción explica lo registrado; estado es el valor guardado; fecha de asignación indica cuándo se vinculó. Una ficha puede aparecer varias veces si tiene varias asignaciones. Sin asignación significa que no tiene vínculo; Sin fecha indica que el vínculo no incluye fecha.'),
        ]
        if self.usuario=='demostracion': secciones.insert(0,('DEMOSTRACIÓN','Datos ficticios para practicar. No corresponden a una operación real en Supabase.'))
        lectura=[{k:v for k,v in row.items() if k!='Hash de datos SHA-256'} for row in filas]
        pdf = crear_pdf(titulo, lectura, "Hash de datos: " + log["hash_sha256"],secciones=secciones)
        archivo_hash = hashlib.sha256(pdf).hexdigest()
        self.auditoria.completar(log["id"], self.usuario, archivo_hash)
        return {"pdf": pdf, "filas": filas, "hash_datos": huella, "hash_archivo": archivo_hash,'resumen':r}
