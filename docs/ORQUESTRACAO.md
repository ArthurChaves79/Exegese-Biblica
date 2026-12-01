# Orquestração e intercâmbio ChatGPT–Codex

Para revisar missões já planejadas e autorizar os dois hashes, consulte a [revisão transacional de planos](REVISAO-DE-PLANOS.md).

O operador usa o CLI no clone Git. O pesquisador pode receber os relatórios no iPad ou ChatGPT, comentar em linguagem natural e devolver a decisão por escrito. O operador transporta os arquivos por um canal autorizado. O CLI não envia conteúdo, inicia sessões ou lança agentes. Uma issue ou um despacho escrito em GitHub não aciona investigação.

O fluxo usa o [método homologado](../metodo/METODO.md), a [continuidade operacional](../AGENTS.md), o [guia científico](../metodo/fundamentacao/GUIA-CIENTIFICO.md) e o mesmo banco do [controle de missões](MISSOES.md). Os IDs e registros LAB/HERM/UCM/EXP permanecem em seus acervos. Escolha os perfis conforme as perguntas. Uma consulta bibliográfica, recuperação documental ou revisão pode ser substantiva quando visa responder a uma pergunta do estudo.

## Apresentação e decisão do pesquisador

Use `estudo-preparar`, `estudo-exportar`, `estudo-editar` e `estudo-revisar` conforme o [guia de preparação](PREPARACAO-EXEGETICA.md). A leitura exploratória pode produzir observações, perguntas textuais e hipótese provisória antes da autorização. Exporte Markdown, apresente o conjunto inteiro, incorpore as alterações solicitadas e reapresente a revisão final. Preserve os IDs, a origem, as objeções e as razões de prioridade. Após refinamentos, o relatório informa qual revisão continua autorizada. Uma alteração material suspende a autorização.

O pesquisador pode dizer “Não acrescento perguntas próprias” sem que o operador invente perguntas de sua autoria. Quando não há perguntas ativas de origem `pesquisador`, a decisão precisa registrar essa manifestação expressa além da autorização. O exemplo abaixo usa marcadores para revisão e hash. O operador apresenta os valores reais ao pesquisador e guarda as linhas efetivamente confirmadas.

```text
NÃO ACRESCENTO PERGUNTAS PRÓPRIAS | Nome declarado | ESTUDO-DEMO | revisão 2 | SHA-256 HASH_DO_PACOTE
AUTORIZO O INÍCIO OU A RETOMADA | Nome declarado | ESTUDO-DEMO | revisão 2 | SHA-256 HASH_DO_PACOTE
```

Use `estudo-decidir` com JSON de decisão e arquivo UTF-8 da evidência recebida. O operador verifica a autoria declarada e preserva o registro na origem. O banco guarda em custódia privada os bytes apresentados e o localizador informado. Uma mensagem do agente, silêncio, “continue” ou autorização de engenharia são insuficientes. Para revogar, use a decisão `revogar` e a declaração `REVOGO A AUTORIZAÇÃO` com o mesmo identificador e hash da última revisão autorizada. Uma revogação pode ser registrada sem conexão ao remoto.

## Planejar, iniciar e despachar

Antes de preparar, aprovar a preparação ou despachar, o CLI consulta a `main` diretamente no remoto oficial público. Também a consulta ao iniciar, importar retorno ou migrar. A consulta falha de modo seguro quando não se pode confirmar a referência ou quando o clone não contém o objeto indicado. Atualize o clone a partir do GitHub oficial se necessário. Um `origin/main` armazenado no clone não substitui a consulta. Um avanço remoto com bytes idênticos do método mantém a referência metodológica fixada e compatível.

O [plano fictício](exemplos/plano-ficticio.json) mostra o contrato JSON v1. Ele lista as missões em ordem de dependência. A importação do lote é atômica. Dependências anteriores podem estar no banco ou em itens precedentes do lote. Cada missão exegética informa estudo, método, escopo, categoria, perfil, fontes, produto, critérios e limites. Missões de análise também exigem perguntas ativas. Use apenas localizadores das fontes autorizadas na preparação. Uma missão exploratória pode ser planejada e atribuída. Seu resultado fica no pacote de preparação e ela não recebe despacho substantivo.

