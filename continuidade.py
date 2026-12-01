"""Recuperação documental em commits Git e intercâmbio de continuidade."""
import argparse
from contextlib import closing, contextmanager, ExitStack
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import re
import sqlite3
import subprocess
import tarfile
from tempfile import TemporaryDirectory
import unicodedata
from typing import Protocol

from exegese import ROOT, catalog, classification, dependents, search
from missoes import carregar, conferir_evidencias_diario
from orquestracao import manifesto_vinculo
from preparacao import COMMIT, IDENTIFICADOR, exigir, ler_json, pacote_exportavel, sha

LAB = 'a505f99dd66a7e9a38636022a27ef2a6d8d782b1'
LAB_PATH = 'metodo/propostas/'
PESQUISA_ID = re.compile(r'(?:LAB|HERM|UCM|MORI|EXP|VAL)-[A-Z0-9][A-Z0-9.-]*')
METODO = 'metodo/METODO.md'
GUIA = 'metodo/fundamentacao/GUIA-CIENTIFICO.md'
BASES = (METODO, GUIA, 'metodo/fundamentacao/MIGRACAO-RC1.md')
CAMPOS = ('perguntas hipotese conclusoes alternativas decisoes contraevidencias '
          'lacunas proximos_testes').split()
LIVROS = {'mt': 'mt', 'mateus': 'mt', '1rs': '1rs', '1reis': '1rs', 'mc': 'mc',
          'marcos': 'mc', 'dt': 'dt', 'deuteronomio': 'dt'}
REF = re.compile(r'(?<!\w)(1\s*(?:reis|rs)|mateus|mt|marcos|mc|deuteronomio|dt)\s*'
                 r'(\d+)\s*[.:,]\s*(\d+)(?:\s*[-–—]\s*(\d+))?(?!\d)')
ETAPA = re.compile(r'\b(EXE|VAL)[ -]?(\d{2}[A-C]?)\b', re.I)


class ProvedorDocumental(Protocol):
    def buscar(self, commit: str, filtros: dict) -> list[dict]:
        """Retorna localizadores e proveniência sem direitos ou acesso presumidos."""
        ...


class ProvedorGit:
    def __init__(self, raiz):
        self.raiz = raiz

    def buscar(self, commit: str, filtros: dict) -> list[dict]:
        with snapshot(self.raiz, commit) as pasta:
            return recuperar(pasta, commit, filtros)


def git(raiz, *args):
    processo = subprocess.run(['git', '-C', str(raiz), *args], capture_output=True, check=False)
    exigir(processo.returncode == 0, 'Objeto Git indisponível: ' + ' '.join(args))
    return processo.stdout


def bytes_git(raiz, versao, caminho):
    exigir(COMMIT.fullmatch(versao), 'Informe um SHA completo.')
    p = PurePosixPath(caminho)
    exigir(not p.is_absolute() and '..' not in p.parts and str(p) == caminho,
           'Caminho documental inválido.')
    exigir(git(raiz, 'cat-file', '-t', f'{versao}:{caminho}').strip() == b'blob',
           'Documento indisponível na versão fixada.')
    return git(raiz, 'show', f'{versao}:{caminho}')


@contextmanager
def snapshot(raiz, versao):
    exigir(COMMIT.fullmatch(versao), 'Informe um SHA completo.')
    exigir(git(raiz, 'cat-file', '-t', versao).strip() == b'commit', 'SHA deve referir commit.')
    dados = git(raiz, 'archive', versao)
    with TemporaryDirectory() as tmp, tarfile.open(fileobj=io.BytesIO(dados)) as arquivo:
        pasta = Path(tmp)
        for item in arquivo:
            if item.isfile() and Path(item.name).suffix in ('.md', '.json', '.txt'):
                alvo = pasta / item.name
                exigir(alvo.resolve().is_relative_to(pasta), 'Arquivo Git fora do snapshot.')
                alvo.parent.mkdir(parents=True, exist_ok=True)
                alvo.write_bytes(arquivo.extractfile(item).read())
        yield pasta


