---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-branch-padrao
commit: 0b0694ab4eda0a640b7267c5c97c9757a886e6f2
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-07
---
# Review: v049 (E1.927, PR 1313, cartão F1, fatia I-276)

- ci: 0b0694ab4eda0a640b7267c5c97c9757a886e6f2 verde

O CI lido é o run 47946255818, no head: todos os checks concluídos e verdes, fora `bateria (espera parecer)`, que espera este parecer.

## Escopo lido
Diff `436483d2..0b0694ab`: `bin/forge-copia` (função `seguir_a_branch` e o desvio no `main`), `bin/forge-testes` (uma linha no mapa), `changelog.d/v049-copia-branch-padrao.md`, `tests/test_forge_copia_branch_padrao.py` (novo), `tests/test_forge_copia.py` (o caso do switch que falha passou a `--branch develop/x`), `tests/mutantes/v049-copia-branch-padrao.json` (7 guardas) e a reâncora das guardas do switch em `tests/mutantes/v048-forge-copia-origem-3.json` e `tests/mutantes/v0481-copia-base.json`. Código: cerca de 20 linhas, dentro do H1, um comportamento só.

## Conferências pedidas pelo brief
- **A cópia que fica nunca segue branch de outro commit:** `bin/forge-copia:215` compara o `rev-parse` de `refs/heads/<b>` com o do ponto antes de qualquer switch; diferente, falha. Num clone novo, a única branch local é a padrão da origem e o ponto dela é sempre `refs/remotes/origin/<b>` (`ponto_de_partida`), então a divergência só nasce de corrida, e o teste a provoca com o falso que faz a branch andar logo depois do clone.
- **Sem upstream:** `bin/forge-copia:219` lê `branch.<b>.remote` e roda `git branch --unset-upstream`, que tira `remote` e `merge`; a falha dele sai 1. O teste confere o `remote` ausente e o `.git/config` da origem intacto.
- **Nenhum caminho de falha novo deixa cópia pela metade:** as três falhas novas devolvem texto e caem no mesmo `if falha:` (`bin/forge-copia:797`), que apaga a cópia e sai 1; a guarda desse `if` tem mutante próprio. O caminho antigo (`switch -c`/`--detach`, D2, revisão sem a branch) mantém a mensagem de `falha_do_ponto`, só que agora calculada uma vez.
- **Ataques do lote F1:** 1 (`--branch develop` segue na develop, rc 0, linha `criei ... (de origin/develop)`), 2 (sem upstream), 3 (diverge: rc 1, sem culpar o ponto, cópia apagada), 4 (branch nova segue o `switch -c` de sempre) e as duas falhas de git (switch, unset-upstream) têm teste de comportamento. O falso de `git` casa o subcomando exato (`switch`, `branch`, `clone`), a mesma forma em que o script o chama (checklist item 12).
- **Arquivo de controle:** nenhuma guarda afrouxada; as guardas antigas do switch foram reancoradas na linha nova, com o mesmo teste, e o caso `test_switch_que_falha_apaga_a_copia` continua provando o switch -c que falha (`develop/x` colide com `develop` no clone).

## Verificação local (só o que o delta toca, FORGE_SUITE_PROCS=1)
- `python3 -m unittest tests.test_forge_copia_branch_padrao`: 6 testes, OK.
- `python3 -m unittest tests.test_forge_copia.Cria.test_switch_que_falha_apaga_a_copia tests.test_forge_copia.Cria.test_clone_com_base_que_nao_existe_falha_com_1`: 2 testes, OK.
- `bin/forge-mutante tests/mutantes/v049-copia-branch-padrao.json`: as 7 guardas morreram (`bin/forge-copia:794`, `:215`, `:217`, `:219` duas, `:797`, `:798`), rev 0b0694ab4eda.
- `bin/forge-mutante` só nas guardas reancoradas de `tests/mutantes/v048-forge-copia-origem-3.json` e `tests/mutantes/v0481-copia-base.json`: morreram, ambas em `bin/forge-copia:797`.

## Achados
- A1 (recomendado) tests/test_forge_copia_branch_padrao.py:102 · o caso do upstream que não sai confere rc 1 e a mensagem, mas não `assertFalse(self.d.exists())` como os outros dois ramos de falha; hoje o `if falha:` comum garante, o assert deixaria a prova local.

## Parecer
Aprovado no head 0b0694ab. O desvio é pequeno, tem uma saída de falha só (que apaga a cópia), respeita o `--no-track` do caminho de sempre e cobre os ataques do F1 com testes de comportamento e mutantes por guarda. O A1 é recomendado: vira cartão depois do merge.
