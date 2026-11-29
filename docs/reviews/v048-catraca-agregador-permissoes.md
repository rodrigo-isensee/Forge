---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-catraca-agregador-permissoes
commit: c58a527fb5d61553b7f65987de1304abd418da77
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-28
---
# Review: v048 (#977, CATRACA-AGREGADOR-PERMISSOES, E14.53, 1ª rodada, classe C)

1ª rodada completa (E14.65) no head c58a527f, diff `4222d7ee..c58a527f`: 1 commit e 3 arquivos (`.github/workflows/catraca.yml` +2, `tests/test_ci_local.py` +8, fragmento `changelog.d/v048-catraca-agregador-permissoes.md`).

## Conferido
- Escopo (E14.53): o job `catraca` ganha `permissions: {}` próprio (`.github/workflows/catraca.yml:76`), sem mudar o que faz. O único passo lê `needs.conferencia.result` por `env:` e não usa token, checkout nem API, então o veredito não muda. Antes, o job herdava o `contents: read` do topo (linha 10). O job `conferencia` mantém as permissões próprias (linhas 27-30).
- Teste: `test_agregador_da_catraca_tem_permissions_vazio_proprio` (`tests/test_ci_local.py:1205`) recorta o bloco do job `catraca` até o próximo job ou o fim do arquivo, olha só o cabeçalho antes de `steps:` e exige a linha exata `permissions: {}`. Passa no head.
- Mutantes à mão, um de cada vez, com o teste do item: tirar a linha, trocar por `permissions:` + `contents: read`, por `permissions: { contents: read }` e por `permissions: write-all`. Os quatro mutantes morrem (FAILED, failures=1), e o arquivo foi restaurado depois.
- Guardas do diff: nenhuma linha de guarda mudou (`if`, `||`, `&&`, `exit`). O `if: always()` do job já existia, então não há mutante a declarar em `tests/mutantes/`.
- YAML: o validador da develop (`scripts/validar-yaml-workflow.py` em 8c29c299, ainda não está na branch) aceita o `catraca.yml` do head com rc 0.
- Testes locais: `tests.test_ci_local.EsperaAmarelaNosWorkflows` OK.
- Tamanho (H1): 2 linhas de código, um comportamento só. Commit em Conventional Commits, em português, com a etapa. O nome do fragmento bate com a branch.
- ci: c58a527fb5d61553b7f65987de1304abd418da77 verde
- CI lido em `gh pr checks 977`, run 46184976260 com headSha c58a527f. Verdes: suíte 1/5 a 5/5, teto de pulados, bateria (passos, python 3.14, verificações longas, pareceres, espera parecer), instalação e árvore já provada. De fora ficam `catraca (conferência)` e `catraca`, run 46184976348. Os dois caem por R-CONFORMIDADE: o diff muda um workflow, que é controle, e o check espera o rótulo `afrouxa-regra` do dono depois do último push. É espera de rótulo, não defeito do código.

## Parecer
Aprovado. A mudança aplica o menor privilégio ao agregador sem alterar o comportamento dele. O teste estrutural falha sem a linha e também com qualquer permissão diferente de vazia, e o CI do head está verde fora da catraca. O merge ainda depende do rótulo `afrouxa-regra` do dono, aplicado depois do último push (R-CONFORMIDADE), e dos pareceres de QA e segurança da classe C.
