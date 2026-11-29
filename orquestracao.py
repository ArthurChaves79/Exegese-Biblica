"""Intercâmbio manual de trabalho sobre o diário de missões."""
import hashlib
import json
import os
from pathlib import Path
import sqlite3

import preparacao as prep
from preparacao import exigir


ACOES_ESTUDO = ('planejar', 'estudo-migrar')
ACOES_MISSAO = ('despachar', 'receber')
FINALIZADOS = {'entregue', 'revisada', 'aprovada', 'substituida'}


def plano_item(item):
    prep.esquema(item, ('id escopo categoria perfil perguntas dependencias fontes produto criterios '
                        'limites sucede'))
    prep.textos(item, 'id escopo categoria perfil produto limites')
    exigir(item['categoria'] in ('analise', 'exploratoria'), 'Categoria inadequada para plano exegético.')
    for campo in ('perguntas', 'dependencias', 'fontes', 'criterios'):
        prep.lista(item[campo], prep.texto, campo)
        exigir(len(item[campo]) == len(set(item[campo])), 'Item repetido em ' + campo)
    exigir(item['fontes'] and item['criterios'], 'Informe fontes autorizadas e critérios de entrega.')
    exigir(item['sucede'] is None or prep.texto(item['sucede']), 'Sucessão inválida.')


def fontes_da_missao(missao, estudo):
    fontes = {}
    for fonte in estudo['pacote']['fontes']:
        localizador = fonte['localizador']
        if localizador in missao['plano']['fontes']:
            exigir(localizador not in fontes, 'Localizador ambíguo no pacote de preparação.')
            fontes[localizador] = fonte
    exigir(set(missao['plano']['fontes']) <= fontes.keys(),
           'Fonte planejada ausente no pacote atual. Revise o escopo antes do despacho.')
    return [fontes[id_] for id_ in missao['plano']['fontes']]


def pacote_despacho(evento, missao, estudo, missoes, autorizacao):
    plano = missao['plano']
    perguntas = [p for p in estudo['pacote']['perguntas'] if p['id'] in missao['perguntas']]
    base = {
        'schema': 1, 'estudo': missao['estudo'], 'missao': evento['missao'],
        'tentativa': evento['id'], 'autorizacao': autorizacao, 'metodo': missao['metodo'],
        'main_verificada': evento['main_verificada'], 'perfil': missao['perfil'],
        'categoria': missao['categoria'], 'escopo': missao['escopo'],
        'pericope': estudo['pacote']['pericope'], 'delimitacao': estudo['pacote']['delimitacao'],
        'perguntas': perguntas, 'fontes': fontes_da_missao(missao, estudo),
        'produto': plano['produto'], 'criterios': plano['criterios'], 'limites': plano['limites'],
        'dependencias': {id_: missoes[id_]['entrega'] for id_ in missao['dependencias']},
        'repositorio': prep.REMOTO_OFICIAL,
        'documentos_metodo': ['AGENTS.md', 'metodo/METODO.md',
                             'metodo/fundamentacao/GUIA-CIENTIFICO.md'],
    }
    if 'guia_main' in evento:
        base.update(modo=estudo.get('modo', 'producao'), guia_cientifico=evento['guia_main'])
    return {**base, 'sha256': prep.sha(base)}


def despacho_markdown(pacote):
    ids = ', '.join(p['id'] for p in pacote['perguntas'])
    json_pacote = json.dumps(pacote, ensure_ascii=False, sort_keys=True, indent=2)
    return (
        f"# Despacho {pacote['missao']} · tentativa {pacote['tentativa']}\n\n"
        f"Trabalhe como {pacote['perfil']} no estudo {pacote['estudo']}, conforme o commit "
        f"`{pacote['metodo']}`. Leia os documentos do método indicados no pacote. "
        f"Examine somente o escopo e as perguntas {ids}. Preserve os checkpoints, a proveniência, "
        "as alternativas e os limites. Use as fontes autorizadas indicadas e informe lacunas de acesso. "
        "Entregue ao operador um JSON de retorno com schema 1. Copie estudo, missão (campo missao), "
        "tentativa e autorizacao. Preencha pacote_sha256 com o sha256 deste pacote e informe resumo, "
        "limites e simulado (booleano). Em evidencias, use arquivo (nome local simples), sha256 dos "
        "bytes, proveniencia e fontes (localizadores deste pacote). Devolva os arquivos ao operador. "
        "Se faltar evidência, informe o bloqueio. Registre apenas o trabalho efetivamente realizado.\n\n"
        f"Escopo: {pacote['escopo']}\n\nProduto: {pacote['produto']}\n\n"
        f"````json\n{json_pacote}\n````\n"
    )


