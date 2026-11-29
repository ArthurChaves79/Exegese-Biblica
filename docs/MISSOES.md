# Controle operacional de missões

O controle registra trabalho do Laboratório e da produção exegética conforme o [método homologado](../metodo/METODO.md), com apoio do [guia científico](../metodo/fundamentacao/GUIA-CIENTIFICO.md). A coordenação escolhe a referência científica, delimita a tarefa e atribui o trabalho. O pesquisador decide sobre a aceitação da entrega e seu alcance. Os estados são administrativos. Uma aprovação registra uma decisão humana sobre uma entrega específica e não resolve, por si, uma controvérsia textual, completa EXE-11 ou autoriza publicação, mudança de norma ou merge.

## Competências

| Perfil | Trabalho e evidência de entrega |
| --- | --- |
| CODEX-MET | Conferir coerência com a versão vigente, localizar critérios e dependentes materiais e formular propostas com evidência, alcance e impacto. Mudança da norma exige aprovação expressa do pesquisador. |
| CODEX-EXE | Conduzir a investigação da perícope e integrar evidência, alternativas e limites. Usar a continuidade do estudo e registrar no acervo os checkpoints de retorno previstos pelo método. |
| CODEX-LING | Apoiar EXE-02–06 com edição, variante, tradução, análise sintática, discursiva ou lexical, alternativas e efeito demonstrável sobre a compreensão. |
| CODEX-BIB | Consultar fontes, registrar edição, localizador e acesso efetivo e distinguir citação direta de mediação. No LAB, usar as UCMs e os critérios de transferência já previstos. |
| CODEX-VAL | Examinar argumentos, resultados e instrumentos em VAL ou em protocolo de pesquisa aprovado para a tarefa. Registrar controles, contraevidências, limites e grau de independência efetivo. |
| CODEX-AUD | Conferir proveniência, rastreabilidade, privacidade, consistência documental e evidência de execução. Identificar o exame como interno quando não houver independência efetiva. |
| CODEX-RAG | Recuperar material com localizador, estatuto, cobertura e versão, reaproveitando inicialmente a busca existente. A recuperação auxilia a consulta e exige abertura da fonte para fundamentar afirmações. |
| CODEX-ED | Preparar ou conferir produtos conforme EXE-15 e sua finalidade. Preservar citações, vínculos, limites e separação entre acervo, manuscrito e derivados. |