def normalizar(texto):
    return ''.join(c for c in unicodedata.normalize('NFD', texto.casefold())
                   if not unicodedata.combining(c))


def referencias(texto):
    encontradas = []
    for livro, cap, inicio, fim in REF.findall(normalizar(texto)):
        encontradas.append((LIVROS[livro.replace(' ', '')], int(cap), int(inicio), int(fim or inicio)))
    return encontradas


def sobrepoe(a, b):
    return a[:2] == b[:2] and a[2] <= b[3] and b[2] <= a[3]


def papel(caminho, tipo):
    if caminho == METODO:
        return 'norma'
    if caminho == GUIA:
        return 'guia'
    if caminho.startswith(('metodo/propostas/', 'metodo/originais/', 'historico/')):
        return 'patrimonio'
    if caminho.endswith('/decisoes.md'):
        return 'decisoes'
    return tipo


def evidencia(pasta, versao, registro, linhas=None):
    nome = registro['path']
    arquivo = pasta / nome
    exigir(arquivo.resolve().is_relative_to(pasta) and arquivo.is_file(),
           'Documento ausente: ' + nome)
    dados = arquivo.read_bytes()
    total = len(dados.decode('utf-8').splitlines())
    inicio, fim = linhas if linhas is not None else (1, total)
    exigir(1 <= inicio <= fim <= total, 'Localizador de linhas inválido: ' + nome)
    tipo, estado = classification(pasta, nome)
    metadados = {}
    meta_sha = None
    if tipo == 'fonte':
        for candidato in (arquivo.with_suffix('.meta.json'), arquivo.with_suffix('.json')):
            if candidato.is_file():
                metadados = ler_json(candidato)
                meta_sha = hashlib.sha256(candidato.read_bytes()).hexdigest()
                break
        declarado = metadados.get('sha256')
        if declarado:
            exigir(declarado == hashlib.sha256(dados).hexdigest(), 'Hash da fonte divergente: ' + nome)
    parcial = estado == 'parcialmente_superado'
    return {
        'id': registro.get('id'), 'path': nome, 'commit': versao, 'linhas': [inicio, fim],
        'sha256': hashlib.sha256(dados).hexdigest(), 'papel': papel(nome, tipo), 'estado': estado,
        'acesso': 'bytes no Git; consulta primária externa não verificada',
        'cobertura': metadados.get('cobertura', 'Sem cobertura bibliográfica documentada neste registro.'),
        'metadados_sha256': meta_sha,
        'origem': ('arquivo-logos' if nome.startswith('fontes/logos/') else metadados.get('origem')),
        'referencia': metadados.get('referencia'),
        'limites': 'Recuperação documental. Vigência, confiança e mérito requerem revisão humana.',
        'aviso': 'Parcialmente superado. Conferir a revisão vigente.' if parcial else None,
        'revisao_vigente': registro.get('revisao_vigente'),
        'alcance_superacao': registro.get('alcance_superacao'),
        'depende_de': sorted(registro.get('depende_de', [])),
    }


