import ast
import copy
import hashlib
import io
import unittest
from datetime import date, timedelta
from importlib import import_module
from pathlib import Path
from config.modulos import MODULOS, CAMPOS, NUMERICOS, REPORTES

class Memoria:
    def __init__(self, modulo):
        self.modulo=modulo
        self.rows={"base":[],"config":[],"rel":[]}
        self.writes=0
    def listar(self,tipo="base"):
        return copy.deepcopy(self.rows[tipo])
    def obtener(self,rid,tipo="base"):
        return next((copy.deepcopy(r) for r in self.rows[tipo] if r["id"]==rid),None)
    def crear(self,data,tipo="base"):
        self.writes+=1
        row=dict(data,id=f"{tipo}-{self.writes}")
        self.rows[tipo].append(row)
        return [row]
    def actualizar(self,rid,usuario,data,tipo="base"):
        self.writes+=1
        row=next(r for r in self.rows[tipo] if r["id"]==rid and r["creado_por"]==usuario)
        row.update(data)
        return [row]
    def eliminar(self,rid,usuario,tipo="base"):
        self.writes+=1
        self.rows[tipo]=[r for r in self.rows[tipo] if not(r["id"]==rid and r["creado_por"]==usuario)]
        return []

def ctrl(numero):
    model=Memoria(numero)
    klass=getattr(import_module(f"controladores.m{numero:02}"),f"ControladorM{numero:02}")
    return klass(model,"u-1"),model

def valores(numero):
    result={}
    for field in CAMPOS[numero]:
        if field in NUMERICOS: result[field]=10
        elif field.startswith("fecha") or field=="fecha": result[field]="2026-11-17"
        else: result[field]="Prueba"
    if numero==12: result.update(entradas=20,salidas=3)
    return result

