---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-g2-r4-origin-git-lido
commit: d604e1614213f1b0d3fe7029fdba6237267eb329
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049 (E1.426, código do E1.418, G2 R4, PR 1216)

## Parecer
Aprovado no d604e161 (rodada 1). Diff `086cb87f..d604e161`, um commit: bin/forge_pareceres.py (+1 −4), tests/test_forge_pareceres.py (+9), a spec `tests/mutantes/v049-g2-r4-origin-git-lido.json` (M1) e o fragmento `changelog.d/v049-g2-r4-origin-git-lido.md`.

- Escopo: só a leitura do `origin` em `repositorio_do_remoto` (bin/forge_pareceres.py:128) muda; o `try/except` com `subprocess.run` herdando o ambiente sai e a chamada passa pelo `git_lido` (:317), que tira as variáveis `GIT_*` e soma os `-c` de `SEM_CONFIG_DA_COPIA`. O regex `REMOTO`, a `Recusa` e o resto da função ficam iguais; nenhum outro chamador muda.
- Equivalência dos ramos de erro: sem `git` ou com tempo esgotado, o antigo dava `url = ""` e o `git_lido` devolve `(128, "")`; sem `origin`, os dois devolvem o stdout vazio. A `Recusa` segue igual nos três casos (`test_c23_sem_origin_ou_origin_fora_das_formas` verde).
- Teste novo `RemotoDoPr.test_c23_origin_por_git_config_no_ambiente_ignorado`: comportamento, sem ler a fonte. O subcaso `url.<outro>.insteadOf` é o que mata o M1; o subcaso `remote.origin.url` é só guarda de regressão, porque o `git remote get-url` devolve a primeira URL (a da config local), e a do ambiente vem depois. Sondas com git puro num repositório temporário: com `GIT_CONFIG_*` de `remote.origin.url` o get-url segue `https://github.com/dono/repo.git`; com o `insteadOf` passa a `https://github.com/outro/projeto.git`.
- Guardas do diff: uma linha mudada (:128), um mutante declarado (M1), com o `de` igual ao texto da fonte e o `para` igual à chamada antiga; não rodei mutante (brief: roda no CI diário).
- Tamanho (H1): 1 linha de código somada, 4 removidas; um comportamento só.
- R-NEUTRO: nada de projeto; os nomes `dono/repo` e `outro/projeto` são os mesmos fictícios dos testes vizinhos.
- Testes afetados: `tests.test_forge_pareceres` 179 OK (d604e161, ambiente limpo, um processo).
- CI: `gh pr checks 1216` no d604e161 verde em todos os checks fora `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer e o rótulo.

- ci: d604e1614213f1b0d3fe7029fdba6237267eb329 verde
- suíte: d604e1614213f1b0d3fe7029fdba6237267eb329 rc=0 módulos=test_forge_pareceres
