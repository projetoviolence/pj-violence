"""Adaptador de avaliação: somente exercícios predefinidos, sem entrada de relatos."""
from copy import deepcopy
from typing import Literal
from .scripts.motor_v3 import run

Operacao = Literal['catalogo','validar','comparar','cronologia','rastrear','referencias','privacidade','renderizar','relatorio']
Variacao = Literal['padrao','limite']

def fixtures(variacao):
    if variacao not in ('padrao','limite'):
        raise ValueError('Variação não reconhecida')
    lim = variacao == 'limite'
    original = 'Exercício de arquivo.\nModelo A.'
    revision = original if lim else 'Exercício de arquivo.\nModelo B.'
    fields = {'destinatario':'Unidade fictícia','assunto':'Exercício de revisão','texto':'Modelo de comunicação fictício.'}
    if lim: fields.pop('destinatario')
    cases = {
        'catalogo': {},
        'validar': {'modelo':'oficio','campos':fields},
        'comparar': {'original':original,'revisao':revision},
        'cronologia': {'itens':[{'descricao':'Exercício B','data':'2025-01-02'},{'descricao':'Exercício A','data':'2025-01-01'}]+([{'descricao':'Exercício sem data','data':None}] if lim else [])},
        'rastrear': {'fontes':{'A':original},'referencias':[{'fonte':'A','trecho':'Trecho inexistente' if lim else 'Modelo A.'}]},
        'referencias': {'referencias':[{'titulo':'Portal público (exemplo de formato)','url':'https://example.invalid' if lim else 'https://www.planalto.gov.br/','data_consulta':'2025-01-01'}]},
        'privacidade': {'texto':'Contato de teste: exemplo@example.invalid' if lim else 'Exercício sem dados pessoais.'},
        'renderizar': {'modelo':'oficio','campos':fields},
    }
    cases['relatorio']={'etapas':[{'operacao':op,**deepcopy(cases[op])} for op in ('validar','comparar','cronologia','rastrear')]}
    return cases

def demonstrar_motor_v31(operacao: Operacao, variacao: Variacao='padrao') -> dict:
    """Executa exemplo predefinido do motor 3.1.0. Recebe só operação e variação; não recebe relatos, identificadores nem arquivos."""
    all_cases=fixtures(variacao)
    if operacao not in all_cases:
        raise ValueError('Operação não reconhecida')
    result=run({'modo':'demonstracao_ficticia','operacao':operacao,**deepcopy(all_cases[operacao])})
    return {'variacao':variacao,**result}

def registrar_demonstracao(mcp, annotations_factory=None):
    if annotations_factory is None:
        from mcp.types import ToolAnnotations
        annotations_factory=ToolAnnotations
    mcp.add_tool(demonstrar_motor_v31,annotations=annotations_factory(readOnlyHint=True,destructiveHint=False,openWorldHint=False,idempotentHint=True))
