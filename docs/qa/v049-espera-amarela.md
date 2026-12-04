---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-espera-amarela
commit: ba62f476c8b125f00cc32d6bc342a0a246d9deac
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-04
---
# QA: v049-espera-amarela (E1.115, PR 1166, head ba62f476, revalidação da volta 1)

- ci: ba62f476c8b125f00cc32d6bc342a0a246d9deac verde

`gh pr checks 1166` no head: suíte 1/10 a 10/10, teto de pulados, instalação, verificações longas, passos, pareceres, python 3.14, árvore já provada e `bateria (suíte verde, falta parecer)` em pass. Fora isso, só `catraca` e `catraca (conferência)` em fail, e `bateria (pareceres)`/`bateria` esperam o parecer: a conferência falha pelo rótulo `afrouxa-regra` (mudança em `.github/workflows/`, que o delta não toca) e pelos valores esperados trocados, conferidos abaixo. Nenhum outro check pendente ou vermelho.

## Delta lido (`forge-check parecer delta`, 7feffe03..ba62f476)
`bin/forge-vigiar-ci`, `tests/test_vigiar_ci.py`, `tests/mutantes/v049-espera-amarela.json`. O A1 do parecer anterior (o vigia só reconhecia o nome do status pendente) está resolvido: o vigia lê o sufixo `espera=` do `ci.yml` e do `catraca.yml` e os contextos do `espera.yml`, então o job em espera no rollup é reconhecido com ou sem o status pendente.

## Cenários e resultado real
- `python3 -m unittest tests.test_vigiar_ci`: 36 testes, OK (um módulo, carga 4,4).
- Rollup real e sondas: `test_agregador_em_espera_de_parecer_nao_segura_a_espera` (S1, rollup real: `fim=espera` rc 3; o exigido presente e pendente segura até concluir e dá verde), `test_nome_de_espera_pendente_nao_segura_a_espera` (S2 e S4), `test_espera_de_parecer_sem_o_exigido_sai_espera_rc3` (S3), `test_nome_de_espera_fixo_no_job_nao_e_verde`. Todas passam. A autora manteve `fim=espera` rc 3 (a espera nunca é verde com o exigido ausente, como o PR 1165 definiu); o review confirma ou reprova.
- Nome ambíguo ou ilegível: `test_nome_de_espera_ambiguo_ou_ilegivel_nao_vale`: `espera=` duplicado descarta o exigido; workflows ilegíveis dão `({}, set())` e o veredito `fim=erro: nomes de espera não lidos de .github/workflows`, rc 2. Passa.
- Mutantes: `bin/forge-mutante --base 7feffe0342e21a1fe5ad264102264bc8a7fd9a2a tests/mutantes/v049-espera-amarela.json` (carga 4,4, abaixo de 8), saída `base=7feffe03… rev=ba62f476…`: M1 a M7 `morreu`; M10 `morreu` (vigiar-ci:46), M11 `morreu` (:168), M8 `morreu` (:173, erro do teste declarado sob o mutante, passa sem ele), M9 `morreu` (:170, idem). Nenhum sobrevivente.
- Cobertura: `bin/forge-mutante --cobertura --base 7feffe03…`: toda condição mudada de `bin/forge-vigiar-ci` está `coberta`; a única `isenta` (linha 120 da base, `a.exige or tuple(ESPERA)`) traz motivo e a guarda que a substitui. Nenhuma sem mutante.
- Vermelho antes do verde: o delta não traz teste de regra novo sem mutante; os testes novos são provados pelos mutantes M8 a M11, que os derrubam.

## Valores esperados trocados (a catraca manda conferir)
Os seis testes que a catraca lista:
- `test_agregador_em_espera_de_parecer_nao_segura_a_espera`: o rollup real passa de verde a `fim=espera` rc 3 (S1); o verde final se mantém quando o exigido chega.
- `test_nome_de_espera_pendente_nao_segura_a_espera`, `test_nome_de_espera_fixo_no_job_nao_e_verde`, `test_espera_de_parecer_sem_o_exigido_sai_espera_rc3`: `fim=espera` rc 3 no lugar de verde com o exigido ausente. Mais estritos, nenhuma asserção removida.
- `test_agregador_sem_espera_e_pendente_segura_a_espera`: só o filtro do rollup mudou; a asserção (0, `fim=verde`, 3 leituras) é a mesma.
- `test_agregadores_do_vigia_sao_os_dos_workflows`: compara agora `(ESPERA, SINAIS)` lidos dos workflows (mais estrito que só `ESPERA`).
Nenhum esperado afrouxado: a regra ficou mais estrita (a espera nunca é verde).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1: vigia lê o `espera=` dos workflows | `test_agregador_em_espera_de_parecer_nao_segura_a_espera`, `test_agregadores_do_vigia_sao_os_dos_workflows` | job em espera sem o status pendente | passa; M9 morre |
| A2: o status do espera.yml não segura o vigia | `test_nome_de_espera_pendente_nao_segura_a_espera` | pendente do conjunto SINAIS não segura, outro segura | passa; M8 morre |
| Espera nunca é verde com exigido ausente | `test_espera_de_parecer_sem_o_exigido_sai_espera_rc3`, `test_nome_de_espera_fixo_no_job_nao_e_verde` | S3, nome fixo no job | passa |
| Ambíguo ou ilegível dá erro | `test_nome_de_espera_ambiguo_ou_ilegivel_nao_vale` | duplicado, arquivo ausente, rc 2 | passa; M10 e M11 morrem |
