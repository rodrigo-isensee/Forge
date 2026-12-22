---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-heredocs-teto-cpu
commit: a6a1ee3f123051ff9d503326d5442ed598923cb7
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-22
---
# QA: v049-heredocs-teto-cpu (E1.3278, volta 1: E1.3280)

Revalidação do delta `ceb333676..a6a1ee3f1` (lista de `forge-check parecer delta`): `hooks/conformidade.py` (filtro `alguma_regra_alcanca` mantém a regra `so_forge` de `~/` fora do Forge, como o laço), o teste novo e as três specs de mutantes. O parecer anterior (aprovado em `ceb333676`) segue valendo para o resto, que não mudou.

- ci: a6a1ee3f123051ff9d503326d5442ed598923cb7 verde
Lido de `gh pr checks 1650` no head: tudo concluído e verde (suíte 10 partes, teto de pulados, instalação, mutação das 6 specs do diff e da lista, árvore provada), fora `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer e o rótulo do dono.

## Critério → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O filtro não pula a regra `so_forge` de `~/` fora do Forge: o veredito com o filtro é igual ao do laço inteiro (A1 do review e da segurança) | `FiltroDasRegras.test_so_forge_do_home_vale_fora_do_forge_como_no_laco` | regra `so_forge` com caminho `~/`, sem manifesto do Forge; controle: o laço inteiro barra | passou |
| Demais obrigações do filtro e da leitura única | testes do parecer anterior, sem mudança além do auxiliar `guarda(pol=)` | as do parecer anterior | passou no CI do head |

## Vermelho antes do verde
Rodado por mim, `bin/forge-testes --vermelho ceb333676 --modulos test_hook_conformidade_custo` (base: o head do parecer anterior; o teste novo vai no HEAD, `hooks/conformidade.py` volta à base):

```
vermelho: base=ceb333676a7d head=a6a1ee3f1230 módulos=test_hook_conformidade_custo (restrito por --modulos)
revertidos à base: docs/qa/v049-heredocs-teto-cpu.md, docs/reviews/v049-heredocs-teto-cpu.md, docs/security/v049-heredocs-teto-cpu.md, hooks/conformidade.py
tests.test_hook_conformidade_custo.FiltroDasRegras.test_so_forge_do_home_vale_fora_do_forge_como_no_laco · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=5; prova (asserção)=1
```
O teste novo cai na base (o filtro pulava a regra do home) e passa no head. Os cinco "não prova" são os testes antigos, que já passavam na base `ceb333676`, como esperado.

## Mutação
Valem pelo job do CI no mesmo sha, todos `pass`: `mutação (specs do diff)` das specs `v049-heredocs-teto-cpu`, `-2` e `-3` (28 s, 39 s, 14 s), mais as três specs antigas realinhadas, e `mutação (lista das specs)`. Nada rodado de novo à mão, como o brief manda.

Delta de mutantes: a spec `-3` ganha o mutante da condição `startswith("~/")` (remove o termo; só o teste novo o mata) e as specs principal e `-2` realinham o trecho `de` das guardas do filtro para o texto que agora termina em `or`, com o mesmo `para` enfraquecido e a mesma lista de `testes`: nada enfraquecido. `bin/forge-mutante --cobertura --base ceb333676` lista a única condição mudada (`hooks/conformidade.py:2304`) coberta por três mutantes declarados.

## Janela de carga
Sem medida de CPU local: o cgroup desta máquina não expõe `cpu.pressure`. Esta rodada não mediu velocidade; o delta é uma condição a mais numa construção feita uma vez por decisão, e o teste do orçamento de heredocs e o teto ficam intactos e verdes no CI do head.

## Resultado
Aprovado. O defeito apontado pelo review e pela segurança está fechado com teste vermelho antes do verde. Nenhum bug aberto.