def recuperar(pasta, versao, filtros):
    registros = {d['path']: d for d in catalog(pasta)}
    for arquivo in sorted((pasta / LAB_PATH).glob('*.md')):
        if re.match(r'^(LAB|HERM|UCM|MORI|EXP|VAL)[-_]|^ESTADO_DO_LABORATORIO$', arquivo.stem):
            nome = arquivo.relative_to(pasta).as_posix()
            registros.setdefault(nome, {'path': nome, 'id': arquivo.stem})
    tema = filtros.get('tema')
    candidatos = (dict(search(pasta, tema, historical=filtros.get('historico', False), limite=None))
                  if tema else registros)
    passagem = filtros.get('passagem')
    refs = referencias(passagem) if passagem else []
    exigir(not passagem or refs, 'Referência fora da gramática documentada.')
    impacto = None
    if filtros.get('dependencia'):
        impacto = {x['id'] for x in dependents(pasta, filtros['dependencia'])}
    resultados = []
    for nome in candidatos:
        if filtros.get('prefixo') and not nome.startswith(filtros['prefixo']):
            continue
        registro = registros.get(nome, {'path': nome})
        tipo, estado = classification(pasta, nome)
        if estado == 'historico' and not filtros.get('historico'):
            continue
        if filtros.get('tipo') and papel(nome, tipo) != filtros['tipo']:
            continue
        if filtros.get('status') and estado != filtros['status']:
            continue
        if impacto is not None and registro.get('id') not in impacto:
            continue
        estudo = filtros.get('estudo')
        if estudo and not (nome.startswith(estudo + '/') or registro.get('id', '').startswith(estudo)):
            continue
        if not (pasta / nome).is_file():
            continue
        linhas = (pasta / nome).read_text(encoding='utf-8').splitlines()
        if tipo == 'fonte' and refs:
            for meta in ((pasta / nome).with_suffix('.meta.json'), (pasta / nome).with_suffix('.json')):
                if meta.is_file() and meta != pasta / nome:
                    metadados = ler_json(meta)
                    if any(sobrepoe(a, b) for a in refs
                           for b in referencias(metadados.get('passagem', ''))):
                        refs_local = []
                        break
            else:
                refs_local = refs
        else:
            refs_local = refs
        recortes = []
        for numero, linha in enumerate(linhas, 1):
            if refs_local and not any(sobrepoe(a, b) for a in refs_local for b in referencias(linha)):
                continue
            if filtros.get('pergunta') and not re.search(
                    r'\b' + re.escape(filtros['pergunta']) + r'\b', linha, re.I):
                continue
            if filtros.get('exe') and filtros['exe'].upper().replace('-', '').replace(' ', '') not in {
                    a.upper() + b.upper() for a, b in ETAPA.findall(linha + ' ' + nome)}:
                continue
            recortes.append(numero)
        if not recortes:
            continue
        item = evidencia(pasta, versao, registro, (recortes[0], recortes[0]))
        fonte = filtros.get('fonte')
        if fonte and normalizar(fonte) not in normalizar(
                ' '.join(str(item[k] or '') for k in ('id', 'path', 'referencia'))):
            continue
        if filtros.get('origem') and filtros['origem'] != item['origem']:
            continue
        if not (refs_local or filtros.get('pergunta') or filtros.get('exe')):
            termos = set(re.findall(r'\w+', normalizar(tema or '')))
            linha_tema = next((n for n in recortes if termos and termos <=
                              set(re.findall(r'\w+', normalizar(linhas[n - 1])))), None)
            item['linhas'] = [linha_tema, linha_tema] if linha_tema else None
        resultados.append(item)
        if len(resultados) == 30:
            break
    return resultados


def diario(raiz, banco, codigo):
    if banco is None:
        return None
    banco = banco.resolve()
    exigir(banco.is_file() and ROOT not in banco.parents, 'Use banco privado fora do acervo.')
    with closing(sqlite3.connect(banco.as_uri() + '?mode=ro', uri=True)) as conexao:
        conexao.execute('BEGIN')
        missoes, estudos, eventos = carregar(conexao)
        conferir_evidencias_diario(conexao, eventos)
    exigir(codigo in estudos, 'Estudo ausente no diário.')
    estudo = estudos[codigo]
    autorizacao = estudo['autorizacao']
    aprovadas = perguntas_aprovadas(eventos, codigo, autorizacao) if autorizacao else set()
    vinculadas = {id_ for id_, m in missoes.items() if m.get('estudo') == codigo}
    pendentes = list(vinculadas)
    while pendentes:
        for dep in missoes[pendentes.pop()]['dependencias']:
            if dep not in vinculadas:
                vinculadas.add(dep)
                pendentes.append(dep)
    return estudo['pacote']['pericope'], {
        'revisao': estudo['revisao'], 'preparacao_sha256': pacote_exportavel(codigo, estudo)['sha256'],
        'modo': estudo.get('modo', 'producao'), 'fase': estudo['estado'],
        'metodo': estudo['metodo'],
        'guia': estudo.get('guia') or git(raiz, 'rev-parse', f"{estudo['main']}:{GUIA}").decode().strip(),
        'perguntas': [{**{k: p[k] for k in ('id', 'origem', 'prioridade', 'status')},
                       'consta_na_autorizacao': p['id'] in aprovadas} for p in estudo['pacote']['perguntas']],
        'marco': sha(eventos),
        'vinculo_plano': manifesto_vinculo(codigo, estudo, missoes),
        'missoes': [{'id': id_, 'estado': m['estado'], 'dependencias': m['dependencias'],
                     'revisao_metodo_pendente': m.get('revisao_metodo_pendente', False),
                     'perguntas': m.get('perguntas', [])}
                    for id_, m in sorted(missoes.items()) if id_ in vinculadas],
    }


