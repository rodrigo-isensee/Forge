---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-test-forge-ambiente-limpo
commit: 84f8f617fa796fff3c99e1eef54df2598b8e24fa
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-23
---
# Review: v049-test-forge-ambiente-limpo (PR 1695, E1.3573; revalidação E1.3585)

## Achados
- A2 (recomendado) tests/test_forge.py:9378 · a leitura não acusa `env=os.environ.copy()`, `os.environ | {...}`, `dict(**os.environ)`, `env=com_gh_falso()` nem `env=sem_manutencao()`, que herdam tudo. Nenhuma está no arquivo hoje. Sugestão: acusar essas formas também no valor do `env=`.

## Sondas
- S1 · módulo test_forge com config vigiado temporário: teste da isca, depois um teste que grava `[user]` nele · espera: tearDownModule acusa a mudança · obtido: 1 erro, tearDownModule (test_forge)
- S2 · a mesma sonda na ordem inversa: a sujeira antes do teste da isca · espera: tearDownModule acusa a mudança · obtido: 1 erro, tearDownModule (test_forge)

## Revalidação
Delta lido: `forge-check parecer delta`, intervalo `3cf49d6242c5bedb1aaacb1bd41e1dde00257170..84f8f617fa796fff3c99e1eef54df2598b8e24fa`; no domínio, só `tests/test_forge.py`.

**A1 (era bloqueante): resolvido.** A suíte de dentro roda com `setUpModule` e `tearDownModule` vazias, e a foto do `guarda_git` da suíte de fora sobrevive. Repeti as S1 e S2 com todos os casos de `MUDADOS`: a guarda acusa a sujeira gravada antes e a gravada depois do teste da isca; sem sujeira, 0 erros.

**O teste das S1 e S2 cai sem o conserto?** Sim. Numa cópia descartável, `test_a_suite_de_dentro_nao_cala_a_guarda_do_config`:

| Variação | Resultado |
|---|---|
| com o conserto | passa |
| sem `sem_guarda` no `with` | falha em S1 e S2 |
| só `setUpModule` trocada | falha em S1 e S2 |
| só `tearDownModule` trocada | falha em S2 |

**Toca a config real?** Não. O teste grava só num arquivo de pasta temporária, `config_comum` é trocada por ele enquanto a suíte roda e `_estado` é restaurado no fim. O hash do `.git/config` da cópia testada, do clone de revisão e do repositório principal ficou igual depois das quatro rodadas, inclusive nas que falham.

**`MINIMO`:** o piso de 18 passou a atributo da classe e segue valendo no teste da isca; só o teste novo o baixa para 1, dentro do próprio `with`, para rodar com um caso.

**Afrouxamento real: não.** O que havia vinha do A1 e saiu com ele; o delta não tira teste nem asserção.

## Parecer
Aprovado. O único bloqueante está resolvido e tem teste que falha sem o conserto. O A2 segue recomendado e não devolve.

Da 1.ª rodada, fora do delta e sem mudança: as 32 chamadas mantêm as variáveis que definiam, nenhuma perdeu uma de que precisava, e o custo do teste da isca vale a prova que ele dá.

A suíte inteira e a mutação ficaram no CI, lidas com `gh pr checks 1695` no `commit:`: concluídas e verdes; só `bateria (espera parecer)` estava pendente.

- ci: 84f8f617fa796fff3c99e1eef54df2598b8e24fa verde
