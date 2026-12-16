import unittest
import inspect
from violence_demo_v31 import adapter as a
class AdapterTests(unittest.TestCase):
    def test_catalog(self):
        self.assertEqual(len(a.listar_catalogo_demo()['resultado']['modelos']),18)
    def test_variants(self):
        for fn in a.FERRAMENTAS[1:]:
            for v in ('padrao','limite'):
                with self.subTest(fn=fn.__name__,v=v):
                    out=fn(v); self.assertEqual(out['variacao'],v); self.assertEqual(out['versao_motor'],'3.1.0')
    def test_missing(self):
        self.assertTrue(a.validar_oficio_demo()['resultado']['estrutura_demo_completa'])
        self.assertIn('destinatario',a.validar_oficio_demo('limite')['resultado']['campos_faltantes'])
    def test_compare(self):
        self.assertFalse(a.comparar_textos_demo()['resultado']['identicos'])
        self.assertTrue(a.comparar_textos_demo('limite')['resultado']['identicos'])
    def test_chronology(self): self.assertEqual(len(a.ordenar_datas_demo('limite')['resultado']['sem_data']),1)
    def test_trace(self): self.assertFalse(a.conferir_trecho_demo('limite')['resultado']['referencias'][0]['correspondencia_literal'])
    def test_reference(self):
        result=a.conferir_referencia_demo('limite')['resultado']['referencias'][0]
        self.assertFalse(result['verificacao_online']); self.assertTrue(result['avisos'])
    def test_privacy(self): self.assertEqual(a.detectar_padrao_demo('limite')['resultado']['padroes_detectados']['possivel_email'],1)
    def test_render(self): self.assertIn('[NÃO INFORMADO]',a.formatar_oficio_demo('limite')['resultado']['texto'])
    def test_report(self):
        out=a.consolidar_verificacoes_demo('limite')['resultado']
        self.assertEqual([x['operacao'] for x in out['etapas']],['validar','comparar','cronologia','rastrear'])
        self.assertTrue(out['validacao_humana_pendente'])
    def test_unknown(self):
        for fn in a.FERRAMENTAS[1:]:
            with self.assertRaises(ValueError): fn('outro')
    def test_no_free_input(self):
        for fn in a.FERRAMENTAS:
            with self.assertRaises(TypeError): fn(texto='não permitido')
    def test_registration_contract(self):
        class Fake:
            def __init__(self): self.tools=[]
            def add_tool(self,fn,**kw): self.tools.append((fn,kw))
        f=Fake(); a.registrar_demonstracao(f,lambda **kw:kw)
        self.assertEqual(len(f.tools),9)
        self.assertEqual(len({fn.__name__ for fn,kw in f.tools}),9)
        for fn,kw in f.tools:
            self.assertTrue(fn.__doc__)
            self.assertEqual(set(inspect.signature(fn).parameters),set() if fn is a.listar_catalogo_demo else {'variacao'})
            self.assertEqual(kw['annotations'],dict(readOnlyHint=True,destructiveHint=False,openWorldHint=False,idempotentHint=True))
        self.assertFalse(hasattr(a,'demonstrar_motor_v31'))
if __name__=='__main__': unittest.main()
