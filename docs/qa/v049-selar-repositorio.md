---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-selar-repositorio
commit: 2be91460d7105539cd820b7cc7bc0f1006de6222
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-16
---
# QA: v049 selar-repositorio, revalidação da volta 7 (E1.2555, PR 1558)

Delta f84ef719..2be91460 (`forge-check parecer delta`): `bin/forge-check` (`FORMA_DE_SHELL["raiz"]` passa a exigir `/` ou `~` no início), `tests/test_selo_repositorio.py` (S15 e o `git -C` com `-x`), spec de mutante `-6` (SR37). Nada fora disso se relê.

Aprovado no domínio do QA: S15 reprova, o `git -C` com `-x` sem `Repositório:` reprova, os 49 testes do módulo passam (A2, A5, A6, A7, S1, S2 e S7 a S14 seguem reprovando) e o brief gerado sem edição passa. Nenhum achado: nem de correção principal nem de formato extra.

- ci: 2be91460d7105539cd820b7cc7bc0f1006de6222 verde

`gh pr checks 1558`, head `2be91460` (run 49857623506): concluídos e verdes bateria (passos, pareceres, python 3.14, verificações longas, suíte verde falta parecer), suíte 1 a 10, mutação (lista e as 7 specs do diff, `-6` inclusa), instalação, teto de pulados, árvore provada, catraca (conferência verde, falta rótulo). Pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer e o rótulo.

## Critério → teste → resultado (delta)
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Cópia do corpo com `-f` reprova | test_s15_copia_com_traco_inicial_reprova | `-` inicial vira opção do `git worktree add` | passou (vermelho na base) |
| `git -C -x` sem `Repositório:` reprova | test_git_c_com_traco_inicial_sem_repositorio_reprova_na_funcao | raiz só com `/` ou `~` no início | passou (vermelho na base) |
| A2, A5, A6, A7, S1, S2, S7 a S14 seguem reprovando; o brief gerado sem edição passa | módulo `tests.test_selo_repositorio` (49) e test_gerar_grava_a_linha_e_o_selo_fica_em_dia | grafia do sha, linha canônica, metacaracteres | passou (módulo inteiro, H=ok) |
| SR37 morre | spec `-6` | `[/~]` no início da raiz | morreu no job de mutação do CI (run do head) |

## Provas
- Vermelho antes do verde, rodado por mim: `bin/forge-testes --vermelho f84ef719 --modulos test_selo_repositorio`: `vermelho: base=f84ef719add2 head=2be91460d710 módulos=test_selo_repositorio (restrito por --modulos)`; test_s15_copia_com_traco_inicial_reprova e test_git_c_com_traco_inicial_sem_repositorio_reprova_na_funcao com `H=ok · B=falha · prova (asserção)`; "contagem: não prova (passa na base)=47; prova (asserção)=2".
- Mutante SR37: local não rodou (`forge-mutante: o semáforo da máquina saiu 3 e a máquina está acima do teto`, nada executado); a prova é o job de CI `mutação (specs do diff) (tests/mutantes/v049-selar-repositorio-6.json)`: pass, no run 49857623506 do head `2be91460`. O mutante troca a regex nova pela antiga; é o único da guarda mudada (uma linha de guarda no diff, um mutante).
- `python3 -m unittest tests.test_selo_repositorio`: 49 testes, OK. `python3 -m unittest tests.test_forge.AntiDuplicacao`: 2 testes, OK.
- Janela de carga: n/a (mudança de regra, sem velocidade nem E2E).
