---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-copia-limpar-pr-mesclado
commit: f31f5910ef1475df6e0798b71607867df7c0cb6f
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (E14.320, PR 1004, 1ª rodada)

- ci: f31f5910ef1475df6e0798b71607867df7c0cb6f verde

## Gatilhos
Gatilhos: controle do Forge que decide apagar dado local (bin/forge-copia limpar), entrada de fonte externa (saída do gh e refs do origin).

## Escopo lido
Diff `1bc33680..f31f5910`: `bin/forge-copia` (função nova `head_do_pr_mesclado`, `sujeira` com a branch), `tests/test_forge_copia.py` (7 testes novos na classe `Limpar`, stub do gh com `--state merged`), `tests/mutantes/v048-copia-limpar-pr-mesclado.json`, fragmento do changelog.

## Análise
Invariante: o limpar não apaga cópia com commit que só existe nela.

- **A prova vem do origin, não do gh.** O gh só escolhe o número do PR (`bin/forge-copia:279-284`); o sha sai de `git ls-remote origin refs/pull/<n>/head` (`:285`) e só vale se `merge-base --is-ancestor HEAD <sha>` passar (`:287`). Se o HEAD está contido num ref do origin, o commit já está no servidor: saída do gh forjada, PR de outro repositório resolvido pelo gh ou número trocado só podem escolher um ref que contém o HEAD, ou seja, nenhum trabalho se perde. O filtro de fork (`:282`) é defesa a mais.
- **Exclusão restrita ao que o ref contém.** O sha entra depois do `--not` (`:302-304`): no clone, `rev-list --all --not --remotes <sha>` ainda acusa commit de outra branch local, tag ou commit após o merge; stash e mudança não salva são conferidos à parte e antes.
- **Falhas fecham.** `ls-remote` da branch com erro ou com saída → None, regra de sempre (`:277-278`); gh falho ou saída vazia → nenhuma linha; ref ausente → sha vazio; objeto não trazido pelo fetch → merge-base falha (`:286-287`). Em todos, a cópia fica.
- **Entrada do gh validada** (`:282`): número só com dígitos, exatamente dois campos, segundo campo literal `false`; o número entra no ref como argumento de lista, sem shell.
- **Corrida (A2 anterior):** a segunda conferência (`:331`) refaz a consulta inteira logo antes de apagar.

Testes do PR cobrem: contido e apagado, PR que não contém o HEAD ignorado, commit além do PR, mudança não salva, PR de fork, ref ausente, branch remota viva. Rodei a classe `Limpar` (28 testes, OK) e sondas próprias (fora da árvore, todas com a cópia ficando): ref do PR apontando para a develop; saída do gh forjada (`HEAD false`, `-1 false`, `7 false extra`, `7 False`, `7`, `../7 false`, `7 true`); gh falhando; commit em outra branch local; stash. Nenhuma fez a cópia sair.

## Achados

## Sondas

## Detalhe dos achados
Sem achado. Notas não bloqueantes, sem caminho de ataque (proporcionalidade): o sha do `ls-remote` não é conferido como hexadecimal, mas só um origin malicioso daria outra coisa e o `merge-base` ainda o exige como commit; os testes novos usam só o modo clone, e o modo worktree passa pelo mesmo caminho (`rev-list HEAD --not --remotes <sha>`); as chamadas de rede não têm prazo, o que afeta só a disponibilidade do próprio comando, como já era com o gh.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, unittest local da classe `Limpar` e sondas descartáveis no diretório temporário. Varredura de segredos e de workflows não se aplica ao diff (sem workflow, sem credencial).
