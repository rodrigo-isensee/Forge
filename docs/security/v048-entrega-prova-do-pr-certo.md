---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-entrega-prova-do-pr-certo
commit: 42dc130ef100df5ed4624b03f88b24b85619942d
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-30
---
# Review de segurança: v048 (E14.780, PR 1063, volta 1)

Gatilhos: controle do Forge (`forge-check entrega` confere a prova de mutação e de pronto do autor, `R-PROVA`).

Delta lido: `forge-check parecer delta` (5c1bbefe..42dc130e; no domínio `bin/forge-check`, `stacks/python/pronto.md`, `stacks/node-react/pronto.md`), mais `tests/test_meta85_entrega.py` (as sondas) e o que o delta chama: `bin/forge-check:1045-1065` (`arquivos_da_entrega`), `bin/forge-check:3628-3634` (o chamador) e `bin/forge-mutante:1041,1156`. A 1.ª rodada fica no git (305a4419).

## Estado dos achados anteriores
- A1 (bloqueante): corrigido. `specs_da_branch` (`bin/forge-check:3779-3793`) lê as specs de `arquivos_da_entrega(raiz, head, base_sha)`, sem o `desde`: na volta a spec da 1.ª rodada continua exigida. S1 e S2 da 1.ª rodada viraram `test_volta_le_as_specs_da_branch_inteira` (rc=0) e `test_volta_sem_a_linha_do_mutante_reprova` (rc=1), `tests/test_meta85_entrega.py:155-168`.
- A2 (recomendado): corrigido. `motivo_da_mutacao` (`bin/forge-check:3831-3849`) recusa `só os ids:` (o `forge-mutante --ids` o imprime, `bin/forge-mutante:1156`) e exige o `spec=<sha256>` do blob no head de cada spec da branch numa linha com `rev` do head. O sha256 é o que o `forge-mutante` imprime (`bin/forge-mutante:1041`, bytes do arquivo): conferido nas três specs da branch (arquivo e blob iguais). Testes de rodada parcial, outra spec do mesmo pedido, só a spec alheia, spec em versão anterior e duas linhas de pedidos diferentes em `tests/test_meta85_entrega.py:170-206`.

## Pontos novos do delta
- Isenção do `or ()` (`bin/forge-check:3783`): justificada. A mesma `arquivos_da_entrega` com a mesma base já roda no chamador (`bin/forge-check:3629`); se o git falha, entra em `falhas` e a entrega reprova. O `None` aqui sem falha lá só vem de falha transitória do git entre as duas leituras, sem entrada que o autor controle.
- Frase nova nos `pronto.md` das stacks python e node-react: descreve o que o controle passa a exigir (testes rodados no pronto; `spec=<sha256>` de cada spec da branch, sem `--ids`); nada afrouxa nem orienta a contornar.
- A mudança só aperta a regra. Risco residual da 1.ª rodada mantido: o log é texto do autor e a forja deliberada de `rev=`/`spec=` passa; a defesa segue sendo o revisor rodar a mutação no head.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática; `python3 -m unittest tests.test_meta85_entrega` no head (29 testes, OK); sha256 das specs por arquivo e por `git cat-file`. Suíte inteira: CI do PR 1063 no head 42dc130e.
