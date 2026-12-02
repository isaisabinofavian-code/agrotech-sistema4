import unittest
from unittest.mock import Mock
from controladores.cuenta import ControladorCuenta
from controladores.demostracion import preparar_demostracion
from servicios.geografia import medir_geometria
from modelos.demostracion import AuditoriaDemostracion
from controladores.reportes import ControladorReportes

class PresentacionTests(unittest.TestCase):
    def test_correo_con_s(self):
        for crear in (False,True):
            modelo=Mock()
            ControladorCuenta(modelo).acceso('susana@senati.pe','Ejemplo123!',crear)
            (modelo.registrar if crear else modelo.ingresar).assert_called_once()

    def test_area_perimetro_huecos_y_multiplos(self):
        exterior=[[0,0],[.001,0],[.001,.001],[0,.001],[0,0]]
        interior=[[.0002,.0002],[.0004,.0002],[.0004,.0004],[.0002,.0004],[.0002,.0002]]
        simple=medir_geometria({'type':'Polygon','coordinates':[exterior]})
        self.assertAlmostEqual(simple['metros_cuadrados'],12309.07,delta=1)
        self.assertAlmostEqual(simple['perimetro_m'],443.79,delta=.1)
        hueco=medir_geometria({'type':'Polygon','coordinates':[exterior,interior]})
        self.assertLess(hueco['hectareas'],simple['hectareas'])
        self.assertGreater(hueco['perimetro_m'],simple['perimetro_m'])
        multi=medir_geometria({'type':'MultiPolygon','coordinates':[[exterior]]})
        self.assertEqual(multi,simple)
        with self.assertRaises(ValueError):
            medir_geometria({'type':'Polygon','coordinates':[exterior[:-1]]})

    def test_ejemplos_y_diez_pdf(self):
        controladores=preparar_demostracion()
        self.assertEqual(len(controladores),20)
        self.assertEqual(sum(len(c.listar()) for c in controladores.values()),81)
        for n,c in controladores.items():
            self.assertEqual(len(c.listar()),len(c.listar('rel')))
            self.assertEqual(len(c.listar()),len(c.listar('config')))
            for r in c.listar():
                self.assertTrue(r['codigo'].startswith('DEMO-'))
                c.validar_datos(r['datos'])
        informes=ControladorReportes({n:c.modelo for n,c in controladores.items()},AuditoriaDemostracion(),'demostracion')
        for n in range(1,11):
            r=informes.preparar(n)
            self.assertTrue(r['pdf'].startswith(b'%PDF'))
            self.assertTrue(all('DEMO' in f['Código'] for f in r['filas']))
        self.assertEqual(controladores[16].entrenar('Palta')['validacion'],5)

    def test_pantallas_ejemplos(self):
        from streamlit.testing.v1 import AppTest
        a=AppTest.from_string('from vistas.demostracion import mostrar; mostrar()').run(timeout=30)
        self.assertFalse(a.exception)
        for n in range(2,21):
            a.selectbox[0].select(n).run(timeout=30)
            self.assertFalse(a.exception,[(e.message) for e in a.exception])

if __name__=='__main__': unittest.main()
