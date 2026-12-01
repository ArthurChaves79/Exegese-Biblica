# Preparação interativa e autorização da investigação

Use o [método homologado](../metodo/METODO.md) e a [continuidade operacional](../AGENTS.md). A preparação registra leitura exploratória, delimitação provisória, contexto, progressão, evidências, lacunas e uma hipótese revisável da orientação comunicativa. A investigação substantiva começa após decisão expressa do pesquisador. Os checkpoints previstos no método continuam aplicáveis. Uma aprovação registra o escopo aceito para investigar. Ela não marca EXE-11 concluído nem confere mérito exegético a uma hipótese.

## Do iPad ou ChatGPT à operação no clone

1. O operador confere a `main` do repositório oficial, lê a continuidade e recolhe apenas referências e sínteses autorizadas para circulação. Em estudo existente, retome o mesmo ID e consulte README, continuidade, estado, perguntas, decisões, cadastro e manuscrito. Para Mateus, use `MT1714-21 --estado ESTADO`. O controle guarda ID e hash do estado anterior e apresenta sua etapa. Preserve a referência do estado anterior em `pericope` e refine `delimitacao` quando pertinente. Use os IDs das perguntas existentes e conserve as versões no acervo. O operador escolhe quais observações e resultados pertinentes registrar no pacote.
2. O pesquisador recebe o Markdown com perguntas, hipótese, fontes, respostas preliminares, pendências e dependências. Pode comentar em linguagem comum, por exemplo, “Edite P01 para perguntar como a forma do convite orienta a resposta. Priorize como Decisiva, pois pode afetar a leitura central. Inclua uma pergunta sobre a objeção à hipótese.” O operador aplica as alterações ao JSON e apresenta a nova versão completa. Preserve objeções defensáveis, IDs e justificativas. Registre conflitos e razões de prioridade. Use `desativada` e documente o motivo para retirar uma pergunta do escopo. Prioridade da pergunta e confiança na resposta são avaliações diferentes.
3. O pesquisador lê o pacote final e envia uma declaração expressa que identifique a revisão e o SHA-256 mostrados. Pode fazê-lo no iPad, no mesmo registro onde recebeu o Markdown. A linha abaixo ilustra a forma, com dados fictícios. Para iniciar a investigação real, o próprio pesquisador deve confirmar a declaração com o identificador exato do pacote real.

   ```text
   AUTORIZO O INÍCIO OU A RETOMADA | Pesquisador Fictício | ESTUDO-DEMO | revisão 2 | SHA-256 HASH_REAL_DO_PACOTE | PLANO SHA-256 HASH_REAL_DO_PLANO
   ```

4. O operador confere a autoria declarada e a origem da mensagem. Guarda a evidência recebida em UTF-8 e fornece seu localizador. O programa exige a linha de declaração no arquivo e registra o hash dos bytes conferidos, o pesquisador declarado, o operador e a data UTC. Uma resposta `continue`, silêncio ou confirmação do agente não autoriza início. Para pedir ajustes, a linha começa com `SOLICITO AJUSTES ANTES DA AUTORIZAÇÃO`, com os mesmos campos. O operador envia nova versão para revisão após os ajustes.

O Markdown e o JSON são transferidos manualmente. O pesquisador pode revisar e decidir sem usar terminal. O programa não envia arquivos ou mensagens, não acessa o chat e não sincroniza interfaces. A checagem de autoria depende do operador. Mantenha banco, decisões e evidências sob custódia com acesso restrito e faça backup separado conforme o [controle de missões](MISSOES.md).

## Comandos e formatos

Consulte também a [orquestração](ORQUESTRACAO.md) para despachos, migração e decisões sem perguntas próprias. Em um clone com remoto `origin` apontando para o GitHub oficial, atualize `origin/main` antes da preparação, da decisão e da execução. A criação exige o commit da `main` consultada diretamente no GitHub oficial. Depois, a operação admite avanço da branch com os mesmos bytes de `METODO.md`. Se o corpo mudar, o programa bloqueia o escopo oficial anterior. Registre no acervo a revisão metodológica conforme a [migração vigente](../metodo/fundamentacao/MIGRACAO-RC1.md) e preserve o histórico operacional. Para fixar uma referência experimental existente no clone, forneça também `--experimental --localizador REF --evidencia caminho.txt`. A evidência precisa conter `AUTORIZO O USO EXPERIMENTAL | NOME_DO_PESQUISADOR | ID_DO_ESTUDO | COMMIT`. Essa decisão é específica para o método experimental, e a abertura da investigação continua sujeita à aprovação do pacote.

```bash
git fetch origin main
METODO=$(git rev-parse origin/main)
BANCO=../missoes.sqlite3

python missoes.py --banco "$BANCO" estudo-preparar ESTUDO-DEMO \
  --ator operador --pesquisador 'Pesquisador Fictício' --metodo "$METODO" \
  --arquivo docs/exemplos/preparacao-ficticia.json
python missoes.py --banco "$BANCO" estudo-exportar ESTUDO-DEMO > ../revisao.md
python missoes.py --banco "$BANCO" estudo-exportar ESTUDO-DEMO --formato json > ../revisao.json
```

