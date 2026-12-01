---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-status-agentes
commit: 626633305b85229e24a94cea046c14f40d5d568f
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-30
---
# QA: v048 forge-status --agentes (E14.898, PR 1081)

- ci: 626633305b85229e24a94cea046c14f40d5d568f verde

Escopo: só o diff contra a develop (`bin/forge-status`, `tests/test_forge_status.py`, duas specs de mutantes). Obrigação: AGENTE-ENCERRA-NA-ENTREGA (a), v048 E14.832.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| vivos, autor parado (retomável) e lápide (liberado) listados; autor que voltou a rodar só como vivo | test_vivos_e_parados_do_registro | duplicidade vivo/parado | passou |
| prazo `expiracao_horas` do projeto vale para vivos e parados | test_vencidos_pelo_prazo_do_projeto_ficam_fora | logo fora do limite | passou |
| reserva sem id/tipo/branch/descrição não mostra `None` | test_reserva_sem_id_tipo_branch_nem_descricao | campos vazios | passou |
| lápide sem id fica fora | test_lapide_sem_id_fica_fora | id nulo | passou |
| registro ilegível: linha e saída 0 | test_registro_ilegivel_vira_linha_e_sai_com_zero | arquivo corrompido | passou |
| fora de projeto: linha e saída 0 | test_fora_de_projeto | fora de projeto | passou |

## Vermelho antes do verde
`bin/forge-testes --vermelho e83f64032cd9 --modulos test_forge_status`: `vermelho: base=e83f64032cd9 head=626633305b85`; revertidos à base `bin/forge-status` e o fragmento; os 6 testes de `StatusAgentes` H=ok · B=falha · prova (asserção); os 4 de `Status` passam na base (anteriores ao diff). Contagem: prova (asserção)=6.

## Mutantes declarados
`bin/forge-mutante --cobertura --base e83f64032cd9`: toda linha de guarda mudada tem mutante declarado, nenhuma sem mutante.
`bin/forge-mutante tests/mutantes/v048-status-agentes.json tests/mutantes/v048-status-agentes-2.json --processos 3`: rev=626633305b85, M1 a M11 todos `morreu` (M1 :171, M2 :179, M3 :178, M4 :182, M5 :202, M6 :174, M7 :185, M8 :186, M9 :186, M10 :187, M11 :189). Nenhum sobrevivente.

## Conclusão
CI do head verde (fora os checks que esperam parecer); 11 de 11 mutantes mortos; vermelho provado; sem bug aberto.
