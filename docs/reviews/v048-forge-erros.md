---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-forge-erros
commit: d6287dd7fb13ac2656529a8c4c2e0441fec6a959
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (forge-erros, P1 de erros-pela-ferramenta, PR 1075, revalidação da volta 2, E14.1045)

Delta lido: `forge-check parecer delta docs/reviews/v048-forge-erros.md`, intervalo `459cebee..d6287dd7` (código num commit só, `d6287dd7`): `bin/forge_erros.py:105-106`, `tests/test_forge_erros.py` (teste novo `test_erro_depois_do_fim_e_ate_agora_recusa` e expectativa nova em `test_primeira_retro_vale_do_inicio_declarado_inclusive`) e `tests/mutantes/v048-forge-erros-8.json` (M54). Os commits de parecer do intervalo ficam fora do domínio.

## Verificação
- ci: d6287dd7fb13ac2656529a8c4c2e0441fec6a959 verde
- `gh pr checks 1075` no head d6287dd7: suíte 1/10 a 10/10, instalação, bateria (passos, verificações longas, python 3.14, pareceres), catraca e catraca (conferência), teto de pulados e árvore já provada em `pass`; só `bateria (espera parecer)` pendente, à espera do parecer.
- `python3 -m unittest tests.test_forge_erros`: 26 testes, OK.
- `bin/forge-mutante tests/mutantes/v048-forge-erros-8.json --processos 1`: M50 a M54 morreram (M54 em `bin/forge_erros.py:106`).
- `bin/forge-mutante --cobertura --base 459cebee`: rc 0; `bin/forge_erros.py:106` coberta por M54.
- Tamanho (H1): `bin/forge_erros.py` com 150 linhas, no teto, sem exceder; um comportamento.

## Revalidação
- A3 da segurança (erro depois do fim da janela): `janela()` passa a devolver o motivo `depois do fim da janela` para todo erro da janela aberta (`desde`) com `fim < quando <= agora()`; a promoção não passa enquanto a retro não cobre o anotado até agora. O erro datado depois de `agora()` não conta, e o teste o prova com o relógio fixado e restaurado no `tearDown` da `Base`.
- A expectativa nova da primeira retro é consequência direta da regra: `l2` (09:00) fica depois do fim 08:59 e antes do `agora` fixo, logo é recusado. A cadeia de retros e a variante do fim recuado (sonda S3) viraram teste. O mérito da ameaça fica com o parecer de segurança.

## Parecer
Aprovado. A guarda nova tem teste do ramo de falha e mutante que morre, e o arquivo fica no teto de 150 linhas.
