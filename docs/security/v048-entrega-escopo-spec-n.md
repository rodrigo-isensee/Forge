---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-entrega-escopo-spec-n
commit: 04fd55082f1f005684212afb09c3be75549e1e03
parecer: reprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (ENTREGA-ESCOPO-SPEC-N, PR 1032, 1ª rodada, E14.527)

Revisor: security-engineer, não o autor. Diff lido por inteiro: `5beee0a5..04fd5508` (`bin/forge-check`, `tests/test_forge_check_entrega.py`, `tests/mutantes/v048-entrega-escopo-spec-n.json`, fragmento do changelog).

- ci: 04fd55082f1f005684212afb09c3be75549e1e03 vermelho (run 46298396890: suíte parte 4/5 falhou em `test_hooks_volta_corpus.CorpusDaVoltaUnica.test_corpus_nos_dois_hooks`, interpretador 6096056 acima do teto 6094950; partes 1 a 3 ainda pendentes na leitura)

Gatilhos: controle do Forge (conferência da entrega, `forge-check entrega`, que acusa arquivo fora do escopo declarado no brief selado).

## Achados
- A1 (bloqueante) bin/forge-check:11021 · le_a_pasta_de_casos aceita qualquer literal "hooks" (chave do manifesto, pasta hooks/ da raiz) e o nome da pasta em qualquer literal: teste declarado que não lê tests/hooks/<pasta>/ isenta os casos dela (S1, S2, S3)

## Sondas
- S1 · escopo_declarado("## Entregar\n- x (E1)\n- arquivos: bin/app, tests/test_forge_check_versao_livre.py\n", "melhoria/x", ".", HEAD)("tests/hooks/parecer/qualquer.json") · espera: None · obtido: tests/test_forge_check_versao_livre.py (caso do teste declarado)
- S2 · mesmo brief com tests/test_maquina.py, nome tests/hooks/pesado/qualquer.json · espera: None · obtido: tests/test_maquina.py (caso do teste declarado)
- S3 · mesmo brief com tests/test_agentes_clone.py, nome tests/hooks/pesado/qualquer.json · espera: None · obtido: tests/test_agentes_clone.py (caso do teste declarado)

## Detalhe dos achados
**A1.** Evidência: `bin/forge-check:11018-11022`. A primeira condição é `\bFIXTURES\b|["']hooks["']`, e a segunda aceita `"<pasta>"` em qualquer literal. Na árvore do head, os três testes das sondas não leem `tests/hooks/`: `tests/test_forge_check_versao_livre.py:21` tem `"hooks": "./hooks/hooks.json"` (chave do manifesto) e `:64` `self.commit("parecer")`; `tests/test_maquina.py:14` lê `RAIZ / "hooks"` (o código dos hooks) e `:218` `self.hook("pesado", ...)`; `tests/test_agentes_clone.py:19` lê `parent.parent / "hooks"` e `:212` `rodar_hook("pesado", ...)`. Rodei a regra contra os 285 testes do head: ela casa com 50 testes, e uma parte deles só pela chave ou pela pasta `hooks/` da raiz. Caminho de ataque: um autor com brief que declara um desses testes edita ou apaga casos em `tests/hooks/parecer/` ou `tests/hooks/pesado/`. Esses arquivos são o corpus dos hooks de controle, lido por `tests/test_hooks.py` e não pelo teste declarado. A conferência da entrega, que existe para acusar o arquivo fora do declarado, sai `escopo: ok`. Isso fere o requisito do brief: nenhum arquivo de outro teste passa a contar como declarado, e um texto no teste não abre isenção. Severidade: média. É um controle de processo; o code review continua de pé, mas a isenção some do relatório que o revisor lê. Correção mínima: a primeira condição passa a exigir que a fonte aponte para `tests/hooks`, nunca só o literal `"hooks"`: o texto `tests/hooks`, ou `"tests" / "hooks"`, ou `Path(__file__)...parent / "hooks"` com um só `.parent`. Também entra no teste novo um caso de recusa com cada uma das três formas das sondas (chave `"hooks"` de manifesto, `RAIZ / "hooks"`, `parent.parent / "hooks"`), mais o mutante que devolve o literal `"hooks"` sozinho. Esforço: P. Dono: o autor de E14.505 (faixa `bin/forge-check`).

Fora dos achados, conferidas sem defeito:
- Spec -N (`:10995`, `:11005`). Exige `fullmatch` e que `<slug>.json` esteja declarado por igualdade exata (glob e `pasta/` não valem). `[\w.-]` não aceita `/`, então o caminho não sai de `tests/mutantes/`. O grupo guloso não confunde slugs: `x-1-2.json` procura `x-1.json`, e `y-2.json` com `x.json` declarado segue fora (teste `test_spec_n_de_outro_slug_segue_fora`).
- Fragmento da marca (`:11007-11009`). Exige `slug` `marca-*`, `CHANGELOG.md` declarado por igualdade, o nome direto em `changelog.d/` e a ausência no head (`ls-tree` com `cod == 0` e saída vazia). O git que falha não isenta, e o fragmento que segue no head também não. O nome da branch vem do `Branch:` do brief selado e não do autor. A regra também isentaria apagar `changelog.d/README.md` numa branch de marca, o que `forge-changelog release` nunca faz (`bin/forge-changelog:343` o exclui). Não vejo ali caminho de ataque com ganho, então não abro achado.
- O caso de hook (`:11010-11014`) só considera itens `tests/test_\w+\.py` exatos, e `git show` com código diferente de 0 não isenta. O defeito está só na heurística de A1.

O CI vermelho não é achado meu: é o teto de custo do corpus dos hooks. Os hooks carregam `bin/forge-check`, e o código novo no módulo sobe a contagem do interpretador. A causa provável é este PR; o dono é o autor, com o tech-lead. Mesmo sem A1, isso impede a aprovação.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: leitura do diff, sondas locais (chamada direta de `escopo_declarado` e `le_a_pasta_de_casos` no head), varredura da heurística contra todos os `tests/test_*.py` do head, `python3 -m unittest tests.test_forge_check_entrega` (9 testes, OK) e o log do job vermelho do CI. `gitleaks`, `zizmor`, `actionlint` e Semgrep não foram usados: o delta não traz segredo nem workflow.
