---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-sem-reinicio-com-portoes
commit: 417bf0c016e9cbb1fc542a82ecda46668292a7fc
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-13
---
# QA: v049 sem reinício com portões (E1.1914, PR 1448)

- ci: 417bf0c016e9cbb1fc542a82ecda46668292a7fc verde

## Achados
- A1 (recomendado) tests/test_jarvis_sem_reinicio.py:46 · o teste do ataque 4 passa também na base (não prova); é guarda negativa, aceitável, sem bloqueio.

## Critério → teste → resultado
| Critério (ataque do cartão) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Ataque 2: o teste reprova se o trecho sumir | test_a_regra_esta_no_passo_5_presa_aos_portoes | trecho presente, preso aos portões do passo 5 | passou no head; falha na base (asserção) |
| Ataque 1: não contradiz a retomada por SendMessage | test_nao_contradiz_a_retomada_por_sendmessage | ordem regra antes da retomada | passou no head; erro na base (exceção) |
| Ataque 3: nenhuma exceção sem avisar | test_nenhuma_excecao_deixa_reiniciar_sem_avisar | uma só ocorrência de "inevitável"; sem salvo/exceto | passou no head; falha na base (asserção) |
| Ataque 4: R-NEUTRO, sem PR nem data no texto | test_sem_numero_de_pr_nem_data_no_texto_do_jarvis | #N e datas | passou no head; passa na base (guarda) |

## Cenários e resultado real
Vermelho antes do verde (`bin/forge-testes --vermelho e1586482a2169c157be5bbd11fb59a6b6d5a02bc --modulos test_jarvis_sem_reinicio`):
```
vermelho: base=e1586482a216 head=417bf0c016e9 módulos=test_jarvis_sem_reinicio (restrito por --modulos)
revertidos à base: agents/jarvis.md, changelog.d/v049-sem-reinicio-com-portoes.md
mantidos no HEAD: tests/test_jarvis_sem_reinicio.py
... test_a_regra_esta_no_passo_5_presa_aos_portoes · H=ok · B=falha · prova (asserção)
... test_nao_contradiz_a_retomada_por_sendmessage · H=ok · B=erro · prova (exceção)
... test_nenhuma_excecao_deixa_reiniciar_sem_avisar · H=ok · B=falha · prova (asserção)
... test_sem_numero_de_pr_nem_data_no_texto_do_jarvis · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=1; prova (asserção)=2; prova (exceção)=1
```
Diff: além da regra, o diff encurta a `description` do Jarvis e reescreve o passo 8 sem mudar o sentido (só `vazio: sim` encerra; `não verificável` não encerra; `R-VERIFY` mantido). Suíte completa: CI do head (check-runs `bateria` verdes no sha acima; só `bateria (espera parecer)` pendente, à espera deste parecer). Sem mutante declarado: não é pedido de controle.
