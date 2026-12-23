---
tipo: qa
contrato: 1
pedido: release-0.50.5
branch: melhoria/release-0.50.5-base-main
commit: d227937d8ce7f087a0b7b69120702bf0dfa37f36
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-23
---
# QA: release-0.50.5, base do CI no teste dos rotulados (E2.25, PR 1676)

Aprovado. O diff contra `22b8db5b` é uma linha de `tests/test_catraca.py`: a chamada `regras` passa `GITHUB_BASE_REF` vazio. Valores esperados, asserções, `tests/catraca.py`, código de produção e `tests/config.json` não mudam.

- ci: d227937d8ce7f087a0b7b69120702bf0dfa37f36 verde

Run 51348176559: suíte 3.12 partes 1 a 10, teto de pulados, instalação e mutação com sucesso, além da catraca.

Afrouxamento real: **não**. O teste segue exigindo o mesmo `(0, "rotulados: incompleta (RuntimeError)\n")`. A conferência da lista da main com a base lida do Actions continua coberta por `test_api_sem_o_pr_atual_decide_pela_base_do_actions`, que passa `main` e `develop` explícitos (lido, não rodado à mão).

A causa bate com o defeito do PR 1674: o job 158613944186 tem `FAIL` neste teste e `FAILED (failures=1, guarda=1)`; na base, só `GITHUB_BASE_REF=main` o reproduz.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E2.23: o teste não herda a base do CI | `test_catraca.RotuladosDaLeva` no head, três ambientes | `main`, `homolog`, variável ausente | passou |
| E2.23: o defeito existia | a mesma classe na base | `main` | falhou na base, como esperado |

## Cenários e resultado real
Python 3.14, `python3 -m unittest tests.test_catraca.RotuladosDaLeva`:

| `GITHUB_BASE_REF` | base `22b8db5b` | head `d227937d` |
|---|---|---|
| `main` | rc=1, 14 testes, 1 falha | rc=0, 14 testes |
| `homolog` | rc=0, 14 testes | rc=0, 14 testes |
| ausente | rc=0, 14 testes | rc=0, 14 testes |

### Vermelho antes do verde
Feito à mão pela tabela acima: a mudança é o próprio teste, sem código de produção a voltar à base, e o brief limita a rodada à classe. Falha observada na base com `main`:

```text
FAIL: test_modo_local_pede_token_repositorio_e_pr_e_nunca_imprime_o_token
AssertionError: Tuples differ: (1, 'rotulados: incompleta (RuntimeError)\[377 chars])\n') != (0, 'rotulados: incompleta (RuntimeError)\n')
```

Sem linha de guarda mudada: não há mutante a declarar.

## O que não rodou
- O CI do PR 1676 tem a `develop` como base. O ambiente com base `main` foi provado aqui só pela classe, com a variável definida à mão; o CI do PR para a main é a prova final.
- Suíte inteira na estação: lida no CI.