def perguntas_aprovadas(eventos, codigo, autorizacao):
    perguntas = []
    for evento in eventos:
        if evento.get('estudo') != codigo:
            continue
        dados = evento['dados']
        if evento['acao'] == 'estudo-preparar':
            perguntas = dados['pacote']['perguntas']
        elif evento['acao'] == 'estudo-editar':
            perguntas = dados['envelope']['pacote']['perguntas']
        elif (evento['acao'] == 'estudo-decidir' and dados['sha256'] == autorizacao['sha256']
              and dados['decisao'] == 'autorizar'):
            return {p['id'] for p in perguntas if p['status'] != 'desativada'}
    return set()


def selecao_documental(pasta, versao, plano):
    registros = {d['id']: d for d in catalog(pasta)}
    itens = {}
    for recorte in plano['evidencias']:
        exigir(set(recorte) == {'id', 'linhas'}, 'Recorte documental inválido.')
        codigo = recorte['id']
        exigir(codigo not in itens and codigo in registros, 'ID documental ausente ou repetido.')
        itens[codigo] = evidencia(pasta, versao, registros[codigo], intervalo(recorte['linhas']))
    exigir(itens, 'Selecione ao menos uma evidência.')
    pendentes = list(itens)
    bases = {}
    while pendentes:
        codigo = pendentes.pop()
        if codigo in bases:
            continue
        exigir(codigo in registros, 'Dependência documental ausente: ' + codigo)
        d = registros[codigo]
        bases[codigo] = itens.get(codigo) or evidencia(pasta, versao, d)
        pendentes.extend(bases[codigo]['depende_de'])
        revisao = d.get('revisao_vigente')
        if revisao:
            atual = next((r for r in registros.values() if r['path'] == revisao), None)
            exigir(atual is not None, 'Revisão vigente ausente do cadastro: ' + revisao)
            pendentes.append(atual['id'])
    return itens, bases


def contribuicoes(raiz, recortes, contra=None):
    exigir(isinstance(recortes, list), 'Informe a lista de contribuições científicas.')
    itens = {}
    with ExitStack() as pilha:
        snapshots = {}
        for recorte in recortes:
            exigir(isinstance(recorte, dict) and set(recorte) == {'id', 'commit', 'linhas'},
                   'Recorte de contribuição inválido.')
            codigo, versao = recorte['id'], contra or recorte['commit']
            exigir(PESQUISA_ID.fullmatch(codigo) and codigo not in itens,
                   'ID científico inválido ou repetido.')
            if versao not in snapshots:
                snapshots[versao] = pilha.enter_context(snapshot(raiz, versao))
            pasta = snapshots[versao]
            candidatos = sorted((pasta / LAB_PATH).rglob(codigo + '.md'))
            exigir(len(candidatos) == 1, 'Contribuição ausente ou ambígua: ' + codigo)
            caminho = candidatos[0].relative_to(pasta).as_posix()
            linhas = intervalo(recorte['linhas'])
            item = evidencia(pasta, versao, {'id': codigo, 'path': caminho}, linhas)
            item.update(papel='patrimonio', estatuto='auxiliar não normativo',
                        origem='registro científico versionado',
                        cobertura='Recorte do registro auxiliar; fontes externas não reabertas.',
                        limites='Recuperação documental; sem revalidação de tese, teste ou consulta primária.')
            itens[codigo] = item
    return itens


