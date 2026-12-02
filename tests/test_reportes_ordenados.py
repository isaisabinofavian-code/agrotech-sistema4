import unittest
from unittest.mock import Mock
from controladores.reportes import ControladorReportes
from streamlit.testing.v1 import AppTest

PANTALLA = '''from unittest.mock import Mock
from vistas.reportes import mostrar
import streamlit as st
if 'real' not in st.session_state:
    c=Mock(); c.usuario='real'; c.vista_previa.side_effect=RuntimeError('sin conexión real')
    st.session_state['real']=c
mostrar(st.session_state['real'])
'''

class ReportesOrdenados(unittest.TestCase):
    def test_ejemplo_llena_la_vista_sin_consultar_supabase(self):
        a=AppTest.from_string(PANTALLA).run(timeout=30)
        self.assertFalse(a.exception)
        a.session_state['real'].vista_previa.assert_not_called()
        self.assertEqual(a.metric[0].value, '3')
        tabla=a.dataframe[0].value
        self.assertEqual(list(tabla['Código']), ['DEMO-M01-001','DEMO-M01-002','DEMO-M01-003'])
        self.assertTrue(all('Parcela' in x for x in tabla['Descripción']))
        self.assertFalse(any('no tiene registros' in x.value for x in a.info))
        next(b for b in a.button if b.label=='Preparar PDF de ejemplo').click().run(timeout=30)
        self.assertFalse(a.exception)
        self.assertEqual(a.session_state['reportes_archivo'][:2], ('Ejemplos guiados (DEMO)',1))
        a.selectbox[0].set_value(2).run(timeout=30)
        self.assertFalse(a.exception)
        self.assertFalse(any(x.value=='PDF de ejemplo listo para descargar.' for x in a.success))
        self.assertTrue(all('DEMO-M02' in x for x in a.dataframe[0].value['Código']))

    def test_fallo_real_no_bloquea_ejemplos_ni_filtra_pdf(self):
        a=AppTest.from_string(PANTALLA).run(timeout=30)
        next(b for b in a.button if b.label=='Preparar PDF de ejemplo').click().run(timeout=30)
        a.radio[0].set_value('Mis registros de Supabase').run(timeout=30)
        self.assertFalse(a.exception)
        self.assertTrue(a.error)
        self.assertFalse(a.get('download_button'))
        next(b for b in a.button if b.label=='Ver ejemplos completos').click().run(timeout=30)
        self.assertFalse(a.exception)
        self.assertEqual(a.metric[0].value,'3')

    def test_los_diez_ejemplos_en_pantalla_tienen_detalle(self):
        a=AppTest.from_string(PANTALLA).run(timeout=30)
        for numero in range(1,11):
            with self.subTest(numero=numero):
                a.selectbox[0].set_value(numero).run(timeout=30)
                self.assertFalse(a.exception)
                self.assertEqual(a.metric[0].value, '3')
                tabla=a.dataframe[0].value
                self.assertEqual(len(tabla),3)
                self.assertEqual(list(tabla['Código']),sorted(tabla['Código']))
                self.assertTrue(all(f'DEMO-M{numero:02}' in x for x in tabla['Código']))

    def test_asignaciones_se_ordenan_con_fechas_vacias_al_final(self):
        m=Mock()
        filas=[{'id':'b','codigo':'B','descripcion':'Segundo','estatus_id':'Activo'},
               {'id':'a','codigo':'A','descripcion':'Primero','estatus_id':'Activo'}]
        rel=[{'m1_id':'a','fecha_asignacion':None},
             {'m1_id':'a','fecha_asignacion':'2026-12-02'},
             {'m1_id':'a','fecha_asignacion':'2026-12-01'}]
        m.listar.side_effect=lambda tipo='base': rel if tipo=='rel' else filas
        c=ControladorReportes({1:m},Mock(),'real')
        previa=c.vista_previa(1)
        self.assertEqual([x['Código'] for x in previa['filas']],['A','A','A','B'])
        self.assertEqual([x['Fecha de asignación'] for x in previa['filas']],
                         ['2026-12-01','2026-12-02','Sin fecha','Sin asignación'])
        self.assertEqual(previa['resumen']['fichas'],2)

if __name__=='__main__': unittest.main()
