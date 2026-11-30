# Auditoria interna — EXE-ENG-004

A base integrada `7e3417be4610940468fb42d4bb4fb94d55134b6a` coincide com o conteúdo do PR #6 revisado e teve CI pós-integração aprovada. O plano mestre, a matriz de transferência e os ciclos até 090 foram recuperados do snapshot de pesquisa `a505f99dd66a7e9a38636022a27ef2a6d8d782b1`. O plano distingue frentes e condições de validação, a matriz registra transferências candidatas e o estado identifica cobertura seletiva e próximos trabalhos. Nenhum desses registros foi promovido a regra normativa. [Issue #7](https://github.com/ArthurChaves79/Exegese-Biblica/issues/7) · [CI da base](https://github.com/ArthurChaves79/Exegese-Biblica/actions/runs/46321586554)

| Requisito | Conferência |
| --- | --- |
| Recuperação existente | Consulta FTS5 reutilizada, com filtros em snapshot Git, hash e referências verificáveis. O cadastro mantém a classificação e os vínculos. |
| Handoff | Exportação JSON e Markdown, reconstrução determinística, comparação de conteúdo e metadados, fecho de dependências e marco do diário. Importação é validação sem escrita. |
| Regressões | 39 testes anteriores mais cinco novos. Os testes exercitam busca, normalização, superação parcial, versão fixada, impacto transitivo, dados e dependências ausentes, mudanças de fonte, revisão obsoleta, adulteração, evidência perdida, privacidade e bloqueio de execução. |
| Mateus | Recuperados estado, perguntas, decisões, VAL-01.1 e referências aos arquivos NA28/BDAG arquivados. O relatório distingue propostas editoriais, evidências e pendências. 1Rs8 permanece avaliação parcial. |
| Limites | Nenhum acesso primário adicional, análise exegética nova, banco privado consultado para o piloto ou redistribuição de arquivos de fonte. Custódia e autorizações do ensaio automatizado usam exemplos fictícios. |

O diff preserva método, guia, manuscritos, fontes e patrimônio. A operação permanece documental e sem integração externa executada. [Guia e contrato](CONTINUIDADE-DOCUMENTAL.md) · [Piloto de Mateus](exemplos/continuidade-mt17.md)

## Revalidação da revisão 6112077572

O contrato v2 seleciona contribuições individuais por ID, commit e linhas. No piloto, UCM-HERM-OSB-006 e UCM-GRK-006 foram recuperadas do snapshot científico conferido, com cobertura e limites de acesso declarados. A exportação inclui a redação registrada das cinco perguntas, a síntese localizada da conclusão do manuscrito e as decisões D81–D85 e D91–D99. Distingue o manuscrito principal da revisão editorial registrada em novembro e mantém as propostas como propostas.

Foram acrescentadas três regressões, totalizando 47 testes. Elas cobrem contribuição fora do cadastro com commits distintos, mudança no recorte científico, colisão de IDs locais com escopo incompatível e mudança concorrente do diário após a captura da fotografia. A validação usa uma captura transacional por tentativa e detecta a obsolescência na tentativa seguinte. O pacote de Mateus foi validado com commits distintos do acervo e da pesquisa. O ensaio não consultou diário real ou fontes primárias externas. [Parecer da coordenação](https://github.com/ArthurChaves79/Exegese-Biblica/pull/8#pullrequestreview-6112077572)
