# Execução fictícia — EXE-ENG-002

Ensaio executado via CLI com banco temporário fora do acervo e dados fictícios. As declarações do pesquisador foram simuladas apenas para verificar o fluxo técnico. A tabela transcreve erros e campos da saída do programa.

Método oficial no ensaio: `5c5346fc90a1754164c3473099be23ce97676f16`.

| Operação | Saída observada |
| --- | --- |
| Criar preparação | `{"estado": "preparacao", "revisao": 1, "sha256": "cae965559ab80f87fe35e582ab286b6b0bf570996125835367f8be6a4a68162f"}` |
| Enviar o pacote inicial para revisão | `{"estado": "em-revisao", "revisao": 1, "sha256": "cae965559ab80f87fe35e582ab286b6b0bf570996125835367f8be6a4a68162f"}` |
| Editar, priorizar e incluir P04 | `{"estado": "preparacao", "revisao": 2, "sha256": "4104794530a956f9aa35c30a51da19de9b2744832ec8dc58eeb3e28a89b9635c"}` |
| Importar decisão para a versão anterior | `ERRO: Decisão de versão antiga ou divergente.` |
| Atribuir missão antes da autorização | `{"estado": "atribuida"}` |
| Tentar iniciar antes da autorização | `ERRO: Análise bloqueada. Falta autorização expressa vigente.` |
| Tentar entregar antes da autorização | `ERRO: Análise bloqueada. Falta autorização expressa vigente.` |
| Enviar pacote revisto ao pesquisador | `{"estado": "em-revisao", "revisao": 2, "sha256": "4104794530a956f9aa35c30a51da19de9b2744832ec8dc58eeb3e28a89b9635c"}` |
| Importar resposta “continue” | `ERRO: A evidência não contém a declaração expressa para este estudo e versão.` |
| Registrar autorização expressa fictícia da revisão 2 | `{"estado": "autorizada", "revisao": 2, "sha256": "4104794530a956f9aa35c30a51da19de9b2744832ec8dc58eeb3e28a89b9635c"}` |
| Iniciar com a autorização da revisão 2 | `{"estado": "iniciada", "autorizacao_inicio": "4104794530a956f9aa35c30a51da19de9b2744832ec8dc58eeb3e28a89b9635c"}` |
| Registrar nova pergunta instrumental durante a execução | `{"estado": "execucao-iniciada", "revisao": 3, "sha256": "f5fafae0ace8092552f0f04e950ef9357f9e6c8edc104b706a1f934a13ff92cb"}` |
| Registrar ampliação material | `{"estado": "preparacao", "revisao": 4, "sha256": "19a2cbac55430482c46ef538f003a855a3398f181af26d60e111305e7590320d"}` |
| Tentar entregar após mudança material | `ERRO: Análise bloqueada. Falta autorização expressa vigente.` |
| Registrar nova autorização expressa fictícia | `{"estado": "autorizada", "revisao": 4, "sha256": "19a2cbac55430482c46ef538f003a855a3398f181af26d60e111305e7590320d"}` |
| Retomar sob a revisão 4 | `{"estado": "iniciada", "autorizacao_inicio": "19a2cbac55430482c46ef538f003a855a3398f181af26d60e111305e7590320d"}` |
| Registrar entrega após retomada | `{"estado": "entregue", "autorizacao_inicio": "19a2cbac55430482c46ef538f003a855a3398f181af26d60e111305e7590320d"}` |
| Reprocessar o diário completo | `{"missoes": 1, "eventos": 14}` |

O relatório a seguir é a saída de `estudo-exportar` após a retomada.

---

## Preparação do estudo ESTUDO-DEMO

