import unittest
from types import SimpleNamespace
from unittest.mock import Mock
from modelos.agenda import ModeloAgenda
from modelos.escenarios import ModeloEscenarios
from controladores.agenda import ControladorAgenda
from controladores.escenarios import ControladorEscenarios
from controladores.calculadora import ControladorCalculadora as C
from test_operaciones import CuentaMemoria

def cliente(filas):
    c=Mock();q=Mock()
    c.auth.get_user.return_value=SimpleNamespace(user=SimpleNamespace(id='propietario',user_metadata={}))
    c.table.return_value=q
    for name in ['select','eq','order','range','insert','update','upsert','limit']:
        getattr(q,name).return_value=q
    q.execute.return_value=SimpleNamespace(data=filas)
    return c,q

class NovaTests(unittest.TestCase):
    def test_portada_persistida_y_rechazo_de_rutas(self):
        from controladores.cuenta import ControladorCuenta
        m=Mock();c=ControladorCuenta(m)
        c.diseno('#41d6af','Mi finca',False,'equipo')
        m.guardar.assert_called_once_with({'agrotech_design':{'visual_color':'#41d6af','farm_name':'Mi finca','visual_effects':False,'visual_portada':'equipo'}})
        m.reset_mock()
        with self.assertRaises(ValueError): c.diseno('#41d6af','Mi finca',True,'../../secrets')
        m.guardar.assert_not_called()
    def test_agenda_filtro_propietario_y_confirmacion(self):
        c,q=cliente([{'id':'uno'}]);m=ModeloAgenda(c)
        m.cambiar_estado('uno','Completada')
        q.eq.assert_any_call('id','uno');q.eq.assert_any_call('usuario_id','propietario')
        m.crear({'titulo':'Revisar riego'})
        self.assertEqual(q.insert.call_args.args[0]['usuario_id'],'propietario')
        q.execute.return_value.data=[]
        with self.assertRaises(RuntimeError): m.cambiar_estado('ajena','Completada')
        with self.assertRaises(RuntimeError): m.crear({'titulo':'Otra tarea'})

    def test_agenda_migracion_idempotente_no_reinicia_estado(self):
        m=CuentaMemoria();c=ControladorAgenda(m)
        m.metadata['agrotech_agenda']=[{'id':'antigua','titulo':'Revisar riego','fecha':'2026-11-30','modulo':3,'prioridad':'Alta','estado':'Pendiente'}, {'id':'invalida'}]
        self.assertEqual(c.importar_anteriores(),{'importadas':1,'omitidas':1})
        c.cambiar_estado(c.listar()[0]['id'],'Completada')
        self.assertEqual(c.importar_anteriores()['importadas'],0)
        self.assertEqual(c.listar()[0]['estado'],'Completada')
        sdk,q=cliente([]);ModeloAgenda(sdk).importar({'titulo':'Revisión'},'antigua')
        self.assertTrue(q.upsert.call_args.kwargs['ignore_duplicates'])

    def test_escenarios_recalcula_y_guarda_lote(self):
        c,q=cliente([{'id':'uno'},{'id':'dos'},{'id':'tres'}])
        ctrl=ControladorEscenarios(ModeloEscenarios(c))
        filas=[{'Escenario':'Riego',**C.riego(2,10,80)}, {'Escenario':'Cosecha',**C.cosecha(2,3)}, {'Escenario':'Costos',**C.costos(2,1000)}]
        filas[0]['Agua bruta (m³)']=-999
        ctrl.guardar(filas)
        lote=q.insert.call_args.args[0]
        self.assertEqual(len(lote),3)
        self.assertEqual(lote[0]['datos']['Agua bruta (m³)'],250)
        self.assertTrue(all(r['usuario_id']=='propietario' for r in lote))
        q.reset_mock()
        with self.assertRaises(ValueError): ctrl.guardar([filas[0]]*3)
        with self.assertRaises(ValueError): ctrl.guardar([None]*3)
        q.insert.assert_not_called()
        q.execute.return_value.data=[]
        with self.assertRaises(RuntimeError): ctrl.guardar(filas)

    def test_sin_sesion_no_guarda(self):
        c,q=cliente([]);c.auth.get_user.return_value=SimpleNamespace(user=None)
        with self.assertRaises(PermissionError): ModeloAgenda(c).crear({})
        with self.assertRaises(PermissionError): ModeloEscenarios(c).guardar([])
        q.insert.assert_not_called()

if __name__=='__main__': unittest.main()
