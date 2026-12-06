---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-atualizar-porcelain
commit: 72f319c287ffd548588e91eefe35f78e119c746d
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-06
---
# QA: v049-atualizar-porcelain (E1.737, PR 1280, revalidação da volta 1)

- ci: 72f319c287ffd548588e91eefe35f78e119c746d verde

Run `CI` do `72f319c2` concluído com sucesso (`gh run list`); o `12c4885d` (só `docs/security/`) também fechou verde, e o `gh pr checks 1280` nele traz tudo em `pass`, fora `bateria (espera parecer)`, que espera este parecer. O parecer anterior (`ca81313d`, aprovado) fica como julgado; este cobre só o delta `ca81313d..72f319c2` (`forge-check parecer delta`: `bin/forge-atualizar`, `changelog.d`, `tests/mutantes/v049-atualizar-porcelain.json`, `tests/test_atualizar_tropecos.py`).

## Achados
- A1 (recomendado) bin/forge-atualizar:60 · continua do parecer anterior: o ramo "C" (cópia) de `{"R","C"}` sem teste nem mutante; a volta não o tocou. Vira cartão depois do merge.

## Critério → teste → resultado
| Obrigação (delta) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| nome que não é UTF-8 sai escapado, sem derrubar o comando | `NaoSalvas.test_nome_que_nao_e_utf8_sai_na_lista_escapado` | bytes inválidos no nome | passou |
| arquivo novo entra com `status.showUntrackedFiles=no` na config | `NaoSalvas.test_arquivo_novo_sai_mesmo_com_showuntrackedfiles_no_na_config` | config do usuário | passou |
| `git status` com erro para sem mexer | `NaoSalvas.test_git_status_que_falha_para_sem_mexer` | falha do git | passou |
| não regride renomeado, espaço/aspas, corte de vinte | `NaoSalvas.test_renomeado_*`, `test_lista_*`, `test_mais_de_vinte_*` | máximo (20) | passou |

## Vermelho antes do verde (base do delta)
`FORGE_SUITE_PROCS=1 bin/forge-testes --vermelho ca81313d --modulos test_atualizar_tropecos` (rc 0):
```
vermelho: base=ca81313db045 head=12c4885d33f1 módulos=test_atualizar_tropecos (restrito por --modulos)
revertidos à base: bin/forge-atualizar, changelog.d/v049-atualizar-porcelain.md, docs/qa/..., docs/reviews/..., docs/security/...
NaoSalvas.test_arquivo_novo_sai_mesmo_com_showuntrackedfiles_no_na_config · H=ok · B=falha · prova (asserção)
NaoSalvas.test_git_status_que_falha_para_sem_mexer · H=ok · B=falha · prova (asserção)
NaoSalvas.test_nome_que_nao_e_utf8_sai_na_lista_escapado · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=8; prova (asserção)=3
```
Os 3 testes novos caem na base e passam no head; os 8 restantes já passavam na base (esperado). O `12c4885d` difere do `72f319c2` só em `docs/security/`.

## Mutantes (delta)
`bin/forge-mutante --cobertura --base ca81313d`: `coberta · bin/forge-atualizar:55 · …:M3 · declarado, não provado` (a linha 54, `-unormal`, entrou como M4 na spec editada). `FORGE_SUITE_PROCS=1 bin/forge-mutante tests/mutantes/v049-atualizar-porcelain.json --base ca81313d --processos 1`:
```
base=ca81313db045 mb=ca81313db045 rev=12c4885d33f1
forge-mutante: pedido=v049-atualizar-porcelain rev=12c4885d33f1 spec=ab81196f9bc655cd452b0435d518705a4a4711383c262c07d03ac3fc17e5636b
M1 · morreu · bin/forge-atualizar:61
M2 · morreu · bin/forge-atualizar:64
M3 · morreu · bin/forge-atualizar:55
M4 · morreu · bin/forge-atualizar:54
```
M3 (git com erro) e M4 (`-unormal`) são os novos e morreram; M1 e M2 seguem mortos. O `backslashreplace` do decodificador não é condição: o teste de nome não UTF-8 o guarda e caiu na base.
