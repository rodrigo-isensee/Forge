---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-guardas-1267
commit: 6da4b62d04ddfd71dd083431713d04caea35974a
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-06
---
# Review: v049 (E1.706), PR 1279, mutantes das 2 guardas de so_pareceres_depois

Escopo: diff `6783ca1b..6da4b62d` (Base-sha do brief até o Revisar-sha), 3 arquivos, 49 linhas: `tests/mutantes/v049-mutante-guardas-1267.json`, `tests/test_entrega_ancestral_pareceres.py` (classe `SoPareceresDepois`) e `changelog.d/v049-mutante-guardas-1267.md`.

## Verificações
- ci: 6da4b62d04ddfd71dd083431713d04caea35974a verde
  - `gh pr checks 1279`: run 47601227007 (headSha 6da4b62d, `completed success`), suíte 1 a 10/10, instalação, verificações longas, teto de pulados e catraca (conferência) em `pass`; só `bateria (espera parecer)` pendente, que espera este parecer.
- `bin/forge-check` não mudou: `git diff --quiet 6783ca1b 6da4b62d -- bin/forge-check` sai 0, como pede a E1.696.
- Tamanho (H1): 0 linhas de código; o diff é só teste, spec e changelog. Um comportamento: cobrir as 2 guardas.
- Mutantes declarados (`bin/forge-mutante --processos 1 tests/mutantes/v049-mutante-guardas-1267.json`, rev 6da4b62d04dd): `M1 · morreu · bin/forge-check:3934`, `M2 · morreu · bin/forge-check:3938`, rc=0.
- `bin/forge-mutante --conferir --base 6783ca1b`: "conferidas: o trecho de cada spec do diff está no lugar". O `de` de cada mutante aparece uma vez só em `bin/forge-check`.
- Testes afetados: `python3 -m unittest -v tests.test_entrega_ancestral_pareceres.SoPareceresDepois`: 2 testes, OK.

## Leitura
- Cada teste tem controle positivo e ramo de falha. `test_x_fora_da_historia_do_head_nao_vale` afirma True para o X da branch e False para `fora`, filho de X fora da branch. Com o M1, `fora..head` traz só o commit de parecer e a função devolveria True, então o teste mata o mutante pelo comportamento. `test_sem_commit_depois_de_x_nao_vale` afirma True com o parecer depois de X e False para `x..x` vazio. Com o M2, o laço não roda e a função devolveria True.
- A chamada direta se justifica. O único chamador (`parecer_sobre_o_codigo`, `bin/forge-check:3964-3965`) só passa um `sha` de `x..head`, então `x..sha` contém ao menos o próprio `sha` e a guarda `not linhas` não tem caminho pela CLI. O teste usa `base.fc` (o módulo carregado do `bin/forge-check`), sem subprocesso. Nenhum teste lê o texto da fonte.
- O resto do diff segue as regras: a spec segue o formato das outras de `tests/mutantes/` (até 8 mutantes, um por linha de guarda) e o changelog fica num fragmento novo, sem tocar no `CHANGELOG.md`.

## Parecer
Aprovado. A entrega faz o que a E1.696 pede: declara os 2 mutantes das guardas acusadas pela catraca do PR 1275, cada um com teste de comportamento do ramo de falha e controle positivo, sem mudar `bin/forge-check`, e o CI do head está verde.
