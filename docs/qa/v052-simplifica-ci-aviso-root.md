---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-simplifica-ci-aviso-root
commit: df3ea9f577aadaab383b0a0d3474388a841000c7
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-28
---
# QA: v052, aviso de rodada local como root (E900.609)

afrouxamento real: não. A mudança só escreve uma linha no stderr; seleção de testes, catraca, stdout do plano e código de saída ficam como na base.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Root fora do CI é avisado uma vez, no stderr | test_root_na_rodada_local_avisa_uma_vez_e_so_no_stderr; test_a_completa_avisa_antes_de_passar_ao_pre_push | uid 0; dirigida e completa | passou |
| Root no CI não é avisado | test_no_ci_nao_avisa; execução real | `CI` e `GITHUB_ACTIONS`; `CI` vazio avisa | passou |
| Usuário comum não é avisado | test_outro_uid_nao_avisa; execução real | uid 1000 | passou |
| `--listar` não avisa | test_listar_nao_roda_teste_e_nao_avisa; execução real | plano sem rodada | passou |
| Stdout igual com e sem o aviso | test_o_plano_e_o_codigo_de_saida_sao_os_mesmos; comparação em bytes | verde e vermelho | passou |

## Cenários e resultado real
Duas instâncias do papel de QA: a primeira fez a verificação abaixo; a segunda, que assina, leu o diff desde a base e rodou o módulo de teste uma vez (`Ran 6 tests in 7.679s`, `OK`). A execução real e o vermelho são da primeira e não foram repetidos.

- `python3 -m unittest -v tests.test_forge_testes_aviso_root`: `Ran 6 tests in 8.057s`, `OK`, nenhum pulado.
- Execução real de `bin/forge-testes` na cópia, com o uid trocado só no processo dela:
  - avisos no stderr: root fora do CI 1; root com `CI` vazio 1; root com `CI=true` 0; root com `GITHUB_ACTIONS=true` 0; uid 1000 0; `--listar` (root e uid 1000) 0; todos com rc 0.
  - `--listar`: stdout idêntico, byte a byte, entre root e uid 1000 (89 bytes).
  - rodada: o stdout tem durações; trocadas as durações por um marcador, os bytes são iguais entre root com aviso, root com `CI=true`, root com `CI` vazio e uid 1000. Com `GITHUB_ACTIONS=true` o formato do executor é outro (grupos de log do CI), por isso fica fora dessa comparação.
- Mutantes declarados em `tests/mutantes/v052-simplifica-ci-aviso-root.json`: cinco, um ou mais por linha de guarda mudada no diff; a rodada é a do CI (`mutação (specs do diff)`, verde).

## Vermelho antes do verde
```
vermelho: base=1080c5980647 head=df3ea9f577aa módulos=test_forge_testes_aviso_root (restrito por --modulos)
revertidos à base: bin/forge-testes, changelog.d/v052-simplifica-ci-aviso-root.md
mantidos no HEAD: tests/mutantes/v052-simplifica-ci-aviso-root.json, tests/test_forge_testes_aviso_root.py
test_a_completa_avisa_antes_de_passar_ao_pre_push · H=ok · B=falha · prova (asserção)
test_listar_nao_roda_teste_e_nao_avisa · H=ok · B=ok · não prova (passa na base)
test_no_ci_nao_avisa · H=ok · B=ok · não prova (passa na base)
test_o_plano_e_o_codigo_de_saida_sao_os_mesmos · H=ok · B=ok · não prova (passa na base)
test_outro_uid_nao_avisa · H=ok · B=ok · não prova (passa na base)
test_root_na_rodada_local_avisa_uma_vez_e_so_no_stderr · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=4; prova (asserção)=2
```
(nomes sem o prefixo `tests.test_forge_testes_aviso_root.AvisoDeRoot.`). Os quatro que passam na base guardam o que não pode mudar.

## CI do Revisar-sha
- ci: df3ea9f577aadaab383b0a0d3474388a841000c7 verde

Leitura de `gh pr checks 1929`: suíte (10 partes), verificações longas, passos, instalação, mutação, catraca e `teto de pulados (python 3.12)` verdes. Pendentes só `bateria (espera parecer)` e `pareceres`, que esperam este parecer.
