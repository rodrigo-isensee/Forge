---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-pendentes-forge-dono
commit: d6dbf6c0d5f609a8be7ee6a150dd024b91ad92d3
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-08
---
# Review: v049 (E1.1029, PR 1333, lote 104 item 2, cartão MUTANTE-SPEC-ANTIGA-ANCORA-FORA-DA-FONTE), 1.ª rodada

Li o diff inteiro, d5f4827e..d6dbf6c0: 4 arquivos, +8 −9. O `bin/forge_dono.py` não muda.

- escopo: os dois mutantes de `tests/mutantes/v0441-o4-resposta.json` (vale a última pergunta; a ambiguidade com escolhas válidas ainda volta) e o de `tests/mutantes/v0441-review-3.json` (a marca sem acento) ganharam contexto até o `de` aparecer uma vez só em `bin/forge_dono.py`. As três linhas saíram de `tests/fixtures/mutantes-pendentes.txt` (de 26 para 23). Nada além do que o cartão pede.
- âncora certa, além de única: cada trecho antigo casava duas vezes (linhas 251 e 347, 262 e 352, 112 e 182). A âncora nova fica na linha que o teste declarado exercita: em `cmd_resposta` (347 e 352) para os testes de `Resposta` e em `marcas` (112) para a marca sem acento. Contei com `str.count`: o `de` de cada um aparece 1 vez e o `para`, nenhuma.
- mutantes (rodei eu, com 1 processo): os três morreram, em `bin/forge_dono.py:347`, `bin/forge_dono.py:352` e `bin/forge_dono.py:112`. O `forge-mutante --conferir --base d5f4827e` diz "conferidas: o trecho de cada spec do diff está no lugar".
- testes afetados (FORGE_SUITE_PROCS=1, um por vez): `tests.test_forge_mutante.ConferirTodas.test_toda_spec_do_forge_confere_com_a_fonte_fora_as_pendentes` passou, e os 3 testes declarados de `tests.test_forge_dono.Resposta` também.
- classe T, sem guarda nova nem mudada: não precisa de mutante novo. O fragmento `changelog.d/v049-pendentes-forge-dono.md` existe e o commit segue o Conventional Commits.
- ci: d6dbf6c0d5f609a8be7ee6a150dd024b91ad92d3 verde
- checks do sha revisado: todos concluídos e verdes, `instalação (python 3.14)` e as 10 partes da suíte inclusas, fora `bateria (espera parecer)`, que espera o parecer.

## Parecer
Aprovado no head d6dbf6c0.