```bash
BANCO=../missoes.sqlite3
python missoes.py --banco "$BANCO" planejar ESTUDO-DEMO --ator operador \
  --arquivo docs/exemplos/plano-ficticio.json
python missoes.py --banco "$BANCO" plano ESTUDO-DEMO
python missoes.py --banco "$BANCO" atribuir TAREFA-TEXTO \
  --ator operador --responsavel equipe --perfil CODEX-EXE
python missoes.py --banco "$BANCO" iniciar TAREFA-TEXTO --ator equipe
python missoes.py --banco "$BANCO" despachar TAREFA-TEXTO --ator equipe > ../despacho.json
python missoes.py --banco "$BANCO" despacho-atual TAREFA-TEXTO --formato markdown > ../despacho.md
```

O despacho requer responsável atribuído, preparação autorizada, início sob a autorização vigente e dependências aprovadas. O Markdown inclui o prompt para Codex e o pacote JSON com a tentativa, o hash da autorização, o método e as referências das entregas dependentes. O JSON pode ser recuperado pelo comando `despacho-atual`. Antes de compartilhar, examine escopo, perguntas e localizadores. Os pacotes omitem dados privados da decisão, mas a redação livre precisa de revisão humana para excluir dados sensíveis ou conteúdo restrito.

## Receber, revisar e retomar

O retorno JSON v1 usa os campos do exemplo abaixo. O operador guarda as evidências na mesma pasta do retorno com nomes simples. Use os SHA-256 efetivos dos arquivos e os localizadores exatos do despacho. Para um ensaio, mantenha `simulado: true`.

```json
{
  "schema": 1,
  "estudo": "ESTUDO-DEMO",
  "missao": "TAREFA-TEXTO",
  "tentativa": "ID_DA_TENTATIVA",
  "pacote_sha256": "SHA256_DO_DESPACHO",
  "autorizacao": "SHA256_DA_AUTORIZACAO",
  "resumo": "Descrição do produto efetivamente obtido",
  "limites": "Corpus fictício",
  "simulado": true,
  "evidencias": [
    {
      "arquivo": "relatorio.md",
      "sha256": "SHA256_DO_ARQUIVO",
      "proveniencia": "Descrição da origem e cobertura do artefato",
      "fontes": ["§§1–3 do cenário"]
    }
  ]
}
```

```bash
python missoes.py --banco "$BANCO" receber TAREFA-TEXTO --ator equipe \
  --pacote ../despacho.json --arquivo ../retorno.json
python missoes.py --banco "$BANCO" revisar TAREFA-TEXTO --ator revisor \
  --entrega ID_DA_ENTREGA --parecer 'Exame registrado'
python missoes.py --banco "$BANCO" devolver TAREFA-TEXTO --ator revisor \
  --entrega ID_DA_ENTREGA --parecer 'Delimitar a cobertura'
```

Depois da devolução, execute `despachar` novamente para criar outra tentativa. Use a saída de `receber` como referência da entrega. A etapa `aprovar` exige revisão por pessoa distinta do executor, decisão declarada e conferência dos bytes preservados. A importação apenas registra a entrega. O SQLite guarda o JSON original e as evidências verificadas. O operador pode recuperar bytes com `anexo SHA256 DESTINO` fora do acervo. `historico` e `verificar` mantêm a rastreabilidade, inclusive das tentativas devolvidas. A aprovação de entrega permanece administrativa. Checkpoints e mérito exegético são avaliados conforme o método.

## Migração explícita do método

Se o corpo oficial mudou, consulte o [procedimento de migração](../metodo/fundamentacao/MIGRACAO-RC1.md). Avalie quais conclusões e dependências são afetadas antes de enviar `estudo-migrar ESTUDO-ID --ator operador --arquivo migracao.json`. Use o contrato abaixo com o hash exato da preparação atual e o commit novo confirmado na `main`.

