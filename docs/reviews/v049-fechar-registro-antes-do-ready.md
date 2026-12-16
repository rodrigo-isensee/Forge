---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-registro-antes-do-ready
commit: 44160e30bc3b53fa48b8e9933a783f4f35b186ea
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-15
---
# Review: v049 (E1.2433, PR 1541, E1.2387)

- ci: 44160e30bc3b53fa48b8e9933a783f4f35b186ea verde

Run 49666922108 (head 44160e30): suíte 10/10, bateria (passos, pareceres, python 3.14, verificações longas, suíte verde falta parecer), instalação, mutação (lista das specs e specs do diff `tests/mutantes/v049-fechar-diz-pronto.json`), teto de pulados e árvore já provada verdes; Catraca (run 49666922264) e Obsoletas verdes. O head atual (c0c98cc1) só soma o parecer do QA em `docs/qa/`.

## Escopo conferido
Diff inteiro de `b6ae261d..44160e30` (um commit, 3 arquivos, nenhum em `bin/`): `git diff --quiet b6ae261d 44160e30 -- bin/` sai 0, então o `bin/forge-fechar` não muda, como a etapa pede.
- `tests/test_fechar_rascunho.py:46`: o teste embrulha o `gh` falso num script que imprime `MARCA-GH-PR-READY` só quando o chamado é `pr ready` e depois faz `exec` do falso original (o registro das chamadas segue igual). A marca e o `echo` do registro (`bin/forge-fechar:2751`) saem no mesmo stdout do processo, sem buffer entre eles (builtin do bash, filho herda o descritor), então a ordem das linhas é a ordem real; teste determinístico.
- As asserções exigem uma marca só, uma linha de registro só (`registro: o rascunho #9 vira pronto`) e o índice do registro menor que o da marca. Se o `pr ready` ganhar outra forma de chamada, a contagem 1 da marca falha alto, sem passar calado.
- O caminho do falso vai com `shlex.quote` no script gerado; o ambiente vem do `setUp` de `test_fechar.Fechar` (FORGE_FECHAR_TESTE, ambiente próprio), sem herdar o do revisor.
- `tests/mutantes/v049-fechar-diz-pronto.json`: M3 troca a ordem das duas linhas (`echo` do registro e `"$gh" pr ready`); o `de` bate com `bin/forge-fechar:2751-2752` (`forge-mutante --conferir --base b6ae261d`: o trecho de cada spec do diff está no lugar).
- `changelog.d/v049-fechar-registro-antes-do-ready.md`: fragmento presente, `CHANGELOG.md` intocado.
- Tamanho (H1): 0 linha de código fora testes e documentação; um comportamento. Commit único em Conventional Commits, com o id da etapa.

## Testes e mutantes
- `python3 -m unittest tests.test_fechar_rascunho` (ambiente limpo, `env -i`): 5 testes, OK.
- `forge-mutante --ids M3 --processos 1 tests/mutantes/v049-fechar-diz-pronto.json`: `M3 · morreu · bin/forge-fechar:2751`.
- `forge-mutante --cobertura --base b6ae261d`: só a spec editada, nenhuma guarda sem mutante (o diff não toca guarda).

## Sondas

## Parecer
Aprovado. O teste prova a ordem do registro antes do `gh pr ready` por comportamento (saída real do script com o `gh` falso marcado), o mutante que inverte a ordem morre e o `bin/forge-fechar` fica sem mudança. Sem achados.