class MVC(unittest.TestCase):
    def test_veinte_controladores_crud(self):
        for n in range(1,21):
            with self.subTest(modulo=n):
                c,m=ctrl(n)
                row=c.crear(f"C{n}","Ficha","Activo","2026-11-17",valores(n))[0]
                c.editar(row["id"],f"C{n}","Actualizada","Pendiente","2026-11-17",valores(n))
                self.assertEqual(m.rows["base"][0]["descripcion"],"Actualizada")
                c.configurar(row["id"],"umbral","30",1)
                conf=m.rows["config"][0]
                c.configurar(row["id"],"umbral","40",2,conf["id"])
                c.asignar(row["id"])
                with self.assertRaises(ValueError): c.asignar(row["id"])
                rel=m.rows["rel"][0]
                c.estado_asignacion(rel["id"],"Finalizado")
                c.eliminar(rel["id"],True,"rel")
                c.eliminar(conf["id"],True,"config")
                c.eliminar(row["id"],True)
                self.assertEqual(m.rows,{"base":[],"config":[],"rel":[]})

    def test_reglas_antes_de_persistir(self):
        for n in range(1,21):
            c,m=ctrl(n)
            data=valores(n)
            data.pop(c.obligatorios[0])
            with self.assertRaises(ValueError):
                c.crear("X","Ficha","Activo","2026-11-17",data)
            self.assertEqual(m.writes,0)
        c,m=ctrl(12)
        with self.assertRaises(ValueError):
            c.crear("X","Ficha","Activo","2026-11-17",dict(valores(12),entradas=1,salidas=2))
        self.assertEqual(m.writes,0)

    def test_propiedad(self):
        c,m=ctrl(1)
        m.rows["base"]=[{"id":"ajeno","creado_por":"otro","datos":valores(1)}]
        with self.assertRaises(PermissionError):
            c.editar("ajeno","X","Ficha","Activo","2026-11-17",valores(1))
        with self.assertRaises(PermissionError): c.eliminar("ajeno",True)
        with self.assertRaises(PermissionError): c.asignar("ajeno")
        self.assertEqual(m.writes,0)

    def test_indicadores(self):
        c,_=ctrl(8)
        self.assertEqual(c.validar_datos(dict(valores(8),hectareas=2,toneladas=6))["rendimiento_t_ha"],3)
        c,_=ctrl(12)
        self.assertEqual(c.validar_datos(valores(12))["stock"],17)
        c,_=ctrl(20)
        self.assertEqual(c.validar_datos(dict(valores(20),agua_m3=100,toneladas=2))["eficiencia_kg_m3"],20)
        c,_=ctrl(14)
        self.assertEqual(c.validar_datos(dict(valores(14),hectareas=2,costo_soles=50))["costo_por_hectarea"],25)

    def test_prediccion_supervisada(self):
        c,m=ctrl(16)
        for i in range(40):
            datos=dict(valores(16),cultivo="Maíz",hectareas=1+i%5,lluvia_mm=10+i,temperatura_c=20+i%7)
            datos["rendimiento_t_ha"]=2+.3*datos["hectareas"]+.01*datos["lluvia_mm"]
            m.rows["base"].append({"id":str(i),"creado_por":"u-1","fecha":str(date(2026,1,1)+timedelta(days=i//2)),"datos":datos})
        modelo=c.entrenar("Maíz")
        self.assertGreaterEqual(modelo["entrenamiento"],10)
        self.assertGreaterEqual(modelo["validacion"],3)
        salida=c.predecir(modelo,2,30,24)
        self.assertGreater(salida["toneladas"],0)
        self.assertLess(modelo["mae_validacion"],modelo["mae_promedio"])
        with self.assertRaises(ValueError): c.entrenar("Café")

    def test_dependencias_mvc(self):
        base=Path(__file__).resolve().parents[1]
        for folder in ("controladores","modelos"):
            for file in (base/folder).glob("*.py"):
                source=file.read_text(encoding="utf8")
                self.assertNotIn("import streamlit",source,str(file))
        for file in (base/"vistas").glob("*.py"):
            source=file.read_text(encoding="utf8")
            self.assertNotIn(".table(",source,str(file))
            self.assertNotIn(".execute(",source,str(file))
        for n in range(1,21):
            for folder in ("modelos","controladores","vistas"):
                self.assertTrue((base/folder/f"m{n:02}.py").exists())

    def test_esquema(self):
        base=Path(__file__).resolve().parents[1]
        sql=(base/"sql/01_instalacion_limpia.sql").read_text(encoding="utf8")
        self.assertEqual(sql.count("create table public."),62)
        for n in range(1,21):
            for table in (f"tbl_4_m{n}_base",f"tbl_4_m{n}_config",f"rel_4_m{n}_entidad"):
                self.assertIn("create table public."+table+" ",sql)
                self.assertIn("alter table public."+table+" enable row level security",sql)

class Auditoria:
    def __init__(self): self.logs=[]
    def registrar(self,payload):
        row=dict(payload,id=str(len(self.logs)+1))
        self.logs.append(row)
        return row
    def completar(self,rid,usuario,archivo_hash):
        row=next(r for r in self.logs if r["id"]==rid)
        row["archivo_sha256"]=archivo_hash

class Reportes(unittest.TestCase):
    def test_mapeo_diez_reportes(self):
        from controladores.reportes import ControladorReportes
        from pypdf import PdfReader
        models={}
        for n in range(1,21):
            c,m=ctrl(n)
            row=c.crear(f"M{n}","Contenido de prueba","Activo","2026-11-17",valores(n))[0]
            c.asignar(row["id"])
            models[n]=m
        audit=Auditoria()
        reporter=ControladorReportes(models,audit,"u-1")
        for n in range(1,11):
            result=reporter.preparar(n)
            self.assertEqual(result["filas"][0]["Código"],f"M{n}")
            self.assertEqual(audit.logs[-1]["modulo_origen"],n)
            self.assertEqual(result["hash_archivo"],hashlib.sha256(result["pdf"]).hexdigest())
            doc=PdfReader(io.BytesIO(result["pdf"]))
            text=" ".join(p.extract_text() or "" for p in doc.pages)
            self.assertIn(f"M{n}",text)
            self.assertIn(result["hash_datos"],text.replace("\n","").replace(" ",""))


class Gateway(unittest.TestCase):
    def test_persistencia_con_confirmacion(self):
        from modelos.m01 import ModeloM01
        class Query:
            def __init__(self):
                self.filters=[]
                self.data=[]
            def update(self,payload): self.payload=payload; return self
            def eq(self,key,value): self.filters.append((key,value)); return self
            def execute(self): return self
        class Client:
            def __init__(self): self.query=Query()
            def table(self,name): self.table_name=name; return self.query
        cliente=Client()
        model=ModeloM01(cliente)
        with self.assertRaises(RuntimeError):
            model.actualizar("registro","usuario",{"descripcion":"Nueva"})
        self.assertEqual(cliente.table_name,"tbl_4_m1_base")
        self.assertIn(("creado_por","usuario"),cliente.query.filters)
        cliente.query.data=[{"id":"registro"}]
        self.assertEqual(model.actualizar("registro","usuario",{})[0]["id"],"registro")

if __name__=="__main__":
    unittest.main()
