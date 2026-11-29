# Relatório de auditoria interna — EXE-ENG-001

A revisão de engenharia parte da RC1 publicada no commit `3fdab269bd7b409e2daae8a4d2ad8c2e31fda47e`. Foram examinados AGENTS, o método, o guia auxiliar, o registro de homologação, a operação, o cadastro e a suíte existente. A [homologação e migração](../metodo/fundamentacao/MIGRACAO-RC1.md) define a separação entre revisão documental, validação e aprovação do método.

| Verificação | Resultado |
| --- | --- |
| Estruturas anteriores | A pesquisa foi inspecionada em `f27f8943abc3a5211eb6d9a1e6efc0b8c89d3edd`. HERM-01–07, o plano mestre, o estado por ciclos, a matriz de transferência e os protocolos UCM/EXP permanecem no histórico de origem. |
| Escopo da alteração | O diff restringe-se ao controle de missões, documentação operacional e de auditoria, cadastro, testes e manifesto. Metodologia, manuscritos, fontes, histórico e workflow de CI foram conferidos contra a base. |
| Fluxo | 17 testes passaram, incluindo cinco testes CLI que cobrem cadastro, atribuição, dependência aprovada, autoria declarada, devolução, nova entrega, rejeição de decisão obsoleta, revisão distinta do executor, decisão, histórico e atribuições concorrentes. |
| Integridade | A suíte cobre divergência do arquivo, erros de cadastro e detecção de transição adulterada no replay. Passaram também `python exegese.py auditar` e `python exegese.py verificar` conforme a CI. |
| Direitos e proveniência | A implementação registra localizadores, resumos, limites e hashes. O fluxo de teste usa evidências fictícias. Nenhuma fonte foi importada ou transferida. |

O ensaio foi técnico e documental, conduzido no próprio trabalho de implementação. A aprovação administrativa usa identidades declaradas e exige custódia operacional do banco. Para avaliação independente, cabe ao pesquisador designar os responsáveis e conferir a evidência preservada. Execuções reais do Laboratório, compartilhamento de banco entre máquinas, autenticação integrada, indexação semântica, automação de agentes e sincronização externa ficam fora desta entrega. Ver [operação das missões](MISSOES.md).
