import unittest
from hashlib import sha256
from violence_demo_v31 import estruturas_v4 as a
class EstruturasTests(unittest.TestCase):
    def test_all_models(self):
        for m in a.Modelo.__args__:
            self.assertEqual(a.consultar_estrutura_modelo(m)['modelo'],m)
            self.assertTrue(a.gerar_modelo_em_branco(m)['texto'].startswith('# '))
    def test_valid_selection(self):
        r=a.conferir_selecao_campos('oficio',['destinatario','assunto','texto'])
        self.assertTrue(r['selecao_compativel_com_catalogo'])
    def test_missing_selection(self):
        r=a.conferir_selecao_campos('oficio',['assunto'])
        self.assertEqual(r['minimos_nao_selecionados'],['destinatario','texto'])
    def test_extra_field(self):
        self.assertEqual(a.conferir_selecao_campos('oficio',['processo'])['fora_do_modelo'],['processo'])
    def test_invalid_input(self):
        for x in ['nome de pessoa','cpf','texto livre']:
            with self.assertRaises(ValueError):a.conferir_selecao_campos('oficio',[x])
        with self.assertRaises(ValueError):a.consultar_estrutura_modelo('invalido')
    def test_duplicate(self):
        with self.assertRaises(ValueError):a.conferir_selecao_campos('oficio',['texto','texto'])
    def test_compare(self):
        r=a.comparar_estruturas_modelos('oficio','oficio')
        self.assertFalse(r['exclusivos_a']);self.assertFalse(r['exclusivos_b'])
        r=a.comparar_estruturas_modelos('oficio','ficha_legislativa')
        self.assertIn('destinatario',r['exclusivos_a']);self.assertIn('url',r['exclusivos_b'])
    def test_blank_hash(self):
        a1=a.gerar_modelo_em_branco('oficio',False);a2=a.gerar_modelo_em_branco('oficio',True)
        self.assertEqual(a1['sha256'],sha256(a1['texto'].encode()).hexdigest())
        self.assertNotEqual(a1['sha256'],a2['sha256']);self.assertNotIn('Fecho:',a1['texto'])
    def test_registration(self):
        class Fake:
            def __init__(self):self.reg=[]
            def add_tool(self,fn,**kw):self.reg.append((fn,kw))
        f=Fake();a.registrar_estruturas(f,lambda **kw:kw)
        self.assertEqual(len(f.reg),4)
        for fn,kw in f.reg:
            self.assertTrue(fn.__doc__);self.assertTrue(kw['annotations']['readOnlyHint'])
            self.assertFalse(kw['annotations']['destructiveHint']);self.assertFalse(kw['annotations']['openWorldHint'])
if __name__=='__main__':unittest.main()
