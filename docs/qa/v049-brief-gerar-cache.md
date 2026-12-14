---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-brief-gerar-cache
commit: 716518d67510e733939b43c55d45d0b7a8cd7736
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-14
---
# QA: v049, PR 1491 (BRIEF-GERAR-LENTO, cache e frescor do `brief gerar`), revalidação da volta 1 (E1.2215)

Código testado: `716518d6`, só o delta `f2d326ee..716518d6` (testes, `tests/catraca.py`, spec de mutantes, fragmento do changelog). A rodada completa do `f2d326ee` (CT-1 a CT-4, sondas, saída igual à base) segue valendo: nenhum arquivo de `bin/` mudou no delta. Cópia só minha em `~/.forge-contrib/wt/v049-brief-gerar-cache-qa-engineer-2`, HEAD destacado. O achado A1 da rodada anterior (o `except` de `historico_do_pedido` sem teste nem mutante) está fechado.

- ci: 716518d67510e733939b43c55d45d0b7a8cd7736 verde
- `gh pr checks 1491`: suíte 10/10, bateria (pareceres, passos, python 3.14, verificações longas, suíte verde), instalação, mutação das duas specs do diff, teto de pulados e árvore já provada verdes; o único vermelho é `catraca` (falta o rótulo do dono, não é falha do código). O PR já avançou para `f347358f`, que só soma pareceres de review e segurança em `docs/`.
- Janela de carga (cgroup, sem `cpu.pressure`; `cpu.stat`): no fim da rodada `usage_usec 112573805622`, `throttled_usec 15143283078`; no início, `usage_usec 110904665948`. A rodada de mutantes foi recusada uma vez por carga (load1/nproc 1.00, teto 0.75) e repetida com a máquina folgada (0.00); os veredictos abaixo vêm da segunda tentativa.

## Critério → teste → resultado
| Obrigação (achado da volta) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1: pedido inexistente no `brief gerar` recusa limpo (rc 2), nada gravado | `PedidoIlegivelNoGerar.test_pedido_inexistente_recusa_limpo_com_rc_2` e o mutante do `except` de `historico_do_pedido` | arquivo do pedido ausente; zero briefs gravados | passou; mutante morto |
| A2 do review: módulos `bin/forge_check_*` protegidos pela catraca | `PoliticaDeConformidade.test_modulo_do_forge_check_e_protegido` e o mutante da lista `PROTEGIDOS` | prefixo `bin/forge_check_` com mudança sem rótulo | passou; vermelho provado; mutante morto |

## Cenários e resultado real
- **Vermelho antes do verde** (`bin/forge-testes --vermelho f2d326ee571f52fe741014d5511fc732cc9979e6 --modulos test_trilha_forge_check,test_catraca`, rc 0): `vermelho: base=f2d326ee571f head=716518d67510 módulos=test_trilha_forge_check,test_catraca (restrito por --modulos)`; revertidos à base `tests/catraca.py`, o fragmento e os docs; mantidos no HEAD os dois arquivos de teste e a spec. `tests.test_catraca.PoliticaDeConformidade.test_modulo_do_forge_check_e_protegido · H=ok · B=falha · prova (asserção)`. Contagem: `não prova (passa na base)=551; prova (asserção)=1`.
- **O teste do pedido inexistente não prova no vermelho, e é esperado:** o `except` com `OSError` já estava no `f2d326ee` (o delta só acrescenta o teste, nenhuma linha de `bin/`), então ele passa na base (`H=ok · B=ok`). Quem o prova é o mutante dele (abaixo): sem o `OSError` o teste dá erro. É teste de regressão de guarda existente, não de código novo.
- **Mutantes do delta** (`bin/forge-mutante tests/mutantes/v049-brief-gerar-cache.json --base f2d326ee571f52fe741014d5511fc732cc9979e6`; saída: `base=f2d326ee571f52fe741014d5511fc732cc9979e6 mb=f2d326ee571f52fe741014d5511fc732cc9979e6 rev=716518d67510e733939b43c55d45d0b7a8cd7736`, `apoio de teste no diff: tests/catraca.py · todos os mutantes entram`):
  - guarda do `except` de `historico_do_pedido` (`bin/forge-check:11944`): `morreu`, com `(erro)` do teste declarado sob o mutante, que passa sem ele;
  - guarda da lista `PROTEGIDOS` (`tests/catraca.py:50`): `morreu`;
  - as seis guardas anteriores (`bin/forge-check:11770` a `11989`): todas `morreu`, uma delas por `(erro)` (`11771`).
  Nenhum sobrevivente. Cada guarda nova do delta tem o seu mutante e o seu teste; o diff não muda outra condição Python (o resto é tupla de dados e texto de changelog).
- **Equivalência do `bin/`:** `git diff f2d326ee..716518d6 --stat` não lista arquivo de `bin/`; a saída igual à base byte a byte (CT-3, CT-4) não precisa ser refeita.
- **Pendência do parecer anterior, ainda aberta:** os 36 arquivos `v049-qa-engineer-511.md` a `-546.md` que meus testes ad hoc deixaram em `~/.forge-contrib/docs/briefs/` seguem pedindo que o Jarvis os apague (o hook me nega; pasta do Jarvis). Não afeta o código.

## Fora do que testei
- O oráculo automático de equivalência byte a byte (A3 do review) é do review; não o repito.
