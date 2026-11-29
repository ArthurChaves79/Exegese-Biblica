"""Controle operacional de missões, subordinado ao método exegético."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sqlite3
import subprocess
from uuid import uuid4

from exegese import ROOT, catalog, digest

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
IDENTIFICADOR = re.compile(r'[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+')
COMMIT = re.compile(r'[0-9a-f]{40}')
SHA256 = re.compile(r'[0-9a-f]{64}')


def exigir(condicao, mensagem):
    if not condicao:
        raise ValueError(mensagem)


def aplicar(missoes, evento):
    acao, codigo, ator, dados = (evento[chave] for chave in
                                ('acao', 'missao', 'ator', 'dados'))
    exigir(bool(IDENTIFICADOR.fullmatch(codigo)), 'ID de missão inválido.')
    exigir(bool(ator) and ator == ator.strip().casefold(), 'Identidade inválida.')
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
        missoes[codigo] = {**dados, 'estado': 'planejada'}
        return

    exigir(codigo in missoes, 'Missão desconhecida.')
    missao = missoes[codigo]
    origem = {
        'atribuir': 'planejada', 'entregar': 'atribuida', 'revisar': 'entregue',
        'aprovar': 'revisada', 'devolver': 'entregue',
    }
    origem_valida = missao['estado'] == origem.get(acao)
    if acao == 'devolver':
        origem_valida = missao['estado'] in ('entregue', 'revisada')
    exigir(origem_valida,
           'Transição incompatível com o estado da missão.')
    if acao == 'atribuir':
        exigir(dados['perfil'] in PERFIS, 'Perfil desconhecido.')
        responsavel = dados['responsavel']
        exigir(responsavel == responsavel.strip().casefold(), 'Responsável inválido.')
        missao.update(dados, estado='atribuida')
        return
    if acao == 'entregar':
        exigir(ator == missao['responsavel'], 'Entrega reservada ao responsável atribuído.')
        pendencias = [dep for dep in missao['dependencias'] if missoes[dep]['estado'] != 'aprovada']
        exigir(not pendencias, 'Dependências sem aprovação: ' + ', '.join(pendencias))
        exigir(bool(SHA256.fullmatch(dados['sha256'])), 'Hash da evidência inválido.')
        missao.update(resultado=dados, entrega=evento['id'], estado='entregue')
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
            missao.update(estado='atribuida')
    elif acao == 'aprovar':
        exigir(ator != missao['responsavel'], 'O responsável pela entrega não pode aprová-la.')
        missao.update(aprovador=ator, decisao=dados['decisao'], estado='aprovada')


def carregar(conexao):
    missoes = {}
    eventos = []
    ids = set()
    for (registro,) in conexao.execute('SELECT registro FROM eventos ORDER BY sequencia'):
        evento = json.loads(registro)
        exigir(evento['id'] not in ids, 'ID de evento duplicado.')
        data = datetime.fromisoformat(evento['data'])
        exigir(data.utcoffset() == timezone.utc.utcoffset(data), 'Data do evento deve estar em UTC.')
        aplicar(missoes, evento)
        ids.add(evento['id'])
        eventos.append(evento)
    return missoes, eventos


def operar(banco, acao, evento=None):
    """Serializa gravações e confere o histórico pelo replay das transições."""
    conexao = sqlite3.connect(banco, isolation_level=None)
    try:
        conexao.execute(
            'CREATE TABLE IF NOT EXISTS eventos (sequencia INTEGER PRIMARY KEY, registro TEXT NOT NULL)'
        )
        conexao.execute('BEGIN IMMEDIATE' if evento else 'BEGIN')
        missoes, eventos = carregar(conexao)
        if evento:
            aplicar(missoes, evento)
            conexao.execute('INSERT INTO eventos (registro) VALUES (?)',
                            (json.dumps(evento, ensure_ascii=False),))
        conexao.commit()
        if acao == 'historico':
            return eventos
        if acao == 'verificar':
            return {'missoes': len(missoes), 'eventos': len(eventos)}
        return missoes
    finally:
        conexao.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--banco', type=Path, help='Banco SQLite de trabalho, fora do acervo')
    sub = parser.add_subparsers(dest='acao', required=True)
    for nome in ('perfis', 'listar', 'historico', 'verificar'):
        sub.add_parser(nome)
    conferir = sub.add_parser('conferir')
    conferir.add_argument('missao')
    conferir.add_argument('arquivo', type=Path)
    campos = {
        'criar': ('escopo', 'referencia', 'metodo'),
        'atribuir': ('perfil', 'responsavel'),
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
    criar = sub.choices['criar']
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
        if args.acao in campos:
            dados = {campo: getattr(args, campo) for campo in campos[args.acao]}
            if args.acao == 'criar':
                exigir(bool(COMMIT.fullmatch(args.metodo)), 'Informe o commit completo do método.')
                consulta = subprocess.run(
                    ['git', 'cat-file', '-t', args.metodo + ':metodo/METODO.md'],
                    cwd=ROOT, capture_output=True, text=True, check=False,
                )
                exigir(consulta.stdout.strip() == 'blob', 'Método ausente no commit Git local.')
                ids = {doc['id'] for doc in catalog(ROOT)}
                exigir(set(args.documentos) <= ids, 'ID documental ausente de documentos.json.')
                dados.update(documentos=args.documentos, dependencias=args.dependencias,
                             sucede=args.sucede)
            elif args.acao == 'atribuir':
                dados['responsavel'] = dados['responsavel'].strip().casefold()
            elif args.acao == 'entregar':
                dados['sha256'] = digest(Path(dados.pop('arquivo')))
            evento = {
                'acao': args.acao, 'missao': args.missao, 'ator': args.ator.strip().casefold(),
                'id': uuid4().hex, 'data': datetime.now(timezone.utc).isoformat(), 'dados': dados,
            }
        else:
            exigir(banco.is_file(), 'Banco de missões ainda inexistente.')
        resultado = operar(banco, args.acao, evento)
        if args.acao == 'conferir':
            entrega = resultado.get(args.missao, {}).get('resultado')
            exigir(entrega and digest(args.arquivo) == entrega['sha256'],
                   'Entrega ausente ou arquivo divergente.')
            resultado = entrega
        elif evento:
            resultado = resultado[args.missao]
        print(json.dumps(resultado, ensure_ascii=False, indent=2))
        return 0
    except (OSError, ValueError, KeyError, TypeError, sqlite3.Error) as exc:
        print('ERRO: ' + str(exc))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
