from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest

from exegese import ROOT


class MissoesTest(unittest.TestCase):
    def setUp(self):
        temporario = tempfile.TemporaryDirectory()
        self.addCleanup(temporario.cleanup)
        pasta = Path(temporario.name)
        self.banco = pasta / 'missoes.sqlite3'
        self.arquivo = pasta / 'relatorio.md'
        self.arquivo.write_text('Evidência fictícia para o teste.', encoding='utf-8')
        # A CI pode usar um checkout raso, com apenas o commit em avaliação.
        consulta = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=ROOT,
                                  capture_output=True, text=True, check=True)
        self.metodo = consulta.stdout.strip()

    def comando(self, *argumentos, erro=None):
        processo = subprocess.run(
            [sys.executable, str(ROOT / 'missoes.py'), '--banco', str(self.banco), *argumentos],
            capture_output=True, text=True,
        )
        esperado = 1 if erro else 0
        self.assertEqual(processo.returncode, esperado, processo.stdout + processo.stderr)
        if erro:
            self.assertIn(erro, processo.stdout)
            return None
        return json.loads(processo.stdout)

    def criar(self, codigo='LAB-TESTE', *opcoes, erro=None):
        return self.comando('criar', codigo, '--ator', 'coord', '--escopo', 'Teste',
                            '--referencia', 'LAB-TESTE', '--metodo', self.metodo,
                            '--documento', 'METODO', *opcoes, erro=erro)

    def atribuir(self, codigo='LAB-TESTE', perfil='CODEX-BIB', erro=None):
        return self.comando('atribuir', codigo, '--ator', 'coord', '--perfil', perfil,
                            '--responsavel', 'Equipe-Bib', erro=erro)

    def entregar(self, codigo='LAB-TESTE', ator='equipe-bib', erro=None):
        return self.comando('entregar', codigo, '--ator', ator, '--resumo', 'Resultado fictício',
                            '--evidencia', 'Localizador fictício', '--arquivo', str(self.arquivo),
                            '--limites', 'Uso exclusivo no teste', erro=erro)

    def decidir(self, acao, entrega, ator='pesquisador', erro=None):
        campo = '--decisao' if acao == 'aprovar' else '--parecer'
        return self.comando(acao, 'LAB-TESTE', '--ator', ator, '--entrega', entrega,
                            campo, 'Parecer fictício', erro=erro)

    def test_fluxo_com_dependencia_e_evidencia(self):
        self.criar()
        self.atribuir()
        self.criar('LAB-SEGUINTE', '--dependencia', 'LAB-TESTE')
        self.atribuir('LAB-SEGUINTE')
        self.entregar('LAB-SEGUINTE', erro='Dependências sem aprovação')
        self.entregar(ator='outro', erro='responsável atribuído')
        entrega = self.entregar()['entrega']
        self.comando('conferir', 'LAB-TESTE', str(self.arquivo))
        self.decidir('aprovar', entrega, erro='Transição incompatível')
        self.decidir('revisar', entrega, ator='EQUIPE-BIB', erro='revisor distinto')
        self.decidir('revisar', entrega, ator='revisor')
        self.decidir('aprovar', entrega, ator='equipe-bib', erro='não pode aprová-la')
        self.assertEqual(self.decidir('aprovar', entrega)['estado'], 'aprovada')
        self.entregar('LAB-SEGUINTE')
        self.arquivo.write_text('Alterado', encoding='utf-8')
        self.comando('conferir', 'LAB-TESTE', str(self.arquivo), erro='divergente')
        self.assertEqual(self.comando('verificar'), {'missoes': 2, 'eventos': 8})

    def test_devolucao_preserva_historico_e_recusa_decisao_antiga(self):
        self.criar()
        self.atribuir()
        primeira = self.entregar()['entrega']
        self.decidir('revisar', primeira)
        self.decidir('devolver', primeira)
        segunda = self.entregar()['entrega']
        self.decidir('revisar', primeira, erro='entrega atual')
        self.decidir('revisar', segunda)
        self.decidir('aprovar', segunda)
        self.criar('LAB-NOVA', '--sucede', 'LAB-TESTE')
        entregas = [e['id'] for e in self.comando('historico') if e['acao'] == 'entregar']
        self.assertEqual(entregas, [primeira, segunda])

    def test_rejeita_registros_invalidos(self):
        self.criar('LAB-TESTE', '--dependencia', 'LAB-TESTE', erro='existentes')
        self.criar('LAB-TESTE', '--documento', 'AUSENTE', erro='ID documental')
        self.criar()
        self.criar(erro='já cadastrada')
        self.atribuir(perfil='CODEX-OUTRO', erro='Perfil desconhecido')
        self.assertEqual(self.comando('verificar')['eventos'], 1)

    def test_atribuicoes_concorrentes_registram_uma_unica_transicao(self):
        self.criar()
        comando = [sys.executable, str(ROOT / 'missoes.py'), '--banco', str(self.banco),
                   'atribuir', 'LAB-TESTE', '--ator', 'coord', '--perfil', 'CODEX-BIB',
                   '--responsavel']
        with ThreadPoolExecutor(max_workers=2) as executor:
            futuros = [executor.submit(subprocess.run, comando + [nome],
                                       capture_output=True, text=True)
                       for nome in ('equipe-a', 'equipe-b')]
        resultados = sorted((f.result() for f in futuros), key=lambda r: r.returncode)
        self.assertEqual([r.returncode for r in resultados], [0, 1])
        self.assertIn('Transição incompatível', resultados[1].stdout)
        self.assertEqual(self.comando('verificar')['eventos'], 2)

    def test_verificacao_detecta_transicao_adulterada(self):
        self.criar()
        with sqlite3.connect(self.banco) as conexao:
            registro, = conexao.execute('SELECT registro FROM eventos').fetchone()
            evento = json.loads(registro)
            evento['acao'] = 'aprovar'
            conexao.execute('UPDATE eventos SET registro = ?', (json.dumps(evento),))
        self.comando('verificar', erro='Missão desconhecida')