def intervalo(linhas):
    exigir(isinstance(linhas, list) and len(linhas) == 2
           and all(type(x) is int for x in linhas), 'Linhas inválidas.')
    return linhas


def mesma_passagem(a, b):
    refs_a, refs_b = referencias(a), referencias(b)
    return refs_a == refs_b if refs_a or refs_b else normalizar(a).strip() == normalizar(b).strip()


def validar_escopo(pasta, plano, itens, fotografia):
    questoes = plano['perguntas']
    ids = [p['id'] for p in questoes]
    exigir(ids and len(ids) == len(set(ids)), 'Selecione perguntas com IDs distintos no plano.')
    escopo = plano['escopo']
    if fotografia:
        pericope, estado = fotografia
        exigir(mesma_passagem(plano['passagem'], pericope), 'Perícope diverge da preparação do estudo.')
        exigir(set(ids) <= {p['id'] for p in estado['perguntas']},
               'Pergunta fora do escopo do estudo no diário.')
    exigir(escopo is not None or fotografia, 'Informe o escopo documental ou forneça o diário.')
    cadernos_citados = {id_ for pergunta in questoes for id_ in pergunta['evidencias']
                        if id_ in itens and itens[id_]['path'].endswith('/perguntas.md')}
    if escopo is None:
        exigir(not cadernos_citados, 'Vincule o caderno de perguntas por meio do escopo documental.')
        return
    exigir(isinstance(escopo, dict) and set(escopo) == {'estado', 'perguntas'}
           and all(chave in itens for chave in escopo.values()),
           'Escopo documental requer estado e perguntas selecionados.')
    exigir(cadernos_citados <= {escopo['perguntas']}, 'Caderno de perguntas de outro estudo.')
    estado_item = itens[escopo['estado']]
    perguntas_item = itens[escopo['perguntas']]
    caminho_estado = PurePosixPath(estado_item['path'])
    caminho_perguntas = PurePosixPath(perguntas_item['path'])
    exigir(caminho_estado.name == 'estado.json' and caminho_perguntas.name == 'perguntas.md'
           and caminho_estado.parent == caminho_perguntas.parent
           and caminho_estado.parts[0] == 'estudos', 'Estado e perguntas devem pertencer ao mesmo estudo.')
    estado = ler_json(pasta / caminho_estado)
    id_estudo = estado.get('documento_mestre', {}).get('id', '').removesuffix('-MESTRE')
    exigir(id_estudo == plano['estudo'], 'ID diverge do estado documental do estudo.')
    exigir(mesma_passagem(plano['passagem'], estado['passagem']), 'Perícope diverge do estado documental.')
    inicio, fim = perguntas_item['linhas']
    linha_pergunta = re.compile(r'^\s*\|\s*(P\d+)\s*\|')
    recorte = (pasta / caminho_perguntas).read_text(encoding='utf-8').splitlines()[inicio - 1:fim]
    ids_documentados = {m.group(1) for linha in recorte if (m := linha_pergunta.match(linha))}
    exigir(set(ids) <= ids_documentados and all(escopo['perguntas'] in p['evidencias']
                                               for p in questoes),
           'Pergunta sem correspondência no recorte documental do estudo.')


def validar_plano(plano, itens):
    exigir(isinstance(plano, dict) and set(plano) == {
        'estudo', 'passagem', 'escopo', 'evidencias', 'contribuicoes', *CAMPOS
    }, 'Campos do plano de continuidade inválidos.')
    exigir(IDENTIFICADOR.fullmatch(plano['estudo']) and referencias(plano['passagem']),
           'Estudo ou passagem inválidos.')
    for campo in CAMPOS:
        exigir(isinstance(plano[campo], list), 'Informe lista para ' + campo)
        for item in plano[campo]:
            exigir(isinstance(item, dict) and set(item) == {'id', 'texto', 'evidencias', 'confianca'}
                   and isinstance(item['id'], str) and item['id'].strip()
                   and isinstance(item['texto'], str) and item['texto'].strip()
                   and isinstance(item['evidencias'], list) and item['evidencias']
                   and set(item['evidencias']) <= itens.keys()
                   and item['confianca'] in (None, 'Alto', 'Moderado', 'Baixo'),
                   'Registro ou referência de evidência inválida em ' + campo)


