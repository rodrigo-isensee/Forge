---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-base-objetos
commit: 7b3df60152aee0d93b91992b1abb006b256b2a7e
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-14
---
# QA: v049 (COPIA-BASE-OBJETOS, corte C1 do COPIA-LEVE-DISCO, PR 1487), volta 1

Revalidação do head 7b3df601, só o delta desde 1f754584 (o que `forge-check parecer delta` lista: `bin/forge-copia`, `tests/test_forge_copia_base.py`, as specs de mutantes -1, -4 e -5, o changelog). Os 6 ataques do C1, a base pela metade e a recusa no sandbox, aprovados na 1.ª rodada, seguem cobertos pelos mesmos testes, que continuam verdes.

- ci: 7b3df60152aee0d93b91992b1abb006b256b2a7e verde

Comentário: `gh pr checks 1487` no head (runs 49355135979 e 49355275215, ambos de 7b3df601): 10 partes da suíte, instalação, árvore já provada, teto de pulados, verificações longas e `catraca (conferência)` verdes; pendente só `bateria (espera parecer)`, que espera os pareceres.

## Achados da 1.ª rodada, reteste
- A1 (bloqueante, teto do git sem teste): resolvido. O falso agora afirma `timeout == TETO_BASE_S` no clone e no fetch; o mutante que tira o `timeout=` (`bin/forge-copia:792`) morre.
- A2 (`realpath` por `abspath`): resolvido por `Cruzamento.test_link_vale_pelo_caminho_real` (XDG por link e allowWrite por link); os mutantes de `bin/forge-copia:806` e `:785` morrem.
- A3 (settings do Forge fora da lista): resolvido por `test_allow_write_do_settings_do_forge_vale`; o mutante de `:781` morre. O código também lê `settings.local.json` e o do usuário (mutantes de `:781` e `:782` morrem).
- A4 (`O_NOFOLLOW` da trava): resolvido por `test_trava_como_link_recusa_sem_tocar_o_alvo`; o mutante de `:818` morre.
- A5 (`--prune`): resolvido por `assertNotIn("--prune", ...)` no teste do fetch; o mutante de `:854` morre.

## Critério → teste → resultado (só o que o delta trouxe)
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E1.2154 (A1 da segurança): objeto trocado no principal não chega à base | `Veneno.test_objeto_trocado_no_principal_nao_chega_a_base` | blob falso no `.git/objects` do principal (sonda armada e conferida), clone por `file://` para o `--reference` valer: rc 1, "não confere com o hash", nem base nem `.novo` | passou |
| `.novo` com alternates não vira base | `Veneno.test_novo_que_depende_do_principal_nao_vira_base` | alternates plantado depois do clone: rc 1, nem base nem `.novo` | passou |
| Base sem a marca passa pelo fsck antes do fetch; com a marca não roda de novo | `Veneno.test_base_sem_a_marca_passa_pelo_fsck_antes_do_fetch`, `Atualizar.test_de_novo_traz_o_commit_novo_do_origin` (exatamente 1 fsck) | base com objeto que não confere: rc 1, mensagem manda `--desligar`, nenhum fetch, marca não regravada | passou |
| Marca `forge.conferida` gravada na criação | `Atualizar.test_cria_a_base_nua_...` | config da base | passou |
| allowWrite dentro da pasta de estado recusa (2.ª direção), em todo settings | `Cruzamento.test_allow_write_dentro_da_pasta_de_estado_recusa_em_todo_settings` (3 settings, subTest) | allowWrite dentro de `objetos/`: rc 2, "se cruzam", nenhum git | passou |
| Settings do Forge, link, trava como link | os três testes de `Cruzamento` acima | `realpath` nos dois lados; trava como link nos dois modos | passou |

## Cenários e resultado real
- Módulo à mão: `python3 -m unittest tests.test_forge_copia_base`: 22 testes, OK. A suíte inteira, só no CI (verde no head, acima).
- Vermelho antes do verde (`R-QA`), rodado por mim (rc 0):

```
vermelho: base=ac9fee9e3e48 head=7b3df60152ae módulos=test_forge_copia_base (restrito por --modulos)
contagem: prova (exceção)=22
```
  Os 22 testes passam no head e caem na base.
- Mutantes (`bin/forge-mutante` com as 3 specs, `--base 1f754584`, `base=1f75458474f3 rev=7b3df60152ae`): 24 mutantes, todos "morreu" (o de `bin/forge-copia:814` morto por erro do teste declarado com o controle verde):

```
forge-mutante: pedido=v049 rev=7b3df60152ae spec=d858993a1382... spec=a26fc2c46c79... spec=3245a5a647c7...
24 linhas, bin/forge-copia:781 a 896: morreu
```
  `bin/forge-mutante --cobertura --base 1f754584`: as linhas mudadas (808, 831, 833, 836, 854, 858) saem "coberta", cada uma com mutante declarado. Sem linha de guarda do diff sem mutante.
- Janela de carga (cgroup, `cpu.stat`; sem `cpu.pressure`): início `nr_throttled` 106820, `throttled_usec` 11735091932; fim `nr_throttled` 109055, `throttled_usec` 11797150845. A 1.ª tentativa de mutantes foi recusada por carga (load1/nproc 1.00, teto 0.75, nada rodou); a rodada que vale correu com 0.00 e 12,2 GB livres.
- Acessibilidade e E2E: não se aplicam (ferramenta de linha de comando).

## Conclusão
A1 a A5 da 1.ª rodada estão fechados por teste, cada um com mutante que o mata, e o fsck antes de a base valer (E1.2154) tem teste de veneno real (blob trocado, alternates, base sem marca). Aprovado; sem achado aberto.
