# Revisão transacional de planos

O plano registrado é a referência operacional das missões. Revisar apenas as perguntas deixa o plano anterior no diário. Use `plano-revisar` para reconciliar essas duas partes antes de apresentar uma autorização. Cada revisão é um evento no mesmo diário SQLite. Os testes desta entrega exercitam apenas dados sintéticos. [Orquestração](ORQUESTRACAO.md)

## Exportar, comparar e revisar

```bash
python missoes.py --banco "$BANCO" verificar
python missoes.py --banco "$BANCO" plano-exportar "$ESTUDO" > plano-base.json
python missoes.py --banco "$BANCO" plano-revisar "$ESTUDO" --ator operador \
  --arquivo revisao-plano.json
python missoes.py --banco "$BANCO" plano-exportar "$ESTUDO" > plano-vigente.json
```

O arquivo de revisão usa este formato. Forneça o objeto completo de cada missão afetada. Os outros objetos permanecem no diário e entram na validação do grafo.

```json
{
  "schema": 1,
  "estudo": "ESTUDO-EXEMPLO",
  "revisao": 2,
  "preparacao_sha256": "HASH_REAL_DAS_PERGUNTAS",
  "plano_base_sha256": "HASH_REAL_DO_PLANO_BASE",
  "motivo": "Agrupar perguntas relacionadas e registrar os limites do trabalho.",
  "missoes": [
    {
      "id": "PILOTO-EXEMPLO",
      "escopo": "Examinar a questão no recorte aprovado.",
      "categoria": "analise",
      "perfil": "CODEX-EXE",
      "perguntas": ["P02"],
      "dependencias": [],
      "fontes": ["LOCALIZADOR_DA_PREPARACAO"],
      "produto": "Nota de continuidade",
      "criterios": ["Explicitar o efeito da evidência e o limite de alcance"],
      "limites": "Preservar hipóteses em aberto",
      "sucede": null
    }
  ]
}
```

- Os IDs precisam existir no mesmo estudo e ter plano. A edição aceita missões planejadas e atribuídas cujo início nunca foi registrado. Uma missão atribuída conserva o responsável, o perfil e a categoria. O escopo e os critérios da atribuição precisam ser reapresentados ao responsável antes do início. A sucessão histórica deve permanecer igual.
- A aplicação valida perguntas ativas, fontes do pacote, campos efetivos e o grafo completo, inclusive dependências de missões não editadas. Erros abortam o evento inteiro. Alterações concorrentes exigem nova exportação e reconciliação. A revisão material incrementa a revisão da preparação e a devolve ao estado `preparacao`.
- O plano canônico inclui as missões vinculadas, ordenadas por ID, com dependências ordenadas, método, perfil, fontes, produto, critérios e limites. Missões vinculadas por cadastro direto também aparecem. Estados de execução e identidade do responsável são registrados no diário e ficam fora dos campos do plano canônico. Atribuir perfil a uma missão direta pode alterar o plano. Atribuir o perfil já fixado por um plano não altera seu hash.
- Os dois hashes são independentes. O hash do plano usa a serialização canônica já usada pelo CLI, com chaves ordenadas, separadores compactos e UTF-8. O hash da preparação conserva seu contrato. `plano-exportar` entrega plano e manifesto. `vinculo` entrega só o manifesto com estado, revisão e hashes. A exportação de continuidade leva o estado do vínculo, sem conceder autorização.

## Cobertura das perguntas selecionadas

O inventário histórico permanece no acervo. Cada pergunta ativa no pacote operacional precisa de missão analítica no mesmo estudo ou de disposição explícita no mapa opcional `disposicoes` da preparação. Exemplo: `"P50": {"tipo": "condicional", "motivo": "Examinar se a comparação discriminar as alternativas."}`. Também são aceitas `resolvida-por-acervo` e `fora-do-recorte`, com motivo suficiente para revisão humana. Uma missão substituída ou com revisão metodológica pendente não cobre a pergunta. O plano canônico exporta as disposições, e sua alteração é material. Uma pergunta ativa sem tratamento gera vínculo divergente e bloqueia a apresentação e a autorização. Na futura reconciliação, P03 e P50 podem ficar condicionais se o pesquisador aprovar o critério explícito.

