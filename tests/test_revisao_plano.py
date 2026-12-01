"""Reprodução sintética da divergência perguntas/plano e regressões ENG005."""
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
import json
import sqlite3
import unittest

from orquestracao import plano_canonico
from preparacao import sha
import test_preparacao


class RevisaoPlanoTest(unittest.TestCase):
    def setUp(self):
        self.f = test_preparacao.PreparacaoTest()
        self.f.setUp()
        self.addCleanup(self.f.doCleanups)
        self.f.preparar('--modo', 'ensaio')
        self.a, self.b, self.c = 'PILOTO-EVIDENCIA', 'PILOTO-DISCRIMINACAO', 'PILOTO-VAL'
        self.itens = [
            self.f.item_plano(self.a, perfil='CODEX-BIB', perguntas=['P01']),
            self.f.item_plano(self.b, dependencias=[self.a]),
            self.f.item_plano(self.c, perfil='CODEX-VAL', dependencias=[self.b]),
        ]
        self.f.planejar(*self.itens)
        self.f.revisao(self.f.pacote())
        proposta = self.f.pacote()
        modelo = proposta['pacote']['perguntas'][1]
        proposta['pacote']['perguntas'].append(dict(modelo, id='Q-NOVA', prioridade='Decisiva'))
        self.f.editar(proposta)
        self.f.revisao(self.f.pacote(), erro='Perguntas ativas sem cobertura ou disposição: Q-NOVA')
        self.assertEqual(self.f.cli('verificar'), {'missoes': 3, 'eventos': 4})

    def exportar(self):
        retorno = self.f.cli('plano-exportar', self.f.codigo)
        self.assertEqual(sha(retorno['plano']), retorno['vinculo']['plano_sha256'])
        return retorno

    def pedido(self, *itens):
        manifesto = self.exportar()['vinculo']
        base = {k: manifesto[k] for k in ('estudo', 'revisao', 'preparacao_sha256')}
        return {**base, 'schema': 1, 'plano_base_sha256': manifesto['plano_sha256'],
                'missoes': list(itens), 'motivo': 'Alteração proporcional no piloto sintético.'}

    def revisar(self, dados, erro=None, estudo=None):
        arquivo = self.f.salvar('revisao-plano.json', dados)
        return self.f.cli('plano-revisar', estudo or self.f.codigo, '--ator', 'coord',
                          '--arquivo', arquivo, erro=erro)

    def test_divergencia_reconciliacao_e_custodia(self):
        antes = self.exportar()
        self.assertNotIn('Q-NOVA', next(m for m in antes['plano']['missoes']
                                        if m['id'] == self.b)['perguntas'])
        pedido = self.pedido(dict(self.itens[1], perguntas=['P02', 'Q-NOVA'],
                                 escopo='Uma nota integrada.', criterios=['Testar contraste']))
        depois = self.revisar(pedido)
        self.assertNotEqual(antes['vinculo']['plano_sha256'], depois['plano_sha256'])
        self.assertEqual(depois['revisao'], 3)
        self.assertEqual(depois['estado'], 'sem-vinculo')
        self.assertEqual(set(self.f.cli('listar')), {self.a, self.b, self.c})
        eventos = self.f.cli('historico')
        self.assertEqual(eventos[1]['dados']['missoes'], self.itens)
        self.assertEqual(eventos[-1]['dados'], pedido)
        self.assertEqual(eventos[-1]['ator'], 'coord')
        self.f.revisao(self.f.pacote())
        self.f.despachar(self.b, erro='Falta autorização')
        conferido = self.exportar()
        copia = self.f.pasta / 'custodia.sqlite3'
        marco = self.f.cli('custodia', copia)
        self.f.banco = self.f.pasta / 'restaurado.sqlite3'
        self.f.cli('custodia-restaurar', copia, '--eventos', marco['eventos'],
                   '--sha256', marco['sha256'], '--ultimo-evento', marco['ultimo_evento'])
        self.assertEqual(self.exportar(), conferido)
        self.assertEqual(self.f.cli('verificar')['eventos'], 6)

    def test_rollback_com_grafo_completo_e_dependencia_valida(self):
        antes = self.exportar()
        dados = self.pedido(dict(self.itens[0], escopo='Mudança inicial', dependencias=[self.c]),
                            dict(self.itens[1], escopo='Mudança dependente'))
        self.revisar(dados, 'Ciclo ou autodependência')
        self.assertEqual(self.exportar(), antes)
        self.assertEqual(self.f.cli('verificar')["eventos"], 4)
        self.revisar(self.pedido(dict(self.itens[2], dependencias=[self.a])))
        self.assertEqual(self.f.cli('listar')[self.c]['dependencias'], [self.a])

    def test_rejeita_ids_escopo_campos_incompativeis_e_hashes(self):
        antes = self.exportar()
        item = self.itens[1]
        for candidato, erro in (
            (dict(item, id='NAO-EXISTE'), 'inexistente'),
            (dict(item, perguntas=['P99']), 'perguntas ativas'),
            (dict(item, fontes=['restrita']), 'Fonte planejada ausente'),
            (dict(item, dependencias=[self.b]), 'autodependência'),
            (dict(item, dependencias=['NAO-EXISTE']), 'Dependência inexistente'),
            (dict(item, perfil='SEM-PERFIL'), 'Perfil desconhecido'),
        ):
            with self.subTest(erro=erro):
                self.revisar(self.pedido(candidato), erro)
                self.assertEqual(self.exportar(), antes)
        self.revisar(self.pedido(item, item), 'ID de missão repetido')
        self.revisar({**self.pedido(item), 'estudo': 'ESTUDO-OUTRO'}, 'estudo divergente')
        self.revisar({**self.pedido(item), 'plano_base_sha256': 'a' * 64}, 'plano-base divergente')
        self.revisar({**self.pedido(item), 'revisao': 1}, 'Preparação obsoleta')
        self.f.codigo = 'ESTUDO-OUTRO'
        self.f.preparar()
        self.f.planejar(self.f.item_plano('TAREFA-OUTRA'))
        self.f.codigo = 'ESTUDO-TESTE'
        self.revisar(self.pedido(dict(item, id='TAREFA-OUTRA')), 'outro estudo')
        proposta = self.f.pacote()
        proposta['pacote']['perguntas'][1]['status'] = 'desativada'
        self.f.editar(proposta)
        self.revisar(self.pedido(dict(self.itens[0], escopo='Alteração parcial')),
                     'depende de pergunta desativada')

    def test_compare_and_swap_concorrente(self):
        a, b = [self.f.salvar(f'{n}.json', self.pedido(dict(self.itens[1], escopo=n)))
                for n in ('primeira', 'segunda')]
        with ThreadPoolExecutor(max_workers=2) as pool:
            respostas = list(pool.map(lambda caminho: self.f.rodar(
                'plano-revisar', self.f.codigo, '--ator', 'coord', '--arquivo', caminho), (a, b)))
        self.assertEqual(sorted(r.returncode for r in respostas), [0, 1])
        self.assertIn('Preparação obsoleta', next(r.stdout for r in respostas if r.returncode == 1))
        self.assertEqual(self.f.cli('verificar')['eventos'], 5)

    def test_atribuicao_autorizacao_e_bloqueio_apos_inicio(self):
        self.f.atribuir(self.a, 'CODEX-BIB')
        self.revisar(self.pedido(dict(self.itens[0], perfil='CODEX-AUD')), 'preservar perfil')
        self.revisar(self.pedido(dict(self.itens[1], perguntas=['P02', 'Q-NOVA'])))
        autorizada = self.f.pacote()
        self.f.revisao(autorizada)
        hash_anterior = self.exportar()['vinculo']['plano_sha256']
        self.f.decidir(autorizada, plano_sha256='a' * 64, erro='hash do plano vigente')
        self.f.decidir(autorizada)
        self.assertEqual(self.exportar()['vinculo']['estado'], 'vinculado')
        self.revisar(self.pedido(dict(self.itens[0], escopo='Cotejo delimitado.')))
        self.assertEqual(self.f.cli('listar')[self.a]['responsavel'], 'equipe')
        self.f.iniciar(self.a, erro='Falta autorização')
        self.f.autorizar()
        self.f.iniciar(self.a)
        self.revisar(self.pedido(dict(self.itens[0], escopo='Já iniciada.')), 'já iniciada')
        despacho = self.f.despachar(self.a)
        self.assertNotEqual(despacho['plano_sha256'], hash_anterior)
        self.f.receber(despacho, self.f.retorno(despacho, simulado=True))
        self.revisar(self.pedido(dict(self.itens[0], escopo='Já entregue.')), 'já iniciada')

    def test_legado_replay_sem_autorizacao_retroativa(self):
        # Constrói um diário v2 sintético para verificar leitura de fatos anteriores.
        with sqlite3.connect(self.f.banco) as conn:
            for seq, registro in list(conn.execute('SELECT sequencia, registro FROM eventos')):
                evento = json.loads(registro)
                evento['schema'] = 2
                if evento['acao'] == 'estudo-revisar':
                    evento['dados'].pop('plano_sha256')
                conn.execute('UPDATE eventos SET registro=? WHERE sequencia=?',
                             (json.dumps(evento), seq))
            ultimo = evento
            revisar = {**ultimo, 'acao': 'estudo-revisar', 'id': 'revisao-legada',
                       'dados': {'sha256': self.f.pacote()['sha256']}}
            conn.execute('INSERT INTO eventos (registro) VALUES (?)', (json.dumps(revisar),))
            dados = {'schema': 1, 'estudo': self.f.codigo, 'pesquisador': 'Pesquisador Fictício',
                     'revisao': 2, 'sha256': self.f.pacote()['sha256'], 'decisao': 'autorizar',
                     'localizador': 'fixture/legado', 'evidencia_sha256': '0' * 64}
            # A fixture referencia o blob da cópia sintética abaixo.
            blob = self.f.git('rev-parse', self.f.main + ':metodo/METODO.md')
            ultimo = {**ultimo, 'acao': 'estudo-decidir', 'id': 'decisao-legada',
                      'dados': dados, 'blob_main': blob}
            conn.execute('INSERT INTO eventos (registro) VALUES (?)', (json.dumps(ultimo),))
        self.assertEqual(self.exportar()['vinculo']['estado'], 'divergente')
        self.f.atribuir(self.a, 'CODEX-BIB')
        self.f.iniciar(self.a, erro='sem vínculo vigente')
        self.f.cli('verificar')

    def test_plano_divergente_do_registro_efetivo(self):
        registros = deepcopy(self.f.cli('listar'))
        registros[self.a]['escopo'] = 'Diferente do plano'
        with self.assertRaisesRegex(ValueError, 'diverge do registro efetivo'):
            plano_canonico(self.f.codigo, registros)

    def test_adicionar_missao_reabre_revisao_e_invalida_decisao(self):
        self.revisar(self.pedido(dict(self.itens[1], perguntas=['P02', 'Q-NOVA'])))
        apresentado = self.f.pacote()
        self.f.revisao(apresentado)
        self.f.planejar(self.f.item_plano('PILOTO-ADICIONAL', dependencias=[self.a]))
        self.assertEqual(self.exportar()['vinculo']['estado'], 'sem-vinculo')
        self.f.decidir(apresentado, erro='versão antiga')
        self.f.autorizar()
        self.f.criar('PILOTO-DIRETA')
        self.assertEqual(self.exportar()['vinculo']['estado'], 'sem-vinculo')
        self.f.despachar(self.a, erro='Falta autorização')

    def test_cobertura_condicional_e_compare_and_swap_da_apresentacao(self):
        pacote = self.f.pacote()
        self.assertEqual(self.exportar()['vinculo']['estado'], 'divergente')
        base = self.exportar()['vinculo']['plano_sha256']
        self.revisar(self.pedido(dict(self.itens[1], perguntas=['P02', 'Q-NOVA'])))
        atual = self.f.pacote()
        self.f.revisao(atual, plano_sha256=base, erro='Hash do plano apresentado divergente')
        self.assertNotEqual(atual['sha256'], pacote['sha256'])
        revisao = self.f.pacote()
        revisao['pacote']['perguntas'].append(
            dict(revisao['pacote']['perguntas'][2], id='P50'))
        disposicoes = revisao['pacote']['disposicoes']
        disposicoes['P03'] = {'tipo': 'condicional', 'motivo': 'Examinar se afetar a conclusão.'}
        disposicoes['P50'] = {'tipo': 'condicional', 'motivo': 'Usar se a comparação discriminar alternativas.'}
        self.f.editar(revisao)
        apresentado = self.exportar()
        self.assertEqual(apresentado['plano']['disposicoes']['P50'], disposicoes['P50'])
        self.assertEqual(apresentado['plano']['disposicoes']['P03'], disposicoes['P03'])
        self.f.autorizar()
        self.assertEqual(self.exportar()['vinculo']['estado'], 'vinculado')
