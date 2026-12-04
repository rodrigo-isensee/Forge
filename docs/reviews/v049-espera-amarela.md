---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-espera-amarela
commit: ba62f476c8b125f00cc32d6bc342a0a246d9deac
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-04
---
# Review: v049-espera-amarela (PR 1166, E1.114)

Revalidação (H3) do review do cartão ESPERA-AMARELA no head ba62f476, volta 1 (E1.107), base c7ffaad1. Instância diferente da autora. A 1.ª rodada (E1.92, head 7feffe03) reprovou por A1.

- delta lido: `forge-check parecer delta docs/reviews/v049-espera-amarela.md`, intervalo 7feffe03..ba62f476 sem o que veio da develop; no domínio: `bin/forge-vigiar-ci`, `tests/test_vigiar_ci.py`, `tests/mutantes/v049-espera-amarela.json`; nada em `.github/` mudou no delta
- ci: ba62f476c8b125f00cc32d6bc342a0a246d9deac verde
- ci, detalhe: `gh pr checks 1166` com as 10 partes da suíte, passos, pareceres, verificações longas, python 3.14, instalação, teto de pulados e `bateria (suíte verde, falta parecer)` em `pass`; `catraca` e `catraca (conferência)` falham só pelo rótulo `afrouxa-regra` (os três workflows) e pela conferência dos seis valores trocados (log do run 47265150701), que este parecer faz abaixo
- testes do diff: `python3 -m unittest tests.test_vigiar_ci`, 36 testes OK
- mutantes: `bin/forge-mutante --processos 1 --ids M8,M9,M10,M11 tests/mutantes/v049-espera-amarela.json` no ba62f476: os 4 morreram (M8 e M9 pelo teto do subprocesso: o vigia sob o mutante segue esperando, que é o defeito que eles simulam)

## A1 e A2 da 1.ª rodada
- A1 resolvido: `nomes_de_espera()` lê o sufixo `espera=` do ci.yml e do catraca.yml (fonte única; `espera=` duplicado não vale, M10) e os contextos do espera.yml; workflows ilegíveis dão `fim=erro` e 2 (M11), em vez de casar nada e esperar sem fim. As cópias instaladas do plugin trazem `.github/workflows` (conferido no cache), então o erro não atinge o uso normal.
- A2 resolvido no mesmo item: o status pendente do espera.yml (`SINAIS`) não segura o vigia (M8).

## fim=espera rc 3 nas sondas (decisão do review)
As sondas da 1.ª rodada esperavam `fim=verde` porque o head 7feffe03 ainda não tinha o PR 1165. Depois do merge da develop (040cffa6), vale o contrato do PR 1165 (VERDE-CONTA-OBRIGATORIO-AUSENTE): o exigido `bateria` ausente nunca é verde, e o nome de espera dá `fim=espera` e 3. Confirmo rc 3 como o certo: verde ali seria falso (o merge exige `bateria`), e o rc 3 diz ao autor o que ele precisa, "suíte verde, falta parecer". O defeito do A1 era o vigia não terminar (None); agora termina. Sondas refeitas com `veredito()` do head:
- S1 (job `bateria (suíte verde, falta parecer)` em SUCCESS, sem status): `('fim=espera: bateria (suíte verde, falta parecer)', 3)`
- S2 (S1 mais o status `bateria (espera parecer)` PENDING): o mesmo, rc 3
- S3 e S4 com o nome antigo do job (`bateria (espera parecer)` como check run em SUCCESS): None, segue esperando. É o rollup de um run feito com o ci.yml anterior a este diff; o vigia lê os workflows da própria cópia, e o próximo push (o do parecer) roda com os nomes novos. Esperar é o lado seguro (nunca verde falso); não é achado. Os testes reusam os rótulos S3 e S4 com o nome novo, que é o caso real deste head.

## Os seis valores esperados trocados (catraca)
Conferidos um a um no diff 040cffa6..ba62f476; nenhum afrouxa: todos seguem em rc 3 e nunca verde, e só trocam o nome velho do job, que o ci.yml do head não produz mais, pelo nome real.
1. `test_agregador_em_espera_de_parecer_nao_segura_a_espera`: a saída esperada passa a `bateria (suíte verde, falta parecer), catraca (conferência verde, falta rótulo)`, rc 3; a entrada ganhou o status pendente real (mais forte).
2. `test_agregador_sem_espera_e_pendente_segura_a_espera`: o filtro que tira a espera da entrada segue os nomes novos (job com `falta`, status com `(espera`); a asserção não muda.
3. `test_agregadores_do_vigia_sao_os_dos_workflows`: compara também `SINAIS` com o espera.yml (mais forte); os nomes ficam presos por valor literal nos testes 1, 4, 5 e 6.
4. `test_espera_de_parecer_sem_o_exigido_sai_espera_rc3`: o nome do job em espera troca; rc 3 mantido.
5. `test_nome_de_espera_fixo_no_job_nao_e_verde`: idem, com o ruleset que exige a matriz; rc 3 mantido.
6. `test_nome_de_espera_pendente_nao_segura_a_espera`: a entrada ganha o job de espera verde ao lado do status pendente; rc 3 e as 2 leituras (outro pendente segura) mantidos.

## Parecer
Aprovado no delta. O diff de `bin/forge-vigiar-ci` é pequeno e direto (uma função que lê a fonte única, uma guarda de erro, uma condição a mais no pendente), cada guarda tem mutante morto e teste do ramo de falha, e o fixture `rollup_real_em_espera` agora monta o que o CI produz (job de espera verde e status pendente), o que fecha o falso frouxo apontado na 1.ª rodada. O rótulo `afrouxa-regra` pelos workflows segue com o dono.
