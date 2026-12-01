# Auditoria interna — EXE-ENG-005

A base homologada `0211f100271cbd2b39258239e14b2c1ace925cbf` foi conferida na main remota. A especificação foi lida na [Issue #10](https://github.com/ArthurChaves79/Exegese-Biblica/issues/10). O diário real não foi consultado nem modificado.

| Critério | Evidência |
| --- | --- |
| Reprodução | A reprodução inicial continha três missões e cinco eventos, incluindo edição de preparação e reapresentação. A revalidação abaixo registra a recusa dessa reapresentação com o plano antigo. A pergunta recém-incluída aparece na preparação e continua ausente no plano até a revisão transacional. |
| Atualização | Revisão preserva IDs, responsável, dependências não alteradas e a autoria de eventos. O teste confere o evento novo e o evento original, além da restauração com plano idêntico. |
| Rejeições | Regressões exercitam rollback de lote, concorrência, hash e revisão obsoletos, IDs repetidos ou de outro estudo, pergunta desativada, fonte indisponível, ciclos em dependências não editadas e edição após início ou entrega. |
| Autorização | Testes rejeitam hash de plano divergente, despacho sem decisão e nova operação com autorização legada sem vínculo. Aprovam uma tentativa apenas em fixture sintética. A adição de missão também exige nova exposição do plano. |
| Continuidade e custódia | Manifesto e exportação de continuidade mostram o vínculo. O diário v2 sintético permanece legível. Replay e hash foram conferidos em cópia restaurada, fora do acervo. |
| Preservação | O diff cobre CLI, documentação, cadastro, testes e manifesto. Método, guia científico, estudos, manuscritos, fontes, originais, histórico e workflow preservados. |

Os 47 testes anteriores continuam presentes. Onde o fluxo anterior autorizava antes de cadastrar o plano ou usava declaração com apenas um hash, o preparo da fixture foi ajustado à nova ordem, mantendo o objetivo da regressão. Foram acrescentados nove testes específicos, totalizando 56. A aceitação científica segue fora desta missão. [Guia e reconciliação futura](REVISAO-DE-PLANOS.md) · [Saídas sintéticas](exemplos/evidencia-exe-eng-005.md)

## Revalidação da revisão 6139561296

A mesma fixture demonstrou que o registro de apresentação da revisão 2 é recusado enquanto Q-NOVA estiver sem tratamento. Após reconciliação, são aceitas missões com cobertura explícita e disposições proporcionais, incluindo P03 e P50 condicionais na fixture. Uma nova regressão confere a rejeição do hash de plano obsoleto mesmo com hash atual da preparação e a aceitação após nova apresentação. O schema 4 preserva o replay anterior e exige os dois hashes no registro da apresentação. O diário real permaneceu fora da execução. [Parecer da coordenação](https://github.com/ArthurChaves79/Exegese-Biblica/pull/11#pullrequestreview-6139561296)
