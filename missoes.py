"""Controle operacional de missões, subordinado ao método exegético."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sqlite3
from tempfile import TemporaryDirectory
from uuid import uuid4

from exegese import ROOT, catalog, digest
import orquestracao as orq
import preparacao as prep
from preparacao import COMMIT, IDENTIFICADOR, SHA256, exigir

PERFIS = {
    'CODEX-MET': 'Coerência com o método vigente e impacto de propostas',
    'CODEX-EXE': 'Investigação da perícope e integração argumentada',
    'CODEX-LING': 'Análise textual, tradução, sintaxe, discurso e léxico',
    'CODEX-BIB': 'Consulta bibliográfica, proveniência e limites de acesso',
    'CODEX-VAL': 'Exame crítico das inferências e dos resultados humanos',
    'CODEX-AUD': 'Auditoria documental e verificação de rastreabilidade',
    'CODEX-RAG': 'Recuperação documental com proveniência e estatuto',
    'CODEX-ED': 'Preparação editorial e conferência dos produtos',
}
CAMPOS_MISSAO = {
    'criar': 'escopo referencia metodo dependencias documentos sucede categoria estudo perguntas',
    'atribuir': 'perfil responsavel',
    'iniciar': '',
    'entregar': 'resumo evidencia limites sha256',
    'revisar': 'entrega parecer',
    'devolver': 'entrega parecer',
    'aprovar': 'entrega decisao',
}
PERFIS_ANALISE = {'CODEX-EXE', 'CODEX-LING'}
MARCADOR_ANALISE = re.compile(r'(?<![A-Z0-9])(?:EXE|VAL)[- ]?\d', re.I)


def dependencias_aprovadas(missoes, missao):
    pendencias = [dep for dep in missao['dependencias']
                  if missoes[dep]['estado'] != 'aprovada'
                  or missoes[dep].get('revisao_metodo_pendente')]
    exigir(not pendencias, 'Dependências sem aprovação: ' + ', '.join(pendencias))


def conferir_dependencias_custodiadas(conexao, missoes, missao):
    pendentes = list(missao['dependencias'])
    conferidas = set()
    while pendentes:
        codigo = pendentes.pop()
        if codigo in conferidas:
            continue
        conferidas.add(codigo)
        dependencia = missoes[codigo]
        exigir(dependencia['estado'] == 'aprovada'
               and not dependencia.get('revisao_metodo_pendente'),
               'Dependências sem aprovação: ' + codigo)
        retorno = dependencia.get('retorno')
        if missao.get('modo', 'producao') == 'producao':
            exigir(dependencia.get('modo', 'producao') != 'ensaio'
                   and not (retorno and retorno['retorno']['simulado']),
                   'Produção não pode depender de ensaio: ' + codigo)
        if retorno:
            orq.conferir_custodia_retorno(conexao, retorno)
        else:
            exigir(dependencia.get('anexo_entrega'),
                   'Dependência sem evidência custodiada: ' + codigo)
            orq.conferir_anexo(conexao, dependencia['anexo_entrega'])
        pendentes.extend(dependencia['dependencias'])


def conferir_vinculo(dados, estudos, codigo):
    categoria = dados['categoria']
    exigir(categoria in ('administrativa', 'exploratoria', 'analise'), 'Categoria inválida.')
    id_estudo = dados['estudo']
    perguntas = dados['perguntas']
    prep.lista(perguntas, prep.texto, 'perguntas da missão')
    exigir(len(perguntas) == len(set(perguntas)), 'IDs de pergunta devem ser distintos.')
    if categoria == 'analise':
        exigir(perguntas, 'Uma análise deve indicar as perguntas associadas ao escopo.')
    elif categoria == 'administrativa':
        exigir(not perguntas, 'Vínculo a perguntas reservado a missões do estudo.')
    if categoria != 'administrativa':
        exigir(id_estudo in estudos, 'Vínculo obrigatório com um estudo preparado.')
        exigir(dados['metodo'] == estudos[id_estudo]['metodo'],
               'O método da missão deve coincidir com o método fixado no estudo.')
        conferir_perguntas(dados, estudos[id_estudo])
        return
    exigir(id_estudo is None, 'Missão vinculada deve ser exploratória ou de análise.')
    referencias = (codigo, dados['referencia'], dados['escopo'], *dados['documentos'])
    referencias_estudo = {*estudos, *(e['pacote']['pericope'] for e in estudos.values())}
    exigir(not any(ref in referencias_estudo or MARCADOR_ANALISE.search(ref)
                   for ref in referencias),
           'Vínculo obrigatório. Classifique o trabalho associado ao estudo.')


def conferir_perguntas(missao, estudo):
    ativas = {p['id'] for p in estudo['pacote']['perguntas'] if p['status'] != 'desativada'}
    exigir(set(missao['perguntas']) <= ativas, 'A missão deve se vincular a perguntas ativas.')


def conferir_perfil(missao, perfil):
    exigir(perfil not in PERFIS_ANALISE or missao.get('categoria') in ('analise', 'exploratoria'),
           'Perfil exegético exige categoria vinculada a um estudo.')


def conferir_metodo(estudo, evento):
    # A referência verificada na gravação permite reexecutar o histórico sem rede.
    blob = evento.get('blob_main')
    exigir(isinstance(blob, str) and COMMIT.fullmatch(blob), 'Verificação do método ausente.')
    exigir(estudo['modalidade'] == 'experimental' or blob == estudo['blob'],
           'Método oficial deixou de coincidir com a main verificada.')
    if 'guia_main' in evento:
        exigir(evento['guia_main'] == estudo.get('guia', evento.get('guia_base')),
               'Guia científico auxiliar alterado. Avalie os impactos em estudo-migrar.')


def liberar_analise(missoes, estudo, missao, evento):
    exigir(estudo['autorizacao'], 'Análise bloqueada. Falta autorização expressa vigente.')
    conferir_metodo(estudo, evento)
    if evento.get('schema', 2) >= 3:
        vinculo = orq.manifesto_vinculo(missao['estudo'], estudo, missoes,
                                       estrito=evento.get('schema', 2) >= 4)
        exigir(vinculo['estado'] == 'vinculado',
               'Análise bloqueada. Autorização sem vínculo vigente com o plano.')
    dependencias_aprovadas(missoes, missao)
    conferir_perguntas(missao, estudo)
    return estudo['autorizacao']['sha256']


def despacho_liberado(missoes, estudos, missao, evento):
    exigir(missao.get('plano') and missao.get('categoria') == 'analise' and missao.get('estudo'),
           'Despacho exige missão planejada de análise vinculada ao estudo.')
    estudo = estudos[missao['estudo']]
    aprovado = liberar_analise(missoes, estudo, missao, evento)
    exigir(missao['estado'] == 'iniciada' and missao.get('autorizacao_inicio') == aprovado,
           'Registre início ou retomada sob autorização vigente antes do despacho.')
    return estudo, aprovado


def aplicar_coordenacao(missoes, estudos, evento):
    acao, dados = evento['acao'], evento['dados']
    if acao in orq.ACOES_ESTUDO:
        codigo = evento['estudo']
        exigir(codigo in estudos, 'Estudo desconhecido.')
        estudo = estudos[codigo]
        if acao == 'estudo-migrar':
            orq.migrar(codigo, estudo, missoes, evento)
            return
        if acao == 'plano-revisar':
            exigir(evento.get('schema', 2) >= 3, 'Revisão de plano exige schema 3.')
            orq.revisar_plano(codigo, estudo, missoes, estudos, dados, PERFIS, conferir_vinculo,
                              estrito=evento.get('schema', 2) >= 4)
            return
        prep.esquema(dados, 'schema missoes')
        exigir(type(dados['schema']) is int and dados['schema'] == 1, 'Schema de plano inválido.')
        prep.lista(dados['missoes'], lambda item: isinstance(item, dict), 'missões')
        exigir(dados['missoes'], 'Informe ao menos uma missão necessária.')
        for item in dados['missoes']:
            orq.plano_item(item)
            exigir(item['perfil'] in PERFIS, 'Perfil desconhecido.')
            registro = {k: item[k] for k in ('escopo', 'categoria', 'perguntas',
                                              'dependencias', 'sucede')}
            registro.update(estudo=codigo, referencia=codigo, metodo=estudo['metodo'], documentos=[])
            aplicar(missoes, estudos, {**evento, 'acao': 'criar', 'missao': item['id'],
                                       'dados': registro})
            missao = missoes[item['id']]
            missao['plano'] = item
            orq.fontes_da_missao(missao, estudo)
        if evento.get('schema', 2) >= 3:
            orq.validar_plano_registrado(codigo, estudo, missoes)
        return

    codigo = evento['missao']
    exigir(codigo in missoes, 'Missão desconhecida.')
    missao = missoes[codigo]
    estudo, aprovado = despacho_liberado(missoes, estudos, missao, evento)
    exigir(evento['ator'] == missao['responsavel'],
           'Despacho e retorno reservados ao responsável atribuído.')
    tentativa = missao.get('despacho')
    if acao == 'despachar':
        prep.esquema(dados, 'pacote')
        exigir(not tentativa or tentativa['autorizacao'] != aprovado,
               'Já existe um despacho para esta execução. Recupere o arquivo com despacho-atual.')
        esperado = orq.pacote_despacho(evento, missao, estudo, missoes, aprovado)
        exigir(dados['pacote'] == esperado, 'Despacho registrado divergente do estado da tentativa.')
        missao['despacho'] = dados['pacote']
        return

    prep.esquema(dados, 'retorno original_sha256 pacote_sha256_verificado')
    exigir(tentativa and tentativa['autorizacao'] == aprovado,
           'Despacho ausente ou obsoleto para a autorização atual.')
    exigir(prep.SHA256.fullmatch(dados['original_sha256']), 'Hash do arquivo original inválido.')
    exigir(dados['pacote_sha256_verificado'] == tentativa['sha256'],
           'Arquivo de despacho diferente da tentativa registrada.')
    if evento.get('schema', 2) >= 3:
        exigir(tentativa.get('plano_sha256') == estudo['autorizacao']['plano_sha256'],
               'Despacho sem vínculo com o plano autorizado.')
    retorno = dados['retorno']
    if 'guia_main' in evento:
        ensaio = estudo.get('modo', 'producao') == 'ensaio'
        exigir(retorno['simulado'] == ensaio, 'Retorno incompatível com o modo do estudo.')
    orq.conferir_retorno(retorno, tentativa)
    entrega = {'resumo': retorno['resumo'], 'limites': retorno['limites'],
               'evidencia': 'Retorno ' + tentativa['tentativa'], 'sha256': dados['original_sha256']}
    aplicar(missoes, estudos, {**evento, 'acao': 'entregar', 'dados': entrega}, retorno_validado=True)
    missao['retorno'] = dados


def aplicar(missoes, estudos, evento, legado=False, retorno_validado=False):
    acao, ator, dados = (evento[chave] for chave in ('acao', 'ator', 'dados'))
    exigir(ator == prep.identidade(ator), 'Identidade inválida.')
    if acao in (*orq.ACOES_ESTUDO, *orq.ACOES_MISSAO):
        exigir(not legado, 'Coordenação exige o schema atual.')
        aplicar_coordenacao(missoes, estudos, evento)
        return
    if acao in prep.ACOES:
        if acao == 'estudo-decidir' and dados['decisao'] == 'autorizar':
            estudo = estudos.get(evento['estudo'])
            exigir(estudo, 'Estudo desconhecido.')
            conferir_metodo(estudo, evento)
        prep.aplicar_estudo(estudos, evento)
        if evento.get('schema', 2) >= 3:
            codigo = evento['estudo']
            estudo = estudos[codigo]
            estrito = evento['schema'] >= 4
            if estrito and acao == 'estudo-editar' and dados['natureza'] == 'refinamento':
                orq.conferir_cobertura(codigo, estudo, missoes)
            if acao in ('estudo-revisar', 'estudo-decidir') and (
                    acao == 'estudo-revisar' or dados['decisao'] == 'autorizar'):
                orq.validar_plano_registrado(codigo, estudo, missoes)
                plano_sha = prep.sha(orq.plano_canonico(codigo, missoes, estudo if estrito else None))
                if estrito:
                    orq.conferir_cobertura(codigo, estudo, missoes)
                if acao == 'estudo-revisar':
                    if estrito:
                        exigir(dados['plano_sha256'] == plano_sha,
                               'Hash do plano apresentado divergente.')
                    estudo['plano_apresentado'] = {
                        'preparacao_sha256': dados['sha256'],
                        'plano_sha256': plano_sha,
                        'schema': evento['schema'],
                    }
                else:
                    apresentado = estudo.get('plano_apresentado')
                    exigir(apresentado and apresentado['preparacao_sha256'] == dados['sha256']
                           and apresentado['plano_sha256'] == dados.get('plano_sha256') == plano_sha
                           and (not estrito or apresentado.get('schema') == 4),
                           'Autorização exige hash do plano vigente apresentado com a preparação.')
                    if estrito:
                        estudo['autorizacao']['plano_apresentado_schema'] = 4
        return
    codigo = evento['missao']
    exigir(bool(IDENTIFICADOR.fullmatch(codigo)), 'ID de missão inválido.')
    for valor in dados.values():
        if isinstance(valor, str):
            exigir(bool(valor.strip()), 'Campos textuais precisam de conteúdo.')
    if acao == 'criar':
        exigir(codigo not in missoes, 'Missão já cadastrada.')
        exigir(bool(COMMIT.fullmatch(dados['metodo'])), 'Informe o commit completo do método.')
        deps = dados['dependencias']
        exigir(len(deps) == len(set(deps)) and all(d in missoes for d in deps),
               'Dependências devem ser missões existentes e distintas.')
        anterior = dados.get('sucede')
        exigir(anterior is None or anterior in missoes, 'Missão anterior desconhecida.')
        exigir(len(dados['documentos']) == len(set(dados['documentos'])),
               'IDs documentais devem ser distintos.')
        if not legado:
            prep.esquema(dados, CAMPOS_MISSAO[acao])
            conferir_vinculo(dados, estudos, codigo)
        missoes[codigo] = {**dados, 'estado': 'planejada'}
        if dados.get('estudo') in estudos and 'modo' in estudos[dados['estudo']]:
            missoes[codigo]['modo'] = estudos[dados['estudo']]['modo']
        return

    exigir(codigo in missoes, 'Missão desconhecida.')
    if not legado:
        exigir(acao in CAMPOS_MISSAO, 'Ação de missão desconhecida.')
        prep.esquema(dados, CAMPOS_MISSAO[acao])
    missao = missoes[codigo]
    analise = missao.get('categoria') == 'analise'
    origem = {
        'atribuir': 'planejada', 'entregar': 'iniciada' if analise else 'atribuida',
        'iniciar': 'atribuida', 'revisar': 'entregue',
        'aprovar': 'revisada', 'devolver': 'entregue',
    }
    origem_valida = missao['estado'] == origem.get(acao)
    if acao == 'iniciar' and analise:
        origem_valida = missao['estado'] in ('atribuida', 'iniciada')
    if acao == 'devolver':
        origem_valida = missao['estado'] in ('entregue', 'revisada')
    if acao == 'entregar' and analise:
        estudo = estudos[missao['estudo']]
        aprovado = liberar_analise(missoes, estudo, missao, evento)
        exigir(missao.get('autorizacao_inicio') == aprovado,
               'Registre o início ou a retomada com a autorização vigente antes da entrega.')
    exigir(origem_valida, 'Transição incompatível com o estado da missão.')
    if acao == 'atribuir':
        exigir(dados['perfil'] in PERFIS, 'Perfil desconhecido.')
        if not legado:
            conferir_perfil(missao, dados['perfil'])
            exigir(not missao.get('plano') or dados['perfil'] == missao['plano']['perfil'],
                   'O perfil atribuído deve coincidir com o perfil do plano.')
        responsavel = dados['responsavel']
        exigir(responsavel == responsavel.strip().casefold(), 'Responsável inválido.')
        missao.update(perfil=dados['perfil'], responsavel=responsavel, estado='atribuida')
        return
    if acao == 'iniciar':
        exigir(analise and not legado, 'Início reservado a missões de análise vinculadas.')
        exigir(ator == missao['responsavel'], 'Início reservado ao responsável atribuído.')
        estudo = estudos[missao['estudo']]
        aprovado = liberar_analise(missoes, estudo, missao, evento)
        exigir(missao.get('autorizacao_inicio') != aprovado, 'A missão já iniciou nesta autorização.')
        missao.update(estado='iniciada', autorizacao_inicio=aprovado, teve_inicio=True)
        estudo['estado'] = 'execucao-iniciada'
        return
    if acao == 'entregar':
        exigir(not missao.get('plano') or retorno_validado,
               'Missão planejada exige retorno pelo comando receber.')
        exigir(ator == missao['responsavel'], 'Entrega reservada ao responsável atribuído.')
        if not legado:
            exigir(missao.get('categoria') != 'exploratoria',
                   'Registre leitura exploratória no pacote de preparação do estudo.')
            conferir_perfil(missao, missao['perfil'])
            if not analise:
                conferir_vinculo({**missao, 'categoria': 'administrativa',
                                   'estudo': None, 'perguntas': []},
                                  estudos, codigo)
        dependencias_aprovadas(missoes, missao)
        exigir(bool(SHA256.fullmatch(dados['sha256'])), 'Hash da evidência inválido.')
        missao.update(resultado=dados, entrega=evento['id'], estado='entregue')
        if evento.get('anexo_entrega'):
            exigir(evento['anexo_entrega'] == dados['sha256'], 'Anexo da entrega divergente.')
            missao['anexo_entrega'] = evento['anexo_entrega']
        return
    exigir(dados['entrega'] == missao['entrega'], 'A decisão precisa identificar a entrega atual.')
    if acao in ('revisar', 'devolver'):
        exigir(ator != missao['responsavel'], 'Informe um revisor distinto do responsável.')
        if acao == 'revisar':
            missao.update(revisor=ator, parecer=dados['parecer'], estado='revisada')
        else:
            missao.pop('resultado')
            missao.pop('entrega')
            missao.pop('revisor', None)
            missao.pop('parecer', None)
            missao.pop('despacho', None)
            missao.pop('retorno', None)
            missao.pop('anexo_entrega', None)
            missao.update(estado='iniciada' if analise else 'atribuida')
    elif acao == 'aprovar':
        exigir(ator != missao['responsavel'], 'O responsável pela entrega não pode aprová-la.')
        missao.update(aprovador=ator, decisao=dados['decisao'], estado='aprovada')


def aplicar_evento(missoes, estudos, evento):
    acao = evento['acao']
    versao = evento.get('schema', 1)
    codigo = evento.get('estudo')
    if acao == 'criar':
        codigo = evento['dados'].get('estudo')
    elif acao == 'atribuir':
        codigo = missoes.get(evento['missao'], {}).get('estudo')
    previa = None
    if versao >= 3 and acao in ('criar', 'planejar', 'atribuir') and codigo in estudos:
        previa = orq.plano_canonico(codigo, missoes)
    aplicar(missoes, estudos, evento, legado=versao == 1)
    if previa is not None and previa != orq.plano_canonico(codigo, missoes):
        estudo = estudos[codigo]
        if estudo['estado'] != 'preparacao':
            orq.invalidar_plano(estudo)


def carregar(conexao):
    missoes, estudos = {}, {}
    eventos = []
    ids = set()
    schema_atual = 1
    for (registro,) in conexao.execute('SELECT registro FROM eventos ORDER BY sequencia'):
        evento = json.loads(registro)
        exigir(evento['id'] not in ids, 'ID de evento duplicado.')
        data = datetime.fromisoformat(evento['data'])
        exigir(data.utcoffset() == timezone.utc.utcoffset(data), 'Data do evento deve estar em UTC.')
        versao = evento.get('schema', 1)
        exigir(type(versao) is int and schema_atual <= versao <= 4,
               'Schema de evento inválido ou regressivo.')
        if versao == 1:
            exigir(evento['acao'] not in (*prep.ACOES, *orq.ACOES_ESTUDO, *orq.ACOES_MISSAO, 'iniciar')
                   and not {'categoria', 'estudo', 'perguntas'} & evento['dados'].keys(),
                   'Evento legado fora da sequência de migração.')
        schema_atual = versao
        aplicar_evento(missoes, estudos, evento)
        ids.add(evento['id'])
        eventos.append(evento)
    return missoes, estudos, eventos


def conferir_prova_autorizacao(conexao, estudo):
    decisao = estudo['autorizacao']
    if decisao and estudo.get('modo', 'producao') == 'producao':
        exigir(decisao.get('prova_custodiada'),
               'Autorização anterior sem original custodiado. Revogue e obtenha nova decisão expressa.')
    if decisao and decisao.get('prova_custodiada'):
        orq.conferir_anexo(conexao, decisao['prova_custodiada'])


def referencia_vigente(estudo):
    main = prep.main_verificada()
    return {'main_verificada': main, 'blob_main': prep.blob_metodo(main),
            'guia_main': prep.blob_guia(main),
            'guia_base': estudo.get('guia') or prep.blob_guia(estudo.get('main', main))}


def conferir_evidencias_diario(conexao, eventos):
    for registro in eventos:
        if 'prova_custodiada' in registro:
            orq.conferir_anexo(conexao, registro['prova_custodiada'])
        if registro.get('anexo_entrega'):
            orq.conferir_anexo(conexao, registro['anexo_entrega'])
        if registro['acao'] == 'receber':
            orq.conferir_custodia_retorno(conexao, registro['dados'])


def operar(banco, acao, evento=None, estudo=None, formato='markdown', *,
           missao_id=None, anexos=None, alvo=None, sha256=None):
    """Grava missões e estudos na mesma transação, com validação pelo replay."""
    conexao = sqlite3.connect(banco, isolation_level=None)
    try:
        conexao.execute(
            'CREATE TABLE IF NOT EXISTS eventos (sequencia INTEGER PRIMARY KEY, registro TEXT NOT NULL)'
        )
        conexao.execute('CREATE TABLE IF NOT EXISTS anexos ('
                        'sha256 TEXT PRIMARY KEY, conteudo BLOB NOT NULL)')
        conexao.execute('BEGIN IMMEDIATE' if evento or acao == 'despacho-atual' else 'BEGIN')
        missoes, estudos, eventos = carregar(conexao)
        if evento:
            exigir(evento['acao'] == acao, 'A ação deve coincidir com o evento.')
            exigir(evento['schema'] == 4, 'Novas operações exigem o schema de eventos atual.')
            exigir(not any(e['id'] == evento['id'] for e in eventos), 'ID de evento duplicado.')
            missao = missoes.get(evento.get('missao'), {})
            if acao in ('iniciar', 'despachar', 'receber', 'estudo-migrar') or (
                    acao == 'estudo-decidir' and evento['dados']['decisao'] == 'autorizar') or (
                    acao == 'entregar' and missao.get('categoria') == 'analise'):
                estudo_atual = estudos.get(evento.get('estudo') or missao.get('estudo'), {})
                evento.update(referencia_vigente(estudo_atual))
            if acao == 'despachar':
                estudo_despacho, aprovado = despacho_liberado(missoes, estudos, missao, evento)
                evento['dados']['pacote'] = orq.pacote_despacho(
                    evento, missao, estudo_despacho, missoes, aprovado)
            if acao in ('criar', 'entregar'):
                dados = evento['dados'] if acao == 'criar' else missao
                if dados.get('categoria', 'administrativa') == 'administrativa':
                    protegidos = {d['id'] for d in catalog(ROOT) if d['path'].startswith('estudos/')}
                    exigir(not protegidos.intersection([dados.get('referencia'),
                                                      *dados.get('documentos', [])]),
                           'Documento de estudo exige vínculo explícito e categoria de trabalho.')
            if acao == 'aprovar' and missao.get('retorno'):
                retorno = missao['retorno']
                exigir(retorno['retorno']['simulado'] == (missao.get('modo') == 'ensaio'),
                       'Retorno incompatível com o modo do estudo.')
                orq.conferir_custodia_retorno(conexao, retorno)
            if acao == 'aprovar' and missao.get('anexo_entrega'):
                orq.conferir_anexo(conexao, missao['anexo_entrega'])
            if acao in ('despachar', 'receber') and missao.get('estudo') in estudos:
                conferir_prova_autorizacao(conexao, estudos[missao['estudo']])
                conferir_dependencias_custodiadas(conexao, missoes, missao)
            for chave, conteudo in (anexos or {}).items():
                exigir(orq.hash_bytes(conteudo) == chave, 'Anexo divergente.')
                conexao.execute('INSERT OR IGNORE INTO anexos VALUES (?, ?)', (chave, conteudo))
            if acao == 'estudo-decidir' and 'prova_custodiada' in evento:
                orq.conferir_anexo(conexao, evento['prova_custodiada'])
            if acao == 'receber':
                orq.conferir_custodia_retorno(conexao, evento['dados'])
            aplicar_evento(missoes, estudos, evento)
            conexao.execute('INSERT INTO eventos (registro) VALUES (?)',
                            (json.dumps(evento, ensure_ascii=False),))
        if acao == 'verificar':
            conferir_evidencias_diario(conexao, eventos)
        if acao == 'anexo':
            conteudo = orq.conferir_anexo(conexao, sha256)
            with open(alvo, 'xb', opener=orq.abrir_privado) as saida:
                saida.write(conteudo)
            return {'sha256': sha256}
        if acao in ('despachar', 'despacho-atual'):
            missao = missoes.get(missao_id)
            exigir(missao and missao.get('despacho'), 'Despacho ainda inexistente.')
            pacote = missao['despacho']
            if acao == 'despacho-atual':
                estudo_despacho, aprovado = despacho_liberado(
                    missoes, estudos, missao, {'schema': 4, **referencia_vigente(estudos[missao['estudo']])})
                conferir_dependencias_custodiadas(conexao, missoes, missao)
                conferir_prova_autorizacao(conexao, estudo_despacho)
                exigir(pacote['autorizacao'] == aprovado
                       and pacote.get('plano_sha256') == estudo_despacho['autorizacao']['plano_sha256'],
                       'Despacho obsoleto ou sem vínculo com o plano autorizado.')
            conexao.commit()
            return orq.despacho_markdown(pacote) if formato == 'markdown' else pacote
        conexao.commit()
        if acao in ('plano-exportar', 'vinculo', 'plano-revisar'):
            exigir(estudo in estudos, 'Estudo desconhecido.')
            vinculo = orq.manifesto_vinculo(estudo, estudos[estudo], missoes)
            if acao == 'plano-exportar':
                return {'plano': orq.plano_canonico(estudo, missoes, estudos[estudo]), 'vinculo': vinculo}
            return vinculo
        if acao in ('planejar', 'plano'):
            exigir(estudo in estudos, 'Estudo desconhecido.')
            return [{'id': id_, 'estudo': estudo, 'metodo': m['metodo'], 'status': m['estado'],
                     'revisao_metodo_pendente': m.get('revisao_metodo_pendente', False),
                     **m['plano']} for id_, m in missoes.items()
                    if m.get('estudo') == estudo and m.get('plano')]
        if acao == 'receber':
            return missoes[missao_id]
        if acao == 'historico':
            return eventos
        if acao == 'estudos':
            return {id_: {'estado': r['estado'], 'pericope': r['pacote']['pericope']}
                    for id_, r in sorted(estudos.items())}
        if acao == 'verificar':
            return {'missoes': len(missoes), 'eventos': len(eventos)}
        if acao.startswith('estudo-'):
            exigir(estudo in estudos, 'Estudo desconhecido.')
            registro = estudos[estudo]
            if acao == 'estudo-exportar':
                if formato == 'json':
                    return prep.pacote_exportavel(estudo, registro)
                vinculo = orq.manifesto_vinculo(estudo, registro, missoes)
                return (prep.relatorio(estudo, registro, missoes)
                        + f"\n## Vínculo do plano\n\n- Estado: {vinculo['estado']}"
                        + f"\n- SHA-256 do plano: `{vinculo['plano_sha256']}`\n")
            return {'estudo': estudo, 'estado': registro['estado'],
                    'revisao': registro['revisao'],
                    'sha256': prep.pacote_exportavel(estudo, registro)['sha256']}
        return missoes
    finally:
        conexao.close()


def transportar(banco, args):
    if args.acao == 'custodia':
        destino = args.destino.resolve()
        exigir(ROOT not in destino.parents and banco.is_file(),
               'Use banco existente e destino fora do acervo.')
        orq.copia_sqlite(banco, destino)
        try:
            # Valide a própria cópia antes de divulgar sua impressão digital.
            operar(destino, 'verificar')
            eventos = operar(destino, 'historico')
            return {**orq.resumo_custodia(eventos), 'sha256': digest(destino)}
        except (OSError, ValueError, KeyError, TypeError, sqlite3.Error):
            destino.unlink()
            raise

    exigir(not banco.exists(), 'Banco mestre já existe. A restauração nunca sobrescreve.')
    with TemporaryDirectory() as pasta:
        temporario = Path(pasta) / 'banco.sqlite3'
        conteudo = args.arquivo.read_bytes()
        exigir(orq.hash_bytes(conteudo) == args.sha256, 'Hash da cópia de custódia divergente.')
        temporario.write_bytes(conteudo)
        operar(temporario, 'verificar')
        eventos = operar(temporario, 'historico')
        resumo = orq.resumo_custodia(eventos)
        exigir(resumo == {'eventos': args.eventos, 'ultimo_evento': args.ultimo_evento},
               'Marco do diário divergente. Confirme o último handoff.')
        orq.copia_sqlite(temporario, banco)
        return resumo


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--banco', type=Path, help='Banco SQLite de trabalho, fora do acervo')
    sub = parser.add_subparsers(dest='acao', required=True)
    for nome in ('perfis', 'listar', 'historico', 'verificar', 'estudos'):
        sub.add_parser(nome)
    conferir = sub.add_parser('conferir')
    conferir.add_argument('missao')
    conferir.add_argument('arquivo', type=Path)
    campos = {
        'criar': ('escopo', 'referencia', 'metodo'),
        'atribuir': ('perfil', 'responsavel'),
        'iniciar': (),
        'entregar': ('resumo', 'evidencia', 'arquivo', 'limites'),
        'revisar': ('entrega', 'parecer'),
        'devolver': ('entrega', 'parecer'),
        'aprovar': ('entrega', 'decisao'),
    }
    for nome, argumentos in campos.items():
        comando = sub.add_parser(nome)
        comando.add_argument('missao')
        comando.add_argument('--ator', required=True)
        for campo in argumentos:
            comando.add_argument('--' + campo, required=True)
    prep.registrar_comandos(sub)
    orq.registrar_comandos(sub)
    criar = sub.choices['criar']
    criar.add_argument('--categoria', choices=('administrativa', 'exploratoria', 'analise'))
    criar.add_argument('--estudo', help='ID do estudo preparado')
    criar.add_argument('--pergunta', action='append', default=[], dest='perguntas')
    criar.add_argument('--dependencia', action='append', default=[], dest='dependencias')
    criar.add_argument('--sucede', help='ID da missão anterior, preservada no histórico')
    criar.add_argument('--documento', action='append', default=[], dest='documentos')
    args = parser.parse_args()

    if args.acao == 'perfis':
        print(json.dumps(PERFIS, ensure_ascii=False, indent=2))
        return 0
    if args.banco is None:
        parser.error('informe --banco')
    try:
        banco = args.banco.resolve()
        exigir(ROOT not in banco.parents, 'Mantenha o banco fora da árvore do acervo.')
        evento = None
        anexos = None
        if args.acao in ('custodia', 'custodia-restaurar'):
            print(json.dumps(transportar(banco, args), ensure_ascii=False, indent=2))
            return 0
        if args.acao in campos:
            dados = {campo: getattr(args, campo) for campo in campos[args.acao]}
            if args.acao == 'criar':
                prep.blob_metodo(args.metodo)
                ids = {doc['id'] for doc in catalog(ROOT)}
                exigir(set(args.documentos) <= ids, 'ID documental ausente de documentos.json.')
                dados.update(documentos=args.documentos, dependencias=args.dependencias,
                             sucede=args.sucede, categoria=args.categoria or 'administrativa',
                             estudo=args.estudo, perguntas=args.perguntas)
            elif args.acao == 'atribuir':
                dados['responsavel'] = dados['responsavel'].strip().casefold()
            elif args.acao == 'entregar':
                conteudo = Path(dados.pop('arquivo')).read_bytes()
                dados['sha256'] = orq.hash_bytes(conteudo)
                anexos = {dados['sha256']: conteudo}
            evento = {
                'acao': args.acao, 'missao': args.missao, 'ator': prep.identidade(args.ator),
                'schema': 4,
                'id': uuid4().hex, 'data': datetime.now(timezone.utc).isoformat(), 'dados': dados,
            }
            if args.acao == 'entregar':
                evento['anexo_entrega'] = dados['sha256']
        elif args.acao in (*orq.ACOES_ESTUDO, *orq.ACOES_MISSAO):
            dados = {}
            chave = 'estudo' if args.acao in orq.ACOES_ESTUDO else 'missao'
            if args.acao in orq.ACOES_ESTUDO:
                dados = prep.ler_json(args.arquivo)
            elif args.acao == 'receber':
                dados, anexos = orq.ler_retorno(args.arquivo, args.pacote)
            evento = {'acao': args.acao, chave: getattr(args, chave), 'schema': 4,
                      'ator': prep.identidade(args.ator), 'id': uuid4().hex,
                      'data': datetime.now(timezone.utc).isoformat(), 'dados': dados}
        elif args.acao in prep.ACOES:
            anexos = {}
            evento = {'acao': args.acao, 'estudo': args.estudo, 'ator': prep.identidade(args.ator),
                      'schema': 4, 'id': uuid4().hex, 'data': datetime.now(timezone.utc).isoformat(),
                      'dados': prep.dados_cli(args, anexos)}
            if args.acao == 'estudo-decidir':
                evento['prova_custodiada'] = evento['dados']['evidencia_sha256']
        else:
            exigir(banco.is_file(), 'Banco de missões ainda inexistente.')
        alvo = getattr(args, 'destino', None)
        if alvo:
            exigir(ROOT not in alvo.resolve().parents, 'Mantenha a custódia fora do acervo.')
        resultado = operar(banco, args.acao, evento, estudo=getattr(args, 'estudo', None),
                           formato=getattr(args, 'formato', 'markdown'),
                           missao_id=getattr(args, 'missao', None), anexos=anexos,
                           alvo=alvo, sha256=getattr(args, 'sha256', None))
        if args.acao == 'conferir':
            entrega = resultado.get(args.missao, {}).get('resultado')
            exigir(entrega and digest(args.arquivo) == entrega['sha256'],
                   'Entrega ausente ou arquivo divergente.')
            resultado = entrega
        elif evento and args.acao in campos:
            resultado = resultado[args.missao]
        if isinstance(resultado, str):
            print(resultado, end='')
        else:
            print(json.dumps(resultado, ensure_ascii=False, indent=2,
                             sort_keys=args.acao == 'estudo-exportar'))
        return 0
    except (OSError, ValueError, KeyError, TypeError, sqlite3.Error) as exc:
        print('ERRO: ' + str(exc))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
