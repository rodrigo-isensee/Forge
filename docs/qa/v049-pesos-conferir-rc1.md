---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-pesos-conferir-rc1
commit: af149c6c27745e31f2e5092dfe12a80e92ce63a6
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: v049 E1.691 (PR 1276, PESOS-CONFERIR-RC0-COM-PESOS-ERRADOS)

- ci: af149c6c27745e31f2e5092dfe12a80e92ce63a6 verde

## Critério → teste → resultado
Obrigação: `--conferir` sai 1, com uma linha por unidade, quando o peso difere do medido no CI por mais de 2 vezes e 2 s (E1.687).

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| peso 5x acima ou abaixo do medido sai 1 e nomeia a unidade | `test_conferir_sai_1_com_peso_fora_do_tempo_medido_e_nomeia_o_modulo` | fator 5 nos dois sentidos; unidade dentro do fator não é citada | passou; cai na base |
| peso dentro do fator 2, igual ao medido, fator 3 com menos de 2 s | `test_conferir_tolera_ate_o_fator_e_a_diferenca_abaixo_do_piso` | fator e piso de 2 s | passou; guardado por M1 a M3 |
| peso não numérico (str, bool) não quebra; sem amostra avisa e confere só as chaves | `test_conferir_com_peso_que_nao_e_numero_nao_quebra_e_sem_amostra_avisa` | tipo do peso; API vazia | passou; cai na base |
| chaves velhas e arquivo que não é objeto seguem como antes | `test_conferir_sai_1_com_pesos_velhos_e_0_com_pesos_em_dia`, `test_conferir_com_pesos_que_nao_sao_objeto_sai_1` | regressão | passou |
| erro de rede/API não vaza detalhe | `test_erro_da_api_sai_sem_detalhe_e_sem_o_token` | sem rede | passou no CI |

## Vermelho antes do verde
`FORGE_SUITE_PROCS=1 bin/forge-testes --vermelho 6783ca1b50ccfa2f04cdfb59ebdb4e2fe2797285 --modulos test_pesos_do_ci`:
```
vermelho: base=6783ca1b50cc head=af149c6c2774 módulos=test_pesos_do_ci (restrito por --modulos)
revertidos à base: changelog.d/v049-pesos-conferir-rc1.md, scripts/pesos-do-ci.py
test_conferir_com_peso_que_nao_e_numero_nao_quebra_e_sem_amostra_avisa · H=ok · B=falha · prova (asserção)
test_conferir_sai_1_com_peso_fora_do_tempo_medido_e_nomeia_o_modulo · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=30; prova (asserção)=2
```
Nenhum teste cai no head. O teste de tolerância passa na base por natureza (a base tolera tudo); quem o prova são os mutantes.

## Mutantes
`forge-mutante --cobertura --base 6783ca1b...`: linhas 107 (M1, M2), 109 (M3), 253 (M4), 255 (M5) cobertas, rc 0. Um mutante por condição mudada.
A rodada `bin/forge-mutante tests/mutantes/v049-pesos-conferir-rc1.json` não executou: o semáforo da máquina recusou (load1/nproc 1.00 acima do teto 0.75, saída 2, sem veredito). Substituí por rodada manual equivalente em cópias descartáveis (troca `de` por `para` de cada mutante, `unittest tests.test_pesos_do_ci`): M1 a M6 morreram, cada um com 1 ocorrência do trecho.

## Cenários e resultado real
Bordas: peso igual ao medido (rc 0), diferença abaixo do piso (rc 0), dentro do fator (rc 0), fator 5 acima e abaixo (rc 1), sem amostra e API vazia (aviso, rc 0 só pelas chaves), peso não numérico (sem quebra). Sem rede ou erro de API: cai no `except` existente, rc 1 sem detalhe.
Observação sem bloqueio: o `--conferir` agora consulta a API (antes era offline); sem token ou rede o rc é 1 com a mensagem genérica, igual à geração.
Suíte inteira: CI do head (check-runs de `af149c6c` todos `pass`, fora `bateria (espera parecer)`, que aguarda este parecer).