def validar_retorno(retorno):
    prep.esquema(retorno, ('schema estudo missao tentativa pacote_sha256 autorizacao resumo limites '
                           'evidencias simulado'))
    prep.textos(retorno, 'estudo missao tentativa pacote_sha256 autorizacao resumo limites')
    exigir(type(retorno['schema']) is int and retorno['schema'] == 1
           and type(retorno['simulado']) is bool and prep.SHA256.fullmatch(retorno['pacote_sha256'])
           and prep.SHA256.fullmatch(retorno['autorizacao']), 'Schema de retorno inválido.')
    prep.lista(retorno['evidencias'], lambda x: isinstance(x, dict), 'evidencias')
    exigir(retorno['evidencias'], 'Acrescente evidência verificável.')
    nomes = set()
    for item in retorno['evidencias']:
        prep.esquema(item, 'arquivo sha256 proveniencia fontes')
        prep.textos(item, 'arquivo sha256 proveniencia')
        nome = item['arquivo']
        exigir(nome == Path(nome).name and nome not in ('.', '..')
               and '\\' not in nome and nome not in nomes
               and prep.SHA256.fullmatch(item['sha256']), 'Arquivo ou hash de evidência inválido.')
        nomes.add(nome)
        prep.lista(item['fontes'], prep.texto, 'fontes da evidência')
        exigir(item['fontes'] and len(item['fontes']) == len(set(item['fontes'])),
               'Liste fontes distintas para cada evidência.')


def conferir_retorno(retorno, pacote):
    validar_retorno(retorno)
    exigir(all(retorno[k] == pacote[k] for k in ('estudo', 'missao', 'tentativa', 'autorizacao'))
           and retorno['pacote_sha256'] == pacote['sha256'], 'Pacote de despacho obsoleto ou divergente.')
    permitidas = {f['localizador'] for f in pacote['fontes']}
    exigir(all(set(e['fontes']) <= permitidas for e in retorno['evidencias']),
           'A evidência cita fonte não autorizada no despacho.')


def hash_bytes(conteudo):
    return hashlib.sha256(conteudo).hexdigest()


def ler_retorno(arquivo, arquivo_pacote):
    pacote = prep.ler_json(arquivo_pacote)
    exigir(isinstance(pacote, dict), 'Schema do despacho inválido.')
    declarado = pacote.pop('sha256', None)
    exigir(declarado == prep.sha(pacote), 'Arquivo de despacho alterado.')

    original = arquivo.read_bytes()
    dados = prep.ler_json(original)
    validar_retorno(dados)
    original_sha = hash_bytes(original)
    anexos = {original_sha: original}
    for item in dados['evidencias']:
        caminho = arquivo.parent / item['arquivo']
        exigir(caminho.is_file() and not caminho.is_symlink(), 'Arquivo de evidência ausente ou inválido.')
        conteudo = caminho.read_bytes()
        exigir(hash_bytes(conteudo) == item['sha256'], 'Hash divergente da evidência.')
        anexos[item['sha256']] = conteudo
    return {'retorno': dados, 'original_sha256': original_sha,
            'pacote_sha256_verificado': declarado}, anexos


def conferir_anexo(conexao, sha256):
    prep.exigir(prep.SHA256.fullmatch(sha256), 'SHA-256 inválido.')
    linha = conexao.execute('SELECT conteudo FROM anexos WHERE sha256 = ?', (sha256,)).fetchone()
    exigir(linha and hash_bytes(linha[0]) == sha256, 'Evidência ausente ou alterada na custódia.')
    return linha[0]


def conferir_custodia_retorno(conexao, dados):
    original = conferir_anexo(conexao, dados['original_sha256'])
    exigir(prep.ler_json(original) == dados['retorno'], 'Original do retorno divergente.')
    for item in dados['retorno']['evidencias']:
        conferir_anexo(conexao, item['sha256'])


