---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-salvar-clone-forge-copia
commit: e04847613977f014b45b2fdf5266278f4d37bd5f
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-10
---
# QA: v049-salvar-clone-forge-copia (E1.1423, PR 1388)

- ci: e04847613977f014b45b2fdf5266278f4d37bd5f verde

`gh pr checks 1388` no head `e0484761`: tudo em `pass` (bateria dos passos, pareceres, python 3.14, verificações longas, suíte 1 a 10 de 10, teto de pulados, instalação, catraca e conferência), fora `bateria (espera parecer)`, que espera este parecer. Sem suíte local; só o vermelho do módulo novo.

Obrigação (SALVAR-RECUSA-CLONE-DO-FORGE-COPIA, `hooks/salvar.py:33-35,62`): o `config_permitida` aceita a config local do `forge-copia clone` (`gc.auto=0`, `maintenance.auto=false`) e do `--no-tags` (`remote.origin.tagopt=--no-tags`), por chave e valor exatos; o resto segue recusado. Conferido contra o diff e contra os ataques da segurança (R2: sem prefixo, sem cópia da CONFIG_PERMITIDAS do forge-copia): lista positiva por chave exata, `FIXAS.get(chave) == valor`.

## Critério → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| clone com `gc.auto=0` e `maintenance.auto=false` passa | `ConfigDoClone.test_clone_com_gc_auto_0_e_maintenance_auto_false_passa` | valor exato | passou (vermelho na base) |
| clone `--no-tags` passa | `ConfigDoClone.test_clone_com_no_tags_passa` | valor exato | passou (vermelho na base) |
| o que o `bin/forge-copia clone` grava passa (prende a lista ao script) | `ConfigDoClone.test_clone_do_forge_copia_passa_no_salvar` | chave nova no forge-copia | passou (vermelho na base) |
| clone simples segue passando (controle) | `ConfigDoClone.test_clone_simples_passa` | n/a | passou |
| outro valor nas chaves novas recusado | `ConfigDoClone.test_outro_valor_nas_chaves_novas_segue_recusado` | gc.auto=1 e 6700, maintenance.auto=true, tagopt=--tags | passou |
| chave vizinha fora da lista recusada | `ConfigDoClone.test_chave_parecida_fora_da_lista_segue_recusada` | gc.autodetach, gc.auto.x, maintenance.strategy, remote.other.tagopt, remote.origin.receivepack, core.hookspath | passou |
| origin diferente segue recusada mesmo com as chaves novas | `ConfigDoClone.test_chaves_novas_com_origin_diferente_seguem_recusadas` | origin | passou |

## Vermelho antes do verde
```
vermelho: base=261ce0da1f64 head=e04847613977 módulos=test_salvar_clone_forge_copia (restrito por --modulos)
revertidos à base: bin/forge-testes, changelog.d/v049-salvar-clone-forge-copia.md, hooks/salvar.py
tests.test_salvar_clone_forge_copia.ConfigDoClone.test_clone_com_gc_auto_0_e_maintenance_auto_false_passa · H=ok · B=falha · prova (asserção)
tests.test_salvar_clone_forge_copia.ConfigDoClone.test_clone_com_no_tags_passa · H=ok · B=falha · prova (asserção)
tests.test_salvar_clone_forge_copia.ConfigDoClone.test_clone_do_forge_copia_passa_no_salvar · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=4; prova (asserção)=3
```
Os 4 que passam na base são controles de recusa e do clone simples, de propósito (não relaxam a guarda).

## Mutação
Spec `tests/mutantes/v049-salvar-clone-forge-copia.json` (uma linha de guarda mudada, um mutante), rodada pelo Controlador (`/root/.forge-contrib/mutante-1388.log`, rc=0):
```
forge-mutante: pedido=v049 rev=e04847613977 spec=85fbad6ba567f810cbc6ae464d7d7cf14396b3c08363042cf78b9fbb60c6d97d
SCF-M1 · morreu · hooks/salvar.py:62
```
O M31 de `tests/mutantes/v0481-d6-resto-5.json` só teve o campo `de` atualizado para a linha nova; o `para` e os testes seguem. Sem sobrevivente.

## Notas
- `bin/forge-testes` e `tests/test_testes_tocados.py`: o mapa do `bin/forge-copia` passa a rodar o módulo novo (o teste roda o script); consistentes entre si.
- A mitigação R1 da segurança (gc automático do commit do salvar) não está neste diff; é cartão da segurança, fora do critério deste PR.
