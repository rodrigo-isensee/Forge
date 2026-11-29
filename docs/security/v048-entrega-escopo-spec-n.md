---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-entrega-escopo-spec-n
commit: 0f1092fa81f6ac9ccf9685edf39b3b8f86e1c611
parecer: reprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (ENTREGA-ESCOPO-SPEC-N, PR 1032, volta 1, E14.572)

Revisor: security-engineer, não o autor. Delta lido com `forge-check parecer delta`: `04fd5508..0f1092fa`. No domínio: `bin/forge-check`, `bin/forge-testes` e `tests/test_forge_check_entrega.py`. As specs de mutante ficam fora do domínio. A rodada anterior está no git.

- ci: 0f1092fa81f6ac9ccf9685edf39b3b8f86e1c611 verde

Gatilhos: controle do Forge (conferência da entrega, `forge-check entrega`).

## Achados
- A1 (bloqueante) bin/forge-check:11022 · aberto (parcial): S1 a S3 corrigidas, mas um texto ainda isenta. "tests/hooks/<pasta>/" num comentário, docstring ou string de repositório temporário casa as duas condições; test_forge.py, test_volta_por_delta.py e o próprio teste novo isentam pastas que não leem (S4 a S7)

## Sondas
- S4 · escopo_declarado(brief com bin/app, tests/test_forge.py, "melhoria/x", ".", 0f1092fa)("tests/hooks/parecer/qualquer.json") · espera: None · obtido: tests/test_forge.py (caso do teste declarado)
- S5 · mesmo brief com tests/test_volta_por_delta.py, nome tests/hooks/parecer/qualquer.json · espera: None · obtido: tests/test_volta_por_delta.py (caso do teste declarado)
- S6 · mesmo brief com tests/test_forge_check_entrega.py, nomes tests/hooks/conformidade/qualquer.json e tests/hooks/pesado/qualquer.json · espera: None · obtido: tests/test_forge_check_entrega.py (caso do teste declarado), nos dois
- S7 · le_a_pasta_de_casos('# os casos ficam em tests/hooks/parecer/\nx = 1\n', "parecer") · espera: False · obtido: True

## Detalhe dos achados
**A1, estado da volta.** As três formas das sondas da 1ª rodada agora ficam fora: `escopo_declarado` devolve None para `test_forge_check_versao_livre.py`, `test_maquina.py` e `test_agentes_clone.py`. O teste novo de recusa (`test_hooks_que_nao_e_a_pasta_dos_casos_segue_fora`) cobre as três. O requisito do brief, porém, segue sem cumprimento: um texto no teste não pode isentar os casos de uma pasta que ele não lê.

Evidência: `bin/forge-check:11022`. A âncora `tests/hooks\b` aceita o texto em qualquer lugar da fonte. A segunda condição aceita `tests/hooks/<pasta>/` também em qualquer lugar. Com isso, uma única ocorrência de `tests/hooks/<pasta>/`, num comentário, numa docstring ou numa string de dado, satisfaz as duas condições (S7).

Casos reais no head, conferidos contra todos os `tests/test_*.py`:
- `tests/test_forge.py:4882` traz `"alvo": "tests/hooks/"`, um evento sintético. O arquivo também tem os literais `"parecer"`, `"agentes"` e `"estado"`, e com isso isenta `tests/hooks/{agentes,estado,parecer}/` sem ler nenhuma dessas pastas (S4).
- `tests/test_volta_por_delta.py:1625` grava `tests/hooks/x/caso.json` num repositório temporário e tem o literal `"parecer"`, o que isenta `tests/hooks/parecer/` (S5).
- `tests/test_forge_check_entrega.py`, o teste declarado deste mesmo PR, traz `"*/*.json"` e `tests/hooks/<pasta>/` dentro das strings de fixture (`:14` e seguintes). Ele isenta as 14 pastas de `tests/hooks/`, sem ler nenhuma (S6).

Caminho de ataque: um autor com brief que declara um desses testes edita ou apaga casos em `tests/hooks/parecer/` ou em outra pasta. `test_forge.py` é declarado com frequência. Esses casos são o corpus dos hooks de controle, e a conferência da entrega sai `escopo: ok`. Severidade: média, porque é um controle de processo e o code review continua de pé.

A culpa é em parte minha: a correção mínima da 1ª rodada propôs aceitar "o texto `tests/hooks`" como âncora, e esse texto continua sendo só texto. O critério não mudou. A1 dizia "teste declarado que não lê tests/hooks/<pasta>/ isenta os casos dela", e é o que S4 a S7 provam.

Correção mínima, das duas opções a preferida é a primeira:
1. Tirar a terceira regra (caso de hook) de `realinhado_do_declarado`. Quem muda casos de `tests/hooks/<pasta>/` passa a declará-los no brief, pelo nome ou pelo padrão da pasta, que a conferência já aceita. Ficam sem heurística a errar e sem custo de `git show` por item. O teste passa a afirmar que o caso de hook segue fora.
2. Se a isenção precisa ficar, a fonte é lida pelos tokens: comentários e docstrings saem, e a pasta precisa aparecer como segmento de caminho na mesma expressão da âncora (`FIXTURES / "<pasta>"`, `FIXTURES.glob("<pasta>/…")`, `RAIZ / "tests/hooks/<pasta>/…"`). Nesse caso, S4 a S7 entram como casos de recusa no teste, mais o mutante que devolve `tests/hooks\b` sozinho.

Esforço: P na opção 1, M na 2. Dono: o autor de E14.505 (faixa `bin/forge-check`).

Fora do achado, no delta, conferido sem defeito:
- `SPEC_N` e `CASO_DE_HOOK` viraram texto e são compilados no uso (`re.fullmatch`). A semântica é a mesma de antes: `fullmatch` e o declarado por igualdade exata. O CI do corpus (partes 1 a 5) está verde no head.
- Falha do git (`test_git_que_falha_nao_isenta_o_fragmento`): o head `0`×40 faz o `ls-tree` sair diferente de 0, e o fragmento segue fora. O teste prova a condição `cod == 0`.
- A asserção de assinatura em `declarado` (`inspect.signature`) só troca o erro por uma falha legível e não abre nada.
- `bin/forge-testes:169` acrescenta `test_forge_check_entrega` ao mapa `FORGE_CHECK`. É só a escolha de testes afetados, sem efeito em controle.

`python3 -m unittest tests.test_forge_check_entrega`: 11 testes, OK. Ou seja, o teste novo passa e não pega S4 a S7.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas usadas:
- `forge-check parecer delta`;
- sondas locais por chamada direta de `escopo_declarado` e `le_a_pasta_de_casos` no head;
- varredura da heurística contra todos os `tests/test_*.py` do head, pasta por pasta;
- o teste do módulo;
- `gh pr checks`.

`gitleaks`, `zizmor`, `actionlint` e Semgrep não foram usados: o delta não traz segredo nem workflow.
