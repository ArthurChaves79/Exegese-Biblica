"""Pacotes de preparação e decisões humanas para o controle de missões."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import gettempdir

from exegese import ROOT, catalog, digest


IDENTIFICADOR = re.compile(r'[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+')
COMMIT = re.compile(r'[0-9a-f]{40}')
SHA256 = re.compile(r'[0-9a-f]{64}')
ORIGENS = ('pesquisador', 'texto', 'orientacao-comunicativa')
PRIORIDADES = ('Decisiva', 'Relevante', 'Complementar')
HIPOTESE = 'situacao necessidade progressao conteudo resposta evidencias alternativa lacunas'
ACOES = ('estudo-preparar', 'estudo-editar', 'estudo-revisar', 'estudo-decidir')


def exigir(condicao, mensagem):
    if not condicao:
        raise ValueError(mensagem)


def esquema(objeto, campos):
    exigir(isinstance(objeto, dict) and objeto.keys() == set(campos.split()),
           'Schema inválido. Campos esperados: ' + campos)


def texto(valor):
    return isinstance(valor, str) and bool(valor.strip())


def textos(objeto, campos):
    exigir(all(texto(objeto[campo]) for campo in campos.split()),
           'Informe texto não vazio para: ' + campos)


def lista(valor, tipo, nome):
    exigir(isinstance(valor, list) and all(tipo(item) for item in valor),
           'Lista inválida: ' + nome)


def identidade(valor):
    exigir(texto(valor) and '\n' not in valor and '\r' not in valor,
           'Identidade declarada inválida.')
    return valor.strip().casefold()


def ler_json(arquivo):
    def sem_duplicatas(pares):
        objeto = dict(pares)
        exigir(len(objeto) == len(pares), 'JSON contém chaves duplicadas.')
        return objeto

    conteudo = arquivo if isinstance(arquivo, bytes) else arquivo.read_bytes()
    return json.loads(conteudo.decode('utf-8'), object_pairs_hook=sem_duplicatas)


def sha(objeto):
    canonico = json.dumps(objeto, ensure_ascii=False, sort_keys=True, separators=(',', ':'))
    return hashlib.sha256(canonico.encode('utf-8')).hexdigest()


def validar_pacote(pacote):
    campos = ('pericope delimitacao contexto escopo estado_anterior observacoes hipotese '
              'fontes perguntas pendencias conflitos')
    if 'disposicoes' in pacote:
        campos += ' disposicoes'
    esquema(pacote, campos)
    textos(pacote, 'pericope delimitacao contexto escopo estado_anterior')
    for campo in ('observacoes', 'pendencias', 'conflitos'):
        lista(pacote[campo], texto, campo)
    exigir(pacote['observacoes'], 'Informe observações da leitura exploratória.')
    esquema(pacote['hipotese'], HIPOTESE)
    textos(pacote['hipotese'], HIPOTESE)
    lista(pacote['fontes'], lambda item: isinstance(item, dict), 'fontes')
    exigir(pacote['fontes'], 'Informe as fontes efetivamente disponíveis.')
    for fonte in pacote['fontes']:
        campos_fonte = 'referencia localizador acesso limites'
        esquema(fonte, campos_fonte)
        textos(fonte, campos_fonte)
    lista(pacote['perguntas'], lambda item: isinstance(item, dict), 'perguntas')
    ids = set()
    for pergunta in pacote['perguntas']:
        esquema(pergunta, ('id origem redacao justificativa prioridade status evidencia '
                           'resposta_preliminar impacto'))
        textos(pergunta, 'id redacao justificativa evidencia impacto')
        exigir(re.fullmatch(r'[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*', pergunta['id'])
               and pergunta['id'] not in ids, 'ID de pergunta inválido ou duplicado.')
        ids.add(pergunta['id'])
        exigir(pergunta['origem'] in ORIGENS and pergunta['prioridade'] in PRIORIDADES
               and pergunta['status'] in ('aberta', 'em-investigacao', 'desativada')
               and isinstance(pergunta['resposta_preliminar'], str),
               'Origem, prioridade, status ou resposta inválida.')
    disposicoes = pacote.get('disposicoes', {})
    exigir(isinstance(disposicoes, dict) and disposicoes.keys() <= ids,
           'Disposição exige pergunta existente no pacote.')
    for disposicao in disposicoes.values():
        esquema(disposicao, 'tipo motivo')
        textos(disposicao, 'tipo motivo')
        exigir(disposicao['tipo'] in ('resolvida-por-acervo', 'condicional', 'fora-do-recorte'),
               'Tipo de disposição inválido.')

    exigir(any(p['origem'] == 'texto' and p['status'] != 'desativada'
               for p in pacote['perguntas']), 'Registre perguntas textuais ativas.')


REMOTO_OFICIAL = 'https://github.com/ArthurChaves79/Exegese-Biblica.git'


def main_verificada():
    ambiente = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
    ambiente.update(GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL=os.devnull,
                    GIT_TERMINAL_PROMPT='0')
    try:
        consulta = subprocess.run(
            ['git', '-c', 'credential.helper=', '-c', 'credential.interactive=never',
             'ls-remote', '--exit-code', REMOTO_OFICIAL, 'refs/heads/main'],
            cwd=gettempdir(), env=ambiente, capture_output=True, text=True, check=False,
            timeout=15,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ValueError('Não foi possível confirmar a main no remoto oficial.') from exc
    campos = consulta.stdout.split()
    exigir(consulta.returncode == 0 and len(campos) == 2
           and campos[1] == 'refs/heads/main' and COMMIT.fullmatch(campos[0]),
           'Não foi possível confirmar a main no remoto oficial.')
    return campos[0]


def git(referencia):
    consulta = subprocess.run(['git', 'rev-parse', '--verify', referencia], cwd=ROOT,
                              capture_output=True, text=True, check=False)
    exigir(consulta.returncode == 0, 'Referência Git local indisponível: ' + referencia)
    return consulta.stdout.strip()


def blob_metodo(commit, caminho="metodo/METODO.md"):
    exigir(isinstance(commit, str) and COMMIT.fullmatch(commit), 'Commit do método inválido.')
    objeto = commit + ':' + caminho
    tipo = subprocess.run(['git', 'cat-file', '-t', objeto], cwd=ROOT,
                          capture_output=True, text=True, check=False)
    exigir(tipo.stdout.strip() == 'blob', 'Método ausente no commit Git local.')
    return git(objeto)


def blob_guia(commit):
    return blob_metodo(commit, 'metodo/fundamentacao/GUIA-CIENTIFICO.md')


def frase_decisao(estudo, decisao):
    verbo = {'autorizar': 'AUTORIZO O INÍCIO OU A RETOMADA',
             'solicitar-ajustes': 'SOLICITO AJUSTES ANTES DA AUTORIZAÇÃO',
             'revogar': 'REVOGO A AUTORIZAÇÃO'}[decisao['decisao']]
    frase = (f"{verbo} | {decisao['pesquisador']} | {estudo} | "
             f"revisão {decisao['revisao']} | SHA-256 {decisao['sha256']}")
    if 'plano_sha256' in decisao:
        frase += f" | PLANO SHA-256 {decisao['plano_sha256']}"
    return frase


def frase_sem_perguntas(estudo, decisao):
    return (f"NÃO ACRESCENTO PERGUNTAS PRÓPRIAS | {decisao['pesquisador']} | {estudo} | "
            f"revisão {decisao['revisao']} | SHA-256 {decisao['sha256']}")


def frase_experimental(estudo, metodo, pesquisador):
    return f'AUTORIZO O USO EXPERIMENTAL | {pesquisador} | {estudo} | {metodo}'


def verificar_evidencia(arquivo, frase):
    exigir(arquivo is not None, 'Arquivo de evidência humana obrigatório.')
    conteudo = arquivo.read_bytes()
    exigir(frase in conteudo.decode('utf-8').splitlines(),
           'A evidência não contém a declaração expressa para este estudo e versão.')
    return hashlib.sha256(conteudo).hexdigest()


def validar_prova(prova):
    textos(prova, 'localizador evidencia_sha256')
    exigir(SHA256.fullmatch(prova['evidencia_sha256']), 'SHA-256 da evidência inválido.')


def validar_decisao(decisao, prova=False):
    campos = 'schema estudo pesquisador revisao sha256 decisao localizador'
    if prova:
        campos += ' evidencia_sha256'
        if 'sem_perguntas_proprias' in decisao:
            campos += ' sem_perguntas_proprias'
            exigir(type(decisao['sem_perguntas_proprias']) is bool, 'Manifestação inválida.')
    if 'plano_sha256' in decisao:
        campos += ' plano_sha256'
        exigir(isinstance(decisao['plano_sha256'], str) and SHA256.fullmatch(decisao['plano_sha256']),
               'Hash do plano inválido na decisão.')
    esquema(decisao, campos)
    textos(decisao, 'estudo pesquisador sha256 localizador')
    identidade(decisao['pesquisador'])
    exigir(type(decisao['schema']) is int and decisao['schema'] == 1
           and type(decisao['revisao']) is int and decisao['revisao'] > 0
           and SHA256.fullmatch(decisao['sha256'])
           and decisao['decisao'] in ('autorizar', 'solicitar-ajustes', 'revogar'),
           'Decisão humana inválida ou insuficiente.')
    if prova:
        validar_prova(decisao)


def localizar_estado(codigo, pericope, estado_id):
    for item in catalog(ROOT):
        if not (item['path'].startswith('estudos/') and item['path'].endswith('/estado.json')):
            continue
        caminho = ROOT / item['path']
        estado = ler_json(caminho)
        mestre = estado.get('documento_mestre', {}).get('id', '')
        id_existente = mestre.removesuffix('-MESTRE')
        coincide = codigo == id_existente or pericope.casefold() == estado['passagem'].casefold()
        if coincide:
            exigir(estado_id == item['id'],
                   'Estudo existente. Informe --estado ' + item['id'] + ' para continuar.')
        if estado_id == item['id']:
            exigir(not id_existente or codigo == id_existente,
                   'Preserve o ID existente do estudo: ' + id_existente)
            textos(estado, 'passagem etapa_atual')
            exigir(pericope.strip().casefold() == estado['passagem'].strip().casefold(),
                   'Preserve a referência do estado anterior e delimite no campo provisório.')
            return {'id': estado_id, 'path': item['path'], 'sha256': digest(caminho),
                    'passagem': estado['passagem'], 'etapa': estado['etapa_atual']}
    exigir(estado_id is None, 'Informe o ID cadastrado do estado.json do estudo.')


def pacote_exportavel(codigo, registro):
    base = {'schema': 1, 'estudo': codigo, 'revisao': registro['revisao'],
            'metodo': registro['metodo'], 'modalidade': registro['modalidade'],
            'pacote': registro['pacote'],
            'estado_base': ({k: registro['anterior'][k] for k in ('id', 'sha256')}
                            if registro['anterior'] else None)}
    if 'modo' in registro:
        base['modo'] = registro['modo']
    return {**base, 'sha256': sha(base)}


def validar_envelope(envelope):
    campos = 'schema estudo revisao metodo modalidade pacote sha256 estado_base'
    esquema(envelope, campos + (' modo' if 'modo' in envelope else ''))
    exigir(type(envelope['schema']) is int and envelope['schema'] == 1
           and type(envelope['revisao']) is int, 'Versão do envelope inválida.')
    validar_pacote(envelope['pacote'])


def refinamento_de_perguntas(antigo, novo, anteriores, novas):
    if antigo.get('disposicoes', {}) != novo.get('disposicoes', {}):
        return False
    if any(antigo[k] != novo[k] for k in antigo if k not in ('perguntas', 'pendencias', 'disposicoes')):
        return False
    for codigo, pergunta in novas.items():
        anterior = anteriores.get(codigo)
        if pergunta == anterior:
            continue
        if pergunta['status'] == 'desativada':
            return False
        if anterior is None:
            if pergunta['prioridade'] == 'Decisiva':
                return False
        elif anterior['status'] == 'desativada' or any(
                pergunta[k] != anterior[k] for k in pergunta
                if k not in ('resposta_preliminar', 'status')):
            return False
    return True


def aplicar_estudo(estudos, evento):
    codigo, acao, dados = evento['estudo'], evento['acao'], evento['dados']
    exigir(IDENTIFICADOR.fullmatch(codigo), 'ID de estudo inválido.')
    if acao == 'estudo-preparar':
        exigir(codigo not in estudos, 'Estudo já preparado. Retome pelo mesmo ID.')
        campos = 'pacote metodo modalidade main blob blob_main anterior experimental pesquisador'
        if 'modo' in dados:
            campos += ' modo guia'
            exigir(dados['modo'] in ('producao', 'ensaio') and COMMIT.fullmatch(dados['guia']),
                   'Modo ou referência do guia inválidos.')
        esquema(dados, campos)
        validar_pacote(dados['pacote'])
        exigir(dados['pesquisador'] == identidade(dados['pesquisador']), 'Pesquisador inválido.')
        for campo in ('metodo', 'main', 'blob', 'blob_main'):
            exigir(COMMIT.fullmatch(dados[campo]), 'Referência metodológica inválida.')
        if dados['modalidade'] == 'oficial':
            exigir(dados['metodo'] == dados['main'] and dados['blob'] == dados['blob_main']
                   and dados['experimental'] is None, 'Método oficial diferente da main verificada.')
        else:
            exigir(dados['modalidade'] == 'experimental', 'Modalidade metodológica inválida.')
            prova = dados['experimental']
            esquema(prova, 'pesquisador localizador evidencia_sha256')
            exigir(identidade(prova['pesquisador']) == dados['pesquisador'],
                   'A autorização experimental deve ser do pesquisador do estudo.')
            validar_prova(prova)
        anterior = dados['anterior']
        if anterior is not None:
            esquema(anterior, 'id path sha256 passagem etapa')
            exigir(SHA256.fullmatch(anterior['sha256'])
                   and not any(e['anterior'] and e['anterior']['id'] == anterior['id']
                               for e in estudos.values()), 'Estado anterior já associado ou inválido.')
        estudos[codigo] = {**dados, 'revisao': 1, 'estado': 'preparacao', 'autorizacao': None,
                          'decisao': None}
        return

    exigir(codigo in estudos, 'Estudo desconhecido. Registre a preparação.')
    estudo = estudos[codigo]
    atual = pacote_exportavel(codigo, estudo)
    if acao == 'estudo-editar':
        esquema(dados, 'envelope natureza motivo')
        envelope = dados['envelope']
        validar_envelope(envelope)
        exigir(all(envelope[k] == v for k, v in atual.items() if k != 'pacote'),
               'Pacote-base divergente ou revisão concorrente. Exporte novamente.')
        textos(dados, 'motivo')
        exigir(dados['natureza'] in ('material', 'refinamento'), 'Natureza da mudança inválida.')
        antigo, novo = atual['pacote'], envelope['pacote']
        exigir(antigo != novo, 'O pacote não contém alterações.')
        anteriores = {p['id']: p for p in antigo['perguntas']}
        novas = {p['id']: p for p in novo['perguntas']}
        exigir(anteriores.keys() <= novas.keys(), 'Preserve IDs. Desative com justificativa.')
        for chave, pergunta in anteriores.items():
            exigir(pergunta['origem'] == novas[chave]['origem'], 'A origem de uma pergunta é estável.')
        if dados['natureza'] == 'refinamento':
            exigir(estudo['estado'] == 'execucao-iniciada',
                   'Refinamento sem nova autorização requer execução já iniciada.')
            exigir(refinamento_de_perguntas(antigo, novo, anteriores, novas),
                   'Mudança de escopo, prioridade ou pergunta decisiva exige revisão material.')
        else:
            estudo.update(estado='preparacao', autorizacao=None, plano_apresentado=None)
        estudo.update(pacote=novo, revisao=atual['revisao'] + 1)
        return

    if acao == 'estudo-revisar':
        esquema(dados, 'sha256 plano_sha256' if evento.get('schema', 2) >= 4 else 'sha256')
        exigir(estudo['estado'] == 'preparacao' and dados['sha256'] == atual['sha256'],
               'Só a versão atual em preparação pode ser enviada para revisão.')
        estudo['estado'] = 'em-revisao'
        return

    exigir(acao == 'estudo-decidir', 'Ação de estudo desconhecida.')
    validar_decisao(dados, prova=True)
    exigir(identidade(dados['pesquisador']) == estudo['pesquisador'],
           'A decisão precisa ser do pesquisador registrado para o estudo.')
    decisao = {**dados, 'data': evento['data'], 'operador': evento['ator']}
    if 'prova_custodiada' in evento:
        exigir(evento['prova_custodiada'] == dados['evidencia_sha256'],
               'Prova custodiada divergente da decisão.')
        decisao['prova_custodiada'] = evento['prova_custodiada']
    if dados['decisao'] == 'revogar':
        vigente = estudo['autorizacao']
        exigir(vigente and dados['estudo'] == codigo and dados['revisao'] == vigente['revisao']
               and dados['sha256'] == vigente['sha256'], 'Revogação sem autorização correspondente.')
        estudo.update(estado='preparacao', autorizacao=None, decisao=decisao, plano_apresentado=None,
                      revisao=estudo['revisao'] + 1)
        return
    exigir(dados['estudo'] == codigo and dados['revisao'] == atual['revisao']
           and dados['sha256'] == atual['sha256'], 'Decisão de versão antiga ou divergente.')
    exigir(estudo['estado'] == 'em-revisao', 'A preparação precisa estar em revisão.')
    estudo['decisao'] = decisao
    if dados['decisao'] == 'autorizar':
        pergunta_propria = any(p['origem'] == 'pesquisador' and p['status'] != 'desativada'
                               for p in estudo['pacote']['perguntas'])
        exigir(pergunta_propria or dados.get('sem_perguntas_proprias'),
               'Falta manifestação expressa do pesquisador sem perguntas próprias.')
        exigir(not (pergunta_propria and dados.get('sem_perguntas_proprias')),
               'A manifestação sem perguntas próprias diverge do pacote ativo.')
        estudo.update(estado='autorizada', autorizacao=decisao)
    else:
        estudo.update(estado='preparacao', plano_apresentado=None, revisao=estudo['revisao'] + 1)


def registrar_comandos(sub):
    for acao in (*ACOES, 'estudo-exportar'):
        comando = sub.add_parser(acao)
        comando.add_argument('estudo')
        if acao in ACOES:
            comando.add_argument('--ator', required=True)
    preparar = sub.choices['estudo-preparar']
    preparar.add_argument('--arquivo', required=True, type=Path)
    preparar.add_argument('--modo', choices=('producao', 'ensaio'), default='producao')
    preparar.add_argument('--metodo', required=True)
    preparar.add_argument('--estado', help='ID cadastrado do estado.json anterior')
    preparar.add_argument('--experimental', action='store_true')
    preparar.add_argument('--pesquisador', required=True)
    preparar.add_argument('--localizador')
    preparar.add_argument('--evidencia', type=Path)
    editar = sub.choices['estudo-editar']
    editar.add_argument('--arquivo', required=True, type=Path)
    editar.add_argument('--natureza', required=True, choices=('material', 'refinamento'))
    editar.add_argument('--motivo', required=True)
    sub.choices['estudo-revisar'].add_argument('--sha256', required=True)
    sub.choices['estudo-revisar'].add_argument('--plano-sha256', required=True)
    decidir = sub.choices['estudo-decidir']
    decidir.add_argument('--arquivo', required=True, type=Path)
    decidir.add_argument('--evidencia', required=True, type=Path)
    sub.choices['estudo-exportar'].add_argument('--formato', choices=('json', 'markdown'),
                                               default='markdown')


def dados_cli(args, anexos=None):
    if args.acao == 'estudo-preparar':
        main = main_verificada()
        pesquisador = identidade(args.pesquisador)
        prova = None
        if args.experimental:
            exigir(texto(args.localizador), 'Informe o localizador da autorização experimental.')
            frase = frase_experimental(args.estudo, args.metodo, args.pesquisador)
            prova = {'pesquisador': args.pesquisador, 'localizador': args.localizador,
                     'evidencia_sha256': verificar_evidencia(args.evidencia, frase)}
        else:
            exigir(args.metodo == main, 'Método oficial diferente da main verificada.')
            exigir(not any((args.localizador, args.evidencia)),
                   'Use --experimental para registrar uma autorização de método experimental.')
        pacote = ler_json(args.arquivo)
        validar_pacote(pacote)
        anterior = localizar_estado(args.estudo, pacote['pericope'], args.estado)
        return {'pacote': pacote, 'metodo': args.metodo, 'main': main,
                'blob': blob_metodo(args.metodo), 'blob_main': blob_metodo(main),
                'modalidade': 'experimental' if prova else 'oficial', 'experimental': prova,
                'anterior': anterior, 'pesquisador': pesquisador, 'modo': args.modo,
                'guia': blob_guia(main)}
    if args.acao == 'estudo-editar':
        return {'envelope': ler_json(args.arquivo), 'natureza': args.natureza, 'motivo': args.motivo}
    if args.acao == 'estudo-revisar':
        return {'sha256': args.sha256, 'plano_sha256': args.plano_sha256}
    decisao = ler_json(args.arquivo)
    validar_decisao(decisao)
    exigir(decisao['estudo'] == args.estudo, 'Decisão pertence a outro estudo.')
    frase = frase_decisao(args.estudo, decisao)
    conteudo = args.evidencia.read_bytes()
    linhas = conteudo.decode('utf-8').splitlines()
    exigir(frase in linhas, 'A evidência não contém a declaração expressa para este estudo e versão.')
    sha256 = hashlib.sha256(conteudo).hexdigest()
    if anexos is not None:
        anexos[sha256] = conteudo
    return {**decisao, 'evidencia_sha256': sha256,
            'sem_perguntas_proprias': frase_sem_perguntas(args.estudo, decisao) in linhas}


def relatorio(codigo, registro, missoes):
    envelope = pacote_exportavel(codigo, registro)
    pacote = envelope['pacote']
    linhas = [
        f'# Preparação do estudo {codigo}', '',
        f"- Estado operacional: {registro['estado']}",
        f"- Modo do estudo: {registro.get('modo', 'producao')}",
        f"- Revisão {envelope['revisao']} · SHA-256 `{envelope['sha256']}`",
        f"- Método {envelope['modalidade']} em `{envelope['metodo']}`",
        f"- Perícope: {pacote['pericope']}",
        f"- Delimitação provisória: {pacote['delimitacao']}",
        f"- Contexto: {pacote['contexto']}",
        f"- Escopo: {pacote['escopo']}",
        f"- Continuidade: {pacote['estado_anterior']}",
    ]
    if registro['anterior']:
        linhas.append(f"- Estado recuperado: {registro['anterior']['id']}"
                      f" · {registro['anterior']['etapa']}")
    for titulo, itens in (
        ('Observações da leitura exploratória', pacote['observacoes']),
        ('Hipótese provisória', [f"{k.capitalize()}: {pacote['hipotese'][k]}" for k in HIPOTESE.split()]),
        ('Fontes disponíveis',
         [f"{f['referencia']} · {f['localizador']} · {f['acesso']} · {f['limites']}"
          for f in pacote['fontes']]),
        ('Pendências', pacote['pendencias']),
        ('Conflitos de prioridade', pacote['conflitos']),
    ):
        linhas.extend(['', '## ' + titulo, '', *[f'- {item}' for item in itens or ['Sem registro.']]])
    linhas.extend(['', '## Perguntas para o pesquisador', ''])
    for pergunta in pacote['perguntas']:
        linhas.extend([
            f"### {pergunta['id']} · {pergunta['origem']} · {pergunta['prioridade']}",
            '', pergunta['redacao'], '',
            f"- Estado: {pergunta['status']}",
            f"- Justificativa: {pergunta['justificativa']}",
            f"- Evidência: {pergunta['evidencia']}",
            f"- Impacto: {pergunta['impacto']}",
            f"- Resposta preliminar: {pergunta['resposta_preliminar'] or 'Em aberto.'}", '',
        ])
        disposicao = pacote.get('disposicoes', {}).get(pergunta['id'])
        if disposicao:
            linhas.extend([f"- Disposição: {disposicao['tipo']} · {disposicao['motivo']}", ''])
    linhas.extend(['## Decisão e dependências', ''])
    decisao = registro['decisao']
    if decisao:
        linhas.append(f"- Última decisão: {decisao['decisao']} · revisão {decisao['revisao']}"
                      f" · {decisao['data']} · SHA-256 `{decisao['sha256']}`")
    else:
        linhas.append('- Aguardando decisão humana.')
    if decisao and decisao.get('sem_perguntas_proprias'):
        linhas.append('- O pesquisador declarou que não acrescentaria perguntas próprias nesta revisão.')
    if registro['autorizacao']:
        aprovada = registro['autorizacao']['revisao']
        linhas.append(f'- Autorização vigente para o escopo da revisão {aprovada}.')
    elif decisao:
        linhas.append('- Este pacote aguarda autorização vigente.')
    for id_, missao in sorted(missoes.items()):
        if missao.get('estudo') == codigo:
            deps = ', '.join(
                f"{dep} (revisão metodológica pendente)" if missoes[dep].get('revisao_metodo_pendente')
                else f"{dep} ({missoes[dep]['estado']})" for dep in missao['dependencias'])
            linhas.append(f"- {id_} ({missao['estado']}) · dependências: {deps or 'nenhuma'}")
    return '\n'.join(linhas) + '\n'
