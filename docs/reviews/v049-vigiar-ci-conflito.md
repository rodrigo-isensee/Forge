---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-vigiar-ci-conflito
commit: 737f607d15cd4daa3f46caa9548f43fc6d950411
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-10
---
# Review: v049-vigiar-ci-conflito (PR 1387, E1.1397)

1.ª rodada do code review do corte 2 de ABRIR-PR-E-ENVIO-COM-CONFLITO-SEM-CI (E1.1378) no head 737f607d, base 261ce0da (develop). Cópia de revisão própria (`forge-copia clone --revisao`), um commit só no diff.

- ci: 737f607d15cd4daa3f46caa9548f43fc6d950411 verde
- ci, detalhe: `gh pr checks 1387` com as 10 partes da suíte, passos, pareceres, verificações longas, python 3.14, instalação, teto de pulados, árvore já provada, `bateria (suíte verde, falta parecer)`, `catraca` e `catraca (conferência)` em `pass`; runs 48578394748 e 48578395090 com `headSha` 737f607d e `success`; só `bateria (espera parecer)` pendente, que espera este parecer
- testes do diff: `python3 -m unittest tests.test_vigiar_ci`, 42 testes OK (os 6 novos da classe `Conflito` inclusos)
- mutantes: não rodei; a mutação oficial é do Controlador (`mutante-1387.log`, ainda ausente na hora deste parecer)

## O que li
- `bin/forge-vigiar-ci`: o `gh pr view` passa a pedir `mergeable`; em `veredito()`, `CONFLICTING` sai `fim=conflito` e 1 depois do teste de estado (MERGED com conflito residual segue MERGED, VCC5) e antes do rollup (rollup vazio não segura, V1). No laço, o verde só vale com `MERGEABLE`; UNKNOWN ou campo ausente relê até `TETO_MERGEABLE` (10) e sai `fim=erro` e 2. A saída `fim=` do valor lido passa por `escapar()`, sem linha forjada.
- Faz o que o corte pede, sem mais: o vigia deixa de esperar para sempre o PR em conflito (o GitHub não roda o CI nele) e de dar o verde de um head antigo. Código de produção: cerca de 15 linhas, dentro do H1.
- Guardas mudadas: a do `CONFLICTING` (VCC2, VCC3, VCC4, VCC5), a do verde sem `MERGEABLE` (VCC6, VCC8), o teto (VCC7) e o campo lido (VCC1, morto pela lista exata de chamadas em `test_pendente_e_depois_verde_sai_com_0`). Um mutante por linha de guarda, 8 no arquivo; cada ramo de falha tem teste de comportamento por subprocesso com `-I`.
- O gh falso do teste casa o prefixo `baseRefName"*`, mas a regra exata (item 12) fica na constante `LEITURA_DO_PR` e na asserção de `chamadas()`: o falso mais frouxo não esconde o campo ausente.
- Os fixtures crus de `test_rollup_vazio_ou_ausente_segue_esperando` não trazem `mergeable`, mas só a 3.ª resposta (pelo `pr()`, MERGEABLE) chega ao verde: o teste continua provando o que provava.
- `skills/esperar-estado/envio-longo.md` e o docstring descrevem `fim=conflito` (1) e o teto do UNKNOWN; fragmento em `changelog.d/`. Nenhum outro leitor da saída do vigia (grep em `bin/`, `hooks/`, `skills/`) precisa do novo valor: `forge_estado.py` só grava o batimento.

## Achados
- A1 (recomendado) bin/forge-vigiar-ci:219 · `incertos` soma leituras não consecutivas e nunca zera: verde-UNKNOWN, depois pendente por um push novo, depois verde-UNKNOWN de novo gasta o mesmo teto de 10. Zerar quando o veredito não é verde deixa o teto valer por head.

## Parecer
Aprovado. O comportamento pedido está implementado e coberto por testes de comportamento; os mutantes declarados cobrem cada guarda mudada; CI do head verde fora do agregador que espera o parecer. O A1 é recomendado: o caso exige três trocas de estado com o `mergeable` ainda não calculado, e o efeito é sair `fim=erro` mais cedo, nunca um verde falso.
