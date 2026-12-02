import json
import unittest
from controladores.demostracion import preparar_demostracion
from controladores.panel import resumen
from servicios.cartografia import construir

class MejorasPro(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.controladores=preparar_demostracion()

    def test_importacion_y_contorno_cruzado(self):
        c=self.controladores[1]
        geo=c.listar()[0]['datos']['geojson']
        for doc in [geo,{'type':'Feature','geometry':geo},{'type':'FeatureCollection','features':[{'type':'Feature','geometry':geo}]}]:
            self.assertEqual(c.importar_geojson(json.dumps(doc).encode()),[geo])
        for doc in [{}, {'type':'FeatureCollection','features':[]},
                    {'type':'Polygon','coordinates':[[[0,0],[1,1],[0,1],[1,0],[0,0]]]}]:
            with self.assertRaises(ValueError): c.importar_geojson(json.dumps(doc).encode())
        with self.assertRaises(ValueError): c.importar_geojson(b'x'*(2*1024*1024+1))

    def test_panel_no_mezcla_unidades(self):
        datos=resumen(self.controladores)
        self.assertEqual(datos['parcelas'],3)
        self.assertEqual(datos['toneladas'],27)
        self.assertEqual(datos['inventario'],3)
        self.assertEqual(datos['pendientes'],[])
        self.assertGreater(datos['area'],7)

    def test_capas_y_ajuste_mapa(self):
        rows=self.controladores[1].listar()
        html=construir([-9.93,-76.24],rows,'Satélite',rows[0]['datos']['geojson']).get_root().render()
        for fragment in ['World_Imagery','World_Topo_Map','openstreetmap','fitBounds','draw:created']:
            self.assertIn(fragment,html)

    def test_acceso_y_panel_ui(self):
        from streamlit.testing.v1 import AppTest
        from pathlib import Path
        app=AppTest.from_file(str(Path(__file__).resolve().parents[1]/'app.py')).run(timeout=30)
        self.assertFalse(app.exception)
        self.assertEqual(len(app.text_input),2)
        panel=AppTest.from_string('''from vistas.panel import mostrar
from controladores.demostracion import preparar_demostracion
mostrar(preparar_demostracion(),lambda destino:None)
''').run(timeout=30)
        self.assertFalse(panel.exception)
        panel.text_input[0].set_value('riego').run(timeout=30)
        self.assertFalse(panel.exception)
        self.assertEqual(len([b for b in panel.button if b.label=='Abrir actividad']),1)
