import copy
import json
import sqlite3
import unittest
from unittest.mock import patch

import continuidade as c
import test_preparacao as preparacao


class ContinuidadeTest(unittest.TestCase):
    def setUp(self):
        self.fixture = preparacao.PreparacaoTest()
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.raiz = self.fixture.repo
        self.registros = [
            {'id': 'FONTE', 'path': 'fontes/logos/x.txt', 'tipo': 'fonte',
             'estado': 'preservado', 'depende_de': []},
            {'id': 'REVISAO', 'path': 'estudos/ficticio/revisao.md', 'tipo': 'acervo',
             'estado': 'atual', 'depende_de': ['FONTE']},
            {'id': 'EXEMPLO', 'path': 'estudos/ficticio/EXE-04.md', 'tipo': 'acervo',
             'estado': 'parcialmente_superado', 'depende_de': ['FONTE'],
             'revisao_vigente': 'estudos/ficticio/revisao.md',
             'alcance_superacao': 'Argumento A'},
            {'id': 'DECISAO', 'path': 'estudos/ficticio/decisoes.md', 'tipo': 'acervo',
             'estado': 'atual', 'depende_de': ['EXEMPLO']},
        ]
        self.registros.extend([
            {'id': 'ESTADO', 'path': 'estudos/ficticio/estado.json', 'tipo': 'acervo',
             'estado': 'atual', 'depende_de': []},
            {'id': 'PERGUNTAS', 'path': 'estudos/ficticio/perguntas.md', 'tipo': 'acervo',
             'estado': 'atual', 'depende_de': []},
        ])
        self.gravar('estudos/ficticio/estado.json', json.dumps({
            'passagem': 'Mt 17.14–20', 'etapa_atual': 'Preparação',
            'documento_mestre': {'id': self.fixture.codigo + '-MESTRE'},
        }))
        self.gravar('estudos/ficticio/perguntas.md', '| P02 | Pergunta fictícia |')
        dados = json.loads(self.fixture.arquivo.read_text())
        dados['pericope'] = 'Mt 17.14–20'
        self.fixture.arquivo.write_text(json.dumps(dados), encoding='utf-8')
        self.gravar('metodo/fundamentacao/MIGRACAO-RC1.md', '# Migração fictícia')
        self.gravar('fontes/logos/x.txt', 'Trecho fictício preservado.')
        self.gravar('fontes/logos/x.meta.json', json.dumps(
            {'cobertura': 'Excerto', 'passagem': 'Mateus 17.14-20', 'referencia': 'Fonte fictícia'}))
        self.gravar('estudos/ficticio/EXE-04.md', 'Mt17:15 P02 narrativo fictício')
        self.gravar('estudos/ficticio/revisao.md', '# Revisão fictícia')
        self.gravar('estudos/ficticio/decisoes.md', '# Decisão fictícia')
        self.gravar('documentos.json', json.dumps({'documentos': self.registros}))
        self.versao = self.commit()
        self.fixture.main = self.versao
        self.fixture.git('update-ref', 'refs/remotes/origin/main', self.versao)
        self.plano = {k: [] for k in c.CAMPOS}
        self.plano.update(estudo=self.fixture.codigo, passagem='Mt 17.14–20',
                          escopo={'estado': 'ESTADO', 'perguntas': 'PERGUNTAS'}, contribuicoes=[],
                          evidencias=[{'id': id_, 'linhas': [1, 1]}
                                      for id_ in ('DECISAO', 'ESTADO', 'PERGUNTAS')])
        self.plano['perguntas'].append(dict(id='P02', texto='Descrição pública fictícia.',
                                           evidencias=['DECISAO', 'PERGUNTAS'], confianca=None))

    def gravar(self, nome, texto):
        caminho = self.raiz / nome
        caminho.parent.mkdir(parents=True, exist_ok=True)
        caminho.write_text(texto, encoding='utf-8')

    def commit(self):
        self.fixture.git('add', '.')
        self.fixture.git('commit', '-qm', 'Fixture documental')
        return self.fixture.git('rev-parse', 'HEAD')

    def exportar(self, banco=None):
        with c.snapshot(self.raiz, self.versao) as pasta:
            foto = c.diario(self.raiz, banco, self.plano['estudo'])
            return c.montar(self.raiz, pasta, self.versao, self.plano, foto)

    def test_busca_fts_filtrada_normalizada_proveniencia_e_superacao(self):
        provedor = c.ProvedorGit(self.raiz)
        itens = provedor.buscar(self.versao, dict(tema='narrativo', estudo='estudos/ficticio',
                               passagem='Mateus 17.14–20', exe='EXE04', pergunta='P02',
                               status='parcialmente_superado', dependencia='FONTE'))
        item, = itens
        self.assertEqual((item['id'], item['linhas'], item['commit']), ('EXEMPLO', [1, 1], self.versao))
        self.assertEqual(item['alcance_superacao'], 'Argumento A')
        self.assertTrue(item['revisao_vigente'].endswith('revisao.md'))
        fonte, = provedor.buscar(self.versao, dict(passagem='Mt 17:18', tipo='fonte',
                                 origem='arquivo-logos', fonte='fictícia'))
        self.assertEqual(fonte['cobertura'], 'Excerto')
        self.assertIsNone(fonte['linhas'])
        self.assertEqual(provedor.buscar(self.versao, dict(pergunta='P99')), [])

    def test_versionamento_e_mudanca_de_fonte_transitiva(self):
        pacote = self.exportar()
        self.assertEqual(pacote, self.exportar())
        self.assertEqual(set(pacote['dependencias_documentais']),
                         {'FONTE', 'REVISAO', 'EXEMPLO', 'DECISAO', 'ESTADO', 'PERGUNTAS'})
        self.assertTrue(c.validar_importacao(self.raiz, pacote, None, self.versao)['valido'])
        self.gravar('fontes/logos/x.txt', 'Fonte mudou.')
        novo = self.commit()
        self.assertEqual(pacote, self.exportar())
        atingidos = c.impacto(self.raiz, self.versao, novo, 'FONTE')
        self.assertEqual([x['id'] for x in atingidos['revisar_dependencias']],
                         ['DECISAO', 'EXEMPLO', 'REVISAO'])
        self.assertEqual(c.impacto(self.raiz, self.versao, novo, 'EXEMPLO')[
            'revisar_dependencias'], [])
        with self.assertRaisesRegex(ValueError, 'alterado: FONTE'):
            c.validar_importacao(self.raiz, pacote, None, novo)

    def test_dependencia_ausente_e_hash_adulterado(self):
        pacote = self.exportar()
        adulterado = copy.deepcopy(pacote)
        adulterado['autorizacao_de_execucao'] = True
        with self.assertRaisesRegex(ValueError, 'Hash do pacote'):
            c.validar_importacao(self.raiz, adulterado, None, self.versao)
        adulterado['sha256'] = c.sha({k: v for k, v in adulterado.items() if k != 'sha256'})
        with self.assertRaisesRegex(ValueError, 'obsoleto ou divergência'):
            c.validar_importacao(self.raiz, adulterado, None, self.versao)
        self.registros.pop(0)
        self.gravar('documentos.json', json.dumps({'documentos': self.registros}))
        novo = self.commit()
        with self.assertRaisesRegex(ValueError, 'Dependência documental ausente'):
            c.validar_importacao(self.raiz, pacote, None, novo)

    def test_diario_privado_obsolescencia_e_bloqueio_de_execucao(self):
        self.fixture.preparar('--estado', 'ESTADO')
        self.fixture.criar()
        self.fixture.atribuir()
        banco = self.fixture.banco
        anterior = self.exportar(banco)
        self.assertFalse(anterior['autorizacao_de_execucao'])
        self.fixture.iniciar(erro='Falta autorização')
        self.fixture.autorizar()
        vigente = self.exportar(banco)
        self.assertTrue(next(p for p in vigente['diario']['perguntas']
                             if p['id'] == 'P02')['consta_na_autorizacao'])
        for privado in ('Pesquisador Fictício', 'registro-ficticio/decisao',
                        'evidencia_sha256', 'operador', 'AUTORIZO O INÍCIO'):
            self.assertNotIn(privado, json.dumps(vigente, ensure_ascii=False))
        self.assertFalse(vigente['autorizacao_de_execucao'])
        with self.assertRaisesRegex(ValueError, 'obsoleto ou divergência'):
            c.validar_importacao(self.raiz, anterior, banco, self.versao)
        with self.assertRaisesRegex(ValueError, 'obsoleto ou divergência'):
            c.validar_importacao(self.raiz, vigente, None, self.versao)

    def test_importacao_rejeita_perda_de_prova_custodiada(self):
        self.fixture.preparar('--estado', 'ESTADO')
        self.fixture.autorizar()
        banco = self.fixture.banco
        pacote = self.exportar(banco)
        with sqlite3.connect(banco) as conexao:
            conexao.execute('DELETE FROM anexos')
        with self.assertRaisesRegex(ValueError, 'Evidência ausente'):
            c.validar_importacao(self.raiz, pacote, banco, self.versao)

    def test_contribuicoes_multiversao_fora_do_cadastro_e_comparacao(self):
        raiz = 'metodo/propostas/'
        self.gravar(raiz + 'UCM-GRK-001.md', '# UCM fictícia')
        primeiro = self.commit()
        self.gravar(raiz + 'HERM-001.md', '# HERM fictício')
        segundo = self.commit()
        self.plano['contribuicoes'] = [
            {'id': 'UCM-GRK-001', 'commit': primeiro, 'linhas': [1, 1]},
            {'id': 'HERM-001', 'commit': segundo, 'linhas': [1, 1]},
        ]
        self.plano['alternativas'] = [{'id': 'A1', 'texto': 'Candidata fictícia.',
                                      'confianca': None, 'evidencias': ['HERM-001']}]
        pacote = self.exportar()
        self.assertEqual(pacote['contribuicoes']['UCM-GRK-001']['commit'], primeiro)
        self.assertEqual(pacote['contribuicoes']['HERM-001']['estatuto'], 'auxiliar não normativo')
        self.assertTrue(c.validar_importacao(
            self.raiz, pacote, None, self.versao, segundo)['valido'])
        self.gravar(raiz + 'HERM-001.md', '# Outra versão')
        terceiro = self.commit()
        with self.assertRaisesRegex(ValueError, 'Contribuição alterada'):
            c.validar_importacao(self.raiz, pacote, None, self.versao, terceiro)
        self.plano['contribuicoes'][1]['commit'] = primeiro
        with self.assertRaisesRegex(ValueError, 'Contribuição ausente'):
            self.exportar()

    def test_rejeita_pericope_estudo_e_pergunta_incompativeis(self):
        self.fixture.preparar('--estado', 'ESTADO')
        self.plano['passagem'] = 'Mt 17.14–21'
        with self.assertRaisesRegex(ValueError, 'Perícope diverge da preparação'):
            self.exportar(self.fixture.banco)
        with self.assertRaisesRegex(ValueError, 'Perícope diverge do estado documental'):
            self.exportar()
        self.plano['passagem'] = 'Mt 17:14–20'
        self.plano['perguntas'][0]['id'] = 'P99'
        with self.assertRaisesRegex(ValueError, 'fora do escopo do estudo'):
            self.exportar(self.fixture.banco)
        with self.assertRaisesRegex(ValueError, 'sem correspondência'):
            self.exportar()
        self.plano['perguntas'][0]['id'] = 'P02'
        self.plano['estudo'] = 'ESTUDO-OUTRO'
        with self.assertRaisesRegex(ValueError, 'ID diverge'):
            self.exportar()

    def test_validacao_usa_fotografia_unica_durante_alteracao_do_diario(self):
        self.fixture.preparar('--estado', 'ESTADO')
        banco = self.fixture.banco
        pacote = self.exportar(banco)
        ler = c.diario

        def ler_e_alterar(*args):
            foto = ler(*args)
            self.fixture.autorizar()
            return foto

        with patch.object(c, 'diario', side_effect=ler_e_alterar) as ler_diario:
            self.assertTrue(c.validar_importacao(self.raiz, pacote, banco, self.versao)['valido'])
            self.assertEqual(ler_diario.call_count, 1)
        with self.assertRaisesRegex(ValueError, 'obsoleto'):
            c.validar_importacao(self.raiz, pacote, banco, self.versao)
