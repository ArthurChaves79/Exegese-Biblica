# Auditoria interna — EXE-ENG-002

A engenharia partiu de `5c5346fc90a1754164c3473099be23ce97676f16`, confirmado na `main` oficial. A RC1 foi homologada em `3fdab269bd7b409e2daae8a4d2ad8c2e31fda47e`. A branch `pesquisa/herm-001-002` foi conferida em `6ce96262c11d240f02ef14d1ea41c337682c00f6`. O trabalho está delimitado aos requisitos da [Issue #3](https://github.com/ArthurChaves79/Exegese-Biblica/issues/3).

| Critério | Conferência |
| --- | --- |
| Preparação interativa | Cenário fictício com leitura exploratória, perguntas diferenciadas por origem, edição, inclusão e mudança de prioridade. A hipótese registra progressão, evidência, alternativa e limites. O diário preserva os pacotes anteriores e os IDs. |
| Bloqueio e autorização | Testados início e entrega sem autorização, versão antiga, dependências, vínculo ausente, classificação alternativa, ausência de declaração expressa, divergência de identidade, referência oficial desatualizada, autorização experimental, decisão repetida e replay inválido. A conferência dos bytes e da declaração do arquivo precede o registro da decisão. |
| Continuidade | Testados edição anterior ao início, questão instrumental nova, ampliação material com nova autorização, retomada, preservação de entrega anterior e vínculo com o estado de Mateus por ID e hash. O arquivo de estado permaneceu intacto. |
| Intercâmbio | A revisão em Markdown e o pacote JSON funcionam por troca manual. Testes cobrem determinismo, schema, rejeição de divergência e propostas concorrentes. O Markdown omite o nome e o localizador privado da decisão. |
| Compatibilidade | Os 17 testes existentes passaram. O teste com diário legado confirma a continuidade de missão administrativa e do seu ID. Testes novos usam bancos temporários e fronteiras reais do CLI. |
| Preservação | Diff delimitado à engenharia de missões, documentação, cadastro, manifesto e testes. Método, guia científico, manuscritos, originais, fontes e histórico preservados. O ensaio usa corpus e declarações fictícios. |

Foram executados `python -m unittest discover -s tests -v` (29 testes), `python exegese.py auditar` e `python exegese.py verificar`. A [evidência de execução](exemplos/execucao-exe-eng-002.md) contém saídas efetivas do CLI e o relatório de preparação ao final da retomada.

Esta é auditoria interna de engenharia. A classificação da atividade, a materialidade da mudança e a autoria da declaração dependem de conferência humana. O bloqueio cobre o CLI e seu diário. A custódia e o backup do banco são externos ao acervo. Uma troca real com o pesquisador, a automação entre aplicativos e a autenticação integrada ficam fora do ensaio. A avaliação científica continua regida pelo [método homologado](../metodo/METODO.md).
