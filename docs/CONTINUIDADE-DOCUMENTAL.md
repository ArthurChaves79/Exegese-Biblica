# Recuperação documental e handoff exegético

A consulta usa arquivos Git em um commit explícito, o cadastro existente e a mesma busca lexical FTS5 de `exegese.py`. O snapshot é temporário e read-only em relação ao acervo. O diário privado, quando informado, é lido na mesma transação que confere suas evidências custodiadas. O método, o guia e a migração têm hashes separados. A [operação do acervo](OPERACAO.md) e a [orquestração](ORQUESTRACAO.md) continuam responsáveis pelas revisões do corpus e pela execução autorizada.

## Recuperar

```bash
BASE=7e3417be4610940468fb42d4bb4fb94d55134b6a
python continuidade.py buscar --commit "$BASE" --tema mostarda --pergunta P37
python continuidade.py buscar --commit "$BASE" --passagem 'Mateus 17:14–20' --tipo fonte --fonte na28
python continuidade.py buscar --commit "$BASE" --dependencia PERGUNTAS
python continuidade.py laboratorio
python continuidade.py laboratorio --commit a505f99dd66a7e9a38636022a27ef2a6d8d782b1 --id UCM-GRK-006
```

- `--tema` usa a busca lexical FTS5 e conjunção de termos. Há até 30 resultados após os filtros. Uma linha só é fornecida para tema se a localização dos termos na mesma linha puder ser mostrada. O filtro de passagem encontra sobreposição no texto ou em metadados da fonte. Linhas ausentes indicam localização ao nível de arquivo.
- `--estudo` usa prefixo de caminho ou ID cadastrado. IDs `--pergunta` e `--exe` são localizadores documentais. Combine-os para reduzir ambiguidades, pois um ID de pergunta pode ser local ao estudo. `--fonte` pesquisa ID, caminho e referência. `--origem arquivo-logos` identifica a origem do arquivo de acervo.
- O normalizador cobre Mateus/Mt, Marcos/Mc, Deuteronômio/Dt e 1 Reis/1Rs com capítulo e versículo, ponto, dois-pontos ou vírgula e intervalo no mesmo capítulo. Formatos fora dessa gramática precisam de consulta lexical ou metadados. A ferramenta não infere equivalências semânticas, versões textuais, lemas ou relações entre idiomas.
- `--tipo` distingue norma, guia, patrimônio (`patrimonio`), fonte, manuscrito, decisões (`decisoes`), derivados e acervo. `--status` filtra o valor cadastral. Use `--historico` para incluir o patrimônio preservado e outros registros históricos. Um documento parcialmente superado indica revisão vigente e alcance registrado. A busca vazia significa ausência de resultado nesse recorte.
- `laboratorio` fornece os localizadores e hashes do plano, matriz e estado fixados em `a505f99dd66a7e9a38636022a27ef2a6d8d782b1`. Obtenha a branch de pesquisa no clone para dispor desse objeto. Referências dessa branch são patrimônio não normativo. Nenhuma menção no catálogo implica consulta primária.
- `impacto ID --de SHA_ANTERIOR --ate SHA_ATUAL` compara bytes, cadastro e metadados no versionamento. Lista apenas descendentes transitivos do item alterado. O operador confere a relevância e registra revisões necessárias segundo a [migração do método](../metodo/fundamentacao/MIGRACAO-RC1.md).

## Exportar e conferir a retomada

```bash
python continuidade.py exportar --commit "$BASE" \
  --plano docs/exemplos/continuidade-mt17.json > ../mt17-pacote.json
python continuidade.py exportar --commit "$BASE" \
  --plano docs/exemplos/continuidade-mt17.json --formato markdown > ../mt17-relatorio.md
python continuidade.py validar ../mt17-pacote.json --contra "$BASE"
```

