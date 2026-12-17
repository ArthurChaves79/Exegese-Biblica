# Painel único de implantação — LAB-REV-001
Versão 0.8 — 17/12/2026, ciclo 023. Experimental, não normativo. Base main a09c0872429f1926acf7a96ca4154c569f17af67; base REV 1dc05b97d68d45ae04bfd1c6424e19ba94b94424. O commit de publicação é o histórico Git deste arquivo. Mandato original intacto. [Diário](LAB-REV-001-diario.md).
## Inventário vigente
METODO blob 1ed60f248b6b0986325c4938f994930ab4da50f3; AGENTS aee2d34b30621e25d102977f1c27287a71148a2c; GUIA 0768ee1eb744cd3dc979cbf3d24f43e34a76241c (registro HCM).
| Família | IDs e função |
|---|---|
| EXE | 01 delimitação; 01B macroestrutura; 02 crítica textual; 03 tradução; 04 sintaxe; 05 discurso; 06 léxico; 07 estrutura; 08 contexto; 08B comentário; 08C conferência verso a verso |
| EXE | 09 cânon; 09B cosmovisão; 10 história da interpretação; 10B controvérsias; 11 síntese; 11B/C trajetórias; 12 teologia bíblica; 12B integração temática; 13 sistemática; 13B antropologia/ética; 14 aplicação; 15A acervo; 15B entrega |
| VAL | 01 morfossintaxe; 02 léxico; 03 variantes; 04 debates; 05 literatura; 06 conexões |
| CTL | 02 curadoria; 03 preservação externa; controle de deriva e checkpoints transversais. CTL01 aparece em registros históricos, não como cabeçalho autônomo vigente; conferir mapeamento operacional antes de declarar divergência. |
Matriz histórica LAB-MATRIZ-EXE.md na HERM a505f99dd66a7e9a38636022a27ef2a6d8d782b1 usa base anterior dd63947d9aafd9d9c04e801f78dfd832572c3211; não é norma concorrente. Plano mestre e transferência localizados nessa branch, confronto granular pendente. Não presumir divergência substantiva pela diferença de versão.
## Estado remoto e dependências
PR #13 FEE corretiva integrada 05/12; #2/4/6/8/11 engenharia integradas; #1 HERM aberta em rascunho. Nenhuma PR REV identificada. FEE homologação main metodo/historico/HOMOLOGACAO-FEE-RC1-A-2026-12-04.md blob bbd0a8e19df761a5db9023df51667af83acd15ee: cinco inserções auxiliares, ressalvas e migração operacional não certificada. HCM f6bb0ca27c8933ea5c4e0314562d48554c7fef41 README blob fffab6799c58f2d93b1e0407b9ae7fc8285ad039, pesquisa não normativa. HERM estado blob 00ee8d1eadd92968aa24c87b2a4e8f26c542f5aa. FEE matriz histórica 153 registros: link no registro de homologação; reconciliação individual pendente, não reabrir itens homologados automaticamente.
## Matriz de candidaturas REV e famílias históricas
Estados: proposta, testada, incorporável, rejeitada, arquivada. Estado de implantação separado. Custos qualitativos estimados (B baixo, M médio, A alto), não medidos. Ciclos remetem ao diário com SHAs e limites.
| ID/origem | Evidência e destino | Estado | Dependência/custo | Decisão |
|---|---|---|---|---|
| AEUC HERM | C1–2, três casos, EXE05/11 | arquivada | falha específica/M | sem ganho exclusivo; auxiliar disponível |
| C6 centros nervosos / REV-MT17-01 | C3–4, A/B 370/369 palavras, EXE11/14/15B | testada | manuscrito/B | sem ganho exclusivo; não impor ficha |
| HCM | C5, Mt15/Mc7 fontes desiguais, EXE06/08/09/11/12 | proposta | corpus igual/M | manter pesquisa existente; não duplicar |
| F5/F9/E6 V1/V2 | C6–8, 1Jo F02, EXE15B/VAL | proposta | isolamento/M | teste pré-registrado não executado; opção operacional |
| UCM cobertura | C9–10, EXE02/06/08 | proposta | reconciliar escalas históricas/B | não recodificar UCM nem criar catálogo |
| Ciampa | C11, EXE02 | incorporável | edição/legenda/B | consulta auxiliar facultativa, não aparato atualizado |
| Gingrich/Gusso | C10, EXE06/04 | proposta | cobertura/OCR/B | triagem, não substituto especializado |
| F0 mapa de páginas | C12–14, §4/continuidade | proposta | cotejo visual/M | opcional, sem página inventada |
| F2/E4 fichas por perguntas | C12, §3–4/EXE06/11 | proposta | vínculos existentes/B | adaptar sem matriz cartesiana |
| F3 matriz de alternativas | C12, §3/EXE10B | incorporável | alternativas reais/B | uso facultativo já permitido |
| Recortes múltiplos | C13–14, BDAG real, JS 6/6 | testada | Python e compatibilidade/M | candidato engenharia, não implantação |
| F8 guia derivado | C3–4, EXE14/15B | testada | base identificada/B | preservar limites; sem eficácia pedagógica demonstrada |
| C10 exposição cristocêntrica | C15, Mt17 §3.1, EXE09/12/14/15B | incorporável | finalidade ministerial/B | estudo intermediário facultativo, não novo EXE |
| Regras rígidas protocolo | C12/15, §1/3/4 | rejeitada | nenhuma/B | sem extensão fixa, escolha forçada, veto confessional, centro imposto, supressão de limites ou condição caída/união universal |
| H01–03 / ONT001–009 | C19, fundamentos/EXE05/09/11/12/13 | arquivada | problema discriminante/M | sem novo patch; teoria aberta, patrimônio preservado |
| DOO001–007/H05 | matriz HERM C67, EXE06/07/08/09B/11/13B/14 | arquivada | problema discriminante/B | controles já vigentes; não checklist modal |
| VTI001–008/PE01–04 | matriz HERM C67, fundamentos/VAL04–05 | arquivada | problema discriminante/B | controles já vigentes; sem falácia genética |
| PLA001–002 | matriz HERM C67, §3/VAL | arquivada | problema discriminante/B | controles já vigentes; sem quantificação arbitrária |
| LEW001–010/MORI PL01–04 | matriz HERM C67, EXE01B/05/07/08B/11/14/15B | proposta | cotejo RC1/B | particularidade narrativa |
| FRA001–005 | matriz HERM C67, fundamentos/EXE08/09B/12/13B/14 | arquivada | problema discriminante/B | controles já vigentes; perspectivas não módulos |
| VAN001–008/OSB001–006 | matriz HERM, EXE04/05/06/07/09/11/14 | proposta | fontes seletivas/M | intenção pública, sentido/referência |
| GRK001–007/SEM001–004 | C9, EXE02–07 | proposta | cobertura desigual/M | instrumentos seletivos, sem leitura integral presumida |
| MORI EXP001–004 | C1, matriz HERM | arquivada | problema novo/M | ganhos editoriais, sem exclusividade |
| FEE-RC1-A | homologação 04/12, PR13 | incorporável | migração ambiente/M | já integrado; não reapresentar cinco inserções |
| FEE M01/P06, M06/P09, 18F | C18/20, EXE10/14/15B/03 | arquivada | falha concreta/M | sem novo requisito; reservas históricas preservadas |
| FEE 19A/D, 13F e demais reservas | C18, homologação 04/12 | proposta | fontes/M | fora do pacote mínimo até problema concreto |
| EXE-ENG001–005 | PR2/4/6/8/11, docs/AUDITORIA-EXE-ENG-00*.md | incorporável | ambiente/M | já integrados; testes não reexecutados nesta rodada |
Matriz inicial por famílias; não certifica inventário individual de todas as 153 entradas FEE nem todos os UCM. Desdobrar somente itens ainda decisórios, preservando referência ao inventário histórico.
## Estudos e infraestrutura
Mt17: C2–4, lacuna de vigência EXE03/EXE11; guia histórico recuperado em C21 FEE, não reaberto em REV; hipótese de transferência não comprovada; ensaio nulo exploratório. 1Jo branch c3422ab6c55e5238676cbc03704f95b748a0849f: C6–8, perda relativa de ênfase R36 e discrepância grega R36/R03; errata futura sem alterar estudo. Hb2 e Dt8: C5–7, originais inequívocos não recuperados, bloqueio local; Dt29 não substitui Dt8.
Acervo: README main blob 0e0b98e1646c6920f1252725c210154e1cde8102, Python 3.10+/SQLite FTS5 reconstruível; exegese.py, continuidade.py, missoes.py, preparacao.py, orquestracao.py, tests, docs/MISSOES.md, ORQUESTRACAO.md, CONTINUIDADE-DOCUMENTAL.md localizados. C13–14: 81 registros, contrato continuidade/2, sem teste Python novo. RAG vetorial, interface de acompanhamento, banco operacional e sincronização Logos/OneDrive não verificados; não pressupor implantação. Original protocolo externo hash c49286732a4dca78c7a41a85442082a9d2408a3bc1323aef6841bc72907c48b6 conforme C12/15, não custodiado na branch nem reaberto nesta rodada.
## Fechamento e fila
WIP 1: painel e reconciliação histórica. Próximo: delimitar ajuste de rastreabilidade documental e recortes múltiplos; conferir candidaturas auxiliares restantes frente RC1. Plano mestre, transferência, FEE e H01 já tratados nos ciclos 017–020. Não repetir AEUC ou retrospectiva sem evidência nova. Pacote agrupado ainda não pronto: falta reconciliação granular remanescente, delimitação de patch mínimo e testes reais de integração se houver patch. Bloqueios locais Hb2/Dt8, isolamento V1/V2 e ambiente Python; não bloqueiam consolidação. Sem pedido de homologação agora. Nenhuma alteração normativa, main, FEE ou estudo.

