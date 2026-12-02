import io,unittest
from unittest.mock import Mock
from pypdf import PdfReader
from controladores.reportes import ControladorReportes
from controladores.demostracion import preparar_demostracion
from modelos.demostracion import AuditoriaDemostracion

class ReportesClaros(unittest.TestCase):
    def test_resumen_cuenta_fichas_y_no_duplica_por_relacion(self):
        modelo=Mock()
        registros=[{'id':'a','codigo':'A','descripcion':'Uno','estatus_id':'Activo'}, {'id':'b','codigo':'B','descripcion':'Dos','estatus_id':'Pendiente'}]
        relaciones=[{'m1_id':'a','fecha_asignacion':'2026-11-30'}, {'m1_id':'a','fecha_asignacion':None}]
        modelo.listar.side_effect=lambda tipo='base':relaciones if tipo=='rel' else registros
        auditoria=Mock();c=ControladorReportes({1:modelo},auditoria,'usuario')
        p=c.vista_previa(1)
        self.assertEqual(p['resumen'],{'fichas':2,'filas':3,'con_asignacion':1,'sin_asignacion':1,'estados':{'Activo':1,'Pendiente':1}})
        self.assertEqual([f['Fecha de asignación'] for f in p['filas']],['2026-11-30','Sin fecha','Sin asignación'])
        self.assertFalse(auditoria.mock_calls)

    def test_diez_pdf_explican_alcance_y_demo(self):
        c=preparar_demostracion()
        reportes=ControladorReportes({n:v.modelo for n,v in c.items()},AuditoriaDemostracion(),'demostracion')
        for n in range(1,11):
            with self.subTest(reporte=n):
                d=reportes.preparar(n)
                texto=' '.join(p.extract_text() or '' for p in PdfReader(io.BytesIO(d['pdf'])).pages)
                for fragmento in ['DEMOSTRACIÓN','Origen y alcance','Resumen de los registros','Cómo leer la tabla','No calcula por sí solo','Fichas: 3']:
                    self.assertIn(fragmento,texto)
                self.assertEqual(d['resumen']['fichas'],3)

if __name__=='__main__': unittest.main()
