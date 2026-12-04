---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-testes-tocados-lento
commit: a0971417b7aaf13e2a260d8e800a3d93db49e542
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-04
---
# QA: v049 testes-tocados-lento (PR 1183, E1.213)

- ci: a0971417b7aaf13e2a260d8e800a3d93db49e542 verde

Diff lido (base b4403ea8): só `tests/test_testes_tocados.py` e o fragmento de changelog. Nenhum código de produção muda.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| mesmas asserções, nenhuma afrouxada | CT-01: `python3 -m unittest tests.test_testes_tocados` no head | 217 testes, o mesmo número da base | passou (217, OK) |
| tempo menor | CT-02: o mesmo módulo na base e no head, mesma máquina | n/a | base 184 s, head 148 s |
| o cache não esconde mudança entre testes | CT-03: mutante manual, cache de `textos_dos_testes` sem a guarda `Path(raiz) == RAIZ` | raiz de brinquedo diferente da árvore real | morreu: 1 falha em 86 testes (`-f`) |
| cache só da árvore real | CT-04: leitura do diff | a raiz de brinquedo vai sempre ao `original(raiz)`; o plano guardado é só de `RAIZ` | conferido |

## Cenários e resultado real
- CT-01 head: `Ran 217 tests in 147.646s · OK (skipped=1)`. O pulado é o `MedidaDaVagaPesada` (sandbox: /proc de outro namespace de pid); no CI não há esse pulado e o job `teto de pulados` passou. Na base, os mesmos 217: `OK (skipped=1)`, 183.9 s.
- CT-03: troca de `da_raiz() if Path(raiz) == RAIZ else original(raiz)` por `da_raiz()`; resultado `Ran 86 tests in 9.354s · FAILED (failures=1)` (parou no primeiro, `-f`). O teste que protege a guarda existe e cai. Arquivo restaurado com `git checkout`.
- CT-04: os textos de `tests/` e `importados` (função pura do texto) são guardados; nenhum teste escreve em `RAIZ` (as escritas vão a `Path(t)` e `self.dir`). O plano da árvore real (`PLANOS_DA_RAIZ`) é por caminho, de uma árvore e um script que não mudam durante a execução. Os testes só leem as tuplas devolvidas, sem mutá-las.
- Vermelho antes do verde: não se aplica; o pedido não adiciona regra nem correção, é desempenho de teste com as 217 asserções iguais.
- Carga na máquina abaixo de 2 durante as rodadas; só este módulo rodou, nunca a suíte inteira.
- CI do head (`gh pr checks 1183`): bateria (todas as partes), 10 partes de suíte, catraca, instalação e teto de pulados, todos pass; os `skipping` são do evento de push na develop.
