---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-parecer-binario-plugin
commit: 5e6b8797e99fe200f257c3acf322fdaa2b32ab39
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-20
---
# Review: v049 (E1.3098, PR 1620, HOOK-PARECER-SEM-BINARIO-DO-PLUGIN)

## Achados
- A1 (recomendado) hooks/parecer.py:922 · o contorno deixa `<pedido>` para o agente preencher, mas o `verificar` já calcula `fc.pedidos_da_branch` logo abaixo; com um pedido só, o comando poderia sair pronto para rodar. Cartão depois do merge.

## Parecer
Aprovado. Diff de 4 commits sobre a base 465c892; código de produção em `hooks/parecer.py` (molde `CONTORNO_DO_PRAZO` com o forge-check de `CLAUDE_PLUGIN_ROOT` ou da raiz dos hooks, branch e base por `shlex.quote`) e `hooks/_comum.py` (`prazo_vencido` põe o contorno próprio na cauda de `bloquear`, depois do corte de 200 de `mensagem`, sem caractere de categoria invisível). Cerca de 16 linhas de código, um comportamento só (H1).

Os 2 `assertIn` com o esperado mudado (`tests/test_pr_hook_prazo.py:217`, `tests/test_pr_hook_rapido.py:95`): o texto antigo `Corrigir: rode antes forge-check pr` era o próprio defeito (binário do PATH). O esperado novo exige o comando inteiro, com `{RAIZ}/bin/forge-check`, `--ref feature/x`, `--base develop` e o início da citação `(em \``; é estritamente mais forte que o antigo e falha com os hooks da base (o texto da base não contém a raiz). O `returncode == 2` e o `R-REVIEW: o hook não decidiu` seguem afirmados nos dois. Não há afrouxamento de teste.

Afrouxamento real: não há. A recusa continua com saída 2, a mesma regra e o mesmo motivo até `Corrigir:`; o contorno próprio substitui o `CONTORNO_DO_TETO` exatamente como antes (`hook.contorno_do_prazo or CONTORNO_DO_TETO`); o heredoc pendente segue com o texto dele e ignora o contorno (teste `test_heredoc_pendente_ignora_o_contorno`). A cauda passa pelo mesmo filtro de invisíveis da citação (C-A6-1), provado com U+202E no teste novo. O rótulo `afrouxa-regra` pedido pela catraca é falso positivo por tocar controle.

Teto do corpus (+672 passos): conferi a conta. 7181720 + 672 = 7182392; o CI (parte 4/10, tmp a 3 níveis) mediu 7182852, menos 460 do nível a mais, dá 7182392; o delta local no 3.14 (7209609 para 7210281) é o mesmo +672; subprocessos iguais (6816) e 557 execuções. Sobre 7150166 o total fica em +0,4507%, dentro da alçada de +0,5% das ordens em vigor do dono. Folga restante até a alçada: cerca de 3500 passos (0,049%); o próximo item que mexer no caminho comum dos hooks deve olhar isso antes. O custo vem do `verificar` montar o contorno (Path, `shlex.quote`) no caminho sem resultado gravado, que o corpus percorre; aceitável.

Mutantes: as specs `tests/mutantes/v049-parecer-binario-plugin.json` e `-2.json` cobrem as guardas novas (contorno vazio no heredoc, filtro de invisíveis, base ausente, variável vazia); os `de` realinhados em `heredoc-donos.json`, `v0480-vigia-trava-critica.json` e `v046-pr-hook-prazo-6.json` preservam a mesma guarda que cada um barrava. Os 5 jobs de mutação do diff estão verdes no CI do head.

Testes: rodei só o novo, `python3 -m unittest tests.test_hook_parecer_binario`: 6 testes, OK. A suíte inteira, no CI. `bin/forge-testes` registra o teste novo no mapa `FORGE_CHECK`. Fragmento de changelog presente; `CHANGELOG.md` e versão intocados.

- ci: 5e6b8797e99fe200f257c3acf322fdaa2b32ab39 verde