def montar(raiz, pasta, versao, plano, fotografia):
    itens, bases = selecao_documental(pasta, versao, plano)
    pesquisa = contribuicoes(raiz, plano['contribuicoes'])
    exigir(not itens.keys() & pesquisa.keys(), 'ID compartilhado por recorte documental e científico.')
    validar_plano(plano, itens | pesquisa)
    validar_escopo(pasta, plano, itens, fotografia)
    estado = None
    if fotografia:
        estado = {**fotografia[1], 'perguntas': [dict(p) for p in fotografia[1]['perguntas']]}
    if estado:
        exigir(bytes_git(raiz, estado['metodo'], METODO) == (pasta / METODO).read_bytes()
               and estado['guia'] == git(raiz, 'rev-parse', f'{versao}:{GUIA}').decode().strip(),
               'Método ou guia divergente. Confira estudo-migrar.')
        por_id = {p['id']: p for p in plano['perguntas']}
        for pergunta in estado['perguntas']:
            item = por_id.get(pergunta['id'])
            pergunta['evidencias'] = item['evidencias'] if item else []
    base = {
        'schema': 'continuidade/2', 'finalidade': 'recuperacao-documental',
        'autorizacao_de_execucao': False, 'commit': versao, 'plano': plano,
        'institucional': {c: hashlib.sha256((pasta / c).read_bytes()).hexdigest() for c in BASES},
        'evidencias': itens, 'dependencias_documentais': bases, 'diario': estado,
        'contribuicoes': pesquisa,
    }
    return {**base, 'sha256': sha(base)}


def validar_importacao(raiz, pacote, banco, atual, pesquisa_contra=None):
    exigir(isinstance(pacote, dict) and pacote.get('schema') == 'continuidade/2',
           'Contrato de continuidade inválido ou anterior. Reexporte o plano atualizado.')
    sem_hash = {k: v for k, v in pacote.items() if k != 'sha256'}
    exigir(pacote.get('sha256') == sha(sem_hash), 'Hash do pacote divergente.')
    versao = pacote['commit']
    fotografia = diario(raiz, banco, pacote['plano']['estudo'])
    with snapshot(raiz, versao) as pasta:
        esperado = montar(raiz, pasta, versao, pacote['plano'], fotografia)
    exigir(esperado == pacote, 'Pacote obsoleto ou divergência do diário/custódia.')
    with snapshot(raiz, atual) as pasta:
        atuais = montar(raiz, pasta, atual, pacote['plano'], fotografia)
    exigir(atuais['institucional'] == pacote['institucional'],
           'Método ou guia alterado. Confira a migração.')
    for grupo in ('evidencias', 'dependencias_documentais'):
        exigir(atuais[grupo].keys() == pacote[grupo].keys(), 'Dependências documentais alteradas.')
        for codigo, registro in atuais[grupo].items():
            anterior = pacote[grupo][codigo]
            exigir(all(v == anterior[k] for k, v in registro.items() if k != 'commit'),
                   'Fonte, dependência ou metadado alterado: ' + codigo)
    exigir(atuais['diario'] == pacote['diario'], 'Resumo do diário divergente.')
    if pesquisa_contra:
        revisadas = contribuicoes(raiz, pacote['plano']['contribuicoes'], pesquisa_contra)
        for codigo, registro in revisadas.items():
            anterior = pacote['contribuicoes'][codigo]
            exigir(all(v == anterior[k] for k, v in registro.items() if k != 'commit'),
                   'Contribuição alterada no commit científico de comparação: ' + codigo)
    return {'valido': True, 'sha256': pacote['sha256'], 'autorizacao_de_execucao': False}


