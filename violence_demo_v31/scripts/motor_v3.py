"""Motor de demonstração documental. Sem rede, sem armazenamento, sem decisões sobre pessoas."""
import sys, json, re, hashlib, difflib
from pathlib import Path
from datetime import date, datetime
from urllib.parse import urlsplit
CAT=json.loads((Path(__file__).resolve().parents[1]/'references/catalogo-v3.json').read_text(encoding='utf-8'))
AVISO='Demonstração fictícia; conferência formal, não certificação jurídica, prova ou decisão policial.'
PATTERNS={'possivel_cpf':r'(?<!\d)\d{3}\.?\d{3}\.?\d{3}-?\d{2}(?!\d)', 'possivel_email':r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}', 'possivel_telefone':r'(?<!\d)(?:\+55\s*)?\(?\d{2}\)?[ -]?9?\d{4}-?\d{4}(?!\d)'}
def obj(v):
    if not isinstance(v,dict):raise ValueError('Esperado objeto JSON')
    return v
def string(v):
    if not isinstance(v,str):raise ValueError('Esperado texto')
    if len(v)>100000:raise ValueError('Texto excede limite da demonstração')
    return v
def arr(v):
    if not isinstance(v,list) or len(v)>500:raise ValueError('Esperada lista de até 500 itens')
    return v
def hash_text(v):return hashlib.sha256(v.encode('utf-8')).hexdigest()
def privacy(text):
    return {k:len(list(re.finditer(p,text))) for k,p in PATTERNS.items() if re.search(p,text)}
def check_safe(v):
    if privacy(json.dumps(v,ensure_ascii=False)):
        raise ValueError('Possível identificador detectado. Use apenas dados de demonstração sem identificadores.')
def valid_day(v):
    s=string(v);d=date.fromisoformat(s)
    if d.isoformat()!=s:raise ValueError('Use data ISO AAAA-MM-DD')
    return d
def validate(d):
    model=CAT['modelos'].get(d.get('modelo'))
    if not model:raise ValueError('Modelo não reconhecido')
    fields=obj(d.get('campos',{}));req=model['campos_obrigatorios_demo'];opt=model['campos_opcionais']
    for v in fields.values():string(v)
    if len(fields)>80:raise ValueError('Máximo de 80 campos')
    missing=[k for k in req if not fields.get(k,'').strip()]
    unknown=sorted(set(fields)-set(req)-set(opt));warnings=[]
    if model['regra_formal']=='fecho_termo' and not fields.get('texto','').rstrip().endswith('E não mais disse.'):
        warnings.append('Fecho demonstrativo ausente ou diferente de E não mais disse.')
    return {'modelo':d['modelo'],'versao_modelo':model['versao'],'campos_faltantes':missing,'campos_desconhecidos':unknown,'avisos_formais':warnings,'estrutura_demo_completa':not(missing or unknown or warnings)}
def compare(d):
    a,b=string(d['original']),string(d['revisao']);al,bl=a.splitlines(keepends=True),b.splitlines(keepends=True);changes=[]
    if max(len(al),len(bl))>1500:raise ValueError('Comparação limitada a 1500 linhas por versão')
    for tag,i,j,k,l in difflib.SequenceMatcher(None,al,bl,autojunk=False).get_opcodes():
        if tag!='equal':changes.append({'operacao':tag,'linhas_original':[i+1,j] if j>i else [],'linhas_revisao':[k+1,l] if l>k else [],'original':al[i:j],'revisao':bl[k:l]})
    return {'sha256_original':hash_text(a),'sha256_revisao':hash_text(b),'identicos':a==b,'mudancas':changes,'observacao':'Hashes identificam o conteúdo exato; não autenticam autoria, cadeia de custódia ou data. Diferenças de final de linha podem alterar o hash.'}
def chronology(d):
    known=[];unknown=[]
    for i,e in enumerate(arr(d.get('itens',[]))):
        e=obj(e);desc=string(e['descricao']);v=e.get('data');item={'posicao_original':i+1,'descricao':desc,'data':v}
        if v is None or v=='':unknown.append(item)
        else:valid_day(v);known.append(item)
    return {'datas_informadas':sorted(known,key=lambda x:x['data']),'sem_data':unknown,'observacao':'Mesma data não estabelece ordem intradiária; preservada a posição de entrada.'}