def registrar_comandos(sub):
    for acao in (*ACOES_ESTUDO, 'plano'):
        com = sub.add_parser(acao)
        com.add_argument('estudo')
        if acao in ACOES_ESTUDO:
            com.add_argument('--ator', required=True)
            com.add_argument('--arquivo', type=Path, required=True)
    for acao in (*ACOES_MISSAO, 'despacho-atual'):
        com = sub.add_parser(acao)
        com.add_argument('missao')
        if acao in ACOES_MISSAO:
            com.add_argument('--ator', required=True)
        if acao == 'receber':
            com.add_argument('--arquivo', type=Path, required=True)
            com.add_argument('--pacote', type=Path, required=True)
        else:
            com.add_argument('--formato', choices=('json', 'markdown'), default='json')
    anexo = sub.add_parser('anexo')
    anexo.add_argument('sha256')
    anexo.add_argument('destino', type=Path)
    custodia = sub.add_parser('custodia')
    custodia.add_argument('destino', type=Path)
    restaurar = sub.add_parser('custodia-restaurar')
    restaurar.add_argument('arquivo', type=Path)
    restaurar.add_argument('--sha256', required=True)
    restaurar.add_argument('--eventos', type=int, required=True)
    restaurar.add_argument('--ultimo-evento')


def resumo_custodia(eventos):
    return {'eventos': len(eventos), 'ultimo_evento': eventos[-1]['id'] if eventos else None}


def copia_sqlite(origem, destino):
    # Cópia exclusiva e consistente, inclusive com WAL. O diário acompanha seus anexos.
    with open(destino, 'xb', opener=abrir_privado):
        pass
    try:
        fonte = sqlite3.connect(origem.resolve().as_uri() + '?mode=ro', uri=True)
        copia = sqlite3.connect(destino)
        try:
            fonte.backup(copia)
        finally:
            copia.close()
            fonte.close()
    except (OSError, sqlite3.Error):
        destino.unlink()
        raise


def migrar(codigo, estudo, missoes, evento):
    dados = evento['dados']
    prep.esquema(dados, 'schema sha256 metodo motivo impactos')
    prep.textos(dados, 'sha256 metodo motivo')
    exigir(type(dados['schema']) is int and dados['schema'] == 1, 'Schema de migração inválido.')
    atual = prep.pacote_exportavel(codigo, estudo)
    exigir(atual['sha256'] == dados['sha256'], 'Pacote-base da migração divergente.')
    main, blob = evento['main_verificada'], evento['blob_main']
    exigir(dados['metodo'] == main and prep.COMMIT.fullmatch(main)
           and prep.COMMIT.fullmatch(blob), 'Migração requer o commit da main confirmada.')
    guia = evento.get('guia_main')
    guia_anterior = estudo.get('guia', evento.get('guia_base'))
    exigir(blob != estudo['blob'] or estudo['modalidade'] == 'experimental'
           or (guia is not None and guia != guia_anterior),
           'Corpo e guia permanecem os mesmos. A migração não é necessária.')
    impactos = dados['impactos']
    vinculadas = {id_: m for id_, m in missoes.items() if m.get('estudo') == codigo}
    exigir(isinstance(impactos, dict) and impactos.keys() == vinculadas.keys(),
           'Declare o impacto em cada missão vinculada.')
    for id_, impacto in impactos.items():
        prep.esquema(impacto, 'decisao motivo')
        prep.textos(impacto, 'decisao motivo')
        missao = vinculadas[id_]
        decisao = impacto['decisao']
        if missao['estado'] in FINALIZADOS:
            exigir(decisao in ('preservar', 'revisar-em-sucessora'),
                   'Preserve resultados e revise os afetados em missão sucessora.')
            if decisao == 'revisar-em-sucessora':
                missao['revisao_metodo_pendente'] = True
        else:
            exigir(decisao in ('retomar', 'substituir'),
                   'Decida se a missão pendente será retomada ou substituída.')
            missao.pop('despacho', None)
            missao.pop('autorizacao_inicio', None)
            if decisao == 'retomar':
                missao['metodo'] = main
                if missao['estado'] == 'iniciada':
                    missao['estado'] = 'atribuida'
            else:
                missao['estado'] = 'substituida'
    if guia is not None:
        estudo['guia'] = guia
    estudo.update(metodo=main, main=main, blob=blob, blob_main=blob, modalidade='oficial',
                  experimental=None, estado='preparacao', autorizacao=None,
                  revisao=estudo['revisao'] + 1)


def abrir_privado(caminho, flags):
    return os.open(caminho, flags, 0o600)
