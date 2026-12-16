"""Utilidades de estrutura de modelos em branco, sem entrada de relatos ou valores."""
from copy import deepcopy
from hashlib import sha256
from typing import Literal
from .scripts.motor_v3 import CAT

Modelo=Literal['termo_de_declaracao','termo_complementar','dinamica_dos_fatos','relato_circunstanciado','oficio','memorando','comunicacao_interna','email_institucional','expediente_encaminhamento','informacao_policial','relatorio_administrativo','quesitos_periciais','relacao_anexos','indice_documental','revisao_documental','historico_alteracoes','ficha_legislativa','ficha_jurisprudencial']
Campo=Literal['fonte','texto','data','referencia','referencia_anterior','encaminhamento','contexto','destinatario','assunto','fecho','anexos','objeto','fontes','pendencias','periodo','versao','titulo','url','data_consulta','dispositivo','vigencia','orgao','processo','data_julgamento']
AVISO='Modelo em branco não oficial; os campos são convenções internas do catálogo, não requisitos legais. Não utilizar para processamento de ocorrências reais sem escopo autorizado.'

def _modelo(modelo):
    if not isinstance(modelo,str) or modelo not in CAT['modelos']:
        raise ValueError('Modelo não reconhecido.')
    return CAT['modelos'][modelo]

def _campos(m):
    return m['campos_obrigatorios_demo']+m['campos_opcionais']

def consultar_estrutura_modelo(modelo: Modelo) -> dict:
    """Consulta a estrutura de um dos 18 modelos em branco escolhidos. Retorna versão, nomes de campos mínimos e opcionais do catálogo, sem conteúdo factual ou requisitos legais."""
    m=_modelo(modelo)
    return {'modelo':modelo,'titulo':m['titulo'],'versao':m['versao'],'minimos_catalogo':list(m['campos_obrigatorios_demo']),'opcionais':list(m['campos_opcionais']),'aviso':AVISO}

def conferir_selecao_campos(modelo: Modelo, campos_selecionados: list[Campo]) -> dict:
    """Verifica a seleção de nomes de campos para montar um modelo em branco. Não recebe valores, textos ou relatos; não avalia a completude de um caso real nem validade jurídica."""
    m=_modelo(modelo)
    if not isinstance(campos_selecionados,list) or len(campos_selecionados)>24 or any(not isinstance(c,str) or c not in Campo.__args__ for c in campos_selecionados):
        raise ValueError('Selecione somente nomes de campos do catálogo (até 24).')
    if len(set(campos_selecionados))!=len(campos_selecionados):
        raise ValueError('Não repita nomes de campos.')
    sel=set(campos_selecionados)
    faltam=[x for x in m['campos_obrigatorios_demo'] if x not in sel]
    extras=[x for x in campos_selecionados if x not in _campos(m)]
    return {'modelo':modelo,'minimos_nao_selecionados':faltam,'fora_do_modelo':extras,'opcionais_selecionados':[x for x in m['campos_opcionais'] if x in sel],'selecao_compativel_com_catalogo':not faltam and not extras,'aviso':AVISO}

def comparar_estruturas_modelos(modelo_a: Modelo, modelo_b: Modelo) -> dict:
    """Compara nomes de campos de dois modelos em branco escolhidos, indicando campos comuns e exclusivos; não compara documentos preenchidos ou ocorrências."""
    a,b=_modelo(modelo_a),_modelo(modelo_b)
    ca,cb=_campos(a),_campos(b)
    return {'modelo_a':modelo_a,'modelo_b':modelo_b,'comuns':[x for x in ca if x in cb],'exclusivos_a':[x for x in ca if x not in cb],'exclusivos_b':[x for x in cb if x not in ca],'aviso':AVISO}

def gerar_modelo_em_branco(modelo: Modelo, incluir_opcionais: bool=True) -> dict:
    """Gera em texto Markdown a estrutura vazia de um modelo escolhido, com opção de incluir campos opcionais. Retorna hash SHA-256 do texto vazio de conteúdo factual, não cria arquivo nem documento oficial."""
    m=_modelo(modelo)
    if not isinstance(incluir_opcionais,bool):
        raise ValueError('Escolha verdadeiro ou falso.')
    campos=m['campos_obrigatorios_demo']+(m['campos_opcionais'] if incluir_opcionais else [])
    texto='# '+m['titulo']+' — MODELO EM BRANCO\n\n'+AVISO+'\n\n'+'\n\n'.join('**'+x.replace('_',' ').capitalize()+':** [a preencher]' for x in campos)+'\n'
    return {'modelo':modelo,'versao':m['versao'],'formato':'markdown','texto':texto,'sha256':sha256(texto.encode('utf-8')).hexdigest(),'aviso':AVISO}

FERRAMENTAS=(consultar_estrutura_modelo,conferir_selecao_campos,comparar_estruturas_modelos,gerar_modelo_em_branco)

def registrar_estruturas(mcp, annotations_factory=None):
    if annotations_factory is None:
        from mcp.types import ToolAnnotations
        annotations_factory=ToolAnnotations
    for fn in FERRAMENTAS:
        mcp.add_tool(fn,annotations=annotations_factory(readOnlyHint=True,destructiveHint=False,openWorldHint=False,idempotentHint=True))