Os perfis são funções de atribuição manual. No Laboratório, HERM-01–07 e as frentes LAB continuam sendo papéis e estruturas científicas. Por exemplo, uma missão HERM-01/P01 pode caber a CODEX-BIB, HERM-05/P05 a CODEX-VAL e P07 a CODEX-AUD. HERM-02/07 podem envolver MET e BIB, HERM-03/06 MET e EXE, e HERM-04 VAL e AUD. A correspondência depende da entrega. Os IDs HERM, LAB, UCM, MORI, EXP e MIN permanecem nas referências dos registros de origem. A fila e a evidência científica continuam no plano mestre e nos ciclos da [branch de pesquisa](https://github.com/ArthurChaves79/Exegese-Biblica/tree/f27f8943abc3a5211eb6d9a1e6efc0b8c89d3edd/metodo/propostas).

## Preparação de estudos exegéticos

Para trabalho associado a uma perícope, use a [preparação interativa e autorização](PREPARACAO-EXEGETICA.md). O planejamento administrativo abaixo usa um exemplo bibliográfico do Laboratório. Missões substantivas de análise devem ter estudo, perguntas e aprovação prévia do pesquisador. Use a [orquestração](ORQUESTRACAO.md) para planejar e trocar pacotes de trabalho.

## Operação

Use um clone Git com Python 3 e um banco de trabalho fora do repositório. Mantenha um banco mestre por equipe, administrado pelo pesquisador ou por operador designado. O exemplo usa uma missão fictícia e pressupõe um relatório já escrito em `../relatorio.md`. Para trabalho real, confira o método publicado na main e informe o commit correspondente. O programa verifica que o arquivo do método existe nesse commit no clone. A confirmação da publicação e vigência é responsabilidade da coordenação.

```bash
python missoes.py perfis
python missoes.py --banco ../missoes.sqlite3 criar LAB-EXEMPLO \
  --ator coordenacao --referencia 'LAB/P01' --escopo 'Conferir acesso à fonte' \
  --metodo 3fdab269bd7b409e2daae8a4d2ad8c2e31fda47e --documento METODO
python missoes.py --banco ../missoes.sqlite3 atribuir LAB-EXEMPLO \
  --ator coordenacao --perfil CODEX-BIB --responsavel equipe-bib
python missoes.py --banco ../missoes.sqlite3 entregar LAB-EXEMPLO \
  --ator equipe-bib --resumo 'Consulta delimitada' --evidencia 'REL-LAB-EXEMPLO' \
  --arquivo ../relatorio.md --limites 'Acesso seletivo'
python missoes.py --banco ../missoes.sqlite3 conferir LAB-EXEMPLO ../relatorio.md
python missoes.py --banco ../missoes.sqlite3 revisar LAB-EXEMPLO \
  --ator revisor --entrega ID_DA_ENTREGA --parecer 'Cobertura e limites conferidos'
python missoes.py --banco ../missoes.sqlite3 aprovar LAB-EXEMPLO \
  --ator pesquisador --entrega ID_DA_ENTREGA --decisao 'Aceita para a finalidade descrita'
python missoes.py --banco ../missoes.sqlite3 verificar
```

- Copie `entrega` da saída de `entregar` ou `listar` para `--entrega`. A decisão fica vinculada a essa tentativa. Use `devolver --entrega ID_DA_ENTREGA --parecer 'Motivo' --ator revisor` com o ID da missão para solicitar correção. A entrega anterior permanece em `historico`. Para revisão posterior à aprovação, crie uma missão sucessora com `--sucede` e registre as razões e o impacto no acervo.
- Repita `--dependencia` em `criar` para indicar missões já registradas que precisam estar aprovadas antes da entrega. Repita `--documento` para vincular IDs de `documentos.json`. Registre dependências de conteúdo e execute a conferência de impacto conforme a [operação do acervo](OPERACAO.md).
- `--evidencia` recebe um localizador estável. O controle registra o SHA-256 do relatório, sem armazenar seus bytes. `conferir` compara o arquivo indicado com a entrega atual. Preserve o artefato sob controle de versão ou guarda autorizada. Inclua fontes, acesso, alternativas, limites e pendências no relatório conforme o escopo. Utilize no banco somente metadados adequados ao público autorizado.
- `historico` lista eventos, operadores declarados, datas UTC e decisões. `verificar` reprocessa as transições. O SQLite serializa gravações concorrentes no mesmo banco. Mantenha cópias protegidas via backup SQLite ou copie o banco com todos os operadores desconectados. O banco e seus arquivos de trabalho ficam fora do manifesto e do backup do acervo.
- As identidades são declaradas na linha de comando. Restrinja a escrita ao operador designado, que registra decisões confirmadas pelo pesquisador, e use controle de acesso do ambiente. A separação nominal entre executor e revisor permite checar o fluxo, mas a independência depende das pessoas e condições reais. O replay detecta transições inválidas e o hash detecta divergência do arquivo fornecido. A autenticação de pessoas, a proteção contra edição direta do banco e a confirmação do mérito científico dependem de controles externos.

## Skills reutilizáveis

O primeiro candidato é um roteiro de proveniência para BIB, RAG e AUD, com localizador, acesso efetivo, estatuto e limites. Outro candidato é um roteiro de preparação da revisão para VAL e ED, que recupera as regras pertinentes e organiza evidências, alternativas e dependentes. Em ambos, uma futura skill pode encaminhar aos procedimentos vigentes e aos comandos já disponíveis. A implantação deve partir de uso repetido observado, com revisão de duplicação e avaliação pelo pesquisador. Estes perfis e o CLI funcionam sem skills instaladas.

A execução acontece por atribuição humana. Para a recuperação documental, use `python exegese.py buscar` com seus filtros e avisos vigentes. Para dependentes e integridade documental, use `revisar`, `auditar` e `verificar` da operação do acervo.
