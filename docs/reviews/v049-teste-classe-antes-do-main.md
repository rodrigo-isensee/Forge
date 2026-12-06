---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-teste-classe-antes-do-main
commit: 3f0415709d988092941bfef1ee363328b8421672
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-06
---
# Review: v049 (E1.758, PR 1282, revalidação da volta 1)

Revalidação (H3, `R-REVIEW`): delta lido `forge-check parecer delta docs/reviews/v049-teste-classe-antes-do-main.md`, intervalo `5a69dc0b..3f041570`, no domínio só `tests/apoio_sandbox.py`, `tests/mutantes/v049-teste-classe-antes-do-main.json` e `tests/test_apoio_sandbox.py` (conserto do A1 do QA). A 1.ª rodada (E1.725, head 5a69dc0b) vale para o resto.

- ci: 3f0415709d988092941bfef1ee363328b8421672 verde

CI lido em `gh run list` e `gh pr checks 1282`: runs CI, Catraca e Obsoletas de 3f041570 `completed success`; o head do PR (a9191c66) só soma o parecer do QA em `docs/qa/` e também está todo verde, suíte 10/10, instalação e teto de pulados inclusos.

## O que foi conferido no delta
- **Conserto do A1 do QA:** `identificador` troca o prefixo `__main__.` pelo nome do arquivo só quando o `__main__.__file__` resolvido está em `tests/` (`AQUI`); `-c` (sem `__file__`) e arquivo de fora seguem com o ID `__main__.`, fora de `PODEM_PULAR`, e reprovam. Não abre a lista fechada para script alheio.
- **Cenário do A1 reproduzido no head:** `python3 tests/test_atualizar.py` dá `OK (skipped=3)`, nenhuma linha `PODEM_PULAR` na saída (no 5a69dc0b, segundo o QA, `failures=3`).
- **Teste do ramo de falha:** `test_rodado_direto_de_tests_vale_pelo_nome_do_arquivo_e_de_fora_reprova` cobre os três ramos (tests/ pula, fora reprova, sem `__file__` reprova), com `sys.modules["__main__"]` remendado, sem ler o texto da fonte. `python3 -m unittest tests.test_apoio_sandbox`: 24 testes, OK.
- **Guardas do diff:** uma linha de guarda nova (`if ident.startswith("__main__.") and arquivo and ...`), com 2 mutantes declarados (desligar a guarda; tirar a condição da pasta). `bin/forge-mutante --processos 1 tests/mutantes/v049-teste-classe-antes-do-main.json`: M1 morreu, M2 morreu.
- **Tamanho (H1):** +11 linhas de código em `tests/apoio_sandbox.py` (módulo de apoio dos testes), um comportamento.

## Achados
- A1 (recomendado) tests/test_main_por_ultimo.py:23 · Falso negativo: atribuição de topo depois do main (`X = 1`, `B = type(...)`) não é acusada; rodado direto, teste acima que use X dá NameError. Sondado: `depois_do_main` devolve [] nos dois casos. Acusar todo nó de topo depois do bloco fecha a classe.
- A2 (recomendado) tests/test_main_por_ultimo.py:29 · `PASTA.glob("test_*.py")` não desce a `tests/evals/` (3 arquivos de teste); hoje limpos pela varredura com rglob, mas sem guarda. `rglob` cobre.

## Parecer
Aprovado no head 3f041570. O delta da volta 1 fecha o A1 do QA (rodada direta de arquivo de tests/ volta a pular pela lista), sem afrouxar a lista fechada para arquivo de fora nem para `-c`, com teste dos três ramos e os 2 mutantes mortos. A1 e A2 da 1.ª rodada seguem recomendados e viram cartão depois do merge (`R-REVIEW`).