Pacotes da versão 1 devem ser reexportados com o plano atualizado. O plano é uma seleção humana de IDs e linhas e de sínteses citadas. Use `confianca: null` quando o grau não tiver sido documentado para a entrada. Indique por escrito se a entrada é conclusão recuperada, alternativa, citação indireta ou proposta. Somente selecione conteúdo autorizado. O [piloto de Mateus](exemplos/continuidade-mt17.md) é documental, sem consulta ao diário privado. Para um dossiê operacional, forneça `--banco` tanto na exportação quanto na validação. O pacote inclui a fase, revisão, modo, questões com origem, prioridade e status, vínculos selecionados e estado das dependências. Uma questão sem vínculo escolhido aparece dessa forma.

**Contrato `continuidade/2`.** O JSON contém finalidade fixa `recuperacao-documental`, `autorizacao_de_execucao: false`, SHA do commit, plano, hashes institucionais, evidências selecionadas, fecho de dependências documentais, resumo opcional do diário e hash SHA-256 do JSON canônico (UTF-8, chaves ordenadas, separadores compactos, sem o campo `sha256`). Os registros de recuperação contêm ID, caminho, commit, recorte quando disponível, hashes e metadados declarados. O contrato não transporta bytes das fontes, excertos, transcrições ou autorizações. Dados de autoria, localizadores de decisões humanas e textos privados do diário ficam de fora. Revisar as sínteses e metadados livres antes de compartilhar.

Em outro ambiente, o custodiante restaura o banco conforme ENG003, obtém os commits Git necessários e valida o JSON com o mesmo banco restaurado. Use como `--contra` o commit atual conferido da fonte oficial. Quando omitido, usa-se o HEAD local. Arquivos não commitados ficam fora das duas versões. A validação recompõe as duas versões documentais com uma única fotografia transacional do diário, incluindo o marco e a conferência dos anexos. A fotografia representa o estado no momento da leitura. Compare novamente antes de operar se houver novas gravações. A validação compara fonte, metadados, dependências, método e guia. Perda de evidência custodiada ou mudança do diário invalida o handoff anterior. Após revisão pertinente, reexporte o pacote. A validação não grava no banco e o intercâmbio não sincroniza conversas automaticamente. A investigação e o despacho continuam usando as verificações de autorização e separação entre ensaio e produção da orquestração.

### Escopo e contribuições de pesquisa

No plano, `escopo` seleciona os IDs cadastrados de `estado.json` e `perguntas.md` do mesmo estudo, já incluídos no recorte de evidências. O ID precisa coincidir com o registrado no estado, a passagem precisa corresponder ao intervalo completo registrado e cada pergunta deve existir no recorte indicado. Com diário, a preparação também delimita a perícope e os IDs. Use `escopo: null` somente com diário e sem citar caderno de perguntas de outro escopo. A comparação normaliza aliases e separadores documentados. Sobreposição parcial de intervalos serve à busca, jamais à validação de escopo.

`contribuicoes` aceita recortes `{"id":"UCM-GRK-006","commit":"SHA_COMPLETO","linhas":[1,4]}`. O ID deve identificar um arquivo único em `metodo/propostas/` no commit indicado. São aceitos IDs LAB, HERM, UCM, VAL, MORI e EXP. Registre cada contribuição com seu próprio commit. Os itens podem ser citados pelas entradas do plano, com estatuto de patrimônio auxiliar. Nenhum merge da pesquisa é necessário. O campo `contribuicoes` do pacote registra caminho, linhas, SHA do arquivo, origem e limites de cobertura. Validação normal reabre cada commit fixado. Use `--pesquisa-contra SHA` para comparar também os recortes científicos com outra versão, sem trocar suas proveniências. Comparação positiva indica consistência documental, sem aferir o mérito de uma conclusão. O piloto diferencia redação citada, síntese do manuscrito e proposta ainda não executada.

## Interface de provedor

`ProvedorDocumental.buscar(commit, filtros)` devolve registros documentais com os mesmos campos da busca Git. Um futuro adaptador Ministério-RAG deve declarar versão, permissão, localizador, integridade, acesso efetivo e cobertura, e devolver ausência explícita quando não puder demonstrá-los. A preparação de pacotes utiliza o provedor versionado Git. A única implementação entregue é `ProvedorGit`. Nenhum serviço, credencial ou acesso a OneDrive e Logos é necessário.
