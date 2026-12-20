---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-c1-selo-suite-inteira
commit: 1aa9ec6d8eb13dd8854fe86b9b1e017f4af7ce2b
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-19
---
# QA: v049 · selo da suíte inteira (PR 1583, E1.2928, revalidação do delta 5d75e5b7..1aa9ec6d)

- ci: 1aa9ec6d8eb13dd8854fe86b9b1e017f4af7ce2b verde
`gh pr checks` do head: tudo verde (suíte 10 partes, mutação das 3 specs do diff, árvore já provada, teto de pulados, instalação 3.14), fora `bateria (pareceres)` já verde, `bateria` (pendente, espera este parecer) e `catraca`/`catraca (conferência)`, vermelhos só por `R-CONFORMIDADE` (mudança em `ci.yml` e `scripts/arvore-testada.py` pede o rótulo `afrouxa-regra` do dono): bloqueio do dono, não é achado. O A1 da rodada anterior (guarda `if selo:` lida como apagada) sumiu: a guarda agora é `type(selo) is not str`, com mutante.

**afrouxamento real: não.** O delta troca o `if selo:` por duas guardas que endurecem: `selo` que não é `str` (None) reprova com "selo sem árvore" e `selo` fora de 40 hex (vazio, 39) reprova com "árvore do selo fora do formato". Mudança de comportamento olhada: antes, selo vazio fazia o passo `suíte inteira, árvore testada ` (só o prefixo) provar; agora reprova. O único chamador passa a árvore do commit, e o controle (árvore no formato, com o passo) segue provando. Nada afrouxa o que o hook decide.

## Critério → teste → resultado (delta)
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| C1.4 selo sem árvore ou fora do formato não prova | `test_arvore_testada` · `test_c1_4_selo_sem_arvore_no_formato_nao_prova` (None, vazio, 39 hex, controle válido) | selo None, vazio, 39 caracteres | passou |
| C1.4 guardas de tipo e de formato provadas por mutação | mutantes de `scripts/arvore-testada.py:228` e `:230` (spec `v049-c1-selo-suite-inteira.json`) | `if False` em cada guarda | morreram |
| Demais CA da 1.ª rodada (S1-a, C1.2, C1.3, C1.5, C1.6) | sem mudança no domínio fora das guardas; aprovados em 5d75e5b7 | n/a | mantidos |

## Execução (head 1aa9ec6d; delta: `scripts/arvore-testada.py`, `tests/test_arvore_testada.py`, spec de mutantes)
- Afetados à mão: `python3 -m unittest tests.test_arvore_testada` · `Ran 39 tests ... OK` (rc=0).
- Vermelho antes do verde: `bin/forge-testes --vermelho 5d75e5b711c33c16f00a104b88debc7303d241de --modulos test_arvore_testada` · rc=0 · `vermelho: base=5d75e5b711c3 head=1aa9ec6d8eb1 módulos=test_arvore_testada` · `test_c1_4_selo_sem_arvore_no_formato_nao_prova · H=ok · B=falha · prova (asserção)`; `contagem: não prova (passa na base)=38; prova (asserção)=1`; nenhum cai no head.
- Mutantes: `bin/forge-mutante tests/mutantes/v049-c1-selo-suite-inteira.json --base 5d75e5b711c33c16f00a104b88debc7303d241de` · `base=5d75e5b711c33c16f00a104b88debc7303d241de mb=5d75e5b711c33c16f00a104b88debc7303d241de rev=1aa9ec6d8eb13dd8854fe86b9b1e017f4af7ce2b` · as guardas de `scripts/arvore-testada.py:228` e `:230` saíram `morreu`; a rodada trouxe 13 linhas `morreu`, nenhum sobrevivente, nenhum sem veredito.
- Cobertura: `bin/forge-mutante --cobertura --base 39dd2bda296ef12019ed41a835e1775ae2b59781` · linhas 228 e 230 `coberta` pelos dois mutantes novos; nenhuma linha de guarda mudada sem mutante (a `apagada` do A1 sumiu).
- Janela de carga: n/a (sem E2E nem velocidade); `forge-mutante` registrou load1/nproc 0.00 (teto 0.75) no início da rodada.