def impacto(raiz, anterior, atual, documento):
    """Identifica a mudança e seus dependentes nos dois cadastros versionados."""
    with snapshot(raiz, anterior) as antes, snapshot(raiz, atual) as depois:
        antigos = {d['id']: d for d in catalog(antes)}
        novos = {d['id']: d for d in catalog(depois)}
        exigir(documento in antigos or documento in novos, 'Documento não cadastrado.')
        original, vigente = antigos.get(documento), novos.get(documento)
        mudou = original != vigente
        if not mudou:
            base = evidencia(antes, anterior, original)
            nova = evidencia(depois, atual, vigente)
            mudou = any(base[k] != nova[k] for k in ('sha256', 'metadados_sha256'))
        candidatos = {}
        if mudou:
            for pasta, d in ((antes, original), (depois, vigente)):
                if d:
                    candidatos.update({x['id']: x['path'] for x in dependents(pasta, documento)})
        return {'documento': documento, 'de': anterior, 'ate': atual, 'mudou': mudou,
                'revisar_dependencias': [{'id': k, 'path': v} for k, v in sorted(candidatos.items())],
                'limite': 'Vínculos documentais. A relevância interpretativa requer revisão humana.'}


def markdown(pacote):
    plano = pacote['plano']
    diario_ = pacote['diario']
    linhas = [f"# Continuidade documental · {plano['estudo']}", '', plano['passagem'], '',
              f"- Commit do acervo: `{pacote['commit']}`",
              f"- Hash do pacote: `{pacote['sha256']}`",
              '- Finalidade: recuperar registros. Execução depende de autorização no diário.',
              '- Método, guia e migração verificados no commit acima.']
    if diario_:
        linhas.extend([f"- Diário: {diario_['fase']} · revisão {diario_['revisao']} · {diario_['modo']}"])
        vinculo = diario_.get('vinculo_plano', {})
        linhas.append(f"- Vínculo do plano: {vinculo.get('estado', 'sem-vinculo')}.")
        if vinculo.get('detalhe'):
            linhas.append(f"- Pendência do plano: {vinculo['detalhe']}")
        for pergunta in diario_['perguntas']:
            vinculo = ', '.join(pergunta['evidencias']) or 'sem evidência selecionada'
            decisao = ('constava na autorização' if pergunta['consta_na_autorizacao']
                       else 'fora do conjunto autorizado')
            linhas.append(f"- {pergunta['id']} · {pergunta['origem']} · {pergunta['prioridade']} · "
                          f"{pergunta['status']} · {decisao} · {vinculo}")
        for missao in diario_['missoes']:
            deps = ', '.join(missao['dependencias']) or 'nenhuma'
            linhas.append(f"- {missao['id']} · {missao['estado']} · dependências: {deps}")
    else:
        linhas.append('- Diário privado não consultado. Autorizações e missões não verificadas.')
    titulos = ['Perguntas', 'Hipótese provisória', 'Conclusões registradas', 'Alternativas',
               'Decisões e propostas registradas', 'Contraevidências', 'Lacunas',
               'Próximos testes discriminantes']
    for campo, titulo in zip(CAMPOS, titulos):
        linhas.extend(['', '## ' + titulo, ''])
        for entrada in plano[campo]:
            apoio = ', '.join(entrada['evidencias'])
            grau = entrada['confianca'] or 'grau não registrado neste pacote'
            linhas.append(f"- **{entrada['id']}** · {entrada['texto']} [{apoio}] · {grau}")
        if not plano[campo]:
            linhas.append('- Sem evidência selecionada para esta seção.')
    linhas.extend(['', '## Evidência efetivamente recuperada', ''])
    for id_, e in pacote['evidencias'].items():
        a, b = e['linhas']
        linhas.append(f"- **{id_}** · `{e['path']}:{a}–{b}` · {e['papel']} · {e['estado']} · {e['acesso']}.")
        linhas.append(f"  Cobertura: {e['cobertura'].rstrip('.')}. SHA-256: `{e['sha256']}`.")
        if e['aviso']:
            linhas.append(f"  {e['aviso']} `{e['revisao_vigente']}` · {e['alcance_superacao']}")
    if pacote['contribuicoes']:
        linhas.extend(['', '## Contribuições científicas auxiliares', ''])
        for id_, e in pacote['contribuicoes'].items():
            a, b = e['linhas']
            linhas.append(f"- **{id_}** · `{e['path']}:{a}–{b}` · commit `{e['commit']}` · {e['estatuto']}.")
            linhas.append(f"  {e['cobertura']} SHA-256: `{e['sha256']}`.")
    return '\n'.join(linhas)


