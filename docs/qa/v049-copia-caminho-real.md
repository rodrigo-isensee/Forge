---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-caminho-real
commit: 25b2518a131a3ab03f3cded25b2481ea3713af25
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-04
---
# QA: v049 (PR 1168, revalidação da volta 1, head 25b2518a)

Revalidação (E1.127) só do delta `101f5f70..25b2518a` (`forge-check parecer delta`: bin/forge-copia, tests/test_forge_copia.py, as duas specs de mutantes, fragmento do changelog). A 1.ª rodada (head 101f5f70) fica como estava; o A1 dela (arquivo ignorado apagado com a pasta) está corrigido.

- ci: 25b2518a131a3ab03f3cded25b2481ea3713af25 verde

## Critério → teste → resultado (delta)
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| arquivo ignorado segura a cópia (QA A1, M12) | `test_clone_com_arquivo_ignorado_fica` (detach e branch) | `.git/info/exclude` | passou |
| commit só no reflog segura no --detach e na branch (segurança A1, M11) | `test_clone_em_detach_com_commit_so_no_reflog_fica`, `test_clone_de_branch_com_commit_so_no_reflog_fica`, `..._fica_mesmo_com_pr_mesclado` | reset e volta à base | passou |
| clone de item em --detach fica (review A1, M10) | `test_clone_de_item_em_detach_com_pr_aberto_fica` | branch local além da padrão | passou |
| origin escrito de outro jeito é o mesmo repositório (review A2, M13) | `test_clone_em_detach_com_origin_escrito_de_outro_jeito_e_apagado` | barra final | passou |

Risco novo conferido: `--ignored` faz o cache ignorado (ex.: `__pycache__`, `node_modules`) segurar a cópia; é a escolha segura (nada se perde) e o custo é a cópia ficar até alguém limpar; não bloqueia.

## Provas
- Testes afetados: `PYTHONPATH=tests python3 -m unittest test_forge_copia` · `Ran 122 tests in 14.207s · OK` (carga abaixo de 8).
- Mutantes: `bin/forge-mutante tests/mutantes/v049-copia-caminho-real.json tests/mutantes/v049-copia-caminho-real-2.json` · M1 a M13 morreram (M10 linha 334, M11 linha 304, M12 linha 300, M13 linha 319); nenhum sobrevivente.
- Cobertura: `forge-mutante --cobertura --base 101f5f70` · as linhas de guarda mudadas (300, 304, 319, 330, 334) têm mutante.
- Vermelho antes do verde: não rodado (ordem do dono de não rodar a suíte); os mutantes M10 a M13 mortos provam que cada teste novo cai sem a linha que guarda.
