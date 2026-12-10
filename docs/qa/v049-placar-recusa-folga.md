---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-placar-recusa-folga
commit: d2b5c0577eb34c95f18a2c2c3553781100bb2b8a
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-07
---
# QA: v049 placar-recusa-folga (E1.866, PR 1298)

- ci: d2b5c0577eb34c95f18a2c2c3553781100bb2b8a verde

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Spec com rc 2 e `Nada foi executado` sai `spec: <spec> rc=2 recusa=<causa>`, fora de `falhas=` e das colunas, com `recusadas=<n>` | test_recusa_por_folga_sai_recusada_com_a_causa_e_fora_de_falhas (ataque 1), test_colunas_somam_so_a_spec_que_rodou (ataque 5) | recusa não soma coluna | passou |
| rc diferente de 2, ou rc 2 sem a frase, segue falha | test_rc_ou_canal_diferente_continua_falha (ataques 2 e 3) | rc 2 sem frase; frase com rc diferente | passou |
| Causa em uma linha, sem controle, até 200 caracteres | test_causa_sai_numa_linha_sem_controle_e_cortada_em_200 (ataque 4) | controle no stderr; causa longa | passou |
| Sem recusa, saída igual byte a byte | test_saida_sem_recusa_fica_igual_a_de_antes (ataque 6) | n/a | passou |

## Cenários e resultado real
- Módulo: `python3 -m unittest tests.test_placar_recusa_folga` rodou 5 testes, OK (um por vez, FORGE_SUITE_PROCS=1). Suíte inteira no CI.
- Vermelho: `bin/forge-testes --vermelho origin/develop --modulos test_placar_recusa_folga` abre com `vermelho: base=399f3d816b58 head=685264f342b1`; prova: test_recusa_por_folga (asserção), test_colunas_somam (asserção), test_causa_sai_numa_linha (exceção); não prova (passa na base, guardas de não regressão, ataques 2, 3 e 6): test_rc_ou_canal_diferente_continua_falha, test_saida_sem_recusa_fica_igual_a_de_antes. Os ataques 1, 4 e 5 caem na develop, como dito.
- Mutantes: `bin/forge-mutante tests/mutantes/v049-placar-recusa-folga.json` saiu 0, PRF-M1 a PRF-M8 todos `morreu` (linhas 93, 93, 121, 124, 132, 97, 96, 95). Conferi a lista contra o diff: cada condição mudada (rc, frase, `causa is not None`, continue, recusadas, teto, limpeza de controle, 1 linha) tem mutante.

## Revalidação no head d2b5c057 (delta 685264f3..d2b5c057, `forge-check parecer delta`)
- Achados do parecer anterior: nenhum bloqueante aberto; o delta é a volta 1 do E1.848 (linha_de_recusa só aceita a linha `forge-mutante: ...` que termina em `Nada foi executado.` ou contém `Nada foi executado; tente de novo`).
- Testes do delta, um por vez, FORGE_SUITE_PROCS=1: `python3 -m unittest tests.test_placar_recusa_folga` 7 testes, OK (inclui SondaS1 com o forge-mutante real e test_frase_ecoada_da_spec_invalida_continua_falha); os 2 de `tests.test_testes_tocados` que citam o mapa de bin/forge-mutante, OK.
- Mutantes: `bin/forge-mutante tests/mutantes/v049-placar-recusa-folga.json tests/mutantes/v049-placar-recusa-folga-2.json` saiu 0; os 10 mutantes `morreu` (os 2 novos nas linhas 95; o do ramo da frase com ponto morre por erro do teste declarado sob o mutante, com o controle verde, que vale como morte). `--cobertura --base 685264f3`: linhas 95, 100 e 101 cobertas (declarado). Mutação manual extra no ramo `; tente de novo` (trocado por False): 2 falhas, morre.
- Furo novo: nenhum. A recusa sem linha própria do forge-mutante cai em falha, como o parecer de segurança pediu.
- CI do head: `gh pr checks` com todos os checks do d2b5c057 verdes, fora `bateria (espera parecer)` (pendente, espera este parecer).
