---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-g2-r3-post-pela-tupla
commit: 66d207291d6e186b069b7b04079670bd5f3456de
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: v049 (E1.339, PR 1205, corte R3 do G2)

Diff testado: `32df55bf..66d20729` (ad6f65af e 66d20729). O commit 4aad3ebe é só o parecer do review (docs/reviews/), sem código.

- ci: 66d207291d6e186b069b7b04079670bd5f3456de verde

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| R3: comentário, releitura e os três status do `publicar` vão ao host e ao caminho da tupla do `origin`, nunca ao `{owner}/{repo}` do `gh` (com `GH_REPO` noutro repositório) | `RemotoDoPr.test_c23_post_vai_ao_repositorio_do_origin` | `GH_REPO` desviado; host diferente de github.com; caixa mista da URL | passou |
| R3: o status do agregado de `parecer agregar` vai à tupla do PR aberto | `Agregar.test_aprovado_vigente_grava_success_e_imprime_as_linhas` | status no head do PR, não na origem | passou |
| R3: falha antes do status segue dizendo o que ficou gravado (caminho literal) | `Publicar.test_falha_antes_do_status_diz_o_que_ficou` | falha na releitura | passou |
| M18.1: PR de outro repositório que o do `origin` recusa | `RemotoDoPr.test_c23_remoto_diferente_do_pr` | URL do PR de outro dono/repo | passou |

## Vermelho antes do verde
`FORGE_SUITE_PROCS=1 bin/forge-testes --vermelho 32df55bf --modulos test_forge_pareceres` (rc=0):

```
vermelho: base=32df55bff752 head=4aad3ebe2320 módulos=test_forge_pareceres (restrito por --modulos)
tests.test_forge_pareceres.Agregar.test_aprovado_vigente_grava_success_e_imprime_as_linhas · H=ok · B=falha · prova (asserção)
tests.test_forge_pareceres.Publicar.test_falha_antes_do_status_diz_o_que_ficou · H=ok · B=falha · prova (asserção)
tests.test_forge_pareceres.RemotoDoPr.test_c23_post_vai_ao_repositorio_do_origin · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=175; prova (asserção)=3
```

Nenhum teste cai no HEAD. O teste novo falha na base e passa no head.

## Mutação
Conferi a lista contra o diff: cada linha de guarda mudada tem mutante (a condição do `pr_aberto`, o caminho e o `--hostname` do `gravar_status`, o POST e a releitura do `publicar`, a tupla no `cmd_parecer_agregar`). As três chamadas `gravar_status` do `publicar` seguem pelo M29, realinhado.

`FORGE_SUITE_PROCS=1 bin/forge-mutante tests/mutantes/v049-g2-r3-post-pela-tupla.json` (rc=0):
```
forge-mutante: pedido=v049 rev=4aad3ebe2320 spec=f811a8f8608d6f4c8e725e88ff4525fe05e2dab12f7d1b7e8b1c76cbc55a2339
M1 · morreu · bin/forge_pareceres.py:155
M2 · morreu · bin/forge_pareceres.py:164
M3 · morreu · bin/forge_pareceres.py:164
M4 · morreu · bin/forge_pareceres.py:372
M5 · morreu · bin/forge_pareceres.py:375
M6 · morreu · bin/forge-check:4589
```
M29 (`v0481-g2-1-publicar-5.json`) e M51 (`v0481-g2-mitigacoes.json`), realinhados, rodados um por vez, cada um com rc=0:
```
M29 · morreu · bin/forge_pareceres.py:381
M51 · morreu · bin/forge_pareceres.py:155
```
Sem sobrevivente.

## Cenários e resultado real
- Caminho feliz, erro e borda (host que não é github.com, `GH_REPO` desviado, caixa mista da URL): cobertos pelo teste novo e passam.
- Permissão (conta da sessão não dona do `origin`): inalterada pelo diff, coberta pelos testes de `publicar` já existentes, verdes no CI.
- Acessibilidade e E2E de navegador: não se aplicam (CLI, sem UI).
- Teste que não rodou: nenhum pulado nos módulos rodados à mão.
- Suíte inteira: não rodada à mão (ordem do dono); vale o CI do `commit:`, run 47474582233 e irmãos, todos concluídos com sucesso em 66d20729 (e 4aad3ebe, também verde fora `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer e o rótulo).
