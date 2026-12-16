import importlib, os, sys, unittest
from unittest.mock import patch
from starlette.testclient import TestClient
class EstruturasHTTP(unittest.TestCase):
    def test_tools(self):
        with patch.dict(os.environ,{'VIOLENCE_ENABLE_DEMO_V31':'1','VIOLENCE_ENABLE_ESTRUTURAS_V4':'1'}):
            sys.modules.pop('server',None)
            try:
                server=importlib.import_module('server')
                with TestClient(server.app) as c:
                    def rpc(method,params=None):
                        obj={'jsonrpc':'2.0','id':1,'method':method}
                        if params is not None:obj['params']=params
                        res=c.post('/mcp',json=obj,headers={'Accept':'application/json, text/event-stream','MCP-Protocol-Version':'2025-03-26'})
                        self.assertEqual(res.status_code,200,res.text)
                        return res.json()
                    names={t['name'] for t in rpc('tools/list')['result']['tools']}
                    self.assertEqual(len(names),15)
                    cases=[('consultar_estrutura_modelo',{'modelo':'memorando'}),('conferir_selecao_campos',{'modelo':'oficio','campos_selecionados':['assunto']}),('comparar_estruturas_modelos',{'modelo_a':'oficio','modelo_b':'memorando'}),('gerar_modelo_em_branco',{'modelo':'oficio','incluir_opcionais':False})]
                    for name,args in cases:
                        self.assertIn(name,names)
                        r=rpc('tools/call',{'name':name,'arguments':args})
                        self.assertFalse(r.get('result',{}).get('isError',False),str(r));self.assertNotIn('error',r)
                    r=rpc('tools/call',{'name':'conferir_selecao_campos','arguments':{'modelo':'oficio','campos_selecionados':['texto arbitrario']}})
                    self.assertTrue('error' in r or r.get('result',{}).get('isError',False))
            finally:sys.modules.pop('server',None)
