---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-status-agentes
commit: 6187b416de4f01f69d81d61e0fb004c358838b9d
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-30
---
# QA: v048 forge-status --agentes (E14.898, PR 1081)

- ci: 6187b416de4f01f69d81d61e0fb004c358838b9d verde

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

## Revalidação delta (volta 1, head 6187b416)
Domínio do delta (forge-check parecer delta): bin/forge-status, tests/test_forge_status.py, tests/mutantes/v048-status-agentes-2.json. Mudança: vivo com desde não finito e id lista viram registro ilegível (linha, saída 0), com as linhas montadas dentro do try.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| desde Infinity ou inteiro de 400 dígitos e id lista: uma linha "registro ilegível", saída 0 | test_vivo_com_desde_nao_finito_ou_id_lista_vira_linha_e_sai_com_zero | não finito, tipo não hasheável | passou |

Local: python3 -m unittest tests.test_forge_status: 11 testes, OK. Os 6 testes anteriores seguem passando.
Vermelho: bin/forge-testes --vermelho 626633305b85229e24a94cea046c14f40d5d568f --modulos test_forge_status: vermelho: base=626633305b85 head=6187b416de4f; o teste novo H=ok · B=falha · prova (asserção); prova (asserção)=1, os 10 demais passam na base (anteriores ao delta).
Mutantes: bin/forge-mutante tests/mutantes/v048-status-agentes.json tests/mutantes/v048-status-agentes-2.json --base 626633305b85229e24a94cea046c14f40d5d568f --processos 3: base=626633305b85229e24a94cea046c14f40d5d568f rev=6187b416de4f; M1 a M13 todos morreu (M12 :176, M13 :181). Nenhum sobrevivente; as duas linhas de guarda novas têm mutante (M12, M13).
CI: gh pr checks 1081 no head: suítes 1/5 a 5/5, pareceres, passos, verificações longas, python 3.14, instalação, teto de pulados, catraca e árvore provada, todos pass; só bateria (espera parecer) pendente, que espera este parecer.
Conclusão do delta: coberto, sem bug aberto.