## Reconciliação histórica — v0.2, ciclo 017
Plano mestre blob 4d713b3518382430daf0e362dad8a00f7f028a70 e transferência blob 2342b228f9d3aabd4f300a7178ebc69d3555dd73, HERM a505f99dd66a7e9a38636022a27ef2a6d8d782b1, relidos. Plano P01–08 é carteira de pesquisa, não etapas EXE; rotação histórica não substitui prioridade REV. Transferência C069 exige snapshot, deltas, regressão, aprovação e migração; RC1 e FEE já publicados, não repetir transferência integral. Matriz EXE blob 42bc32eb6e19fa01a66c0bf258eb9fbf19ef9a61: cinco guias históricos, 66 UCM até C090; preservar como patrimônio, não cinco novos módulos. Guia vigente blob 0768ee1eb744cd3dc979cbf3d24f43e34a76241c. Divergência de estado: plano C065/066 e matriz C090 precedem homologação RC1/FEE; não tratar candidatos históricos como pendências normativas automáticas. CTL01 continua sem equivalência autônoma demonstrada.
FEE: [matriz original C14](https://github.com/ArthurChaves79/Exegese-Biblica/blob/acf33c957b187fd0030d2386e2fbc8db06d61c88/metodo/propostas/LAB-HERM-FEE-001-CICLO-14.md), blob ef0050847b8ee0d8ef6e95015515855659325a0b, 153 linhas de registros, 153 IDs únicos; 49 marcados E* (reserva), 16 D (exemplo), sobreposição permitida. Contagem por família: P07=18, P01=40, P03=20, P02=28, P04=16, P05=19, P06=9, P09=7, P08=3. Classificação histórica B/C não é homologação. Inventário granular recuperado por referência imutável, não duplicado; ainda não cotejados todos os registros de origem. Decisão por família, provisória, custo qualitativo:
| Família | Destino | Estado REV / decisão | Dependência/custo |
|---|---|---|---|
| P01 gênero | EXE01B/05/07/11 | incorporável: exemplo de nove gêneros já integrado; não universalizar | reservas E*, B |
| P02 normatividade | EXE09/12/14 | incorporável: Dt25/1Co9 já integrado; demais controvérsias abertas | 06/13E focais, M |
| P03 inferência | EXE08/10B/VAL06 | incorporável: suspensão genética Mt17 já integrada; sem nova norma | P1 indisponível, M |
| P04 cânon | EXE09/11/12/12B | proposta: exemplo existente, H01 contraditório; não reapresentar P04 como novidade | H01, M |
| P05 causalidade | EXE09B/13B/14 | incorporável: exemplo Ef4/Jó/Sl88 integrado; demais reservas abertas | 19A/D, M |
| P06 bibliografia | EXE10/10B/VAL05/CTL03 | proposta: M01/P06 reservado; não duplicar catálogo | continuidade, M |
| P07 epistemologia | fundamentos/Guia1/4 | arquivada para nova alteração: bibliografia preservada, controvérsias não resolvidas | reabrir por problema, B |
| P08 tradução | EXE02–04/VAL01/03 | proposta: exemplo escopo/aspecto Ef4 integrado, delta 18F pendente | texto/aparato, M |
| P09 pedagogia | EXE14/15B | proposta: M06/P09 reservado, sem eficácia certificada | finalidade ministerial, M |
Não cancelar testes C14; não inferir que todos os IDs de família incorporável foram homologados. Cinco inserções apenas conforme homologação 04/12. Próximo: cotejar C20/21 e reservas específicas, depois H01. WIP 1.

## Reconciliação FEE — v0.3, ciclo 018
C20 blob 5ac21785f952829c220ba9503962103aaea86fdf e C21 blob 069aab6b080e80ac5557944fe5cfc72b73c36798 relidos pelos commits imutáveis da homologação. Guia main blob 0768ee1eb744cd3dc979cbf3d24f43e34a76241c consultado. Decisões REV sobre novas alterações, sem cancelar reservas históricas:
| Minuta/reserva | Evidência e módulo | Estado / decisão | Dependência/custo |
|---|---|---|---|
| M01/P06 | C21 §P06; EXE10/VAL05 já exigem contribuição e limites | arquivada para novo formulário; reabrir se falha concreta de rastreio | comparação controlada ausente/M |
| M02/18F | C20 M02; C21 parecer; EXE02–04 | proposta: delta tradução inicial/final, avaliar com registros existentes antes de patch | texto/aparato/M |
| M03 | C21 parecer; EXE01B/05/07/11 | incorporável já integrado, sem novo patch | colação por gênero não certificada/B |
| M04 | C21 parecer; EXE09/12/VAL06 | incorporável já integrado; H01 separado | contraditório H01/M |
| M05 | C21 parecer; EXE13B | incorporável já integrado; 19A/D permanecem abertas | análise causal/sintática/M |
| M06/P02 | C21 parecer; EXE14 | incorporável já integrado, sem resolver renovação explícita/equidade | questão específica/M |
| M06/P09 | C21 §P09: guia Mt17 recuperado em 04/12, comparação documental com EXE12 | arquivada para novo requisito; eficácia incremental não demonstrada | acesso atual ao guia e ensaio com grupo/M |
| 19E–G, 06/13E, 13F | C20 pendências, C21 encerramento | proposta histórica preservada, fora do pacote mínimo até problema concreto | fontes/colação/M |
Correção de alcance: guia indutivo Mt17 não recuperado nos ciclos REV anteriores, mas C21 documenta recuperação histórica de Estudo_Indutivo_Mateus_17_PG.docx, versão1, pp1–3, em biblioteca; não reaberto neste ciclo. Não inferir inexistência nem certificar perda ministerial. P1 indisponível é outro objeto. C21 não demonstra eficácia pedagógica ou ganho semântico exclusivo. M01/P09 arquivamento operacional REV não revoga reserva FEE. Próximo: contraditório H01; 18F permanece candidato focal, não abrir frente paralela. WIP 1.

## Contraditório H01–03 — v0.4, ciclo 019
Base HERM a505f99dd66a7e9a38636022a27ef2a6d8d782b1. MORI-BASE001 d2c63c1a8c7cc2c16d6882f6ff599ace693d0c01; REV001 c367e8f0909b3db686bde38fb1eff0da1f172a33; VAL003 68c07a88690c5dbea837f580303d381ca796cbef; VAL004 37657d0b3aebd3b12046c35a612f8367fe96971b; PLA001 ed018e712699284f296fac5a086b49e66bf14e79; GUIA EXE09-12 f0183c7b246a5b7b1f6ca18c2aa9664e4d469e81. Confronto documental, não nova exegese ou consulta primária. 
| Objeção | Resultado e limite |
|---|---|
| Plantinga: possibilidade de ensino divino distinto da intenção humana (PLA001, cap12 II, consulta histórica seletiva) | H01 não exclui possibilidade; Kd>Kh não implica Cd=Ch nem Cd≠Ch. Não refutação de Plantinga; teoria positiva de identidade ainda indeterminada. |
| Jo11.49–52: profecia e cálculo político | VAL003 distingue conteúdo especificado, força, finalidade e voz. Refuta generalização de identidade exaustiva entre todos os agentes, não H01 restrita à composição. Não prova identidade dentro da composição. |
| Os11.1/Mt2.15: Israel e Jesus | VAL004 distingue dois atos, mudança de referente e cumprimento afirmado. H01 compatível, insuficiente para explicar mecanismo; H02 requer nexo demonstrado, H03 distingue autoridade da afirmação e reconstrução. Tipologia preferencial no registro, não adjudicação definitiva. |
| 1Pe1/Dn12 | REV001 registra apoio à limitação cognitiva, não prova igualdade de conteúdo; não contar como confirmações independentes. |
| Finitude em Bavinck | ONT002/005–009: conhecimento verdadeiro não exaustivo é fundamento compatível, não dedução suficiente de teoria da inspiração. |
RC1 §1, EXE09 e Guia vigente (blob 0768ee1eb744cd3dc979cbf3d24f43e34a76241c, parágrafos MORI-REV001 e VAN007) já contêm as distinções e os dois casos. Estado REV: H01–03 arquivadas **para novo patch**, preservadas como hipóteses teóricas abertas e controles já incorporados; ONT001–009 preservadas como patrimônio, não homologação integral. Custo de nova matriz M, ganho exclusivo não demonstrado; não executar A/B redundante sem falha específica. Reabrir se nexo controverso não adjudicável pelos controles atuais ou evidência primária discriminar teorias. Próximo: reserva 18F, rastreabilidade da tradução inicial/final em Mt17, antes de delimitar pacote mínimo. WIP1.

## Reserva 18F — v0.5, ciclo 020
Auditoria retrospectiva documental Mt17, main a09c0872429f1926acf7a96ca4154c569f17af67. EXE-03-recuperado.txt blob 2f07ef7fc5d1b413dc83d0aea707e294e99b6ccb, linhas 19/25/66–68/122/152–156; conferência blob 6a57c3dea49d3a60074684421fb01203360f5f10; EXE-02-03-texto-traducao.md 33b7e7fa2c520e40b37e86315df48713ae0ee937; tradução revisada 8a7af4b71432ba885e9376316dafb64dfc3861c6; decisões 39613eb653b57baa62443d28984d12e512343678 D34/D46; perguntas P18/P21/P33; manuscrito 72b1603b7af76c274a308c2f2e0d6a88ea8cf315 linhas 100/106/120/126–130; entrega final Markdown f65ea8edc2cbbd15375d39ab780cc2badb0e1bf6 linhas 107–111/171/175/213/245. 
| Local | Literal inicial / trabalho histórico / final | Razão recuperada |
|---|---|---|
|17 διεστραμμένη| pervertida / perversa / perversa | EXE03 linhas66–68: equivalência idiomática, evitar estreitamento contemporâneo |
|17 δέ| trabalho histórico sem porém / final com porém | D46 e relatório 28/10: explicitar transição, sem oposição absoluta |
|18 ὥρα| hora / momento / hora | D46: conservar expressão temporal, sem inferir duração de sessenta minutos ou instantaneidade pelo aoristo |
Tradução atual propagada ao manuscrito e entrega Markdown. Catálogo: TRADUCAO-ATUAL depende TEXTO-20261028/LING-20261028; TEXTO depende TRADUCAO03; manuscrito depende diretamente TRADUCAO03 e TEXTO, mas não TRADUCAO-ATUAL: lacuna de vínculo direto, não prova de tradução divergente. RC1 EXE03/08C e regra de revisão já exigem justificativa e propagação. Estado 18F: arquivada para novo requisito normativo; reabrir se alteração substantiva sem motivo rastreável. Custo B; eventual ajuste de dependência candidato de engenharia, não alterar cadastro agora. Não autentica consultas históricas de versões, não compara DOCX, não executa Python nem certifica todos os estudos. Próximo: reconciliar candidaturas remanescentes do painel com controles RC1, distinguir auxiliares facultativos de patches necessários, antes de proposta agrupada. WIP1.

## Reconciliação da matriz corrente — v0.6, ciclo 021
Atualizadas as linhas H01–03/ONT e reservas FEE conforme decisões documentadas C18–20; corrigida a descrição do guia Mt17 e a fila superada. Nenhuma nova decisão teórica: arquivamento diz respeito a novo requisito, não à revogação de reservas ou patrimônio. Histórico v0.2–0.5 preservado. Norma main blob 1ed60f248b6b0986325c4938f994930ab4da50f3 e Guia 0768ee1eb744cd3dc979cbf3d24f43e34a76241c conferidos. Candidaturas DOO/VTI/PLA/LEW/FRA/VAN/OSB/GRK/SEM ainda requerem cotejo dirigido, sem presumir homologação individual. Próximo: delimitar ajuste de engenharia de rastreabilidade (dependência direta e recortes múltiplos), com critérios de regressão e ambiente real; não alterar estudos. WIP1. Nenhum teste de software novo.


## Engenharia mínima — ciclo 022
Cadastro localizado na raiz documentos.json, blob a4ba0c6948457ddcfceb3946d332f0e2875a72c8, após 404 nos caminhos do estudo. Código continuidade.py blob 35c3585b1baf2e4e83805af94c0001e425bbe37b, linhas 279–303, 344–460: segundo recorte do mesmo ID é explicitamente rejeitado, não sobrescrito. Limitação de representação, não falha silenciosa. Fecho reverso de TRADUCAO-ATUAL calculado em JS sobre cadastro real: somente o próprio ID, sem manuscrito MT1714-21-MANUSCRITO. Lacuna de propagação cadastral, não divergência textual.
Missão delimitada para engenharia existente/Codex, não despachada: fixar baseline, rodar suite Python antes/depois; reproduzir rejeição dos recortes BDAG-COMPLEMENTO linhas 3 e 41 em plano válido. A: comparar intervalo amplo/pacotes separados com extensão opt-in versionada que preserve continuidade/2 e pacotes legados, chave de recorte distinta do ID documental, referências inequívocas e fecho por documento. Testar duplicata, intervalo inválido, colisão científica, hash, revisão vigente, escopo, diário e autorização false. Não alterar semântica v2 nem acrescentar paginação ou RAG. B: em fixture isolada, acrescentar dependência direta TRADUCAO-ATUAL ao manuscrito, demonstrar impacto antes/depois, ausência de ciclo e de efeitos alheios; não alterar estudo homologado. Registrar comandos, versão Python, saídas, diff e SHAs; suite integral e casos negativos. A testada apenas em JS histórico; B proposta com lacuna de grafo demonstrada. Arquivar A se alternativa sem patch suficiente. Custos M/B estimados. Nenhum teste Python ou patch nesta rodada. Próximo: cotejo dirigido das famílias auxiliares restantes enquanto execução Python pendente. WIP1; sem homologação.


## Cotejo auxiliar dirigido — ciclo 023
Guia vigente main blob 0768ee1eb744cd3dc979cbf3d24f43e34a76241c, linhas 18,27,30,33–42,51,138–161; RC1 blob 1ed60f248b6b0986325c4938f994930ab4da50f3, §1 e EXE09B/10B/13B/14, VAL04–05. Cotejo documental de quatro famílias, não revisão primária nem ensaio de eficácia.
| Família | Controle existente e decisão REV | Limite/reabertura |
|---|---|---|
| DOO001–007/H05 | Guia 30,51,138–149 e RC1 §1/13B distinguem sentido ontológico/semântico, estrutura/direção, modalidade pística e fé salvífica; arquivar novo requisito | reabrir diante de redução demonstrada não corrigível pelos controles; controvérsia ontológica não adjudicada |
| VTI001–008/PE01–04 | Guia 33–42 e RC1 §1/10B distinguem antítese, graça comum, validade local e fundamentação, necessidade ontológica e suficiência demonstrativa; arquivar novo requisito | reabrir se inferência específica escapar aos controles; controvérsias históricas abertas |
| PLA001–002 | Guia 27–30 e RC1 §1/VAL distinguem garantia da fé e inferência especializada, objeção à sustentação e falsidade; arquivar novo requisito | não adjudica warrant ou crítica de 1958; reabrir por objeção discriminante |
| FRA001–005 | Guia 152–161 e RC1 §1/13B/14 já distinguem perspectivas relacionais, modalidades e aplicação; arquivar novo requisito | não impor simetria nem três etapas; reabrir por perda demonstrada |
Custo B estimado; ganho normativo incremental não identificado no cotejo, não resultado nulo experimental. Arquivamento somente para novo patch REV; patrimônio e hipóteses preservados. Próximo LEW/VAN/OSB e instrumentos GRK/SEM, sem reabrir quatro famílias sem evidência nova. Engenharia C22 permanece pendente de execução real. WIP1.
