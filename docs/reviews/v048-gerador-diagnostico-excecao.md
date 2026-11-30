---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-gerador-diagnostico-excecao
commit: 4d72669b5e49d374e5b16b9f984c75a1beea491b
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-28
---
# Review: v048 exceção do gerador como gerador vermelho (#979, GERADOR-DIAGNOSTICO-EXCECAO, E14.76)

1ª rodada completa no head 4d72669b (Base-sha 8c29c299, E14.79). Diff: scripts/gerar-derivados.py (+14/-3, 1 função nova e 1 ramo; H1 folgado), tests/test_gerar_derivados.py (2 testes), tests/mutantes/v048-gerador-diagnostico-excecao.json (3 mutantes) e o fragmento changelog.d/v048-gerador-diagnostico-excecao.md.

- ci: 4d72669b5e49d374e5b16b9f984c75a1beea491b verde
- ferramenta: `bin/forge-mutante tests/mutantes/v048-gerador-diagnostico-excecao.json`: M1 e M2 (scripts/gerar-derivados.py:49) e M3 (:66) morreram. `--cobertura --base 8c29c299`: as duas linhas de guarda mudadas cobertas; `--conferir --base 8c29c299`: trechos no lugar.
- testes do diff: `python3 -m unittest tests.test_gerar_derivados`: 12 OK. `scripts/gerar-derivados.py --conferir` na cópia: rc=0, derivados em dia.

## O que conferi
- Requisito (E14.76): no `--conferir`, gerador que sai com rc 1 e traceback antes caía em "desatualizado"; agora o ramo `excecao()` vem antes e diz "gerador vermelho (exceção em <gerador>): <última linha do traceback>", com rc 1 (falha fechada mantida). Fora do `--conferir` o rc e a classe ("gerador vermelho") já eram os mesmos; só o texto ganhou a exceção, coerente com a docstring.
- Os outros ramos ficam iguais: rc 0 nunca é exceção (guarda `rc == 0` primeiro, provada por M2 e `test_traceback_citado_com_rc_0_nao_e_excecao`); rc 1 sem traceback segue "desatualizado" e rc 3 segue "gerador vermelho (rc=3)" (testes anteriores verdes).
- Teste de comportamento, não de texto da fonte: gerador falso real com `raise RuntimeError`, nos dois modos, afirma a linha inteira, a ausência de "desatualizado" e de "Traceback" na saída. Subprocesso do gerador com `-I` e sem `GIT_*` (já existente).
- `saida.splitlines()[-1]` só roda com o traceback presente, então a saída não é vazia; o traceback vai ao stderr, concatenado por último, e a última linha é a da exceção.
- Commit único, Conventional Commits em português com a etapa; fragmento de changelog presente; R-NEUTRO e R-CUSTO sem toque. Segurança é do `security-engineer` (R-SEGURANCA), citada e não refeita.

## Parecer
Aprovado. Faz o que a E14.76 pede, com rc 1 mantido, guarda nova com mutante morto e teste do ramo de falha; o CI do head está verde fora os checks que esperam parecer ou rótulo.
