import unittest
from motor_v3 import run

def call(op,**kw):return run({'modo':'demonstracao_ficticia','operacao':op,**kw})['resultado']
class Tests(unittest.TestCase):
 def test_catalog(self):self.assertEqual(len(call('catalogo')['modelos']),18)
 def test_model_required(self):self.assertEqual(call('validar',modelo='oficio',campos={'assunto':'Arquivo fictício','texto':'Exercício.'})['campos_faltantes'],['destinatario'])
 def test_model_unknown(self):self.assertEqual(call('validar',modelo='oficio',campos={'outro':'a'})['campos_desconhecidos'],['outro'])
 def test_term(self):self.assertTrue(call('validar',modelo='termo_de_declaracao',campos={'fonte':'Personagem fictício','texto':'QUE leu o exemplo. E não mais disse.'})['estrutura_demo_completa'])
 def test_term_missing(self):self.assertFalse(call('validar',modelo='termo_de_declaracao',campos={'fonte':'Personagem fictício','texto':'Exemplo.'})['estrutura_demo_completa'])
 def test_diff(self):
  r=call('comparar',original='A\nB',revisao='A\nC');self.assertEqual(r['mudancas'][0]['operacao'],'replace');self.assertNotEqual(r['sha256_original'],r['sha256_revisao'])
 def test_same(self):self.assertTrue(call('comparar',original='A',revisao='A')['identicos'])
 def test_dates(self):
  r=call('cronologia',itens=[{'descricao':'Fim','data':'2020-02-02'},{'descricao':'Sem data'},{'descricao':'Início','data':'2020-02-01'}]);self.assertEqual(r['datas_informadas'][0]['descricao'],'Início');self.assertEqual(len(r['sem_data']),1)
 def test_bad_date(self):
  with self.assertRaises(ValueError):call('cronologia',itens=[{'descricao':'Exemplo','data':'2020-02-30'}])
 def test_trace(self):
  r=call('rastrear',fontes={'A':'Exemplo de arquivo'},referencias=[{'fonte':'A','trecho':'arquivo'},{'fonte':'A','trecho':'ausente'}]);self.assertEqual([x['correspondencia_literal'] for x in r['referencias']],[True,False])
 def test_refs(self):
  r=call('referencias',referencias=[{'titulo':'Exemplo','url':'https://www.planalto.gov.br','data_consulta':'2020-01-01'},{'titulo':'Exemplo','url':'https://gov.br.example.org','data_consulta':'2020-01-01'}]);self.assertEqual(r['referencias'][0]['avisos'],[]);self.assertTrue(r['referencias'][1]['avisos']);self.assertFalse(r['referencias'][0]['verificacao_online'])
 def test_privacy(self):self.assertEqual(call('privacidade',texto='exemplo@example.invalid')['padroes_detectados']['possivel_email'],1)
 def test_block_identifier(self):
  with self.assertRaises(ValueError):call('comparar',original='exemplo@example.invalid',revisao='A')
 def test_scope(self):
  with self.assertRaises(ValueError):run({'operacao':'catalogo'})
 def test_report(self):self.assertTrue(call('relatorio',etapas=[{'operacao':'validar','modelo':'oficio','campos':{}}])['validacao_humana_pendente'])
 def test_newline_only(self):
  r=call('comparar',original='A\n',revisao='A');self.assertFalse(r['identicos']);self.assertTrue(r['mudancas'])
 def test_diff_limit(self):
  with self.assertRaises(ValueError):call('comparar',original='A\n'*1501,revisao='B')
 def test_false_date(self):
  with self.assertRaises(ValueError):call('cronologia',itens=[{'descricao':'Exemplo','data':False}])
 def test_trace_source_type(self):
  with self.assertRaises(ValueError):call('rastrear',fontes={'A':1},referencias=[])
 def test_render_missing(self):
  r=call('renderizar',modelo='oficio',campos={'assunto':'Arquivo fictício','texto':'Exercício.'});self.assertIn('[NÃO INFORMADO]',r['texto']);self.assertTrue(r['revisao_humana_pendente'])
 def test_render_literal(self):
  r=call('renderizar',modelo='oficio',campos={'assunto':'Exemplo [destinatario]','texto':'Exercício.','destinatario':'Unidade fictícia'});self.assertIn('Exemplo [destinatario]',r['texto']);self.assertTrue(r['validacao']['estrutura_demo_completa'])
 def test_render_unknown(self):
  with self.assertRaises(ValueError):call('renderizar',modelo='oficio',campos={'extra':'Exemplo'})
 def test_render_privacy(self):
  with self.assertRaises(ValueError):call('renderizar',modelo='oficio',campos={'texto':'exemplo@example.invalid'})
 def test_nested_report(self):
  with self.assertRaises(ValueError):call('relatorio',etapas=[{'operacao':'relatorio'}])
 def test_empty_report(self):
  with self.assertRaises(ValueError):call('relatorio',etapas=[])
 def test_privacy_metadata(self):
  r=run({'modo':'demonstracao_ficticia','operacao':'privacidade','texto':'Exemplo'});self.assertEqual(r['versao_motor'],'3.1.0')
if __name__=='__main__':unittest.main(verbosity=2)
