from concurrent.futures import ThreadPoolExecutor
import copy
import json
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest

from exegese import ROOT
from preparacao import frase_decisao, frase_experimental, sha


class PreparacaoTest(unittest.TestCase):
    def setUp(self):
        temporario = tempfile.TemporaryDirectory()
        self.addCleanup(temporario.cleanup)
        self.pasta = Path(temporario.name)
        self.repo = self.pasta / 'repo'
        self.repo.mkdir()
        for arquivo in ('missoes.py', 'exegese.py', 'preparacao.py', 'documentos.json',
                        'metodo/METODO.md', 'estudos/mateus/17-14-20/estado.json'):
            destino = self.repo / arquivo
            destino.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / arquivo, destino)
        self.git('init', '-q')
        self.git('add', '.')
        self.git('commit', '-qm', 'Método de teste')
        self.main = self.git('rev-parse', 'HEAD')
        self.git('update-ref', 'refs/remotes/origin/main', self.main)
        self.banco = self.pasta / 'banco.sqlite3'
        self.arquivo = self.pasta / 'preparacao.json'
        shutil.copyfile(ROOT / 'docs/exemplos/preparacao-ficticia.json', self.arquivo)
        self.relatorio = self.pasta / 'entrega.md'
        self.relatorio.write_text('Relatório fictício de teste.', encoding='utf-8')
        self.codigo = 'ESTUDO-TESTE'

    def git(self, *args):
        return subprocess.run(
            ['git', '-c', 'user.name=Teste', '-c', 'user.email=teste@example.invalid', *args],
            cwd=self.repo, capture_output=True, text=True, check=True,
        ).stdout.strip()

    def rodar(self, *args):
        return subprocess.run([sys.executable, str(self.repo / 'missoes.py'),
                               '--banco', str(self.banco), *map(str, args)],
                              capture_output=True, text=True)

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

    def revisao(self, pacote):
        return self.cli('estudo-revisar', self.codigo, '--ator', 'operador',
                        '--sha256', pacote['sha256'])

    def decidir(self, pacote, escolha='autorizar', erro=None, frase=None, **alteracoes):
        decisao = {'schema': 1, 'estudo': self.codigo, 'pesquisador': 'Pesquisador Fictício',
                   'revisao': pacote['revisao'], 'sha256': pacote['sha256'],
                   'decisao': escolha, 'localizador': 'registro-ficticio/decisao', **alteracoes}
        arquivo = self.salvar('decisao.json', decisao)
        evidencia = self.pasta / 'decisao.txt'
        evidencia.write_text(frase if frase is not None else frase_decisao(self.codigo, decisao),
                             encoding='utf-8')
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
        inicial = self.autorizar()
        self.criar('TAREFA-PRONTA')
        self.atribuir('TAREFA-PRONTA')
        self.iniciar('TAREFA-PRONTA')
        pronta = self.entregar('TAREFA-PRONTA')
        self.concluir('TAREFA-PRONTA', pronta)
        self.criar()
        self.atribuir()
        self.iniciar()
        reativacao = self.pacote()
        reativacao['pacote']['perguntas'][2]['status'] = 'aberta'
        self.editar(reativacao, 'refinamento', erro='revisão material')
        refinamento = self.pacote()
        perguntas = refinamento['pacote']['perguntas']
        perguntas.append(dict(perguntas[1], id='P05', prioridade='Complementar',
                             redacao='Qual elemento instrumental ajuda a descrever a sequência?',
                             impacto='Esclarecimento dentro do escopo vigente.'))
        perguntas[1]['resposta_preliminar'] = 'A sequência formal permanece sob exame.'
        self.assertEqual(self.editar(refinamento, 'refinamento')['estado'], 'execucao-iniciada')
        self.criar('TAREFA-SEGUNDA')
        self.atribuir('TAREFA-SEGUNDA')
        self.assertEqual(self.iniciar('TAREFA-SEGUNDA')['autorizacao_inicio'], inicial['sha256'])
        ampliacao = self.pacote()
        ampliacao['pacote']['escopo'] += ' e sua relação com a unidade seguinte'
        perguntas = ampliacao['pacote']['perguntas']
        perguntas.append(dict(perguntas[1], id='P06', prioridade='Decisiva',
                             redacao='A unidade seguinte redefine o desfecho?',
                             impacto='Amplia o corpus a examinar.'))
        self.editar(ampliacao, 'refinamento', erro='revisão material')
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
        autorizado = self.autorizar()
        self.criar()
        self.atribuir()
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
        self.autorizar()
        self.criar()
        self.atribuir()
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
        envelope['pacote']['perguntas'].pop()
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
