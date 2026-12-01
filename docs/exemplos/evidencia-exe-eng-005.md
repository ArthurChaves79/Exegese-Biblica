# Evidência de execução sintética — EXE-ENG-005

Saídas do CLI em diário temporário de teste. Nenhuma decisão de autorização foi registrada neste ensaio.

| Operação | Resultado observado |
| --- | --- |
| Revisão 2 com pergunta ativa ausente do plano | `{"schema": 1, "estudo": "ESTUDO-TESTE", "revisao": 2, "preparacao_sha256": "c364d365b36fecbae215350c3ba8587cae3fc6dce09e58d3dbc7bab9d22f9101", "plano_sha256": "922c02858b997b1fe0cff0673d853101b288be999fbf16f3d763e0c67302fa70", "estado": "divergente", "detalhe": "Perguntas ativas sem cobertura ou disposição: Q-NOVA", "revisao_autorizada": null, "preparacao_autorizada_sha256": null}` |
| Apresentar antes de reconciliar | `ERRO: Perguntas ativas sem cobertura ou disposição: Q-NOVA` |
| Apresentar hash antigo com preparação vigente | `ERRO: Hash do plano apresentado divergente.` |
| Apresentar após reconciliar e conferir ambos os hashes | `{"schema": 1, "estudo": "ESTUDO-TESTE", "revisao": 3, "preparacao_sha256": "833d0785fe28ca5e87411b767ef316defb00a6011cbae114ed3772368e6bc835", "plano_sha256": "ddb1799607c525250cda6c79cbf5878bc40b05a6709205f28491addafe965231", "estado": "aguardando-decisao", "detalhe": null, "revisao_autorizada": null, "preparacao_autorizada_sha256": null}` |
| Tentar despachar sem autorização | `ERRO: Análise bloqueada. Falta autorização expressa vigente.` |
| Verificar o diário após as recusas e a apresentação válida | `{"missoes": 3, "eventos": 6}` |

As regressões em `tests/test_revisao_plano.py` também exercitam disposições condicionais P03/P50 e a custódia em cópia restaurada.
