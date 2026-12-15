---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-dir27-aviso-main-verde
commit: f8c8fdde6ec2ff782804013edd62e26a5ef98452
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-14
---
# QA: v049, PR 1493 (aviso ao dono do PR da main verde, E1.2224)

- ci: f8c8fdde6ec2ff782804013edd62e26a5ef98452 verde

`gh pr checks 1493` no head: tudo verde (suíte 1 a 10 de 10, instalação, mutação, catraca, conferência, teto de pulados), fora `bateria (espera parecer)`, que espera este parecer.

Escopo do diff (1ª rodada, completo): a linha do PR `homolog` -> `main` em `skills/trabalho-em-paralelo/ritmo-e-corte.md`, o fragmento de changelog e `tests/test_jarvis_aviso_main_verde.py`. Texto de skill, sem código de produção; `agents/jarvis.md` intacto.

## Vermelho antes do verde
`bin/forge-testes --vermelho 614739fa --modulos test_jarvis_aviso_main_verde`:
```
vermelho: base=614739fadadf head=f8c8fdde6ec2 módulos=test_jarvis_aviso_main_verde (restrito por --modulos)
revertidos à base: changelog.d/v049-dir27-aviso-main-verde.md, skills/trabalho-em-paralelo/ritmo-e-corte.md
test_cita_r_main_e_nao_manda_mesclar · H=ok · B=falha · prova (asserção)
test_o_detalhe_esta_na_linha_da_main · H=ok · B=falha · prova (asserção)
test_sem_nome_de_projeto_numero_de_pr_nem_data · H=ok · B=ok · não prova (passa na base)
test_uma_vez_por_head · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=1; prova (asserção)=3
```
O teste que passa na base é a guarda de neutralidade (R-NEUTRO): protege contra o que o texto novo poderia introduzir (nome, número de PR, data) e por natureza passa antes; foi provado por ataque (abaixo). O módulo reprova quando a linha volta à base: o teste novo prova a mudança.

## Cada ataque do teste, conferido por mutação do texto (cópia minha, restaurada)
Cada alteração foi aplicada à linha da versão, com o módulo rodado a seguir; todas reprovaram (12 de 12 mortas, nenhuma sobrevivente):
| Ataque do teste | Alteração aplicada | Resultado |
|---|---|---|
| 1 detalhe sai ou linha some | tirar "uma vez por head"; trocar o `:` por ponto final; linha duplicada | reprovou (detalhe, uma vez por head; duplicata zera a linha única) |
| 2 manda mesclar (R-MAIN) | trocar "e não o mescla" por ordem de `gh pr merge`; tirar a negação; "o Jarvis mescla e avisa"; tirar `R-MAIN`; tirar "o merge é seu" | reprovou em todas |
| 3 repete a cada volta | tirar "uma vez por head"; tirar "o head curto" | reprovou |
| 4 R-NEUTRO | inserir número de PR com `#`; inserir data | reprovou (guarda de neutralidade e do detalhe) |

## Orçamentos do Jarvis
`python3 -m unittest tests.test_orcamento_instrucao tests.test_vigia_teto_jarvis tests.test_textos_ci_custo tests.test_invariante_gatilho`: 24 testes OK, mais a invariante OK. `agents/jarvis.md` não foi tocado (7888 bytes); o texto novo mora na skill, fora do orçamento do agente. O CI do head confirma a suíte inteira.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Aviso ao dono com número do PR, head curto, "verde, o merge é seu" (E1.2221) | test_o_detalhe_esta_na_linha_da_main | linha única, fim exato, sem sumir | passou |
| Não mescla; cita R-MAIN | test_cita_r_main_e_nao_manda_mesclar | só as formas "mesclado" e "mescla"; sem `gh pr merge` | passou |
| Uma vez por head | test_uma_vez_por_head | "o head curto" e "uma vez por head" presentes | passou |
| R-NEUTRO no texto | test_sem_nome_de_projeto_numero_de_pr_nem_data | termos proibidos (mínimo de 10 itens afirmado), `#n`, datas, números de 3 dígitos | passou |

## Observação (não bloqueia)
O teste lê só o texto da linha: prova que o aviso está escrito, não que o Jarvis o cumpre em execução. É o escopo declarado do pedido ("só o texto"); a medida de campo (PR da main verde sem aviso = 0) fica para as versões seguintes.
