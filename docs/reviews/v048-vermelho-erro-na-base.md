---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-vermelho-erro-na-base
commit: 30a42c678373c8327e1d3040db32acd703695847
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-30
---
# Review: v048 (E14.719, PR 1050, 1ª rodada, b8a052cd..30a42c67)

## Achados
- A1 (recomendado) skills/qa-testing/SKILL.md:57 · o texto do rc 2 diz "erro do próprio módulo de teste" e não cita a classe nova `prova (exceção)`; quem lê a skill não sabe que a exceção do próprio teste na base agora prova. Uma frase basta, num cartão.
- A2 (recomendado) bin/forge-testes:801 · `ImportError` em ERROS_DE_CARGA é inalcançável: o mesmo nome está em ERROS_DE_API e sai `prova (API ausente)` antes (l. 915-920). Tirar do conjunto ou comentar, para o leitor não supor que o import quebrado cai em sem veredito.

## Verificação
- ci: 30a42c678373c8327e1d3040db32acd703695847 verde
- Escopo: 2 commits (52a57d03 E14.701, 30a42c67 E14.715); o diff contra o Base-sha toca só bin/forge-testes, o teste, a spec de mutantes e o fragmento do changelog; a linha de docs/melhoria/faixa-forge-testes.md saiu do diff.
- Local: `unittest tests.test_testes_tocados.ClassificacaoDoVermelho` mais os 2 testes novos de `Vermelho`: 18 testes OK.
- Mutantes: `bin/forge-mutante --processos 1 tests/mutantes/v048-vermelho-erro-na-base.json`: M1 (l. 919), M2 e M3 (l. 923) morreram. `--cobertura --base b8a052cd`: l. 923 coberta por M2 e M3.
- Ponto do brief (erro de carga e do módulo ou setup sem veredito): sonda direta em `da_base` + `classificar`, H=ok: módulo com ValueError na carga, `_FailedTest` com SyntaxError, setUpModule com KeyError, TabError e ModuleNotFoundError fora de `removidos` no próprio teste saem `sem veredito`; setUpClass de teste que já existia sai `não prova (herdada da base)`; RuntimeError do próprio teste sai `prova (exceção)`. Nenhum vira prova falsa.
- Tamanho (H1): cerca de 9 linhas de código em bin/forge-testes, dentro do teto.

## Parecer
Aprovado. A guarda nova (bin/forge-testes:923) só dá `prova (exceção)` quando a entrada da base é a do próprio teste (`b.id == h.id`); a entrada herdada do módulo, do setUpClass ou do setUpModule tem outra chave em `da_base` e segue sem veredito (M2 a mata), e o erro de carga do próprio teste (sintaxe, indentação, módulo ausente) também (M3 e o teste de ponta a ponta com rc 2). O `prova (exceção)` entra em PROVA, contado no resumo (l. 1082), e o rc 0 sai só com ele. A troca do teste do A3 antigo (l. 1184) acompanha a regra nova: a FileNotFoundError do próprio teste fora de `removidos` agora prova, e o caso sem veredito passou a ser o do setUpClass, que é o que o comentário da l. 917 descreve. A1 e A2 são de texto, viram cartão.
