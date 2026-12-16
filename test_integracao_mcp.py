"""Integração MCP local; requer SDK e httpx instalados."""
import os, sys, unittest, importlib
try:
    import mcp
    from starlette.testclient import TestClient
except ImportError:
    mcp = None

NOMES={'listar_catalogo_demo','validar_oficio_demo','comparar_textos_demo','ordenar_datas_demo','conferir_trecho_demo','conferir_referencia_demo','detectar_padrao_demo','formatar_oficio_demo','consolidar_verificacoes_demo'}

@unittest.skipIf(mcp is None, 'SDK MCP não instalado')
class Integracao(unittest.TestCase):
    def carregar(self, ativo):
        antigo=os.environ.get('VIOLENCE_ENABLE_DEMO_V31')
        def restaurar():
            if antigo is None: os.environ.pop('VIOLENCE_ENABLE_DEMO_V31',None)
            else: os.environ['VIOLENCE_ENABLE_DEMO_V31']=antigo
        self.addCleanup(restaurar)
        if ativo: os.environ['VIOLENCE_ENABLE_DEMO_V31']='1'
        else: os.environ.pop('VIOLENCE_ENABLE_DEMO_V31',None)
        sys.modules.pop('server',None)
        self.addCleanup(sys.modules.pop,'server',None)
        return importlib.import_module('server')
    def rpc(self, client, method, params=None, ident=1):
        payload={'jsonrpc':'2.0','id':ident,'method':method}
        if params is not None: payload['params']=params
        response=client.post('/mcp',json=payload,headers={'Accept':'application/json, text/event-stream','MCP-Protocol-Version':'2025-03-26'})
        self.assertEqual(response.status_code,200,response.text)
        return response.json()
    def test_desabilitado(self):
        with TestClient(self.carregar(False).app) as client:
            tools=self.rpc(client,'tools/list')['result']['tools']
            self.assertEqual({t['name'] for t in tools},{'listar_modelos','consultar_modelo'})
    def test_ativo_catalogo_e_rotas(self):
        with TestClient(self.carregar(True).app) as client:
            tools=self.rpc(client,'tools/list')['result']['tools']; byname={t['name']:t for t in tools}
            self.assertEqual(set(byname),NOMES|{'listar_modelos','consultar_modelo'})
            for name in NOMES:
                tool=byname[name]
                self.assertEqual(set(tool['inputSchema'].get('properties',{})),set() if name=='listar_catalogo_demo' else {'variacao'})
                for k,v in [('readOnlyHint',True),('openWorldHint',False),('destructiveHint',False)]: self.assertEqual(tool['annotations'][k],v)
                for args in ([{}] if name=='listar_catalogo_demo' else [{'variacao':'padrao'},{'variacao':'limite'}]):
                    result=self.rpc(client,'tools/call',{'name':name,'arguments':args})['result']
                    self.assertFalse(result.get('isError',False),str(result))
            for name,args in [('listar_modelos',{}),('consultar_modelo',{'tipo':'oficio'})]:
                result=self.rpc(client,'tools/call',{'name':name,'arguments':args})['result'];self.assertFalse(result.get('isError',False))
            for name,args in [('validar_oficio_demo',{'variacao':'inexistente'}),('demonstrar_motor_v31',{'operacao':'catalogo'})]:
                result=self.rpc(client,'tools/call',{'name':name,'arguments':args})
                self.assertTrue('error' in result or result.get('result',{}).get('isError',False))
            for url in ['/','/suporte','/privacidade','/termos','/style.css','/health']:
                self.assertEqual(client.get(url).status_code,200)
if __name__=='__main__': unittest.main()
