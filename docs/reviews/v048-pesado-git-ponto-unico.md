---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-pesado-git-ponto-unico
commit: b125c99bcf6f3a552a9cc7f71dfe969aacbd38ef
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (E14.442, PR 1018, 1.ª rodada no head b125c99b)

Escopo: GIT-FORA-DO-PONTO-UNICO (E14.427). Diff `1e2ac345...b125c99b`: `hooks/pesado.py` (4 linhas de código), `tests/test_hooks_pesado.py` (novo, 4 testes), `tests/mutantes/v048-pesado-git-ponto-unico.json` (M1), `changelog.d/v048-pesado-git-ponto-unico.md`.

## Verificação
- ci: b125c99bcf6f3a552a9cc7f71dfe969aacbd38ef verde
- CI: run 46281633914 (headSha b125c99b, conclusion success); `gh pr checks 1018` rc=0, as cinco partes da suíte, bateria, instalação e catraca verdes.
- Um comportamento só: `branch_de` passa a chamar `_comum.git` (sem GIT_* herdadas, `GIT_NEUTRO`, filtros zerados, limite de tempo) e devolve `""` com código diferente de 0; sai o `import subprocess`. Depois do diff, `grep -n 'subprocess\|"git"' hooks/pesado.py` não acha nada: nenhum outro git do hook fica fora do ponto único.
- Prioridade no erro: o `rev-parse --abbrev-ref HEAD` antigo, em branch sem commit, escrevia `HEAD` no stdout com código 128; agora sai `""`. `prioridade("")` e `prioridade("HEAD")` caem os dois em `SEM_VERSAO` (sem casar com `VERSAO_DA_BRANCH`), e `aguardando_o_dono` já devolve False com branch vazia (`bool(branch) and ...`): a fila não muda de ordem por causa do vazio.
- Limite de tempo: o `TimeoutExpired` que agora pode subir do `_comum.git` vira erro interno do hook, que libera (ADR 0009, seção 7), como os outros git dos hooks; antes, sem limite, o hook podia ficar preso.
- Testes do diff: `python3 -m unittest tests.test_hooks_pesado` · 4 testes, OK; afetados `tests.test_forge_pesado tests.test_pesado_fila tests.test_pesado_livre tests.test_pesado_v046` · 52 testes, OK (1 pulado). Nenhum teste fazia mock de `pesado.subprocess`.
- `test_git_dir_herdado_nao_troca_o_repositorio` falha no código antigo (com `GIT_DIR` absoluto herdado, o `git -C` lia a branch do outro repositório): o teste prova o defeito.
- Mutante: `bin/forge-mutante tests/mutantes/v048-pesado-git-ponto-unico.json` · `M1 · morreu · hooks/pesado.py:72`. Única linha de guarda do diff, um mutante para ela; o teste do ramo de falha é de comportamento (mock do `git` com código 128 e stdout `HEAD`).
- Tamanho (H1): 4 linhas de código, dentro do teto.
- Commit: um só, Conventional Commits em português, com a etapa citada.

## Achados
- A1 (recomendado) tests/test_hooks_pesado.py:51 · `test_pasta_fora_de_repositorio_devolve_vazio` supõe que o `tempfile.mkdtemp()` não fica dentro de um repositório git; com TMPDIR dentro de uma árvore git, o teste falha sem defeito. Criar a pasta sob um repositório falso ou conferir a premissa no setUp.

## Sondas

## Parecer
Aprovado. A mudança faz só o que E14.427 pede, fecha o único git do `pesado.py` fora do ponto único, e o vazio no erro equivale ao comportamento antigo para a prioridade e para "Aguardando o dono". O A1 é recomendado e vira cartão depois do merge.
