---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-entrega-escopo-spec-n
commit: 0f1092fa81f6ac9ccf9685edf39b3b8f86e1c611
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (ENTREGA-ESCOPO-SPEC-N, PR 1032, volta 1, E14.570)

Revisor: tech-lead, não o autor. Revalidação pelo delta: li só a saída de `forge-check parecer delta docs/reviews/v048-entrega-escopo-spec-n.md`, intervalo `04fd5508..0f1092fa`, com `bin/forge-check`, `bin/forge-testes`, `tests/mutantes/v048-entrega-escopo-spec-n.json`, `tests/mutantes/v048-entrega-escopo-spec-n-2.json` e `tests/test_forge_check_entrega.py`.

- ci: 0f1092fa81f6ac9ccf9685edf39b3b8f86e1c611 verde

## Parecer
Aprovado. O A1 e o A2 da 1ª rodada (`commit` 04fd5508) estão resolvidos.

- **A1 (custo do corpus):** `SPEC_N` e `CASO_DE_HOOK` passam a ser texto e são compilados só no uso (`re.fullmatch`). Por isso, carregar o módulo não compila mais nada. O teto não foi remedido. `test_hooks_volta_corpus.CorpusDaVoltaUnica.test_corpus_nos_dois_hooks` passa à mão no head, e as cinco partes da suíte do CI passam no run 46308387560.
- **A2 (git que falha):** o teste `test_git_que_falha_nao_isenta_o_fragmento` usa um head de 40 zeros, e o `ls-tree` sai com 128 e saída vazia. O mutante M9 vai na spec `-2` e morre.
- **A1 da segurança:** quem dá o parecer dele é a segurança. Do lado do código, `le_a_pasta_de_casos` agora só aceita um teste que aponta para `tests/hooks`. As três formas recusadas (a chave do manifesto, `hooks/` da raiz e `parent.parent`) estão em `test_hooks_que_nao_e_a_pasta_dos_casos_segue_fora`, e o M10 morre. Conferi a regex: com `.resolve().parent.parent`, o segundo `.parent` impede o casamento, porque ela exige `/` logo depois do primeiro.
- **Vermelho por asserção:** `declarado` afirma que `escopo_declarado` recebe o `head` (`inspect.signature`) antes de chamá-lo. Assim, contra a base, o teste falha por asserção, não por `TypeError`.
- **Mapa do forge-testes:** muda só a linha que acrescenta `test_forge_check_entrega` à tupla `FORGE_CHECK`, como pede a exceção delegada pelo dono.
- Os mutantes M1, M5 e M7 foram realinhados ao texto novo, e M1 a M10 morrem (`bin/forge-mutante`, 1 processo). Como na 1ª rodada, o M2 morre por erro, e isso basta.
- O delta acrescenta umas 6 linhas líquidas em `bin/forge-check` e fica dentro do teto H1.
