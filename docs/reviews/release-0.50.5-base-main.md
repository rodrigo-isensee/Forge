---
tipo: review
contrato: 1
pedido: release-0.50.5
branch: melhoria/release-0.50.5-base-main
commit: d227937d8ce7f087a0b7b69120702bf0dfa37f36
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-23
---
# Review: release-0.50.5, base do CI no teste dos rotulados (E2.24, PR 1676)

- ci: d227937d8ce7f087a0b7b69120702bf0dfa37f36 verde

Run 51348176559, neste commit: suíte 10/10, instalação, mutação das specs do diff, passos, verificações longas e teto de pulados em success.

## Parecer
Aprovado, sem achados. Afrouxamento real: **não**. O diff contra `22b8db5bf190eb7d1e588b9e844d989be3aa32ce` é uma linha de `tests/test_catraca.py`: a chamada passa `GITHUB_BASE_REF` vazio. Nenhum valor esperado, asserção, isenção, configuração ou linha de produção muda.

**A causa é a declarada?** Sim. Com a API sem resposta, `conferir_lista_da_main` (`tests/catraca.py:2045`) decide a base pelo `GITHUB_BASE_REF`. O teste simula a API fora do ar e herdava a variável do CI: no PR para a main, a conferência da lista entrava e devolvia 1. A catraca está certa; o teste é que dependia do ambiente.

**O conserto resolve?** Sim. Rodei a classe `tests.test_catraca.RotuladosDaLeva` (14 testes):

| Commit | `GITHUB_BASE_REF` | Resultado |
|---|---|---|
| 22b8db5b (antes) | main | 1 falha, com o texto "lista da main: incompleta" |
| d227937d | main, develop, homolog, vazia e ausente | OK nas cinco |

**O teste deixa de cobrir algo?** Não. A falha fechada com a base `main` tem teste próprio, `ListaDaMain.test_api_sem_o_pr_atual_decide_pela_base_do_actions`, com mutante declarado em `tests/mutantes/v048-rotulo-lista-da-main-2.json`. Nenhum dos dois muda.

**Sobra outro teste com o mesmo defeito?** Não encontrei. Em `bin/`, `hooks/`, `scripts/`, `tests/` e `.github/`, só `tests/catraca.py` lê a variável. No PR 1674, para a main, a parte 7/10 foi a única da suíte a falhar. A prova final é o CI do PR para a main com este commit, porque o CI deste PR roda com a base develop.
