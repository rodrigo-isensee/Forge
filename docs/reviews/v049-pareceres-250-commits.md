---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-pareceres-250-commits
commit: a86c3525b0f81a6cd66d561ed034d3a0d3b1a488
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-14
---
# Review: v049 (PR 1454, Publicações do PR com 250 commits ou mais, revalidação da volta 1, E1.2129)

## Escopo lido
- Delta lido: `forge-check parecer delta docs/reviews/v049-pareceres-250-commits.md`, intervalo b394e8cb..a86c3525 sem o que veio da develop; no domínio só `.github/workflows/ci.yml` (comentário A6, linha 722), `tests/mutantes/v049-catraca-publicacoes-ci-a1.json` e `tests/test_ci_workflow.py`.
- Head a86c3525 = a4d79f89 (código da volta 1) + pareceres de segurança, devops e QA + a junção da origin/develop b7dd7169 feita por mim. Conflito só em `docs/reviews/v049.md`: ficou a versão da develop, e o parecer da 1.ª rodada do PR 1454 veio para este arquivo. A junção não muda código, teste nem CI da branch (diff contra a develop: só os arquivos do item e os pareceres).

## Conferência da volta
- A1 resolvido: `env_git` dá ambiente limpo (`sem_manutencao`, HOME e config global isolados) a todo git de `pr_grande` e ao checkout de `test_e1965_ataque_git_que_falha_derruba`; a parte 5/10 do CI, antes vermelha, está verde.
- A2 resolvido: as duas specs da guarda ci.yml:706 seguem `-ge 250 ]`; `test_forge_mutante` verde na parte 6/10.
- A3 resolvido: `bin/forge-mutante --cobertura --base a516d1ea` dá como cobertas ci.yml:706 (2), 707, 708 e 709 (3), todas em `tests/mutantes/v049-catraca-publicacoes-ci-a1.json`, cada uma com teste do ramo de falha (head diferente do 2.º pai, `rev-list` que falha com a mensagem da lista, 240 contra 250 da API, acima de 1000). O teste novo de `rev-list` usa um git falso que só falha em `rev-list` e repassa o resto ao git real, mesma regra do passo.
- A4 resolvido: o comentário A6 diz o teto 1000 e o risco de rate limit, que cai fechado.
- O ajuste do teste de 240 commits (API com 100+100+50, o que a API real devolve) deixa a sonda fiel; o mutante da guarda do mínimo de 250 continua morto.
- Mutação: cito o QA (`docs/qa/v049-pareceres-250-commits.md`), todos os mutantes da spec mortos em a4d79f89; minha rodada foi recusada pelo semáforo de carga (load1/nproc 1.00, teto 0.75), e o código não mudou desde então.

## Parecer
Aprovado. A volta corrige os três bloqueantes e o recomendado sem tocar a lógica do passo; a falha fechada se mantém, e a junção da develop só moveu o parecer comum para o arquivo da branch.
- ci: a86c3525b0f81a6cd66d561ed034d3a0d3b1a488 verde
`gh pr checks 1454`: suíte 10/10, bateria (passos, pareceres, python 3.14, verificações longas), instalação, catraca (conferência) e teto de pulados verdes; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.