```json
{
  "schema": 1,
  "sha256": "HASH_DA_PREPARACAO_ATUAL",
  "metodo": "COMMIT_DA_MAIN_ATUAL",
  "motivo": "Mudança examinada conforme o procedimento vigente",
  "impactos": {
    "TAREFA-TEXTO": {"decisao": "preservar", "motivo": "Resultado permanece válido"},
    "TAREFA-REVISAO": {"decisao": "retomar", "motivo": "Reconfirmar perguntas e fontes"}
  }
}
```

Informe impacto de cada missão vinculada. Para entregas registradas, use `preservar` ou `revisar-em-sucessora`. Mantenha a evidência original e abra sucessora com o novo método quando a revisão exigir. Uma entrega marcada para revisão em sucessora permanece no histórico e deixa de liberar dependências novas. Substitua a missão dependente quando precisar alterar suas dependências. Para pendentes, use `retomar` ou `substituir`. A migração preserva IDs e decisões anteriores, invalida a autorização e suspende as tentativas abertas. Envie a preparação atualizada ao pesquisador e registre nova autorização antes de iniciar a retomada. Revise as dependências que mudaram e a pertinência dos resultados anteriores.

## Custódia e transporte entre ambientes

Use um operador custodiante de cada vez e um banco mestre fora do acervo, em diretório com acesso restrito. Ao transferir a custódia, encerre as atividades de escrita, execute `verificar` e gere uma cópia consistente com `custodia CAMINHO`. Guarde o manifesto de handoff exibido, com o total de eventos, o último ID e o SHA-256. Transporte o banco por um canal privado. A sessão que entrega a custódia arquiva o banco anterior em modo de leitura e cessa a escrita. Leve o manifesto por canal verificável e confirme o marco antes de operar.

```bash
python missoes.py --banco "$BANCO" custodia ../handoff.sqlite3
python missoes.py --banco ../mestre-novo.sqlite3 custodia-restaurar ../handoff.sqlite3 \
  --sha256 SHA256_DA_COPIA --eventos TOTAL --ultimo-evento ID_DO_ULTIMO_EVENTO
python missoes.py --banco ../mestre-novo.sqlite3 verificar
```

A restauração exige destino livre e confere hash, marco, eventos e anexos. Ela não mescla históricos concorrentes nem sobrescreve o mestre. Se houver duas cópias divergentes, suspenda a escrita e confronte os históricos com o custodiante antes de escolher a sequência válida. O banco e suas cópias são privados e ficam fora do manifesto do acervo. O replay e os hashes verificam consistência e transporte. A custódia, a autoria da decisão e a proteção contra adulteração arbitrária dependem de controles humanos e do ambiente. O CLI não bloqueia atividades feitas fora dele.

## Separação de ensaio e produção

Fixe `--modo ensaio` em preparações fictícias e use `simulado: true` nos retornos desse modo. Em produção, use `--modo producao` e retornos com `simulado: false`. Estudos legados são tratados como produção. O modo fica fixado na preparação e aparece no despacho. Aprovações de ensaio servem à continuidade do próprio ensaio. A produção recusa dependências diretas ou transitivas de ensaio, inclusive retornos antigos marcados como simulados.

No despacho, na recuperação do despacho e na importação de retorno, o CLI reconfere o original e os anexos das dependências aprovadas. Entregas diretas novas também guardam o arquivo original. Para dependências legadas sem arquivo custodiado, recupere o trabalho por revisão documentada em missão sucessora, com evidência preservada antes de aprovar a entrega.

Para uma autorização legada sem original custodiado, obtenha do pesquisador a revogação expressa da autorização anterior, reapresente a nova revisão e registre a nova decisão e seu arquivo original antes da retomada. O relatório e o histórico conservam a decisão anterior. Use apenas mensagens efetivamente recebidas.

A referência vigente confere também os bytes do guia científico oficial. Se apenas o guia mudou, compare as seções pertinentes e registre a avaliação no motivo e nos impactos de `estudo-migrar`. Preserve resultados válidos, encaminhe os dependentes afetados à revisão e reapresente as perguntas para nova autorização. Esse controle documental não atribui ao guia autoridade normativa concorrente.

A visibilidade pública do GitHub foi confirmada na revisão. Publique somente os exemplos fictícios e a documentação autorizada. Mantenha decisões, fontes restritas e bancos sob custódia privada.
