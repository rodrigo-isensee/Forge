---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-prazo-do-git-sem-veredito
commit: dc15652d391ee5324bc8753b4dce6620fc775551
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-25
---
# QA: prazo do git sem veredito (E900.358, PR 1788)

Reprovado: o comportamento pedido funciona, mas a suíte do head está vermelha por causa da entrega.

## Achados
- A1 (bloqueante) tests/test_prazo_do_git_sem_veredito.py:13 · O `COBRE` põe o módulo novo no plano de `bin/forge-mutante`, e `test_forge_mutante_tem_regra_no_mapa_e_nao_cai_na_suite_completa` (tests/test_testes_tocados.py:713) exige a lista exata: falha no head e passa na base. No CI, parte 1/10 e `bateria` vermelhas.
- A2 (recomendado) bin/forge-testes:1764 · Prazo do git estourado no `rev-parse --show-toplevel` sai 1, também com `--vermelho` (o `forge-mutante` sai 2 no mesmo caso). Já era assim na base e fica fora de "resolver a referência"; mesma classe de falta de veredito.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Prazo na base sai 2 com o motivo, nas duas ferramentas | `test_prazo_na_base_sai_2_com_o_motivo` (duas classes) e sonda de prazo real | base | passou |
| Prazo no head sai 2 com o motivo, nas duas ferramentas | `test_prazo_no_head_sai_2_com_o_motivo` (duas classes) e sonda de prazo real | head | passou |
| Referência inexistente segue como antes | `test_sem_estouro_igual_a_hoje` (duas classes) e sonda | referência que não existe | passou |
| Outro erro do git segue como antes | `test_outro_erro_do_git_segue_como_hoje` (duas classes) | erro que não é prazo | passou |
| Os 8 mutantes declarados cobrem cada condição mudada | `--cobertura` local e check de mutação do CI | condição mudada | passou |
| A suíte do head fica verde | CI do PR | n/a | falhou (A1) |

## Cenários e resultado real

Módulo novo, `python3 -m unittest -v tests.test_prazo_do_git_sem_veredito`: `Ran 8 tests`, `OK`. Também `OK` pela descoberta (`discover -s tests`).

Sonda em repositório de brinquedo, com um `git` de mentira que dorme além do limite (limite reduzido a 2 s), sem injetar exceção:

| Chamada | Onde o git parou | Saída | stderr |
|---|---|---|---|
| `forge-testes --vermelho` | base; head | 2 | uma linha, `... TimeoutExpired); sem veredito.` |
| `forge-mutante SPEC --base` | base; head | 2 | idem |
| `forge-mutante SPEC` e `--rev` | referência pedida | 2 | idem |
| referência inexistente (`--vermelho`, `--rev`, `--base`) | não parou | 2 | a linha de "ilegível", como antes |
| `--cobertura` e `--conferir` (com e sem `--todas`) | base ou head | 2 | uma linha com o motivo (sem mudança) |
| `forge-testes --vermelho` | `rev-parse --show-toplevel` | 1 | A2 |

A1, rodada local com `-k test_forge_mutante_tem_regra_no_mapa`: no head `dc15652d`, `FAILED (failures=1)`, com `test_prazo_do_git_sem_veredito` a mais no plano obtido; na base `a26993d0`, `Ran 1 test`, `OK`.

Vermelho antes do verde, `bin/forge-testes --vermelho a26993d0d7ce95355806e8f33081747d33277dbf --modulos test_prazo_do_git_sem_veredito`:
```
vermelho: base=a26993d0d7ce head=dc15652d391e módulos=test_prazo_do_git_sem_veredito (restrito por --modulos)
revertidos à base: bin/forge-mutante, bin/forge-testes, changelog.d/v052-prazo-do-git-sem-veredito.md
mantidos no HEAD: tests/mutantes/v052-prazo-do-git-sem-veredito.json, tests/test_prazo_do_git_sem_veredito.py
contagem: não prova (passa na base)=4; prova (asserção)=4
```
Provam os quatro `test_prazo_na_base_*` e `test_prazo_no_head_*`; os quatro que passam na base guardam o que não muda.

Mutação: `forge-mutante --cobertura --base a26993d0` lista as três condições mudadas como cobertas, e `--conferir` confirma o trecho de cada spec no lugar. A rodada é a do CI no head: check-run `mutação (specs do diff)` 160356324464, `success`. O log dele não foi lido (host de logs fora da rede liberada), então a saída não está colada.

CI do head `dc15652d`: `suíte (python 3.12, parte 1/10)` (160355785001) e `bateria` (160359907773) com `failure`; as outras nove partes, mutação e instalação com `success`. Sem linha `ci:`.

## Afrouxamento
Afrouxamento real: não. Comparado com a develop, o diff não remove teste nem muda config ou regra; o prazo estourado passa de 1 para 2, e os dois códigos seguem diferentes de zero.

## Para a volta
Corrigir A1 e reenviar; o reteste olha o que `forge-check parecer delta` listar. A lista do teste de `tests/test_testes_tocados.py` e o `COBRE` têm de concordar.