def laboratorio(raiz):
    resultado = []
    for nome in ('LAB-PLANO-MESTRE', 'LAB-MATRIZ-EXE', 'ESTADO_DO_LABORATORIO'):
        caminho = LAB_PATH + nome + '.md'
        dados = bytes_git(raiz, LAB, caminho)
        resultado.append({'id': nome, 'path': caminho, 'commit': LAB,
                          'linhas': [1, len(dados.decode('utf-8').splitlines())],
                          'papel': 'patrimonio', 'sha256': hashlib.sha256(dados).hexdigest(),
                          'acesso': 'registro interno versionado',
                          'limites': 'Estatuto não normativo e cobertura primária não revalidada.'})
    return resultado


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--raiz', type=Path, default=ROOT)
    sub = cli.add_subparsers(dest='acao', required=True)
    busca = sub.add_parser('buscar')
    busca.add_argument('--commit', required=True)
    busca.add_argument('--historico', action='store_true')
    for filtro in ('tema', 'estudo', 'passagem', 'pergunta', 'exe', 'fonte',
                   'status', 'tipo', 'origem', 'dependencia'):
        busca.add_argument('--' + filtro)
    exportar = sub.add_parser('exportar')
    exportar.add_argument('--commit', required=True)
    exportar.add_argument('--plano', type=Path, required=True)
    exportar.add_argument('--banco', type=Path)
    exportar.add_argument('--formato', choices=('json', 'markdown'), default='json')
    importar = sub.add_parser('validar')
    importar.add_argument('arquivo', type=Path)
    importar.add_argument('--contra', help='Commit atual conferido. Padrão: HEAD.')
    importar.add_argument('--banco', type=Path)
    importar.add_argument('--pesquisa-contra', help='Commit científico para avaliação de diferenças.')
    impactos = sub.add_parser('impacto')
    impactos.add_argument('documento')
    impactos.add_argument('--de', required=True)
    impactos.add_argument('--ate', required=True)
    lab = sub.add_parser('laboratorio')
    lab.add_argument('--commit')
    lab.add_argument('--tema')
    lab.add_argument('--id')
    args = cli.parse_args()
    try:
        if args.acao == 'laboratorio':
            if args.commit:
                resultado = ProvedorGit(args.raiz).buscar(args.commit, {
                    'tema': args.tema, 'historico': True, 'tipo': 'patrimonio',
                    'estudo': args.id, 'prefixo': LAB_PATH,
                })
            else:
                exigir(not (args.id or args.tema), 'Informe commit científico para aplicar filtros.')
                resultado = laboratorio(args.raiz)
        elif args.acao == 'impacto':
            resultado = impacto(args.raiz, args.de, args.ate, args.documento)
        elif args.acao == 'validar':
            atual = args.contra or git(args.raiz, 'rev-parse', 'HEAD').decode().strip()
            resultado = validar_importacao(args.raiz, ler_json(args.arquivo), args.banco, atual, args.pesquisa_contra)
        elif args.acao == 'buscar':
            resultado = ProvedorGit(args.raiz).buscar(args.commit, vars(args))
        else:
            with snapshot(args.raiz, args.commit) as pasta:
                plano = ler_json(args.plano)
                fotografia = diario(args.raiz, args.banco, plano['estudo'])
                resultado = montar(args.raiz, pasta, args.commit, plano, fotografia)
            if args.formato == 'markdown':
                resultado = markdown(resultado)
        print(resultado if isinstance(resultado, str) else
              json.dumps(resultado, ensure_ascii=False, indent=2, sort_keys=True))
        return 0
    except (ValueError, OSError, KeyError, TypeError, AttributeError, sqlite3.Error) as exc:
        print('ERRO: ' + str(exc))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
