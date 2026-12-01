from concurrent.futures import ThreadPoolExecutor
import copy
import hashlib
import json
import os
import shlex
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest

from exegese import ROOT
from preparacao import frase_decisao, frase_experimental, frase_sem_perguntas, sha


class PreparacaoTest(unittest.TestCase):
    def setUp(self):
        temporario = tempfile.TemporaryDirectory()
        self.addCleanup(temporario.cleanup)
        self.pasta = Path(temporario.name)
        self.repo = self.pasta / 'repo'
        self.repo.mkdir()
        for arquivo in ('missoes.py', 'exegese.py', 'preparacao.py', 'orquestracao.py', 'documentos.json',
                        'metodo/METODO.md', 'metodo/fundamentacao/GUIA-CIENTIFICO.md', 'estudos/mateus/17-14-20/estado.json'):
            destino = self.repo / arquivo
            destino.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / arquivo, destino)
        self.git('init', '-q')
        self.git('add', '.')
        self.git('commit', '-qm', 'Método de teste')
        self.main = self.git('rev-parse', 'HEAD')
        self.git('update-ref', 'refs/remotes/origin/main', self.main)
        pasta_git = self.pasta / 'bin'
        pasta_git.mkdir()
        self.transporte = pasta_git / 'git'
        self.git_real = shutil.which('git')
        self.ambiente = dict(os.environ, PATH=str(pasta_git) + os.pathsep + os.environ['PATH'])
        self.configurar_transporte()
        self.banco = self.pasta / 'banco.sqlite3'
        self.arquivo = self.pasta / 'preparacao.json'
        cenario = json.loads((ROOT / 'docs/exemplos/preparacao-ficticia.json').read_text())
        cenario['disposicoes'] = {
            p['id']: {'tipo': 'condicional', 'motivo': 'Retomar se necessário ao cenário da missão.'}
            for p in cenario['perguntas']
        }
        self.arquivo.write_text(json.dumps(cenario), encoding='utf-8')
        self.relatorio = self.pasta / 'entrega.md'
        self.relatorio.write_text('Relatório fictício de teste.', encoding='utf-8')
        self.codigo = 'ESTUDO-TESTE'

    def configurar_transporte(self, disponivel=True):
        # Substitui somente o transporte da consulta pública no processo isolado do teste.
        git = shlex.quote(self.git_real)
        repo = shlex.quote(str(self.repo))
        consulta = (f'sha=$({git} -C {repo} rev-parse refs/remotes/origin/main) || exit 2\n'
                    'printf "%s\\trefs/heads/main\\n" "$sha"\n') if disponivel else 'exit 2\n'
        self.transporte.write_text(
            '#!/bin/sh\n'
            'if [ "$5" = ls-remote ]; then\n'
            '  [ "$7" = https://github.com/ArthurChaves79/Exegese-Biblica.git ] || exit 2\n'
            + consulta + 'else\nexec ' + git + ' "$@"\nfi\n', encoding='utf-8')
        self.transporte.chmod(0o700)

    def git(self, *args):
        return subprocess.run(
            ['git', '-c', 'user.name=Teste', '-c', 'user.email=teste@example.invalid', *args],
            cwd=self.repo, capture_output=True, text=True, check=True,
        ).stdout.strip()

    def rodar(self, *args):
        return subprocess.run([sys.executable, str(self.repo / 'missoes.py'),
                               '--banco', str(self.banco), *map(str, args)],
                              capture_output=True, text=True, env=self.ambiente)

    def cli(self, *args, erro=None, markdown=False):
        resposta = self.rodar(*args)
        self.assertEqual(resposta.returncode, bool(erro), resposta.stdout + resposta.stderr)
        if erro:
            self.assertIn(erro, resposta.stdout)
        elif markdown:
            return resposta.stdout
        else:
            return json.loads(resposta.stdout)

    def salvar(self, nome, objeto):
        arquivo = self.pasta / nome
        arquivo.write_text(json.dumps(objeto, ensure_ascii=False), encoding='utf-8')
        return arquivo

    def preparar(self, *opts, erro=None):
        return self.cli('estudo-preparar', self.codigo, '--ator', 'operador',
                        '--arquivo', self.arquivo, '--metodo', self.main, '--pesquisador',
                        'Pesquisador Fictício', *opts, erro=erro)

    def pacote(self):
        return self.cli('estudo-exportar', self.codigo, '--formato', 'json')

    def editar(self, pacote, natureza='material', erro=None):
        arquivo = self.salvar('mudancas.json', pacote)
        return self.cli('estudo-editar', self.codigo, '--ator', 'operador', '--arquivo', arquivo,
                        '--natureza', natureza, '--motivo', 'Evidência examinada.', erro=erro)

    def revisao(self, pacote, *, plano_sha256=None, erro=None):
        if plano_sha256 is None:
            plano_sha256 = self.cli('vinculo', self.codigo)['plano_sha256']
        return self.cli('estudo-revisar', self.codigo, '--ator', 'operador',
                        '--sha256', pacote['sha256'], '--plano-sha256', plano_sha256, erro=erro)

    def decidir(self, pacote, escolha='autorizar', erro=None, frase=None,
                sem_perguntas=False, **alteracoes):
        decisao = {'schema': 1, 'estudo': self.codigo, 'pesquisador': 'Pesquisador Fictício',
                   'revisao': pacote['revisao'], 'sha256': pacote['sha256'],
                   'decisao': escolha, 'localizador': 'registro-ficticio/decisao', **alteracoes}
        if escolha == 'autorizar' and 'plano_sha256' not in alteracoes:
            decisao['plano_sha256'] = self.cli('vinculo', self.codigo)['plano_sha256']
        arquivo = self.salvar('decisao.json', decisao)
        evidencia = self.pasta / 'decisao.txt'
        mensagem = frase if frase is not None else frase_decisao(self.codigo, decisao)
        if sem_perguntas:
            mensagem += '\n' + frase_sem_perguntas(self.codigo, decisao)
        evidencia.write_text(mensagem, encoding='utf-8')
        return self.cli('estudo-decidir', self.codigo, '--ator', 'operador',
                        '--arquivo', arquivo, '--evidencia', evidencia, erro=erro)

    def autorizar(self):
        pacote = self.pacote()
        self.revisao(pacote)
        return self.decidir(pacote)

    def criar(self, codigo='TAREFA-TEXTO', *opts, vinculada=True, erro=None):
        vinculo = ('--categoria', 'analise', '--estudo', self.codigo, '--pergunta', 'P02')
        return self.cli('criar', codigo, '--ator', 'operador', '--escopo', 'Examinar o contraste',
                        '--referencia', 'Corpus de teste', '--metodo', self.main,
                        *(vinculo if vinculada else ()), *opts, erro=erro)

    def atribuir(self, codigo='TAREFA-TEXTO', perfil='CODEX-EXE', erro=None):
        return self.cli('atribuir', codigo, '--ator', 'operador', '--responsavel', 'equipe',
                        '--perfil', perfil, erro=erro)

    def iniciar(self, codigo='TAREFA-TEXTO', erro=None):
        return self.cli('iniciar', codigo, '--ator', 'equipe', erro=erro)

    def entregar(self, codigo='TAREFA-TEXTO', erro=None):
        return self.cli('entregar', codigo, '--ator', 'equipe', '--resumo', 'Simulação',
                        '--evidencia', 'relatorio-ficticio', '--arquivo', self.relatorio,
                        '--limites', 'Apenas teste', erro=erro)

    def concluir(self, codigo, entrega):
        for acao, campo in (('revisar', 'parecer'), ('aprovar', 'decisao')):
            self.cli(acao, codigo, '--ator', 'responsavel-humano',
                     '--entrega', entrega['entrega'], '--' + campo, 'Conferência fictícia.')

    def test_cenario_completo(self):
        self.assertEqual(self.preparar()['estado'], 'preparacao')
        original = self.pacote()
        self.assertEqual(original, self.pacote())
        self.assertEqual(original['sha256'], sha({k: v for k, v in original.items() if k != 'sha256'}))
        self.revisao(original)
        proposta = copy.deepcopy(original)
        perguntas = proposta['pacote']['perguntas']
        perguntas[0].update(redacao='Como a forma do convite orienta a resposta?', prioridade='Decisiva')
        perguntas.append(dict(perguntas[0], id='P04', redacao='Qual objeção o contraste suscita?'))
        proposta['pacote']['disposicoes']['P04'] = {'tipo': 'condicional', 'motivo': 'Testar se necessário.'}
        self.editar(proposta)
        self.decidir(original, erro='versão antiga')
        self.criar()
        self.atribuir()
        self.iniciar(erro='Falta autorização')
        self.entregar(erro='Falta autorização')
        autorizado = self.autorizar()
        self.assertEqual(autorizado['estado'], 'autorizada')
        self.entregar(erro='Registre o início')
        inicio = self.iniciar()
        self.assertEqual(inicio['autorizacao_inicio'], autorizado['sha256'])
        self.iniciar(erro='já iniciou')
        entrega = self.entregar()
        self.concluir('TAREFA-TEXTO', entrega)
        relatorio = self.cli('estudo-exportar', self.codigo, markdown=True)
        for esperado in ('P04', 'Decisiva', 'Hipótese provisória', 'Conflitos de prioridade',
                         'execucao-iniciada', autorizado['sha256'], 'TAREFA-TEXTO (aprovada)'):
            self.assertIn(esperado, relatorio)
        self.assertNotIn('Pesquisador Fictício', relatorio)
        self.assertNotIn('registro-ficticio/decisao', relatorio)
        eventos = self.cli('historico')
        self.assertEqual(eventos[0]['dados']['pacote'], original['pacote'])
        self.assertEqual(eventos[2]['dados']['envelope']['pacote'], proposta['pacote'])
        self.assertEqual(self.cli('verificar')['eventos'], len(eventos))

    def test_refinamento_e_ampliacao_preservam_resultados(self):
        self.preparar()
        base = self.pacote()
        base['pacote']['perguntas'][2]['status'] = 'desativada'
        self.editar(base)
        self.criar('TAREFA-PRONTA')
        self.atribuir('TAREFA-PRONTA')
        self.criar()
        self.atribuir()
        self.criar('TAREFA-SEGUNDA')
        self.atribuir('TAREFA-SEGUNDA')
        inicial = self.autorizar()
        self.iniciar('TAREFA-PRONTA')
        pronta = self.entregar('TAREFA-PRONTA')
        self.concluir('TAREFA-PRONTA', pronta)
        self.iniciar()
        reativacao = self.pacote()
        reativacao['pacote']['perguntas'][2]['status'] = 'aberta'
        self.editar(reativacao, 'refinamento', erro='revisão material')
        refinamento = self.pacote()
        perguntas = refinamento['pacote']['perguntas']
        perguntas[1]['resposta_preliminar'] = 'A sequência formal permanece sob exame.'
        self.assertEqual(self.editar(refinamento, 'refinamento')['estado'], 'execucao-iniciada')
        self.assertEqual(self.iniciar('TAREFA-SEGUNDA')['autorizacao_inicio'], inicial['sha256'])
        ampliacao = self.pacote()
        ampliacao['pacote']['escopo'] += ' e sua relação com a unidade seguinte'
        perguntas = ampliacao['pacote']['perguntas']
        perguntas.append(dict(perguntas[1], id='P06', prioridade='Decisiva',
                             redacao='A unidade seguinte redefine o desfecho?',
                             impacto='Amplia o corpus a examinar.'))
        self.editar(ampliacao, 'refinamento', erro='revisão material')
        ampliacao['pacote']['disposicoes']['P06'] = {'tipo': 'condicional', 'motivo': 'Questão adicional.'}
        self.editar(ampliacao)
        self.entregar(erro='Falta autorização')
        self.iniciar('TAREFA-SEGUNDA', erro='Falta autorização')
        retomada = self.autorizar()
        self.entregar(erro='início ou a retomada')
        self.assertEqual(self.iniciar()['autorizacao_inicio'], retomada['sha256'])
        self.entregar()
        self.assertEqual(self.cli('listar')['TAREFA-PRONTA']['entrega'], pronta['entrega'])

    def test_edicao_antes_do_inicio_revoga_a_autorizacao_anterior(self):
        self.preparar()
        self.criar()
        self.atribuir()
        autorizado = self.autorizar()
        proposta = self.pacote()
        proposta['pacote']['observacoes'].append('Leitura preliminar adicional.')
        self.editar(proposta)
        self.iniciar(erro='Falta autorização')
        self.entregar(erro='Falta autorização')
        nova = self.autorizar()
        self.assertNotEqual(nova['sha256'], autorizado['sha256'])
        self.iniciar()

    def test_dependencias_e_atalhos(self):
        self.preparar()
        self.criar('TAREFA-SEM-VINCULO', '--categoria', 'analise', '--pergunta', 'P02',
                   vinculada=False, erro='Vínculo obrigatório')
        self.criar('TAREFA-OCULTA', '--referencia', self.codigo, vinculada=False,
                   erro='Vínculo obrigatório')
        self.criar('TAREFA-DOC', '--documento', 'ESTADO', vinculada=False,
                   erro='Documento de estudo')
        self.criar('EXE-02', vinculada=False, erro='Vínculo obrigatório')
        self.criar('TAREFA-ADMIN', vinculada=False)
        self.atribuir('TAREFA-ADMIN', erro='exige categoria vinculada')
        self.atribuir('TAREFA-ADMIN', perfil='CODEX-BIB')
        self.iniciar('TAREFA-ADMIN', erro='reservado a missões de análise')
        self.criar('TAREFA-EXPLORA', '--categoria', 'exploratoria', '--estudo', self.codigo,
                   vinculada=False)
        self.atribuir('TAREFA-EXPLORA')
        self.entregar('TAREFA-EXPLORA', erro='Registre leitura exploratória')
        self.criar('TAREFA-TEXTO', '--dependencia', 'TAREFA-ADMIN')
        self.atribuir()
        self.autorizar()
        self.iniciar(erro='Dependências sem aprovação')
        self.entregar(erro='Dependências sem aprovação')
        self.concluir('TAREFA-ADMIN', self.entregar('TAREFA-ADMIN'))
        self.iniciar()

    def test_decisao_expressa_e_evidencia(self):
        self.preparar()
        pacote = self.pacote()
        self.revisao(pacote)
        for frase in ('continue', '', 'Autorizado pelo agente'):
            self.decidir(pacote, frase=frase, erro='declaração expressa')
        self.decidir(pacote, escolha='continue', frase='continue', erro='Decisão humana inválida')
        self.decidir(pacote, pesquisador='', erro='texto não vazio')
        self.decidir(pacote, pesquisador='Agente', erro='pesquisador registrado')
        self.decidir(pacote, localizador='', erro='texto não vazio')
        self.decidir(pacote, escolha='solicitar-ajustes')
        self.decidir(pacote, erro='versão antiga')
        self.autorizar()
        self.decidir(self.pacote(), erro='precisa estar em revisão')

    def test_versao_oficial_e_autorizacao_experimental(self):
        metodo_antigo = self.main
        arquivo = self.repo / 'metodo/METODO.md'
        with arquivo.open('a', encoding='utf-8') as stream:
            stream.write('\nOutra referência fictícia.\n')
        self.git('commit', '-qam', 'Método de teste alterado')
        novo = self.git('rev-parse', 'HEAD')
        self.git('update-ref', 'refs/remotes/origin/main', novo)
        self.preparar(erro='diferente da main')
        self.preparar('--experimental', erro='localizador da autorização')
        prova = self.pasta / 'experimental.txt'
        prova.write_text(frase_experimental(self.codigo, metodo_antigo, 'Pesquisador Fictício'),
                         encoding='utf-8')
        self.preparar('--experimental', '--localizador',
                      'registro-experimental', '--evidencia', prova)
        self.assertEqual(self.pacote()['modalidade'], 'experimental')
        self.criar()
        self.atribuir()
        self.autorizar()
        self.iniciar()

    def test_mudanca_dos_bytes_do_metodo_bloqueia_autorizacao_e_inicio(self):
        self.preparar()
        self.criar()
        self.atribuir()
        self.autorizar()
        self.iniciar()
        arquivo = self.repo / 'metodo/METODO.md'
        arquivo.write_text('Método alternativo fictício', encoding='utf-8')
        self.git('commit', '-qam', 'Mudança de método')
        self.git('update-ref', 'refs/remotes/origin/main', self.git('rev-parse', 'HEAD'))
        self.iniciar(erro='deixou de coincidir')
        self.entregar(erro='deixou de coincidir')
        proposta = self.pacote()
        proposta['pacote']['contexto'] += ' Outro registro.'
        self.editar(proposta)
        atual = self.pacote()
        self.revisao(atual)
        self.decidir(atual, erro='deixou de coincidir')
        self.cli('verificar')

    def test_schema_divergencia_e_edicao_concorrente(self):
        self.preparar()
        original = self.pacote()
        envelope = copy.deepcopy(original)
        envelope['pacote']['perguntas'][1]['confianca'] = 'Decisiva'
        self.editar(envelope, erro='Schema inválido')
        envelope = copy.deepcopy(original)
        id_ = envelope['pacote']['perguntas'].pop()['id']
        envelope['pacote']['disposicoes'].pop(id_)
        self.editar(envelope, erro='Preserve IDs')
        envelope = copy.deepcopy(original)
        envelope['sha256'] = 'f' * 64
        self.editar(envelope, erro='Pacote-base divergente')
        a, b = copy.deepcopy(original), copy.deepcopy(original)
        a['pacote']['perguntas'][2].update(status='desativada', impacto='Objeto de revisão posterior.')
        b['pacote']['perguntas'][2]['prioridade'] = 'Complementar'
        arquivos = [self.salvar('a.json', a), self.salvar('b.json', b)]
        with ThreadPoolExecutor(max_workers=2) as pool:
            respostas = list(pool.map(lambda f: self.rodar(
                'estudo-editar', self.codigo, '--ator', 'operador', '--arquivo', f,
                '--natureza', 'material', '--motivo', 'Justificativa de teste.'), arquivos))
        self.assertEqual(sorted(r.returncode for r in respostas), [0, 1])
        self.assertIn('revisão concorrente', next(r.stdout for r in respostas if r.returncode))
        self.assertEqual(self.pacote()['revisao'], 2)
        self.assertEqual({p['id'] for p in self.pacote()['pacote']['perguntas']}, {'P01', 'P02', 'P03'})

    def test_referencia_ao_estado_anterior_e_ids_preservados(self):
        self.codigo = 'MT1714-21'
        estado = self.repo / 'estudos/mateus/17-14-20/estado.json'
        anterior = estado.read_bytes()
        pacote = json.loads(self.arquivo.read_text(encoding='utf-8'))
        pacote['pericope'] = json.loads(anterior)['passagem']
        pacote['estado_anterior'] = 'Retomada da revisão crítica registrada no acervo.'
        self.arquivo = self.salvar('estado-anterior.json', pacote)
        self.preparar(erro='Estudo existente')
        self.preparar('--estado', 'ESTADO')
        self.assertEqual(self.pacote()['estado_base']['id'], 'ESTADO')
        self.assertIn('Revisão crítica reaberta', self.cli('estudo-exportar', self.codigo, markdown=True))
        self.preparar('--estado', 'ESTADO', erro='Retome pelo mesmo ID')
        self.assertEqual(estado.read_bytes(), anterior)

    def test_replay_nao_aceita_entrega_injetada_ou_duplicada(self):
        self.preparar()
        self.criar()
        self.atribuir()
        self.autorizar()
        with sqlite3.connect(self.banco) as conn:
            ultimo = self.cli('historico')[-1]
            conn.execute('INSERT INTO eventos (registro) VALUES (?)', (json.dumps(ultimo),))
        self.cli('verificar', erro='ID de evento duplicado')
        with sqlite3.connect(self.banco) as conn:
            conn.execute('DELETE FROM eventos WHERE sequencia = (SELECT MAX(sequencia) FROM eventos)')
            evento = {k: v for k, v in ultimo.items() if k != 'estudo'}
            evento.update(id='novo', missao='TAREFA-TEXTO', acao='entregar', ator='equipe',
                          dados={'sha256': 'b' * 64, 'resumo': 'Injeção', 'evidencia': 'Arquivo',
                                 'limites': 'Teste'})
            conn.execute('INSERT INTO eventos (registro) VALUES (?)', (json.dumps(evento),))
        self.cli('verificar', erro='Registre o início')

    def test_replay_recusa_reclassificacao_na_atribuicao(self):
        self.preparar()
        self.criar()
        self.atribuir()
        with sqlite3.connect(self.banco) as conn:
            seq, registro = conn.execute(
                'SELECT sequencia, registro FROM eventos ORDER BY sequencia DESC LIMIT 1'
            ).fetchone()
            evento = json.loads(registro)
            evento['dados'].update(categoria='administrativa', estudo=None)
            conn.execute('UPDATE eventos SET registro = ? WHERE sequencia = ?',
                         (json.dumps(evento), seq))
        self.cli('verificar', erro='Schema inválido')

    def test_replay_aceita_schema_legado_e_mantem_id(self):
        self.criar('TAREFA-ADMIN', vinculada=False)
        self.atribuir('TAREFA-ADMIN', 'CODEX-BIB')
        with sqlite3.connect(self.banco) as conn:
            for seq, conteudo in conn.execute('SELECT sequencia, registro FROM eventos'):
                evento = json.loads(conteudo)
                evento.pop('schema')
                for campo in ('categoria', 'estudo', 'perguntas'):
                    evento['dados'].pop(campo, None)
                conn.execute('UPDATE eventos SET registro = ? WHERE sequencia = ?',
                             (json.dumps(evento), seq))
        self.entregar('TAREFA-ADMIN')
        self.assertIn('TAREFA-ADMIN', self.cli('listar'))
        self.assertEqual(self.cli('verificar')['eventos'], 3)

    def item_plano(self, codigo='TAREFA-TEXTO', **alteracoes):
        return {'id': codigo, 'escopo': 'Examinar o contraste', 'categoria': 'analise',
                'perfil': 'CODEX-EXE', 'perguntas': ['P02'], 'dependencias': [],
                'fontes': ['§§1–3 do cenário'], 'produto': 'Relatório documentado',
                'criterios': ['Distinguir evidência e inferência'], 'limites': 'Corpus sintético',
                'sucede': None, **alteracoes}

    def planejar(self, *itens, erro=None):
        arquivo = self.salvar('plano.json', {'schema': 1, 'missoes': list(itens)})
        return self.cli('planejar', self.codigo, '--ator', 'operador', '--arquivo', arquivo,
                        erro=erro)

    def despachar(self, codigo='TAREFA-TEXTO', erro=None):
        return self.cli('despachar', codigo, '--ator', 'equipe', erro=erro)

    def retorno(self, despacho, **alteracoes):
        evidencia = self.pasta / 'produto.md'
        evidencia.write_text('Artefato fictício de teste.\n', encoding='utf-8')
        return {k: despacho[k] for k in ('estudo', 'missao', 'tentativa', 'autorizacao')} | {
            'schema': 1, 'pacote_sha256': despacho['sha256'], 'resumo': 'Retorno sintético',
            'limites': 'Não houve investigação real', 'simulado': False,
            'evidencias': [{'arquivo': evidencia.name,
                            'sha256': hashlib.sha256(evidencia.read_bytes()).hexdigest(),
                            'proveniencia': 'Corpus fictício, seção 3',
                            'fontes': ['§§1–3 do cenário']}], **alteracoes,
        }

    def receber(self, despacho, retorno=None, erro=None, pacote=None):
        arquivo_pacote = self.salvar('despacho.json', despacho if pacote is None else pacote)
        arquivo = self.salvar('retorno.json', retorno if retorno is not None else self.retorno(despacho))
        return self.cli('receber', despacho['missao'], '--ator', 'equipe', '--arquivo', arquivo,
                        '--pacote', arquivo_pacote, erro=erro)

    def test_orquestracao_completa_e_devolucao(self):
        inicial = json.loads(self.arquivo.read_text(encoding='utf-8'))
        inicial['disposicoes'].pop(inicial['perguntas'].pop(0)['id'])
        self.arquivo = self.salvar('somente-texto.json', inicial)
        self.preparar('--modo', 'ensaio')
        proposta = self.pacote()
        proposta['pacote']['perguntas'][0].update(prioridade='Relevante',
                                                  redacao='Que relação as duas reações destacam?')
        self.editar(proposta)
        plano = self.planejar(self.item_plano(),
                             self.item_plano('TAREFA-REVISAO', perfil='CODEX-VAL',
                                             dependencias=['TAREFA-TEXTO']))
        self.assertEqual([m['id'] for m in plano], ['TAREFA-TEXTO', 'TAREFA-REVISAO'])
        self.atribuir()
        self.atribuir('TAREFA-REVISAO', 'CODEX-VAL')
        revisado = self.pacote()
        self.revisao(revisado)
        self.decidir(revisado, erro='sem perguntas próprias')
        self.decidir(revisado, sem_perguntas=True)
        self.despachar(erro='Registre início')
        self.despachar('TAREFA-REVISAO', erro='Dependências sem aprovação')
        self.iniciar()
        pacote = self.despachar()
        self.assertEqual(pacote['main_verificada'], self.main)
        self.assertEqual(pacote, self.cli('despacho-atual', 'TAREFA-TEXTO'))
        markdown = self.cli('despacho-atual', 'TAREFA-TEXTO', '--formato', 'markdown', markdown=True)
        self.assertIn(pacote['tentativa'], markdown)
        self.assertNotIn('Pesquisador Fictício', markdown)
        self.despachar(erro='Já existe um despacho')
        primeira = self.receber(pacote, self.retorno(pacote, simulado=True))
        self.assertEqual(primeira['estado'], 'entregue')
        self.receber(pacote, erro='Registre início')
        self.cli('devolver', 'TAREFA-TEXTO', '--ator', 'revisor', '--entrega', primeira['entrega'],
                 '--parecer', 'Especifique a cobertura.')
        segunda_tentativa = self.despachar()
        self.assertNotEqual(segunda_tentativa['tentativa'], pacote['tentativa'])
        self.receber(pacote, erro='diferente da tentativa')
        segunda = self.receber(segunda_tentativa, self.retorno(segunda_tentativa, simulado=True))
        self.concluir('TAREFA-TEXTO', segunda)
        self.iniciar('TAREFA-REVISAO')
        analise = self.despachar('TAREFA-REVISAO')
        self.assertEqual(analise['dependencias'], {'TAREFA-TEXTO': segunda['entrega']})
        relatorio = self.cli('estudo-exportar', self.codigo, markdown=True)
        self.assertIn('declarou que não acrescentaria perguntas', relatorio)
        self.assertIn('TAREFA-TEXTO (aprovada)', relatorio)
        self.assertEqual(sum(e['acao'] == 'receber' for e in self.cli('historico')), 2)
        original = self.pasta / 'original-recuperado.json'
        self.cli('anexo', primeira['retorno']['original_sha256'], original)
        self.assertIn(pacote['tentativa'], original.read_text(encoding='utf-8'))
        self.cli('verificar')

    def test_bloqueios_de_despacho_e_retorno(self):
        self.preparar()
        self.planejar(self.item_plano(categoria='administrativa'), erro='Categoria inadequada')
        self.planejar(self.item_plano(perguntas=[]), erro='indicar as perguntas')
        self.planejar(self.item_plano(fontes=['privada']), erro='Fonte planejada ausente')
        self.planejar(self.item_plano(), self.item_plano('TAREFA-FALHA', perfil='INEXISTENTE'),
                      erro='Perfil desconhecido')
        self.assertEqual(self.cli('plano', self.codigo), [])
        self.planejar(self.item_plano())
        self.atribuir(perfil='CODEX-BIB', erro='perfil do plano')
        self.atribuir()
        self.despachar(erro='Falta autorização')
        self.criar('TAREFA-ADMINISTRATIVA', vinculada=False)
        self.despachar('TAREFA-ADMINISTRATIVA', erro='missão planejada')
        self.autorizar()
        self.iniciar()
        self.entregar(erro='pelo comando receber')
        pacote = self.despachar()
        self.receber(pacote, self.retorno(pacote, simulado=True), erro='modo do estudo')
        self.receber(pacote, pacote={**pacote, 'escopo': 'Outro'}, erro='Arquivo de despacho alterado')
        self.receber(pacote, self.retorno(pacote, autorizacao='0' * 64), erro='obsoleto ou divergente')
        self.receber(pacote, self.retorno(pacote, tentativa='antiga'), erro='obsoleto ou divergente')
        conteudo = self.retorno(pacote)
        conteudo['evidencias'][0]['fontes'] = ['não-autorizada']
        self.receber(pacote, conteudo, erro='fonte não autorizada')
        conteudo = self.retorno(pacote)
        (self.pasta / 'produto.md').write_text('Evidência divergente', encoding='utf-8')
        self.receber(pacote, conteudo, erro='Hash divergente')
        (self.pasta / 'produto.md').unlink()
        self.receber(pacote, conteudo, erro='Arquivo de evidência ausente')
        entrega = self.receber(pacote)
        self.cli('revisar', 'TAREFA-TEXTO', '--ator', 'revisor', '--entrega', entrega['entrega'],
                 '--parecer', 'Relatório examinado.')
        self.cli('aprovar', 'TAREFA-TEXTO', '--ator', 'equipe', '--entrega', entrega['entrega'],
                 '--decisao', 'Aprovo.', erro='não pode aprová-la')
        with sqlite3.connect(self.banco) as conexao:
            chave = entrega['retorno']['retorno']['evidencias'][0]['sha256']
            conexao.execute('DELETE FROM anexos WHERE sha256 = ?', (chave,))
        self.cli('aprovar', 'TAREFA-TEXTO', '--ator', 'revisor', '--entrega', entrega['entrega'],
                 '--decisao', 'Aprovo.', erro='Evidência ausente')
        self.cli('verificar', erro='Evidência ausente')

    def test_confirmacao_remota_obrigatoria(self):
        self.configurar_transporte(False)
        self.preparar(erro='confirmar a main no remoto oficial')
        self.configurar_transporte()
        self.preparar()
        self.planejar(self.item_plano())
        self.atribuir()
        pacote = self.pacote()
        self.revisao(pacote)
        self.configurar_transporte(False)
        self.decidir(pacote, erro='confirmar a main')
        self.configurar_transporte()
        self.decidir(pacote)
        self.iniciar()
        self.configurar_transporte(False)
        self.despachar(erro='confirmar a main')
        self.cli('verificar')
        self.configurar_transporte()
        decisao = next(e for e in self.cli('historico') if e['acao'] == 'estudo-decidir')
        with sqlite3.connect(self.banco) as conexao:
            conexao.execute('DELETE FROM anexos WHERE sha256 = ?', (decisao['prova_custodiada'],))
        self.despachar(erro='Evidência ausente')
        self.cli('verificar', erro='Evidência ausente')

    def test_revogacao_edicao_material_e_renovacao_de_tentativa(self):
        self.preparar()
        self.planejar(self.item_plano())
        self.atribuir()
        self.autorizar()
        aprovado = self.pacote()
        self.iniciar()
        antigo = self.despachar()
        self.decidir(aprovado, escolha='revogar')
        self.receber(antigo, erro='Falta autorização')
        self.cli('despacho-atual', 'TAREFA-TEXTO', erro='Falta autorização')
        self.autorizar()
        self.iniciar()
        segundo = self.despachar()
        proposta = self.pacote()
        proposta['pacote']['escopo'] += ' e ampliar o corpus'
        self.editar(proposta)
        self.receber(segundo, erro='Falta autorização')
        self.autorizar()
        self.iniciar()
        self.despachar()
        self.receber(segundo, erro='diferente da tentativa')

    def test_migracao_suspende_dependencia_material_sem_apagar_entrega(self):
        self.preparar()
        self.planejar(self.item_plano(), self.item_plano('TAREFA-DEPENDENTE',
                                                       dependencias=['TAREFA-TEXTO']))
        self.atribuir()
        self.atribuir('TAREFA-DEPENDENTE')
        self.autorizar()
        self.iniciar()
        entrega = self.receber(self.despachar())
        self.concluir('TAREFA-TEXTO', entrega)
        (self.repo / 'metodo/METODO.md').write_text('Método distinto fictício.',
                                                  encoding='utf-8')
        self.git('commit', '-qam', 'Mudança de método')
        novo = self.git('rev-parse', 'HEAD')
        self.git('update-ref', 'refs/remotes/origin/main', novo)
        migracao = self.salvar('migracao.json', {
            'schema': 1, 'sha256': self.pacote()['sha256'], 'metodo': novo,
            'motivo': 'Dado decisivo afetado', 'impactos': {
                'TAREFA-TEXTO': {'decisao': 'revisar-em-sucessora', 'motivo': 'Rever tese'},
                'TAREFA-DEPENDENTE': {'decisao': 'retomar', 'motivo': 'Exige resultado revisto'},
            },
        })
        self.cli('estudo-migrar', self.codigo, '--ator', 'operador', '--arquivo', migracao)
        self.autorizar()
        self.iniciar('TAREFA-DEPENDENTE', erro='Dependências sem aprovação')
        self.assertEqual(self.cli('listar')['TAREFA-TEXTO']['entrega'], entrega['entrega'])
        self.cli('verificar')

    def test_migracao_e_handoff_preservam_trabalho(self):
        self.preparar()
        self.planejar(self.item_plano(), self.item_plano('TAREFA-PENDENTE'))
        self.atribuir()
        self.atribuir('TAREFA-PENDENTE')
        self.autorizar()
        self.iniciar()
        self.iniciar('TAREFA-PENDENTE')
        antigo = self.despachar('TAREFA-PENDENTE')
        entregue = self.receber(self.despachar())
        self.concluir('TAREFA-TEXTO', entregue)
        (self.repo / 'metodo/METODO.md').write_text('Revisão metodológica sintética.',
                                                  encoding='utf-8')
        self.git('commit', '-qam', 'Método sintético alterado')
        novo = self.git('rev-parse', 'HEAD')
        self.git('update-ref', 'refs/remotes/origin/main', novo)
        self.cli('despacho-atual', 'TAREFA-PENDENTE', erro='deixou de coincidir')
        proposta = {'schema': 1, 'sha256': self.pacote()['sha256'], 'metodo': novo,
                    'motivo': 'Revisão de dependências por mudança metodológica',
                    'impactos': {
                        'TAREFA-TEXTO': {'decisao': 'preservar', 'motivo': 'Entrega válida no escopo'},
                        'TAREFA-PENDENTE': {'decisao': 'retomar', 'motivo': 'Revisar após autorização'},
                    }}
        arquivo = self.salvar('migracao.json', proposta)
        self.cli('estudo-migrar', self.codigo, '--ator', 'operador', '--arquivo', arquivo)
        self.assertEqual(self.pacote()['metodo'], novo)
        self.despachar('TAREFA-PENDENTE', erro='Falta autorização')
        self.autorizar()
        self.iniciar('TAREFA-PENDENTE')
        pacote = self.despachar('TAREFA-PENDENTE')
        self.assertEqual(pacote['metodo'], novo)
        self.receber(antigo, erro='diferente da tentativa')
        destino = self.pasta / 'handoff.sqlite3'
        marco = self.cli('custodia', destino)
        self.assertEqual(destino.stat().st_mode & 0o777, 0o600)
        self.cli('custodia', destino, erro='File exists')
        argumentos = ('custodia-restaurar', destino, '--sha256', marco['sha256'],
                      '--eventos', marco['eventos'], '--ultimo-evento', marco['ultimo_evento'])
        self.cli(*argumentos, erro='já existe')
        self.banco = self.pasta / 'mestre-restaurado.sqlite3'
        self.cli(*argumentos, '--ultimo-evento', 'outro', erro='Marco do diário divergente')
        self.cli(*argumentos)
        self.assertEqual(self.cli('listar')['TAREFA-TEXTO']['entrega'], entregue['entrega'])
        self.assertEqual(self.cli('despacho-atual', 'TAREFA-PENDENTE'), pacote)
        self.cli('verificar')

    def test_producao_bloqueia_dependencia_de_ensaio(self):
        self.preparar('--modo', 'ensaio')
        self.planejar(self.item_plano())
        self.atribuir()
        self.autorizar()
        self.iniciar()
        pacote = self.despachar()
        self.concluir('TAREFA-TEXTO', self.receber(pacote, self.retorno(pacote, simulado=True)))
        self.codigo = 'ESTUDO-PRODUCAO'
        self.preparar('--modo', 'producao')
        self.planejar(self.item_plano('TAREFA-PRODUCAO', dependencias=['TAREFA-TEXTO']))
        self.atribuir('TAREFA-PRODUCAO')
        self.autorizar()
        self.iniciar('TAREFA-PRODUCAO')
        self.despachar('TAREFA-PRODUCAO', erro='não pode depender de ensaio')

    def test_dependencia_custodiada_reconferida_no_despacho_e_retorno(self):
        self.preparar()
        self.planejar(self.item_plano(), self.item_plano('TAREFA-DEPENDENTE',
                                                       dependencias=['TAREFA-TEXTO']))
        self.atribuir()
        self.atribuir('TAREFA-DEPENDENTE')
        self.autorizar()
        self.iniciar()
        entrega = self.receber(self.despachar())
        self.concluir('TAREFA-TEXTO', entrega)
        self.iniciar('TAREFA-DEPENDENTE')
        chave = entrega['retorno']['retorno']['evidencias'][0]['sha256']
        with sqlite3.connect(self.banco) as conn:
            original, = conn.execute('SELECT conteudo FROM anexos WHERE sha256 = ?', (chave,)).fetchone()
            conn.execute('UPDATE anexos SET conteudo = ? WHERE sha256 = ?', (b'alterado', chave))
        self.despachar('TAREFA-DEPENDENTE', erro='Evidência ausente ou alterada')
        with sqlite3.connect(self.banco) as conn:
            conn.execute('UPDATE anexos SET conteudo = ? WHERE sha256 = ?', (original, chave))
        despacho = self.despachar('TAREFA-DEPENDENTE')
        with sqlite3.connect(self.banco) as conn:
            conn.execute('DELETE FROM anexos WHERE sha256 = ?', (chave,))
        self.cli('despacho-atual', 'TAREFA-DEPENDENTE', erro='Evidência ausente ou alterada')
        self.receber(despacho, erro='Evidência ausente ou alterada')

    def test_autorizacao_legada_exige_renovacao_expressa_em_producao(self):
        self.preparar()
        self.planejar(self.item_plano())
        self.atribuir()
        self.autorizar()
        antiga = self.pacote()
        with sqlite3.connect(self.banco) as conn:
            seq, registro = conn.execute(
                'SELECT sequencia, registro FROM eventos ORDER BY sequencia DESC LIMIT 1'
            ).fetchone()
            evento = json.loads(registro)
            conn.execute('DELETE FROM anexos WHERE sha256 = ?', (evento.pop('prova_custodiada'),))
            conn.execute('UPDATE eventos SET registro = ? WHERE sequencia = ?', (json.dumps(evento), seq))
        self.iniciar()
        self.despachar(erro='sem original custodiado')
        self.decidir(antiga, escolha='revogar', frase='continue', erro='declaração expressa')
        self.decidir(antiga, escolha='revogar')
        self.autorizar()
        self.iniciar()
        self.despachar()
        self.cli('verificar')

    def test_mudanca_apenas_do_guia_exige_avaliacao(self):
        self.preparar()
        self.planejar(self.item_plano())
        self.atribuir()
        self.autorizar()
        self.iniciar()
        anterior = self.despachar()
        guia = self.repo / 'metodo/fundamentacao/GUIA-CIENTIFICO.md'
        guia.write_text('Guia auxiliar fictício revisado.', encoding='utf-8')
        self.git('commit', '-qam', 'Altera apenas o guia fictício')
        novo = self.git('rev-parse', 'HEAD')
        self.git('update-ref', 'refs/remotes/origin/main', novo)
        self.cli('despacho-atual', 'TAREFA-TEXTO', erro='Guia científico auxiliar alterado')
        self.receber(anterior, erro='Guia científico auxiliar alterado')
        dados = {'schema': 1, 'sha256': self.pacote()['sha256'], 'metodo': novo,
                 'motivo': 'A alteração do guia não afeta a hipótese do cenário',
                 'impactos': {'TAREFA-TEXTO': {'decisao': 'retomar', 'motivo': 'Mesmo escopo'}}}
        self.cli('estudo-migrar', self.codigo, '--ator', 'operador',
                 '--arquivo', self.salvar('migracao-guia.json', dados))
        self.autorizar()
        self.iniciar()
        self.assertNotEqual(self.despachar()['guia_cientifico'], anterior['guia_cientifico'])
