---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-selo-confere-cobre
commit: 3b2409ab5748058e0109c70a7bc7faf508cd4276
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-11
escopo: incremental
---
# Review: v049 (o selo confere o Cobre, revalidação E1.1516)

Escopo: PR 1397, só o delta `e4d79cc5..3b2409ab` (volta E1.1526). A 1.ª rodada (head e4d79cc5) achou o A1: os briefs de `tests/test_guarda_conferente.py` sem `Cobre:` davam 10 falhas no CI. Ela não chegou a ser gravada na branch. Este parecer é o primeiro.

- ci: 3b2409ab5748058e0109c70a7bc7faf508cd4276 vermelho. Run 48767615226: `suíte (python 3.12, parte 2/10)` e `parte 3/10` falharam, e a `parte 8/10` ainda rodava quando li. Li pela API REST (check-runs do commit) porque o GraphQL do `gh pr checks` deu 504.
- testes do item: `python3 -m unittest tests.test_selo_confere_cobre`, 32 testes, OK.
- mutação: o `bin/forge-mutante tests/mutantes/v049-selo-confere-cobre-2.json --processos 1` foi recusado duas vezes pela carga (load1/nproc acima do teto de 0.75). Provei os mutantes à mão, numa cópia do head, com os testes que a spec declara. Os três de `tests/mutantes/v049-selo-confere-cobre-2.json` morrem: o que tira o `or do_destino` com 5 falhas, o que inverte o papel com 1 falha e o que inverte o `in papeis` com 1 erro (KeyError). Os três de `tests/mutantes/v049-selo-confere-cobre.json` reescritos no delta também morrem: a volta, o aviso no lugar da reprovação e o Entregar.

O que o delta acerta: a falta do `Cobre:` agora reprova também quando o Entregar cita uma etapa do papel do destino, com qualquer `Tipo:`. Isso fecha o desvio pelo `Tipo:` ausente, maiúsculo, `qa` ou `review`. Cada guarda nova tem mutante e teste do ramo de falha. Nos testes antigos, só entrou a linha `Cobre:` e o `cobre=""`. Este último preserva a premissa dos dois casos do G1 que gravam o próprio `Cobre:`. Nenhuma asserção mudou.

O que falta: a regra nova vale para todo brief que cita etapa do destino, mas três testes de `tests/test_forge.py` usam fixtures sem `Cobre:` e quebram. É a mesma classe do A1 da 1.ª rodada, agora causada pela guarda nova. As três falhas não existem no `e4d79cc5` nem na base `16c9198e`, onde os mesmos testes passam. Ainda ficam sem `Cobre:` as fixtures `corte-completo.md`, `corte-sem-marca.md`, `item-so-em-etapas.md`, `pq-cmd-sem-espera.md` e `volta-anterior.md`. Antes do envio, o autor deve rodar os módulos que as usam (`forge-testes --listar` sobre o diff).

## Achados
- A1 (bloqueante) tests/fixtures/brief/corte-completo.md:1 · sem Cobre:, a guarda do do_destino (bin/forge-check:10151) reprova a fixture e test_forge.ConferirBrief.test_corte_completo_passa_e_cada_campo_da_marca_conta cai (1 != 0) no CI parte 2/10 e aqui. Acrescentar o Cobre: E1.1, sem mudar asserção.
- A2 (bloqueante) tests/fixtures/brief/item-so-em-etapas.md:1 · mesma causa: test_forge.ConferirBrief.test_item_que_so_existe_em_etapas_e_etapa cai (1 != 0) no CI parte 2/10 e aqui. Acrescentar o Cobre: da etapa do destino.
- A3 (bloqueante) tests/test_forge.py:6742 · test_so_o_cabecalho_conta_e_exatamente_uma_linha, caso "fora do cabeçalho", espera rc 2 e recebe 0 no CI parte 3/10 e aqui. Passa no e4d79cc5. Achar por que o do_destino muda a saída do brief mensagem e corrigir sem afrouxar a asserção.

## Sondas
- S1 · python3 -m unittest dos dois testes de tests.test_forge.ConferirBrief do A1 e do A2, no head 3b2409ab · espera: OK · obtido: FAILED (failures=2), "Cobre: ausente no brief de código, de volta ou com etapa do destino no Entregar"
- S2 · python3 -m unittest tests.test_forge.MensagemDestinoDoBrief.test_so_o_cabecalho_conta_e_exatamente_uma_linha no head 3b2409ab e no e4d79cc5 · espera: OK nos dois · obtido: FAILED no 3b2409ab (0 != 2), OK no e4d79cc5

## Parecer
Reprovado. A regra nova está correta e cada guarda tem mutante. Mas o CI do head está vermelho, com 3 falhas que o próprio delta causou (A1 a A3). A correção é acrescentar o `Cobre:` nas fixtures e explicar o A3, sem mudar asserção. Depois, o autor roda os módulos afetados e envia de uma vez (R-CUSTO).
