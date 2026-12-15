---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-teste-p3-intermitente
commit: 489fccae63fc622225f1864d7327472bfc0271ab
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-15
---
# Review: v049 (E1.2292, PR 1506, teste do prazo do P3)

Revisão de instância diferente da autora, no head `489fccae`. Diff: `tests/test_fechar_p3_sem_execucao.py` (prazo 4 para 6, limite 4 para 5, comentário) e o fragmento `changelog.d/v049-teste-p3-intermitente.md`. O `bin/forge-fechar` não muda.

## Parecer
Aprovado. O limite novo separa o prazo inteiro da carência com folga, e a margem do lado do prazo inteiro é garantida pela aritmética, não por sorte de agenda.

- Lado do prazo inteiro (falso vermelho). O `esperar_ci` (`bin/forge-fechar:1629` e `:1647`) sai quando `SECONDS - t0 >= prazo`. As duas leituras do `$SECONDS` são inteiras e truncadas, então a diferença só chega a 6 depois de mais de 5 s reais. Uma sonda local em bash 5.3 confirma: 12 laços de `$SECONDS - t0 < 2`, com o tempo real medido por `$EPOCHREALTIME`, ficaram entre 1,046 e 2,015 s, nunca 1 s ou menos. O `dt` do teste ainda soma a partida do processo e os passos antes do P3. Assim, `dt >= 5` com prazo 6 é piso estrito e não cai por resolução. O limite antigo (`dt >= 4` com prazo 4) tinha piso real de pouco mais de 3 s, o que explica os 3,46 e 3,71 s do CI.
- Lado da carência (mutante sobrevivente). Prazo de 2 intervalos de 1 s: sai entre uns 1,05 e 3 s reais, mais a partida. A distância até 5 s é de uns 2 s, o bastante para um runner lento. Medi um mutante que só encurta a espera e mantém o código de saída 1 (`prazo=$((intervalo * 2))` no `local` de `bin/forge-fechar:1629`). O teste reprovou nas 3 rodadas pelo `dt`, com 2,47, 2,54 e 2,43 s. Isso bate com a faixa de 1,8 a 3,0 s relatada pela autora. Um mutante que força a carência pelo caminho real (`[ -n "${4:-}" ] && [ "$4" != "$2" ]` trocado por `true`, `bin/forge-fechar:1634`) também morre, mas pelo código de saída (0 != 1), antes do `dt`.
- Custo: o teste fica uns 2 s mais longo (6,7 s locais, 3 rodadas verdes). É aceitável.
- Checklist: faz só o que o cartão pede (E1.2285). Sem guarda nova nem mudada no diff, então não há mutante a declarar em `tests/mutantes/`. O comentário em `tests/test_fechar_p3_sem_execucao.py:56` explica o porquê do número. O commit segue Conventional Commits. O fragmento de changelog está presente e o `CHANGELOG.md` não foi tocado. Neutro (`R-NEUTRO`).
- Testes semelhantes (`tests/test_forge_pesado.py:161` e `tests/test_pre_push_trava.py:249`) já usam tolerância abaixo do prazo e não dependem do `$SECONDS`. Não há outro caso da mesma classe no diff.

CI do head (PARECER-LE-O-CI): o `gh pr checks 1506` no `489fccae` está todo verde, com as 10 partes da suíte, instalação e mutação. Fica pendente só `bateria (espera parecer)`, que espera este parecer.

- ci: 489fccae63fc622225f1864d7327472bfc0271ab verde
