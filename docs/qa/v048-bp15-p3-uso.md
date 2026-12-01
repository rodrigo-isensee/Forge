---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-bp15-p3-uso
commit: e1cc5b005a737b6d04e581878d8e77f485f50461
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: v048 BP15 P3, eventos de uso, revalidação da volta 1 (E14.1192, PR 1116)

- ci: e1cc5b005a737b6d04e581878d8e77f485f50461 verde

`gh pr checks 1116` no head: tudo verde (suíte 10 partes, python 3.14, instalação, pareceres, catraca, catraca conferência); só `bateria (espera parecer)` pendente, que espera este parecer.

Delta desde a 1.ª rodada (9966198): modelo `uso.md` (evento sem id da requisição nem hora; proibidos com identificador de requisição, de rastreio ou de correlação; retenção padrão sem ADR), skill, changelog e `tests/test_modelo_uso.py`.

## Critério → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Proibidos incluem identificador de requisição, rastreio e correlação (ampliado) | `test_proibidos_contem_o_minimo` | mínimo de 6 itens e o termo novo | passou |
| Esse proibido não vira permitido (ampliado) | `test_nenhum_proibido_vira_permitido` | fronteira permitido/proibido | passou |
| `funcao` é nome fixo, nunca URL nem rota (novo) | `test_funcao_e_nome_fixo_nunca_url_nem_rota` | valor de rota e parâmetro | passou |
| Evento sai sem id da requisição e sem hora, só `dia`, log próprio (novo) | `test_evento_sai_sem_id_de_requisicao_e_sem_hora` | seção "Onde fica" | passou |
| Retenção padrão sem ADR (novo) | `test_retencao_tem_padrao_sem_adr` | frase exata do padrão | passou |
| Skill aponta para o modelo, sem id nem hora (reescrito) | `test_skill_aponta_para_o_modelo_sem_id_nem_hora` | seção "Uso do produto" | passou |

Local: `python3 -m unittest tests.test_modelo_uso` → `Ran 8 tests ... OK`.

## Vermelho antes do verde
`bin/forge-testes --vermelho 9966198c6bc5ff9d9e48bfa733deb6582cb2a015 --modulos test_modelo_uso` (saída 0), log `/root/.forge-contrib/wt/v048-bp15-p3-uso-qa-engineer-2-vermelho.log`:
```
vermelho: base=9966198c6bc5 head=e1cc5b005a73 módulos=test_modelo_uso (restrito por --modulos)
tests.test_modelo_uso.ModeloUso.test_evento_sai_sem_id_de_requisicao_e_sem_hora · H=ok · B=falha · prova (asserção)
tests.test_modelo_uso.ModeloUso.test_funcao_e_nome_fixo_nunca_url_nem_rota · H=ok · B=falha · prova (asserção)
tests.test_modelo_uso.ModeloUso.test_nenhum_proibido_vira_permitido · H=ok · B=ok · não prova (passa na base)
tests.test_modelo_uso.ModeloUso.test_proibidos_contem_o_minimo · H=ok · B=falha · prova (asserção)
tests.test_modelo_uso.ModeloUso.test_retencao_tem_padrao_sem_adr · H=ok · B=falha · prova (asserção)
tests.test_modelo_uso.ModeloUso.test_skill_aponta_para_o_modelo_sem_id_nem_hora · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=3; prova (asserção)=5
```
Os 3 "não prova" são testes sem mudança de lógica ou guarda negativa (`test_nenhum_proibido_vira_permitido` só ganhou o termo novo na lista; os permitidos não o contêm, na base nem no head): o teste que prova o termo novo é `test_proibidos_contem_o_minimo`. Nenhum teste cai no HEAD.

Mutação: o delta não muda regra de código (bin, hooks, .githooks); sem spec de mutantes.

Nota: `forge-check proximo --etapa E14.1192` recusa a etapa de 4 dígitos (defeito conhecido, sem efeito no veredito).
