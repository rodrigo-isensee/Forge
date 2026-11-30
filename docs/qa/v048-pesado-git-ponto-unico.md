---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-pesado-git-ponto-unico
commit: b125c99bcf6f3a552a9cc7f71dfe969aacbd38ef
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048-pesado-git-ponto-unico (E14.443, 1ª rodada)

- ci: b125c99bcf6f3a552a9cc7f71dfe969aacbd38ef verde

## Critério → teste → resultado
Obrigação: GIT-FORA-DO-PONTO-UNICO (E14.427): `pesado.branch_de` pede a branch por `_comum.git` e devolve vazio na falha.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| GIT-FORA-DO-PONTO-UNICO: sem GIT_* herdadas | `BranchDe.test_git_dir_herdado_nao_troca_o_repositorio` | GIT_DIR apontando outro repositório | passou; vermelho na base (asserção) |
| falha do git devolve vazio | `BranchDe.test_falha_do_git_devolve_vazio` | rc≠0 com saída não vazia | passou; vermelho na base (API ausente); morre no M1 |
| caminho feliz | `BranchDe.test_le_a_branch_da_pasta` | n/a | passou (passa na base, é regressão) |
| fora de repositório | `BranchDe.test_pasta_fora_de_repositorio_devolve_vazio` | pasta sem repositório | passou (passa na base, é regressão) |

## Cenários e resultado real
- Vermelho (`bin/forge-testes --vermelho 1e2ac345 --modulos test_hooks_pesado`): `base=1e2ac34505f7 head=b125c99bcf6f`; 2 provam (API ausente; asserção), 2 não provam por passarem na base (regressão do caminho feliz e da pasta fora de repositório, declarados como tal).
- Mutação (`bin/forge-mutante tests/mutantes/v048-pesado-git-ponto-unico.json`): `M1 · morreu · hooks/pesado.py:72`. `--cobertura --base 1e2ac345`: `coberta · hooks/pesado.py:72 · M1`; única linha de guarda mudada, coberta.
- Módulos do pesado em série, todos OK: test_hooks_pesado 4, test_forge_pesado 20, test_pesado_fila 8, test_pesado_livre 9, test_pesado_v046 15 (1 pulado preexistente).
- Diff conferido: `import subprocess` removido sem uso restante; `git` importado de `_comum`.
- CI do head: `gh pr checks 1018`, todos os checks verdes fora `bateria (pareceres)`, `bateria` e `catraca`.