- Estado operacional: execucao-iniciada
- Revisão 4 · SHA-256 `19a2cbac55430482c46ef538f003a855a3398f181af26d60e111305e7590320d`
- Método oficial em `5c5346fc90a1754164c3473099be23ce97676f16`
- Perícope: Narrativa fictícia §§1–3
- Delimitação provisória: Da chegada do mensageiro até a resposta coletiva
- Contexto: Texto inventado para testar o programa. §1 apresenta um mensageiro. §2 registra seu convite. §3 descreve duas reações.
- Escopo: Investigar a relação entre o convite e as duas reações e sua relação com a unidade seguinte
- Continuidade: Estudo fictício novo, sem resultados anteriores.

## Observações da leitura exploratória

- O convite é enunciado antes da mudança de participantes.
- As duas reações são narradas em sequência.

## Hipótese provisória

- Situacao: Um mensageiro se dirige ao grupo.
- Necessidade: Talvez orientar a leitura das duas reações ao convite.
- Progressao: Chegada, convite e reações.
- Conteudo: O narrador apresenta uma resposta dividida.
- Resposta: A eventual resposta visada permanece em aberto.
- Evidencias: A mudança de participantes em §3 e o convite de §2.
- Alternativa: O contraste pode caracterizar os participantes sem orientar uma resposta do leitor.
- Lacunas: A unidade seguinte pode alterar a compreensão do contraste.

## Fontes disponíveis

- Corpus fictício incluído na descrição do cenário · §§1–3 do cenário · Descrição integral disponível · Exclusivo para teste técnico

## Pendências

- Conferir a unidade seguinte somente se o escopo for ampliado.

## Conflitos de prioridade

- P02 precede P01 no esforço previsto. O interesse do pesquisador permanece registrado.

## Perguntas para o pesquisador

### P01 · pesquisador · Decisiva

Como a forma do convite orienta a resposta?

- Estado: aberta
- Justificativa: Interesse inicial registrado para o cenário.
- Evidência: §2 do cenário.
- Impacto: Delimita o levantamento inicial.
- Resposta preliminar: Em aberto.

### P02 · texto · Decisiva

Como a sucessão das reações estrutura a unidade?

- Estado: aberta
- Justificativa: Duas reações encerram a unidade.
- Evidência: §3 do cenário.
- Impacto: Uma resposta diferente pode afetar o eixo da leitura.
- Resposta preliminar: Em aberto.

### P03 · orientacao-comunicativa · Relevante

A narrativa procura suscitar uma resposta do leitor?

- Estado: aberta
- Justificativa: O contraste permite mais de uma hipótese sobre a função do desfecho.
- Evidência: Relação entre o convite de §2 e a reação de §3.
- Impacto: Pode qualificar a hipótese de necessidade comunicativa.
- Resposta preliminar: Hipótese auxiliar em exame. A caracterização é uma alternativa defensável.

### P04 · pesquisador · Relevante

Qual objeção o contraste suscita?

- Estado: aberta
- Justificativa: O pesquisador fictício pediu que a alternativa permanecesse em exame.
- Evidência: As duas reações de §3.
- Impacto: Testa a hipótese provisória.
- Resposta preliminar: Em aberto.

### P05 · texto · Complementar

Que marcador formal indica a sequência?

- Estado: aberta
- Justificativa: Duas reações encerram a unidade.
- Evidência: §3 do cenário.
- Impacto: Esclarece um instrumento interno ao escopo.
- Resposta preliminar: Em aberto.

### P06 · texto · Decisiva

A unidade seguinte redefine o desfecho?

- Estado: aberta
- Justificativa: Duas reações encerram a unidade.
- Evidência: §3 do cenário.
- Impacto: Aumenta o corpus e pode alterar a leitura.
- Resposta preliminar: Em aberto.

## Decisão e dependências

- Última decisão: autorizar · revisão 4 · 2026-11-29T21:53:13.750219+00:00 · SHA-256 `19a2cbac55430482c46ef538f003a855a3398f181af26d60e111305e7590320d`
- Autorização vigente para o escopo da revisão 4.
- TAREFA-TEXTO (entregue) · dependências: nenhuma
