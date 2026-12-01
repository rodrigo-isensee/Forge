---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-entrega-ignora-espera-rotulo
commit: 9a6e0de9ec22a0c848a8e30ebf2314e87d2d6891
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: v048 entrega ignora espera do rótulo (E14.875, PR 1086)

Escopo: só o diff contra a develop em `bin/forge-check`: (1) `FORA_DA_ENTREGA` passa a incluir `catraca (espera rótulo)`; (2) `brief gerar --volta` recusa sem `entrega conferida` da branch (`conferida_da_branch`).

- ci: 9a6e0de9ec22a0c848a8e30ebf2314e87d2d6891 verde

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Defeito 1: espera do rótulo pendente não barra a entrega; o merge segue barrado | `test_forge_pronto.ProvaDoCi.test_status_de_espera_do_rotulo_pendente_nao_barra_a_entrega` | status pendente com o resto verde; `checks_ruins` sem `fora` | passou (vermelho na base) |
| Defeito 2: volta sem conferida da branch recusa (rc 1) | `test_brief_volta_selada.VoltaSemEntregaConferida.test_volta_sem_entrega_conferida_da_branch_recusa` | nenhuma conferida; conferida de outra branch; conferida já na base | passou (vermelho na base) |
| Defeito 2: volta com conferida da branch gera | `test_brief_volta_selada.VoltaSemEntregaConferida.test_volta_com_entrega_conferida_da_branch_gera` | caminho feliz | passou |

## Cenários e resultado real
- CI do head: `gh pr checks 1086`, head do PR = 9a6e0de9ec22. Verdes: bateria (passos, pareceres, verificações longas, python 3.14), suíte 1 a 5, instalação, teto de pulados, catraca (conferência, espera rótulo), árvore já provada. Fora da linha: `catraca` (fail), `bateria (espera parecer)` e `catraca (espera rótulo)` (pending), que esperam parecer e rótulo.
- Vermelho: `bin/forge-testes --vermelho 641b539eea72 --modulos test_brief_volta_selada,test_forge_pronto` saiu 0, `vermelho: base=641b539eea72 head=9a6e0de9ec22`; os dois testes novos de regra: H=ok, B=falha, "prova (asserção)"; nenhum cai no head; contagem: não prova (passa na base)=50; prova (asserção)=2.
- Mutantes: `bin/forge-mutante tests/mutantes/v048-entrega-ignora-espera-rotulo.json`: M1 a M4 morreram (bin/forge-check:11224, 5045, 4835, 4835); sem sobrevivente. Um mutante por linha de guarda mudada, conferido contra o diff (FORA_DA_ENTREGA, chamada da recusa, as duas condições de `conferida_da_branch`).
- Ajustes de testes existentes (fixtures de `conferida`) conferidos no diff: só adaptam a volta à nova exigência.
