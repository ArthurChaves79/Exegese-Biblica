# Evidência de execução sintética — EXE-ENG-005

Saídas selecionadas do CLI no cenário de `RevisaoPlanoTest`. Diário de teste isolado. Nesta demonstração, nenhuma decisão de autorização foi registrada.

| Operação | Resultado observado |
| --- | --- |
| Conferir fixture antes da reconciliação | `{"missoes": 3, "eventos": 5}` |
| IDs de missão preservados | `["PILOTO-DISCRIMINACAO", "PILOTO-EVIDENCIA", "PILOTO-VAL"]` |
| Perguntas do plano anterior na missão de discriminação | `["P02"]` |
| Manifesto anterior da revisão 2, com a nova pergunta na preparação | `{"schema": 1, "estudo": "ESTUDO-TESTE", "revisao": 2, "preparacao_sha256": "c6ec2b21ffd3b4f75f37f900e9690cb5b933b480b4731c88716310a531ae9a58", "plano_sha256": "265168d3a73244e909663444b764b5bf6476f03d26c2879e8030314d33fbfd2f", "estado": "aguardando-decisao", "detalhe": null, "revisao_autorizada": null, "preparacao_autorizada_sha256": null}` |
| Revisar o plano com a nova pergunta | `{"schema": 1, "estudo": "ESTUDO-TESTE", "revisao": 3, "preparacao_sha256": "1fa799ae8128837e29610ab315e086b1042bc6e120f81b0fd379e494651e0742", "plano_sha256": "eb74a28026f80349b6ebfaa63b1821a985ef0e9d3d8018c828bf11124d0d4648", "estado": "sem-vinculo", "detalhe": null, "revisao_autorizada": null, "preparacao_autorizada_sha256": null}` |
| Tentar despachar após apresentar a nova revisão | `ERRO: Análise bloqueada. Falta autorização expressa vigente.` (saída 1) |
| Restaurar em arquivo separado e conferir o mesmo plano | `{"missoes": 3, "eventos": 7}` |

A mesma fixture sustenta os testes de regressão em `tests/test_revisao_plano.py`. O teste de autorização usa somente provas identificadas como fictícias.
