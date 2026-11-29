---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-abrir-pr
commit: c1f81d6b5f007e360057a026c95dd074a4c5109b
parecer: reprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-28
---
# QA: v048 forge-abrir-pr (O2-ABRIR-PR-UNICO, PR1, classe C, E14.186, volta 1, delta até c1f81d6b)

Delta de d0727d1b a c1f81d6b (`forge-check parecer delta`: bin/forge-abrir-pr, as duas specs de mutante e tests/test_forge_abrir_pr.py). O gh recebe pelo stdin o corpo conferido, `--corpo -` sai 2, o `origin/<ramo>` tem de ser igual ao HEAD pelo nome inteiro da ref, e o teste do `GITHUB_TOKEN` falha sem a retirada. Os 11 testes passam, os 13 mutantes morrem e os 11 testes saem vermelhos na base. Os A1 e A2 da 1ª rodada estão resolvidos; reprovado por um teste estrutural que o delta derruba (A1 abaixo).

- ci: não cumprido. No head c1f81d6b a `suíte (python 3.12, parte 3/5)` e a `bateria` falham: `test_ambiente_git.LeituraEstatica.test_todo_repositorio_bare_recebe_a_configuracao_no_remoto` (A1). Reproduzido local.

## Critério → teste → resultado (delta)
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O gh recebe o corpo conferido, não outro arquivo (A1 review e segurança) | `test_tudo_verde_cria_o_pr_sempre_em_rascunho` (stdin igual ao CORPO), `test_de_subpasta_o_gh_recebe_o_corpo_conferido` | cwd em subpasta; corpo da raiz reprovado | passa; M5 morre |
| `--corpo -` recusado | `test_corpo_traco_e_recusado_sem_gh` | stdin diferente do arquivo conferido | passa; M9 morre |
| origin/<ramo> igual ao HEAD pelo nome inteiro (A2 segurança) | `test_remoto_diferente_do_head_sai_1_sem_gh` (ausente com ref `a/refs/heads/...` que termina igual; push pendente) | ref com sufixo; remoto atrás | passa; M11 e M12 morrem |
| Catraca sem `GITHUB_TOKEN` (meu A1) | `test_catraca_roda_sem_github_token` | token no env, proxy morto | passa; M13 morre; vermelho na base |
| Fora de repositório sai 2 (A2 review) | `test_fora_de_repositorio_sai_2_sem_gh` | cwd fora do git | passa; M10 morre |

## Execução
- `python3 -m unittest tests.test_forge_abrir_pr` · Ran 11 tests, OK.
- `bin/forge-testes --vermelho c6edfe252eb20da14d82745164a86c484c57775c --modulos tests.test_forge_abrir_pr` · `vermelho: base=c6edfe252eb2 head=c1f81d6b5f00`; os 11 testes `H=ok · B=falha · prova (asserção)`; `contagem: prova (asserção)=11`.
- `bin/forge-mutante tests/mutantes/v048-abrir-pr.json tests/mutantes/v048-abrir-pr-2.json` · `rev=c1f81d6b5f00`; M1 a M13 `morreu`. Um mutante por linha de guarda mudada no diff: conferido (corpo `-`, `cod` do rev-parse, `not ramo`, remoto igual, nome inteiro, retirada do token).

- `python3 -m unittest tests.test_ambiente_git.LeituraEstatica.test_todo_repositorio_bare_recebe_a_configuracao_no_remoto` · FAIL: `test_forge_abrir_pr.py:22: setUp cria repositório bare sem remoto_sem_manutencao`.

## Achados
- A1 (bloqueante) tests/test_forge_abrir_pr.py:40 · O `git init --bare` do setUp não usa `remoto_sem_manutencao`; a guarda de ambiente de git derruba a suíte (parte 3/5 e bateria do CI; reproduzido local). Criar o bare pela regra de `test_ambiente_git`, com o ambiente do helper.
