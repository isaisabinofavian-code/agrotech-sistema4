import io,unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock
from PIL import Image
from controladores.cuenta import ControladorCuenta
from controladores.diseno import validar,preparar_imagen,DEFAULTS
from servicios.errores import explicar

class AmpliacionTests(unittest.TestCase):
    def test_diseno_validado_no_escribe_con_opciones_invalidas(self):
        m=Mock();m.actual.return_value=SimpleNamespace(id='usuario')
        c=ControladorCuenta(m)
        for opciones in [{'visual_size':35},{'visual_columns':True},{'visual_font':'<script>'},{'css':'color:red'}]:
            with self.assertRaises(ValueError): c.diseno_ampliado('#41d6af','Finca',True,'agua',opciones)
        m.guardar.assert_not_called();m.subir_diseno.assert_not_called()
        d=c.diseno_ampliado('#41d6af','Finca',False,'agua',{'visual_font':'Moderna','visual_size':18})
        self.assertEqual(d['visual_size'],18)
        self.assertEqual(m.guardar.call_args.args[0]['agrotech_design']['visual_font'],'Moderna')

    def test_imagenes_corruptas_y_rutas_ajenas_no_se_guardan(self):
        m=Mock();m.actual.return_value=SimpleNamespace(id='usuario');c=ControladorCuenta(m)
        for ruta in ['otro/diseno/cover_'+'a'*32+'.jpg','usuario/diseno/../../secreto.jpg']:
            with self.assertRaises(PermissionError): c.diseno_ampliado('#41d6af','Finca',True,'agua',{'visual_cover_path':ruta})
        with self.assertRaises(ValueError): c.diseno_ampliado('#41d6af','Finca',True,'agua',{}, {'cover':b'archivo falso'})
        m.guardar.assert_not_called();m.subir_diseno.assert_not_called()
        imagen=io.BytesIO();Image.new('RGB',(2000,1000),'green').save(imagen,'PNG')
        r=preparar_imagen(imagen.getvalue(),'cover')
        with Image.open(io.BytesIO(r)) as p:self.assertLessEqual(p.width,1600);self.assertLessEqual(p.height,800)

    def test_error_de_tabla_es_entendible_sin_filtrar_detalles(self):
        class Error(Exception): code='PGRST205'
        mensaje,codigo=explicar(Error('API KEY SUPER_SECRETA'))
        self.assertEqual(codigo,'TABLA_FALTANTE');self.assertIn('SQL 03',mensaje);self.assertNotIn('SUPER_SECRETA',mensaje)

    def test_guardado_cuenta_requiere_confirmacion(self):
        from modelos.cuenta import ModeloCuenta
        sdk=Mock();sdk.auth.update_user.return_value=SimpleNamespace(user=None)
        with self.assertRaises(RuntimeError): ModeloCuenta(sdk).guardar({'dato':'x'})

    def test_agenda_demo_y_datos_separados(self):
        from controladores.agenda_demo import preparar_agenda
        a=preparar_agenda();b=preparar_agenda()
        tarea=a.listar()[0];a.cambiar_estado(tarea['id'],'Completada')
        self.assertEqual(a.listar()[0]['estado'],'Completada')
        self.assertEqual(b.listar()[0]['estado'],'Pendiente')

    def test_pantallas_vacias_y_boton_pdf_deshabilitado(self):
        from streamlit.testing.v1 import AppTest
        a=AppTest.from_string('''from vistas.aplicacion import reportes
from unittest.mock import Mock
c=Mock();c.vista_previa.return_value={'titulo':'Prueba','filas':[],'origen':'Parcelas','alcance':'Listado','resumen':{'fichas':0,'filas':0,'con_asignacion':0,'sin_asignacion':0,'estados':{}}}
reportes(c)
''').run(timeout=30)
        self.assertFalse(a.exception)
        a.radio[0].set_value('Mis registros de Supabase').run(timeout=30)
        self.assertTrue(next(b for b in a.button if b.label=='Preparar reporte').disabled)
        next(b for b in a.button if b.label=='Ver ejemplos completos').click().run(timeout=30)
        a.button[[b.label for b in a.button].index('Preparar PDF de ejemplo')].click().run(timeout=30)
        self.assertFalse(a.exception)
        b=AppTest.from_string('from vistas.analitica import mostrar; mostrar([],1)').run(timeout=30)
        self.assertFalse(b.exception)
        self.assertTrue(len(b.dataframe)>0)

    def test_agenda_faltante_permite_practicar(self):
        from streamlit.testing.v1 import AppTest
        a=AppTest.from_string('''from vistas.agenda import mostrar
from unittest.mock import Mock
class FaltaTabla(Exception): code='PGRST205'
c=Mock();c.listar.side_effect=FaltaTabla('schema cache')
mostrar(c)
''').run(timeout=30)
        self.assertFalse(a.exception)
        self.assertTrue(any(b.label=='Abrir agenda de ejemplo' for b in a.button))
        next(b for b in a.button if b.label=='Abrir agenda de ejemplo').click().run(timeout=30)
        self.assertFalse(a.exception)
        self.assertTrue(any(b.label=='Guardar solo en DEMO' for b in a.button))

    def test_inicio_sin_registros_ofrece_muestras_y_panel_demo(self):
        from streamlit.testing.v1 import AppTest
        a=AppTest.from_string('''from vistas.panel import mostrar
from unittest.mock import Mock
c={n:Mock() for n in range(1,21)}
for x in c.values(): x.listar.return_value=[]
mostrar(c,lambda destino:None)
''').run(timeout=30)
        self.assertFalse(a.exception)
        next(b for b in a.button if b.label=='Ver indicadores y actividad de ejemplo').click().run(timeout=30)
        self.assertFalse(a.exception)
        self.assertEqual(a.metric[0].value,'3')

if __name__=='__main__': unittest.main()
