import copy
import unittest
from types import SimpleNamespace
from datetime import date
from unittest.mock import Mock
from controladores.agenda import ControladorAgenda
from controladores.analitica import analizar
from controladores.demostracion import preparar_demostracion
from controladores.reportes import ControladorReportes
from modelos.demostracion import AuditoriaDemostracion

class CuentaMemoria:
    def __init__(self): self.metadata={}; self.escrituras=0; self.filas=[]
    def actual(self): return SimpleNamespace(user_metadata=copy.deepcopy(self.metadata))
    def guardar(self,datos): self.metadata.update(copy.deepcopy(datos)); self.escrituras+=1
    def listar(self): return copy.deepcopy(self.filas)
    def crear(self,datos):
        from uuid import uuid4
        fila={**datos,'id':str(uuid4())};self.filas.append(fila);self.escrituras+=1
        return [copy.deepcopy(fila)]
    def cambiar_estado(self,identificador,estado):
        for fila in self.filas:
            if fila['id']==identificador:
                fila['estado']=estado;self.escrituras+=1;return [copy.deepcopy(fila)]
        raise PermissionError('Tarea ajena o inexistente.')
    def anteriores(self): return copy.deepcopy(self.metadata.get('agrotech_agenda',[]))
    def importar(self,datos,legacy_id):
        if any(f.get('legacy_id')==legacy_id for f in self.filas): return []
        return self.crear({**datos,'legacy_id':legacy_id})

class OperacionesTests(unittest.TestCase):
    def test_calculadoras_y_limites(self):
        from controladores.calculadora import ControladorCalculadora as C
        self.assertEqual(C.riego(2,10,80)['Agua bruta (m³)'],250)
        self.assertEqual(C.cosecha(2,3.5)['Producción (kg)'],7000)
        self.assertEqual(C.costos(2,1500)['Costo por ha (S/)'],750)
        for args in [(0,10,80),(2,10,0),(2,10,101),(2,float('nan'),80)]:
            with self.assertRaises(ValueError): C.riego(*args)
    def test_agenda_persistencia_y_estado(self):
        m=CuentaMemoria(); c=ControladorAgenda(m)
        c.agregar('Revisar goteo','2026-11-20',3,'Alta','Revisar conexiones')
        tarea=ControladorAgenda(m).listar()[0]
        self.assertEqual(tarea['titulo'],'Revisar goteo')
        self.assertEqual(c.resumen(c.listar(),date(2026,11,26))['vencidas'],1)
        c.cambiar_estado(tarea['id'],'Completada')
        self.assertEqual(c.resumen(c.listar())['activas'],0)
        c.cambiar_estado(tarea['id'],'Archivada')
        c.cambiar_estado(tarea['id'],'Pendiente')
        self.assertEqual(c.listar()[0]['estado'],'Pendiente')

    def test_agenda_impide_datos_invalidos(self):
        m=CuentaMemoria();c=ControladorAgenda(m)
        for titulo,fecha,modulo,prioridad in [('x','2026-11-20',1,'Alta'),('Revisión','fecha',1,'Alta'),('Revisión','2026-11-20',21,'Alta'),('Revisión','2026-11-20',1,'Crítica')]:
            with self.assertRaises(ValueError): c.agregar(titulo,fecha,modulo,prioridad)
        self.assertEqual(m.escrituras,0)
        with self.assertRaises(PermissionError): c.cambiar_estado('ajena','Completada')
        for n in range(51): c.agregar('Nueva tarea '+str(n),'2026-11-20',1,'Alta')
        self.assertEqual(len(c.listar()),51)

    def test_analitica_vacios_y_calidad(self):
        self.assertIsNone(analizar([],1)['calidad'])
        c=preparar_demostracion()
        for n,controlador in c.items():
            datos=analizar(controlador.listar(),n)
            self.assertEqual(datos['calidad'],1)
        row=c[1].listar()[0];row['datos'].pop('cultivo')
        a=analizar([row],1)
        self.assertEqual(a['calidad'],.8)
        self.assertEqual(a['completos'],0)

    def test_vista_previa_no_crea_auditoria(self):
        c=preparar_demostracion(); auditoria=Mock()
        reportes=ControladorReportes({n:ctrl.modelo for n,ctrl in c.items()},auditoria,'demostracion')
        for n in range(1,11): self.assertEqual(len(reportes.vista_previa(n)['filas']),3)
        self.assertFalse(auditoria.mock_calls)
        self.assertEqual(len(c[1].comparar_parcelas(c[1].listar())['filas']),3)

    def test_agenda_y_reportes_ui(self):
        from streamlit.testing.v1 import AppTest
        codigo='''from vistas.agenda import mostrar
from controladores.agenda import ControladorAgenda
from tests.test_operaciones import CuentaMemoria
mostrar(ControladorAgenda(CuentaMemoria()))
'''
        # Imports the test helper from an explicit path instead of relying on a tests package.
        codigo=codigo.replace('from tests.test_operaciones import CuentaMemoria','from test_operaciones import CuentaMemoria')
        import sys
        from pathlib import Path
        sys.path.insert(0,str(Path(__file__).resolve().parent))
        a=AppTest.from_string(codigo).run(timeout=30)
        self.assertFalse(a.exception)
        b=AppTest.from_string('''from vistas.aplicacion import reportes
from controladores.demostracion import preparar_demostracion
from controladores.reportes import ControladorReportes
from modelos.demostracion import AuditoriaDemostracion
c=preparar_demostracion()
reportes(ControladorReportes({n:v.modelo for n,v in c.items()},AuditoriaDemostracion(),'demostracion'))
''').run(timeout=30)
        self.assertFalse(b.exception)
        self.assertTrue(any(x.value=='Vista previa del documento' for x in b.subheader))

    def test_calculadoras_perfil_y_diseno_ui(self):
        from streamlit.testing.v1 import AppTest
        app=AppTest.from_string('from vistas.calculadora import mostrar; mostrar()').run(timeout=30)
        self.assertFalse(app.exception)
        perfil=AppTest.from_string('''from vistas.aplicacion import perfil_vista
from types import SimpleNamespace
from unittest.mock import Mock
controlador=Mock();controlador.avatar_url.return_value=None
perfil_vista(controlador,SimpleNamespace(email='ejemplo@example.com',user_metadata={}))
''').run(timeout=30)
        self.assertFalse(perfil.exception)
        diseno=AppTest.from_string('''from vistas.aplicacion import personalizar
from unittest.mock import Mock
personalizar(Mock())
''').run(timeout=30)
        self.assertFalse(diseno.exception)
        diseno.color_picker[0].set_value('#ffffff').run(timeout=30)
        self.assertFalse(diseno.exception)

if __name__=='__main__': unittest.main()
