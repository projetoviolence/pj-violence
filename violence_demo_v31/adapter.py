"""Ferramentas independentes para exercícios fictícios predefinidos."""
from copy import deepcopy
from typing import Literal
from .scripts.motor_v3 import CAT, AVISO, validate, compare, chronology, trace, reference, privacy, render_demo

Variacao = Literal['padrao','limite']

def fixtures(variacao):
    if variacao not in ('padrao','limite'):
        raise ValueError('Variação não reconhecida')
    lim = variacao == 'limite'
    original = 'Exercício de arquivo.\nModelo A.'
    revision = original if lim else 'Exercício de arquivo.\nModelo B.'
    fields = {'destinatario':'Unidade fictícia','assunto':'Exercício de revisão','texto':'Modelo de comunicação fictício.'}
    if lim:
        fields.pop('destinatario')
    return {
        'validar': {'modelo':'oficio','campos':fields},
        'comparar': {'original':original,'revisao':revision},
        'cronologia': {'itens':[{'descricao':'Exercício B','data':'2025-01-02'},{'descricao':'Exercício A','data':'2025-01-01'}]+([{'descricao':'Exercício sem data','data':None}] if lim else [])},
        'rastrear': {'fontes':{'A':original},'referencias':[{'fonte':'A','trecho':'Trecho inexistente' if lim else 'Modelo A.'}]},
        'referencias': {'referencias':[{'titulo':'Portal público (exemplo de formato)','url':'https://example.invalid' if lim else 'https://www.planalto.gov.br/','data_consulta':'2025-01-01'}]},
        'privacidade': {'texto':'Contato de teste: exemplo@example.invalid' if lim else 'Exercício sem dados pessoais.'},
        'renderizar': {'modelo':'oficio','campos':fields},
    }

def resposta(operacao, resultado, variacao=None):
    out={'operacao':operacao,'versao_motor':'3.1.0','resultado':resultado,'aviso':AVISO}
    if variacao is not None:
        out['variacao']=variacao
    return out

def listar_catalogo_demo() -> dict:
    """Retorna o catálogo estático versionado de 18 esquemas de documentos para exercícios fictícios. Não recebe relatos, não consulta a internet e não altera dados."""
    return resposta('catalogo',deepcopy(CAT))

def validar_oficio_demo(variacao: Variacao='padrao') -> dict:
    """Confere campos de um ofício fictício predefinido. Padrão: campos completos; limite: destinatário ausente. Retorna pendências formais, não certificação jurídica. Não recebe textos de usuários nem altera dados."""
    return resposta('validar',validate(fixtures(variacao)['validar']),variacao)

def comparar_textos_demo(variacao: Variacao='padrao') -> dict:
    """Compara duas versões predefinidas de texto fictício, retornando diferenças e hashes SHA-256. Padrão: uma linha alterada; limite: textos idênticos. Não autentica autoria ou cadeia de custódia. Não recebe textos de usuários nem altera dados."""
    return resposta('comparar',compare(fixtures(variacao)['comparar']),variacao)

def ordenar_datas_demo(variacao: Variacao='padrao') -> dict:
    """Ordena datas ISO de itens fictícios predefinidos. Padrão: duas datas conhecidas; limite: inclui item sem data. Mantém lacunas e não infere fatos. Não recebe relatos nem altera dados."""
    return resposta('cronologia',chronology(fixtures(variacao)['cronologia']),variacao)

def conferir_trecho_demo(variacao: Variacao='padrao') -> dict:
    """Verifica se um trecho fictício predefinido aparece literalmente em uma fonte fictícia. Padrão: trecho presente; limite: trecho ausente. Não verifica veracidade ou autoria. Não recebe textos de usuários nem altera dados."""
    return resposta('rastrear',trace(fixtures(variacao)['rastrear']),variacao)

def conferir_referencia_demo(variacao: Variacao='padrao') -> dict:
    """Confere sintaxe e metadados de uma referência predefinida. Padrão: URL com domínio governamental; limite: domínio example.invalid. Não abre links, não pesquisa leis ou jurisprudência, não verifica vigência e não altera dados."""
    return resposta('referencias',reference(fixtures(variacao)['referencias']),variacao)

def detectar_padrao_demo(variacao: Variacao='padrao') -> dict:
    """Conta padrões de possíveis identificadores em texto fictício predefinido. Padrão: nenhum identificador; limite: e-mail fictício. Heurística parcial, não comprova anonimização. Não recebe dados pessoais de usuários nem altera dados."""
    resultado={'padroes_detectados':privacy(fixtures(variacao)['privacidade']['texto']),'observacao':'Heurística parcial; ausência de alerta não garante anonimização.'}
    return resposta('privacidade',resultado,variacao)

def formatar_oficio_demo(variacao: Variacao='padrao') -> dict:
    """Retorna em texto um ofício fictício predefinido e seu hash, marcado como exercício não oficial. Padrão: completo; limite: destinatário sinalizado como não informado. Não cria arquivo, não registra ocorrência e não altera dados."""
    return resposta('renderizar',render_demo(fixtures(variacao)['renderizar']),variacao)

def consolidar_verificacoes_demo(variacao: Variacao='padrao') -> dict:
    """Retorna relatório fixo de quatro verificações de exemplos fictícios: campos, diferenças, datas e correspondência literal. Padrão: exemplos usuais; limite: exemplos com lacunas ou divergências. Não permite selecionar operações adicionais, não certifica fatos e não altera dados."""
    c=fixtures(variacao)
    result={'etapas':[
        {'operacao':'validar','resultado':validate(c['validar'])},
        {'operacao':'comparar','resultado':compare(c['comparar'])},
        {'operacao':'cronologia','resultado':chronology(c['cronologia'])},
        {'operacao':'rastrear','resultado':trace(c['rastrear'])},
    ],'validacao_humana_pendente':True}
    return resposta('relatorio',result,variacao)

FERRAMENTAS=(listar_catalogo_demo,validar_oficio_demo,comparar_textos_demo,ordenar_datas_demo,conferir_trecho_demo,conferir_referencia_demo,detectar_padrao_demo,formatar_oficio_demo,consolidar_verificacoes_demo)

def registrar_demonstracao(mcp, annotations_factory=None):
    if annotations_factory is None:
        from mcp.types import ToolAnnotations
        annotations_factory=ToolAnnotations
    for ferramenta in FERRAMENTAS:
        mcp.add_tool(ferramenta, annotations=annotations_factory(readOnlyHint=True,destructiveHint=False,openWorldHint=False,idempotentHint=True))
