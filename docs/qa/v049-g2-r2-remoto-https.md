---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-g2-r2-remoto-https
commit: a794148fbf55c438035c2649071e787a8d99d0e3
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-04
---
# QA: v049 (E1.315, PR 1202, corte R2 do G2)

- ci: a794148fbf55c438035c2649071e787a8d99d0e3 verde

Diff testado `ba53eebf..a794148f`: `bin/forge_pareceres.py:18` (`REMOTO` perde `http://`), dois casos novos em `tests/test_forge_pareceres.py`, spec `tests/mutantes/v049-g2-r2-remoto-https.json` (M1). A cópia nasceu no head com o parecer de review (876dadf8), que só soma `docs/reviews/`; o código é o do Revisar-sha.

## Critério → teste → resultado
| Critério (brief E1.315) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| `http://` recusado (sem usuário e com `x-access-token:...@`) | `RemotoDoPr.test_c23_sem_origin_ou_origin_fora_das_formas` | esquema sem TLS; `http://` com `@` não escapa pela alternativa `git@` | passou no head, falha na base |
| `https://`, `ssh://`, `git@` seguem aceitos | `RemotoDoPr.test_formas_do_remoto_que_valem` | formas válidas (https, https com token, git@, ssh://) | passou no head e na base (guarda de regressão) |
| mutante M1 morre | spec `v049-g2-r2-remoto-https.json` | linha 18 | morreu |

## Vermelho antes do verde
`bin/forge-testes --vermelho ba53eebf --modulos test_forge_pareceres`:
```
vermelho: base=ba53eebf460f head=876dadf84722 módulos=test_forge_pareceres (restrito por --modulos)
tests.test_forge_pareceres.RemotoDoPr.test_c23_sem_origin_ou_origin_fora_das_formas · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=176; prova (asserção)=1
```
Nenhum teste cai no head (rc=0).

## Mutante
```
forge-mutante: pedido=v049 rev=876dadf84722 spec=8992e5d253b4700bb5973e916b46d3e2125c9f51a0974115cd0fe28e5626b8c5
M1 · morreu · bin/forge_pareceres.py:18
```
Conferência da lista contra o diff: uma linha de guarda mudada, um mutante (M1, reintroduz `https?`).

## Cenários e resultado real
Só os testes afetados rodaram à mão (módulo `test_forge_pareceres`, 177 testes, todos ok no head); a suíte inteira é do CI. CI do `a794148f`: runs CI, Catraca e Obsoletas concluídos com sucesso; os checks `bateria (espera parecer)` e `catraca (espera rótulo)` seguem pendentes por desenho (esperam o parecer e o rótulo). Sem tela: acessibilidade n/a.
