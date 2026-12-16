---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-selar-repositorio
commit: 86910fa68c6ea01d26b065c8a65d230b98e08f6c
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-16
---
# Review: v049-selar-repositorio (PR 1558, revalidação E1.2554)

Revalidação (H3) do review de fe8b210 no head 86910fa, só o delta. Instância distinta do autor.

Delta lido (`forge-check parecer delta docs/reviews/v049-selar-repositorio.md`, intervalo fe8b210b..86910fa6, domínio código e testes): `bin/forge-check`, `changelog.d/v049-selar-repositorio.md`, `skills/checagem-do-brief/por-tema.md`, `tests/mutantes/v049-selar-repositorio-5.json`, `tests/test_selo_repositorio.py` (commits e35c811b, 86910fa6).

## Achados
- A2 (bloqueante) bin/forge-check:12356 · regressão do delta: ancorar só no texto fixo de `linha_da_copia_local` solta a linha da cópia reescrita. Trocar "criada no repositório do código com" por "criada com" e o sha pelo da develop dá rc=0 (S1, S2); em fe8b210 reprovava. Sugestão: brief com `Repositório:` sem a linha canônica reprova.

## Sondas
- S1 · `copia_fora_do_sha` com Revisar-sha `a`*40 e, em `## Ler`, a linha "- cópia: `git -C /r worktree add --no-track -b melhoria/x-parecer-tl-cccccccccccc /wt/y <c*40>`" · espera: reprova (a cópia diverge do Revisar-sha) · obtido: em fe8b210 reprova; em 86910fa passa
- S2 · `brief gerar --codigo-em`; na linha da cópia, "criada no repositório do código com" vira "criada com" e o sha do `worktree add` vira o da develop; `brief selar --sem-selar` · espera: rc=1 · obtido: rc=0, "campos derivados em dia"

## Parecer
Reprovado pelo A2. O que o delta pede está resolvido:
- A1 anterior (review, citação de cópia de outra rodada reprovava): `copia_fora_do_sha` lê só as linhas que casam `COPIA_NO_CODIGO`. `test_s1_copia_de_rodada_anterior_citada_fora_da_linha_nao_reprova` é a minha S1 (sufixo velho e `worktree add` com outro sha fora da linha) e espera rc=0; o mutante de `bin/forge-check:12356` em `tests/mutantes/v049-selar-repositorio-5.json` (filtro trocado por `if True`) o mata.
- A5 da segurança (grafia): o último token do `worktree add` e o fim do sufixo `-parecer-` (por `rsplit`) são comparados literalmente ao Revisar-sha e a `sha[:12]`. Os testes S7 (ref), S8 (maiúsculas), S9 (sha curto), sufixo em maiúsculas e sufixo de outro tamanho reprovam sem regravar o brief; os mutantes de `bin/forge-check:12357` e `:12358` no mesmo arquivo voltam cada regex antiga, um mutante por linha de guarda. A linha gerada (cópia entre crases e o ramo `<branch>-parecer-<papel>-<sha12>` no `-b`) passa: a sonda do caso legítimo dá sem reprova. O fechamento do A5 é da segurança (`R-SEGURANCA`).
- O A2 bloqueia por ser defeito provado e regressão deste delta (a S1 pegava em fe8b210), na família do A4 e do A5, com o mesmo gatilho (brief editado antes do selo). A correção é pequena: no brief de parecer com `Repositório:`, a falta da linha canônica (`COPIA_NO_CODIGO`) reprova, com um teste da S2 e um mutante dessa guarda. Os briefs gerados sempre trazem a linha, e a citação do A1 continua passando.

Documentação (`por-tema.md`) e changelog batem com o código do delta. Cerca de 5 linhas de código mudadas em `bin/forge-check`, dentro do H1; commits em Conventional Commits. Rodei aqui `python3 -m unittest tests.test_selo_repositorio` com ambiente limpo: 34 casos, OK. A mutação do `-5.json` é do CI (verde abaixo).

- ci: 86910fa68c6ea01d26b065c8a65d230b98e08f6c verde
Run `CI` 49791909378 no head: suíte 10/10, as 5 specs de mutação do diff (o `-5.json` incluso), instalação, verificações longas e `bateria (pareceres)`; `catraca (conferência)` do run 49792648577 verde. Só `bateria (espera parecer)` pendente.
