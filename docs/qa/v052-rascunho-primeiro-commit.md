---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-rascunho-primeiro-commit
commit: 1196342f4439b3ff9a2cfc7cdb5626fa091cd052
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-30
---
# QA: v052, PR 2033 (PR em rascunho no primeiro commit, volta 1, E900.1336)

Aprovado no que mudou desde 8c982feae: A1, A2, A3, A4 e A6 fecharam. A5 segue aberto, de fora por decisão, e vai às ideias.

afrouxamento real: não. A abertura deixa de esperar mutantes e catraca, e o risco fica contido porque o PR segue em rascunho e o CI roda os dois antes do merge; o delta só acrescenta recusas.

- ci: 1196342f4439b3ff9a2cfc7cdb5626fa091cd052 verde

`gh pr checks 2033` no head: as 10 partes da suíte, a mutação das specs do diff, a instalação e a `catraca` em `pass`; só `bateria (espera parecer)` pendente, à espera do parecer.

Os testes e as sondas rodaram em ed4382ea. O head revisado é o merge da develop 09edac6e sobre ele, sem conflito: o patch-id do diff contra a develop, fora das pastas de parecer, é o mesmo antes e depois (e24152a8). Os testes não foram refeitos.

## Achados

- A5 (recomendado) bin/forge-abrir-pr:64 · Linha do autor que começa com `Revisão: ainda não` ou `Revisão: pronto no head`, em qualquer ponto do corpo, é apagada (código igual ao da rodada anterior, onde foi reproduzido).

## Critério → teste → resultado

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Nenhuma conferência some (A1 a A3) | `test_modelos_citados`, `test_forge.VerificadoresDoAutor`, `test_ambiente_git`, `test_orcamento_instrucao` | teto de instrução | passou (54 testes) |
| Head que muda no meio é recusado (A4) | S1 a S3 e o teste novo | commit no `ls-remote`, no `merge-tree` e sem push | passou |
| Só PR aberto é editado | S4 e `test_revisao_so_edita_pr_aberto` | MERGED, CLOSED, resposta vazia | passou |
| `gh` sem GITHUB_TOKEN nos dois modos (A6) | S4 e `test_o_gh_nao_recebe_o_github_token` | os dois modos | passou |
| Texto do autor preservado | CT-06 | linha que imita a marca | falhou; A5 |

## Cenários e resultado real

Repositório local com `origin` próprio e `gh` falso; nenhum PR de verdade foi aberto ou editado.

- S1 e S2: commit com push durante o `--revisao`: rc=1 com `head: era ... e agora é ...`, sem chamar o `gh`.
- S3: commit sem push durante o `--revisao`: rc=1 com `remoto:` e `head:`, sem chamar o `gh`.
- S4: com PR mesclado, o `--revisao` só faz o `pr view`, rc=1, sem `pr edit`; o `gh` não recebe o token em nenhum dos modos.

`tests.test_abrir_pr_primeiro_commit`: 10 verdes. `forge-mutante --cobertura --base 8c982feae25cd3fcf336aeffd376fa6a709dd5a5` lista as guardas do delta como cobertas pela spec de `tests/mutantes/v052-rascunho-primeiro-commit.json`; a prova dos mutantes é o job de mutação do CI, verde em 1196342f.

Vermelho antes do verde, sobre o delta:

```
vermelho: base=8c982feae25c head=ed4382eaf1fe módulos=test_abrir_pr_primeiro_commit (restrito por --modulos)
test_o_gh_nao_recebe_o_github_token · H=ok · B=falha · prova (asserção)
test_revisao_recusa_o_head_que_mudou_durante_a_conferencia · H=ok · B=falha · prova (asserção)
test_revisao_so_edita_pr_aberto · H=ok · B=falha · prova (asserção)
test_revisao_verde_troca_o_corpo_do_pr_e_diz_o_head · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=6; prova (asserção)=4
```
