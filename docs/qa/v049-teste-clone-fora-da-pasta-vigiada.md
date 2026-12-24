---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-teste-clone-fora-da-pasta-vigiada
commit: afca06cca0ca230872ee384294476fa7b7ca4313
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-24
---
# QA: v049 E1.3721 (PR 1705, teste da sessão vigiada sem depender do TMPDIR)

- ci: afca06cca0ca230872ee384294476fa7b7ca4313 verde

Check-runs do head revisado lidos pela API: todos `success` ou `skipped`, com as 10 partes da suíte e o `teto de pulados`. Suíte e mutação completas não rodaram nesta máquina.

Diff de código contra `bb9a9754204e`: `tests/test_hooks.py` (2 linhas novas, 1 trocada) e o fragmento em `changelog.d/`. `hooks/`, `bin/` e `.githooks/` não mudam.

**Afrouxamento real: não.** Os mesmos asserts, sem `skip`, repetição nem troca de esperado; o `HOME` próprio só vale dentro do `mock.patch.dict` e o teste continua caindo quando a regra quebra (CT-05).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E1.3551: não cai com o `TMPDIR` dentro da pasta vigiada | CT-01 | pasta temporária dentro de `~/.forge-contrib` | passou |
| E1.3551: causa reproduzida (antes caía) | CT-02 | a mesma, no código da base | caiu como esperado |
| E1.3551: segue passando com o `TMPDIR` fora | CT-03, CT-04 | fora de `~/.forge-contrib` | passou |
| E1.3551: não afrouxa | CT-05 | pasta corrente fora da vigiada não vigia | caiu como esperado |

## Cenários e resultado real
Teste: `tests.test_hooks.Hooks.test_raiz_de_estado_no_clone_do_forge`, com `python3 -B -m unittest`. A troca de ambiente foi por `env HOME=<rascunho>/casa TMPDIR=...` e os hooks a aceitaram. "Dentro" é `casa/.forge-contrib/tmp` (conferido com `tempfile.gettempdir()`); "fora" é uma pasta irmã de `casa`. A base é a árvore de `bb9a9754204e` extraída por `git archive`; o código do head revisado é igual ao da cópia usada.

| CT | Código | `TMPDIR` | Resultado |
|---|---|---|---|
| CT-01 | head | dentro | `Ran 1 test ... OK` |
| CT-02 | base | dentro | `FAIL`, linha 1802, `assertFalse(_comum.sessao_vigiada(hook))`, `True is not false` |
| CT-03 | head | fora | `OK` |
| CT-04 | base | fora | `OK` |
| CT-05 | head com `hooks/_comum.py:285` trocado por `return True`, só na cópia descartável | dentro | `FAIL`, linha 1803, `True is not false` |

A queda de CT-02 é a que a segurança não repetiu.

## Vermelho antes do verde
A prova é o par CT-02 (vermelho) e CT-01 (verde). O `bin/forge-testes --vermelho bb9a9754204e --modulos test_hooks`, com o `TMPDIR` dentro, **não deu veredito** e não conta como prova:

```
vermelho: [1/1] test_hooks H 600.1 s, B 600.0 s; 1204 s no total
vermelho: base=bb9a9754204e head=23e7a723665c módulos=test_hooks (restrito por --modulos)
revertidos à base: changelog.d/v049-teste-clone-fora-da-pasta-vigiada.md, docs/security/v049-teste-clone-fora-da-pasta-vigiada.md
mantidos no HEAD: tests/test_hooks.py
test_hooks · sem veredito (prazo, sinal ou executor sem registro em H,B)
```

A correção está no próprio arquivo de teste, que a ferramenta mantém no HEAD nas duas cópias; por isso ela não separa o antes do depois neste diff. O `head=23e7a723665c` é o parecer de segurança sobre o head revisado, só documento. O `-k` não combina com `--vermelho`.

## Mutantes
Nenhuma linha de guarda mudou; não há spec do pedido a exigir. CT-05 é a conferência à mão de que o teste ainda pega a regra.
