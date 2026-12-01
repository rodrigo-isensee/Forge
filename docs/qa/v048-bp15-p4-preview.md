---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-bp15-p4-preview
commit: 61a0d8eb9821d65a1c4aff12e2db7a2a36313805
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: v048 BP15 P4, preview por PR no modelo de CI (E14.1180, PR 1115)

- ci: 61a0d8eb9821d65a1c4aff12e2db7a2a36313805 verde

`gh pr checks 1115` no head 61a0d8eb: todos verdes (suíte 1 a 10 de 10, teto de pulados, instalação python 3.14, catraca (conferência), verificações longas), fora `bateria (espera parecer)`, que espera o parecer.

## Achados
- A1 (recomendado) templates/projeto/.github/workflows/ci.yml:76 · mutante extra meu: tirar `github.event_name == 'pull_request' &&` do `if` do teto sobrevive (30 testes OK). Equivalente no Actions real (push não tem `pull_request.head`), mas test_push_nao_roda só passa pela cláusula de fork; um teste com push e fork igual fecharia.
- A2 (recomendado) templates/projeto/.github/workflows/ci.yml:80 · mutante extra: trocar `du -sm -- "$PASTA"` por `du -sm "$PASTA"` sobrevive. A variável é do admin do repositório (risco baixo), mas falta teste com PASTA começando por `-`.

## Critério → teste → resultado
O pedido não traz `CA-n` para esta etapa; as obrigações vêm do `R-CUSTO` (desligado por padrão, teto, retenção) e do escopo de E14.1160 (só PR do próprio repositório, sem segredo).

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| PR do próprio repositório com a variável roda | Preview.test_pr_do_proprio_repositorio_com_a_variavel_roda | caminho feliz | passou |
| PR de fork não roda | Preview.test_pr_de_fork_nao_roda | repo do head diferente | passou (M1) |
| Sem PREVIEW_PASTA nada roda (`R-CUSTO`) | Preview.test_sem_a_variavel_nada_roda | variável vazia e ausente | passou (M2, M3) |
| Push não roda | Preview.test_push_nao_roda | evento | passou |
| Pasta acima do teto falha e diz o tamanho | Preview.test_pasta_acima_do_teto_falha_e_diz_o_tamanho | logo acima do teto | passou (M6) |
| Pasta dentro do teto passa | Preview.test_pasta_dentro_do_teto_passa | dentro | passou |
| Teto não numérico falha | Preview.test_teto_que_nao_e_numero_falha | vazio, texto, `1e9`, `-1` | passou (M4) |
| Pasta ausente falha dizendo qual | Preview.test_pasta_ausente_falha_e_diz_qual | pasta inexistente | passou (M5) |
| Teto e pasta por env, padrão 100 | Preview.test_teto_e_pasta_vem_por_env_com_padrao_de_100 | sem interpolação em `run` | passou |
| Retenção até 3 dias, sem pasta vazia | Preview.test_envio_com_retencao_de_ate_3_dias_e_sem_pasta_vazia | retenção | passou (M7) |
| Job suíte sem segredo | Preview.test_job_suite_sem_segredo | `secrets` ausente | passou |

## Cenários e resultado real
- Contagem: a classe Preview tem 11 casos, não 12 como o brief diz; todos provam no vermelho (abaixo). Divergência só de contagem, sem caso faltando para as obrigações acima.
- Vermelho antes do verde (`bin/forge-testes --vermelho origin/develop --modulos test_modelo_ci`): `vermelho: base=e38e7371b5ff head=61a0d8eb9821 módulos=test_modelo_ci`; revertidos à base: changelog.d, skills/ci-cd/SKILL.md, ci.yml; `contagem: não prova (passa na base)=19; prova (asserção)=10; prova (exceção)=1`. Os 11 Preview provam (H=ok, B=falha/erro); os 19 que passam na base são herdados.
- Avaliador de expressões (`avaliar`, subconjunto `==`/`!=` unidos por `&&`): lido e exercitado. Forma fora do subconjunto falha por `assert` (não passa calada), caminho ausente vale '' como no Actions, e `roda` confere que o envio roda se, e só se, o teto rodou. Adequado ao `if` do modelo; um `||` ou `!` novo no `if` derruba o teste em vez de ser mal avaliado.
- Mutantes (`bin/forge-mutante tests/mutantes/v048-bp15-p4-preview.json`): `pedido=v048 rev=61a0d8eb9821`; M1 a M7 todos `morreu` (ci.yml:76, 76, 91, 82, 83, 85, 96). Nenhum sobrevivente da lista.
- `bin/forge-mutante --cobertura --base e38e7371b5ff`: `não coberto: templates/projeto/.github/workflows/ci.yml`; a checagem lê condição Python, o ci.yml é YAML e os 7 mutantes declarados cobrem uma por guarda mudada (condição de fork, variável, envio após teto, número, pasta, comparação, retenção).
- Suíte do módulo no head: `python3 -m unittest tests.test_modelo_ci`, 30 testes, OK. O restante da bateria vem do CI (linha `ci:`).
- Skill `ci-cd`: diff só encurta texto e acrescenta duas linhas de preview; sem regra afrouxada.
- Segurança: sem `pull_request_target`, sem `secrets` no job, ação fixada por sha, teto e pasta por env. Fora do meu domínio declarar seguro (`R-SEGURANCA`).
