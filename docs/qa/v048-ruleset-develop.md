---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-ruleset-develop
commit: d1821aaf37695a73b0a349d266aa42ac4ec09f9a
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-30
---
# QA: v048 ruleset da develop (E14.792), revalidação do delta 11728e47..d1821aaf

O parecer anterior aprovou sem ver o ruleset 28232670. Agora a seção descreve o estado lido (sem PUT nem reversão) e há teste novo. Sem PR aberto: o CI não rodou e este parecer não afirma CI verde.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A seção bate com todos os rulesets (GET `rulesets`) | CT-01 | ruleset desconhecido | passou: 5 rulesets (26701749, 28232670, 24947028 disabled, 25432260, 27992073 tag); ids e papéis citados batem |
| `rules/branches/develop` | CT-02 | regra que alcança a develop | passou: `required_status_checks` (26701749), `non_fast_forward` e `deletion` (28232670); nenhum outro |
| 28232670: ativo, bypass vazio, alvo só develop | CT-03 GET `rulesets/28232670` | bypass | passou: `active`, `bypass_actors: []`, include `refs/heads/develop` |
| 25432260 cobre homolog e main; 24947028 desligado | CT-04 GET | alvo | passou; `rules/branches/main` traz as duas regras do 25432260 |
| Sem passo de escrita no doc | `test_sem_passo_de_escrita` | `-X PUT` volta | passou |
| Seção registra os rulesets | `test_registra_os_rulesets_que_tocam_a_develop` | id ou regra sumir | passou |
| Nota A3 (desligar o 28232670 é decisão do dono, `R-CONFORMIDADE`) | CT-05 leitura | n/a | passou, presente na seção |

Só GET foi usado. Limite do teste novo: confere o texto do doc, não o estado do servidor; o estado se prova pelos GET acima.

## Provas
- Teste novo: `python3 -m unittest tests.test_protecao_develop_ruleset` deu 2 testes, OK.
- Vermelho: `bin/forge-testes --vermelho f5c014d93 --modulos test_protecao_develop_ruleset` deu `vermelho: base=f5c014d93ca8 head=d1821aaf3769`; os 2 testes `H=ok · B=erro · prova (exceção)`; `contagem: prova (exceção)=2`.
