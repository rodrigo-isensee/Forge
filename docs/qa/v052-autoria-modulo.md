---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-autoria-modulo
commit: 763b1580f3438d4c49d8c4cfcfaf6e79562c9531
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 0
data: 2026-12-28
---
# QA: v052, etapa E900.538 (PR 1915, módulo do registro de autoria)

- ci: 763b1580f3438d4c49d8c4cfcfaf6e79562c9531 verde

Lido no `gh pr checks 1915` com o head em 763b1580: suíte (10 partes), mutação (3 specs), instalação, catraca e teto de pulados verdes; pendente só `bateria (espera parecer)`.

afrouxamento real: não. `tests/catraca.py` só ganha dois caminhos protegidos (`hooks/_autoria.py` e `hooks/_maquina.py`), `tests/test_catraca.py` só ganha asserções, e o módulo novo não é importado por hook nem comando. Nenhum controle fica mais fraco.

## Achados

- A1 (recomendado) hooks/_autoria.py:38 · Linha cortada sem quebra no fim (escrita interrompida, disco cheio) absorve a gravação seguinte: `gravar` responde True e `ler` não a devolve; a posterior volta. Começar linha nova quando o arquivo não termina em quebra. Médio: vira cartão.

## Critério → teste → resultado
Sem especificação com `CA-n`: os critérios são as obrigações do brief.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| gravar e ler de volta | `test_grava_e_le_de_volta`, `test_a_gravacao_acrescenta`, `test_duas_bases_nao_se_misturam` | modo 0700/0600, base | passou |
| duas gravações ao mesmo tempo | `test_gravacoes_ao_mesmo_tempo_ficam_inteiras`, `test_a_gravacao_espera_a_trava`; sonda com 8 processos | trava | passou (160 de 160) |
| linha ilegível no meio | `test_linha_ilegivel_nao_derruba_as_outras`; sonda com linha sem quebra | linha inteira e linha cortada | passou com quebra no fim; sem ela, A1 |
| pasta ausente | `test_ler_nao_cria_e_distingue_sem_pasta_de_sem_registro`; sonda com casa ausente | None, [] e False | passou |
| link em cada nível | `test_link_em_qualquer_nivel_e_recusado`, `test_link_para_pasta_vazia_nao_recebe_nada`, `test_trava_por_link_nao_e_seguida` | `.forge`, `maquina`, `autoria`, arquivo, trava | passou |
| pasta real não é tocada | casa e `pwd` fictícios no `setUp`; data conferida antes e depois, sem abrir | isolamento | `autoria/` não existia antes nem depois |
| catraca protege os dois módulos | `test_hooks_e_validador_que_decidem_o_bloqueio_sao_protegidos` | arquivos protegidos | passou; vermelho na base |

## Cenários e resultado real

- `python3 -m unittest tests.test_autoria_maquina`: `Ran 21 tests`, `OK`.
- `tests/test_catraca.py` local: Ran 579 tests in 569.717s, OK (a primeira tentativa, com prazo de 580 s, foi encerrada pelo prazo com a máquina carregada; vale a segunda).
- Sonda em casa fictícia (scratchpad), saída do A1: grava 1; acrescenta `{"n": 99, "ba` sem quebra; `gravar` de 2 responde True e a leitura dá `[1]`; `gravar` de 3 dá `[1, 3]`. Com teto de tamanho de arquivo no meio da escrita: `[1]` depois de um `gravar` posterior.
- A1 pesa pouco hoje: o módulo não tem uso, perde-se uma linha e a falha é para o lado fechado (registro a menos, nunca a mais). O corte que ligar o consumidor deve levar o conserto.
- `bin/forge-mutante --cobertura --base 9464fd2f`: todas as linhas listadas `coberta`, nenhuma sem mutante. A rodada dos 24 mutantes é a do CI (`mutação (specs do diff)`, três specs, verdes); não rodei localmente.
- Data de `~/.forge/maquina` (a pasta de cima): 19:26:37 antes, 19:35:37 no meio e 19:46:45 depois, em 28/12; outras sessões gravam nela pelos hooks, então a mudança não se atribui aos testes. A pasta autoria, que o módulo criaria, não existe.

### Vermelho antes do verde
```
vermelho: base=9464fd2f4bad head=763b1580f343 módulos=test_autoria_maquina (restrito por --modulos)
revertidos à base: changelog.d/v052-autoria-modulo.md, docs/indice-forge.md, hooks/_autoria.py, tests/catraca.py
mantidos no HEAD: tests/mutantes/v052-autoria-modulo-2.json, tests/mutantes/v052-autoria-modulo-3.json, tests/mutantes/v052-autoria-modulo.json, tests/test_autoria_maquina.py, tests/test_catraca.py
contagem: prova (API ausente)=21
```
Os 21 testes: `H=ok · B=erro`. O caso da catraca, numa cópia com `tests/catraca.py` da base: `FAILED (failures=2)`, `'hooks/_autoria.py' not found` e `'hooks/_maquina.py' not found`.