O arquivo inicial contém apenas o pacote. Use o [exemplo fictício completo](exemplos/preparacao-ficticia.json) como referência de campos. A exportação JSON inclui `schema`, estudo, revisão, método, modalidade, estado-base, pacote e hash canônico. Na edição, mantenha os campos externos e o hash **da versão-base** e altere somente `pacote`. A importação valida chaves, tipos, enumerações e IDs. A primeira gravação concorrente muda a revisão. A segunda precisa obter o novo pacote e conciliar deliberadamente as propostas. O hash da nova versão aparece na saída. Exporte-a para o pesquisador.

```bash
python missoes.py --banco "$BANCO" estudo-editar ESTUDO-DEMO \
  --ator operador --arquivo ../revisao.json --natureza material \
  --motivo 'Registra o ajuste de redação e prioridade solicitado'
python missoes.py --banco "$BANCO" estudo-revisar ESTUDO-DEMO \
  --ator operador --sha256 HASH_DA_VERSAO_ATUAL --plano-sha256 HASH_REAL_DO_PLANO
```

Exporte o plano canônico com `plano-exportar` e apresente os dois hashes conforme a [revisão transacional de planos](REVISAO-DE-PLANOS.md). Depois de receber a decisão, o operador prepara o JSON de importação. Preencha revisão, hash, nome e localizador com os dados da autorização recebida. O arquivo da evidência é fornecido separadamente. Use um localizador verificável pelo custodiante.

```json
{
  "schema": 1,
  "estudo": "ESTUDO-DEMO",
  "pesquisador": "Pesquisador Fictício",
  "revisao": 2,
  "sha256": "HASH_REAL_DO_PACOTE",
  "plano_sha256": "HASH_REAL_DO_PLANO",
  "decisao": "autorizar",
  "localizador": "registro-autorizado/decisao"
}
```

```bash
python missoes.py --banco "$BANCO" estudo-decidir ESTUDO-DEMO \
  --ator operador --arquivo ../decisao.json --evidencia ../mensagem-recebida.txt

python missoes.py --banco "$BANCO" criar TAREFA-TEXTO \
  --ator operador --categoria analise --estudo ESTUDO-DEMO --pergunta P02 \
  --escopo 'Examinar a função provisória do contraste' --referencia 'Narrativa fictícia' \
  --metodo "$METODO"
python missoes.py --banco "$BANCO" atribuir TAREFA-TEXTO \
  --ator operador --perfil CODEX-EXE --responsavel equipe
python missoes.py --banco "$BANCO" iniciar TAREFA-TEXTO --ator equipe
```

Use `entregar`, `revisar` e `aprovar` conforme o controle de missões. A aceitação de um relatório ao final da missão é independente da autorização inicial de investigação. `estudos` lista estudos preparados. `estudo-exportar` em Markdown apresenta a situação atual e as dependências das missões. `historico` fornece a trilha interna, inclusive versões anteriores e provas registradas. `verificar` reaplica as transições do mesmo diário SQLite.

## Categorias e mudanças de escopo

| Categoria | Operação |
| --- | --- |
| `administrativa` | Fluxo de engenharia ou administração sem investigação vinculada. É o padrão dos comandos antigos compatíveis. Identificadores, referências reconhecidas de estudos e documentos do acervo de estudos exigem vínculo. |
| `exploratoria` | Planejamento e atribuição vinculados. Registre observações e perguntas por meio dos comandos de preparação. O programa não aceita `iniciar` e `entregar` nessa categoria. |
| `analise` | Vincule o estudo, o método fixado e ao menos um ID de pergunta ativo. Dependências podem ser adicionadas por `--dependencia` no cadastro da missão. Planejar e atribuir são permitidos durante a preparação. Início e entrega exigem autorização vigente, dependências aprovadas e responsável atribuído. A entrega também exige início registrado sob essa autorização. |

Antes do início, toda edição do pacote invalida a aprovação. Durante a execução, uma ampliação material retorna a preparação e exige nova decisão. Uma missão já iniciada volta a operar com `iniciar` após a nova autorização, desde que seus vínculos ainda sejam pertinentes. Entregas previamente registradas permanecem acessíveis. Quando o trabalho proposto mudar, use uma missão sucessora com escopo e perguntas atualizados.

Durante a execução, registre novas questões instrumentais e respostas preliminares com `estudo-editar --natureza refinamento`. Justifique o impacto dentro do escopo aceito. A validação restringe o refinamento a respostas, andamento, pendências e novas questões Relevantes ou Complementares. Alterações de prioridade, redação, desativação, perguntas decisivas novas ou mudança de contexto, escopo ou hipótese exigem revisão material. A coordenação decide se a mudança é substantiva. Questões ainda abertas não bloqueiam por si só uma missão autorizada.

Os comandos controlam operações registradas neste programa. A classificação declarada exige supervisão, sobretudo para trabalho externo ou descrito genericamente. O replay detecta transições e sequências inválidas, sem proteção criptográfica contra alterações arbitrárias do banco. O JSON de revisão e o Markdown omitem a identidade e o localizador privado da decisão. Antes de compartilhar, revise os campos de texto e referências, que devem conter somente sínteses e material autorizado. Nunca exporte `historico` como pacote público.
