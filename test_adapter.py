import unittest
from violence_demo_v31.adapter import demonstrar_motor_v31 as demo, registrar_demonstracao, fixtures
class AdapterTests(unittest.TestCase):
    def test_all_cases(self):
        for variant in ('padrao','limite'):
            for op in fixtures(variant):
                with self.subTest(op=op,variant=variant):
                    out=demo(op,variant); self.assertEqual(out['operacao'],op); self.assertEqual(out['versao_motor'],'3.1.0')
    def test_catalog(self): self.assertEqual(len(demo('catalogo')['resultado']['modelos']),18)
    def test_missing(self): self.assertIn('destinatario',demo('validar','limite')['resultado']['campos_faltantes'])
    def test_compare(self): self.assertFalse(demo('comparar')['resultado']['identicos']); self.assertTrue(demo('comparar','limite')['resultado']['identicos'])
    def test_chronology(self): self.assertEqual(len(demo('cronologia','limite')['resultado']['sem_data']),1)
    def test_trace(self): self.assertFalse(demo('rastrear','limite')['resultado']['referencias'][0]['correspondencia_literal'])
    def test_reference(self): self.assertFalse(demo('referencias')['resultado']['referencias'][0]['verificacao_online'])
    def test_privacy(self): self.assertEqual(demo('privacidade','limite')['resultado']['padroes_detectados']['possivel_email'],1)
    def test_render(self): self.assertIn('[NÃO INFORMADO]',demo('renderizar','limite')['resultado']['texto'])
    def test_unknown(self):
        with self.assertRaises(ValueError): demo('outro')
        with self.assertRaises(ValueError): demo('catalogo','outro')
    def test_no_free_input(self):
        with self.assertRaises(TypeError): demo('catalogo',texto='não permitido')
    def test_registration_contract(self):
        class Fake:
            def add_tool(self,fn,**kw): self.fn=fn; self.kw=kw
        f=Fake(); registrar_demonstracao(f,lambda **kw:kw)
        self.assertIs(f.fn,demo); self.assertEqual(f.kw['annotations'],dict(readOnlyHint=True,destructiveHint=False,openWorldHint=False,idempotentHint=True))
if __name__=='__main__': unittest.main()