def trace(d):
    sources=obj(d['fontes']);out=[]
    for value in sources.values():string(value)
    for item in arr(d['referencias']):
        item=obj(item);key=string(item['fonte']);q=string(item['trecho']);src=sources.get(key)
        ok=bool(q.strip() and isinstance(src,str) and q in src)
        out.append({'fonte':key,'trecho':q,'correspondencia_literal':ok,'posicao_caracter':src.find(q) if ok else None})
    return {'referencias':out,'observacao':'Correspondência literal não verifica verdade, autoria ou pertinência.'}
def reference(d):
    results=[]
    for x in arr(d['referencias']):
        x=obj(x);missing=[k for k in ['titulo','url','data_consulta'] if not isinstance(x.get(k),str) or not x[k].strip()];issues=[]
        url=urlsplit(string(x.get('url','')));host=url.hostname or ''
        official=any(host==z or host.endswith('.'+z) for z in ['gov.br','jus.br','leg.br'])
        if url.scheme!='https' or not official or url.username or url.password:issues.append('Endereço não reconhecido como domínio público oficial HTTPS')
        if x.get('data_consulta'):
            try:
                if valid_day(x['data_consulta'])>date.today():issues.append('Data de consulta futura')
            except (ValueError,TypeError):issues.append('Data de consulta inválida')
        results.append({'titulo':x.get('titulo',''),'faltantes':missing,'avisos':issues,'verificacao_online':False})
    return {'referencias':results,'observacao':'Somente sintaxe e metadados; não verifica disponibilidade, vigência, teor ou atualidade.'}
def render_demo(d):
    """Renderização literal de esquema, não geração de fatos ou decisão jurídica."""
    report=validate(d)
    model=CAT['modelos'][d['modelo']]; fields=obj(d.get('campos',{}))
    if report['campos_desconhecidos']:raise ValueError('Campos fora do esquema; revise antes da exportação')
    lines=['EXERCÍCIO FICTÍCIO — NÃO OFICIAL',model['titulo'].upper(),'']
    for key in model['campos_obrigatorios_demo']+model['campos_opcionais']:
        val=fields.get(key,'')
        if not val.strip():
            if key in model['campos_obrigatorios_demo']:lines.append(key.replace('_',' ').capitalize()+': [NÃO INFORMADO]')
            continue
        lines.append(key.replace('_',' ').capitalize()+': '+val)
    text='\n'.join(lines)+'\n'
    return {'texto':text,'sha256':hash_text(text),'validacao':report,'revisao_humana_pendente':True,'observacao':'Texto literal para exportação TXT; não é documento oficial.'}

def run(d):
    d=obj(d)
    if d.get('modo')!='demonstracao_ficticia':raise ValueError('Disponível apenas em avaliação com dados fictícios e fontes públicas.')
    op=d.get('operacao')
    if op=='privacidade':return {'operacao':op,'versao_motor':'3.1.0','resultado':{'padroes_detectados':privacy(string(d.get('texto',''))),'observacao':'Heurística parcial; ausência de alerta não garante anonimização.'},'aviso':AVISO}
    check_safe(d)
    if op=='catalogo':res=CAT
    elif op=='validar':res=validate(d)
    elif op=='comparar':res=compare(d)
    elif op=='cronologia':res=chronology(d)
    elif op=='rastrear':res=trace(d)
    elif op=='referencias':res=reference(d)
    elif op=='renderizar':res=render_demo(d)
    elif op=='relatorio':
        tasks=arr(d.get('etapas',[]))
        if not tasks or len(tasks)>20:raise ValueError('Relatório exige de 1 a 20 etapas')
        if any(obj(x).get('operacao')=='relatorio' for x in tasks):raise ValueError('Relatórios aninhados não são permitidos')
        res={'etapas':[{'operacao':obj(x).get('operacao'),'resultado':run({**x,'modo':'demonstracao_ficticia'})['resultado']} for x in tasks],'validacao_humana_pendente':True}
    else:raise ValueError('Operação desconhecida')
    return {'operacao':op,'versao_motor':'3.1.0','resultado':res,'aviso':AVISO}
if __name__=='__main__':
    try:
        raw=sys.stdin.read(500001)
        if len(raw)>500000:raise ValueError('Entrada excede limite')
        print(json.dumps(run(json.loads(raw)),ensure_ascii=False,indent=2))
    except (ValueError,KeyError,TypeError,AttributeError) as e:
        print(json.dumps({'erro':str(e)},ensure_ascii=False));sys.exit(2)
