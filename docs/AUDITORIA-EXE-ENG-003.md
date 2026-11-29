# Auditoria interna — EXE-ENG-003

A base de engenharia `6665369729148248263e2e61de8394d24613d0bc` foi confirmada diretamente na `main` oficial e comparada com o conteúdo revisado do PR #4. O método RC1 permanece vinculado à homologação `3fdab269bd7b409e2daae8a4d2ad8c2e31fda47e`. A análise partiu das condições e ressalvas da [Issue #5](https://github.com/ArthurChaves79/Exegese-Biblica/issues/5#issuecomment-7263547774).

| Critério | Evidência |
| --- | --- |
| Participação humana | Ensaio com pacote sem pergunta de origem pesquisador, edição solicitada, reapresentação, declaração de que não serão acrescentadas perguntas próprias e autorização vinculada à revisão. O teste recusa autorização desacompanhada da manifestação quando necessária. |
| Plano e despacho | O plano usa os oito perfis já cadastrados e ordena apenas as missões necessárias. Testes recusam lote parcialmente inválido, categoria administrativa, vínculo ausente, perfil divergente, dependência pendente e início sem autorização. |
| Retorno e revisão | Ensaiados despacho, devolução, nova tentativa e continuidade. Testes recusam arquivo alterado, tentativa ou autorização obsoleta, repetição, fonte não autorizada, evidência ausente ou divergente e autoaprovação. A aprovação confere os bytes custodiados. |
| Vigência e migração | A consulta pública real confirmou o SHA no ensaio. Testes em repositório isolado exercitam indisponibilidade do remoto, revogação, mudança material, migração explícita e retomada mantendo IDs, evidências e resultados válidos. |
| Custódia | O ensaio produziu uma cópia privada, restaurada em destino novo com hash e marco verificados. Testes recusam sobrescrita e marco divergente. O mesmo diário SQLite contém os eventos e anexos. |
| Preservação | O diff foi conferido contra a base. Método, guia, manuscritos, originais, fontes e registros históricos permanecem idênticos na branch de engenharia. A branch de pesquisa não recebeu alterações deste trabalho. |

Passaram 35 testes automatizados, incluindo os 29 anteriores, mais `python exegese.py auditar` e `python exegese.py verificar`. A [execução sintética](exemplos/execucao-exe-eng-003.md) contém saídas do CLI, o prompt emitido e o relatório de continuidade. Declarações, entregas e decisões de aceitação desse ensaio são fictícias.

O intercâmbio implementado é manual e assistido por arquivos. A operação depende de um custodiante por vez, conferência humana de autoria e escopo, e possibilidade real de consultar a referência pública. Evidência de transporte e replay permite conferência de consistência, com a proteção do ambiente como controle contra edição arbitrária do banco. Nenhum serviço foi conectado, nenhum despacho foi enviado e nenhuma investigação real foi lançada. Consulte o [guia de operação](ORQUESTRACAO.md).

## Revalidação solicitada na revisão 6105198657

A revisão incremental acrescenta quatro regressões dedicadas, totalizando 39 testes. Produção recusa retornos simulados e dependências de ensaio. O despacho e a importação reconferem bytes de dependências, com testes de remoção e alteração. A retomada de autorização legada exige renovação expressa com custódia do original. A mudança isolada do guia auxiliar aciona avaliação explícita de impacto e nova autorização. A visibilidade pública foi confirmada pela API sem alteração da configuração. O ensaio público usa exclusivamente dados fictícios.