## Apresentar ao pesquisador e autorizar

Exporte a preparação revista e o plano canônico. Use `estudo-revisar --sha256 HASH_DAS_PERGUNTAS --plano-sha256 HASH_DO_PLANO` com os hashes exibidos ao pesquisador. Ambos são comparados na transação. Consulte `vinculo` e confira `aguardando-decisao` e os dois hashes. A aprovação do pesquisador precisa citar a revisão e os dois hashes efetivos. No JSON de `estudo-decidir`, inclua `plano_sha256` em uma autorização. A linha de evidência expressa termina assim:

```text
AUTORIZO O INÍCIO OU A RETOMADA | NOME | ESTUDO-ID | revisão N | SHA-256 HASH_DAS_PERGUNTAS | PLANO SHA-256 HASH_DO_PLANO
```

O operador preserva a mensagem original e as demais manifestações aplicáveis conforme a preparação. O início, a entrega e o despacho verificam o plano vigente. O pacote de despacho vincula o plano, e a recepção confere o vínculo da tentativa. Uma autorização anterior permanece como evidência histórica após mudança material. Refinamentos permitidos pelo método preservam o vínculo se o plano e o escopo autorizado permanecerem vigentes. O manifesto identifica a revisão efetivamente autorizada. O CLI controla integridade e autorização operacional. Mérito exegético requer exame próprio.

O diário usa schema 4 para novas gravações, com replay dos schemas anteriores. Apresentações e autorizações anteriores ao schema 4 permanecem replayáveis e exigem nova apresentação com os dois hashes para novas operações. Para uma preparação legada em revisão sem vínculo, use a revisão de plano quando houver mudança material. Se o plano já for o desejado, registre um novo ciclo de preparação com uma edição material documentada. Se existir autorização legada, obtenha e registre revogação expressa conforme o fluxo existente, ou faça revisão material pertinente. Reapresente os hashes e obtenha nova decisão. Uma tentativa histórica aberta exige nova autorização e um novo início operacional antes de novo despacho. Entregas e identificadores anteriores permanecem no histórico.

## Reconciliação futura de MT1714-21

Execute somente após homologação e autorização operacional separada. A missão de engenharia não abre nem regrava o diário real.

1. Identifique o banco mestre privado e confirme o operador escritor único. Execute `verificar`, gere a cópia com `custodia` e teste sua restauração em destino privado separado. Compare hash, total de eventos e último ID com o marco.
2. Exporte a preparação do diário restaurado e confira o identificador `MT1714-21`, perícope e conjunto de perguntas. A revisão 2 e o hash relatado no piloto são referências de comparação. Se o banco atual divergir, preserve o histórico e solicite conferência antes de editar.
3. Exporte o plano-base canônico. Compare escopos, perguntas, critérios, fontes e dependências com a proposta P0. Confira os três IDs `MT1714-PILOTO-EVIDENCIA`, `MT1714-PILOTO-DISCRIMINACAO` e `MT1714-PILOTO-VAL` e confirme que as missões nunca foram iniciadas. Use os hashes reais das exportações. O hash anterior de um arquivo externo não substitui o hash canônico do diário.
4. Ensaie `plano-revisar` na cópia. Confira o diff, a validação e a ausência de autorização vigente. Com aprovação operacional, aplique ao diário mestre usando os dados de base conferidos. Reexporte e faça novo backup verificado. Os IDs e o plano anterior ficam preservados no replay.
5. Reapresente a preparação e o plano vigentes. Aguarde autorização expressa que cite os hashes reais. Guarde banco, preparação e evidência humana em custódia privada. O GitHub público recebe somente documentação autorizada e exemplos sintéticos.

A conferência e restauração disponíveis nesta missão foram realizadas com fixtures. Nenhuma decisão sobre o diário real ou sobre o início de P1 foi registrada.
