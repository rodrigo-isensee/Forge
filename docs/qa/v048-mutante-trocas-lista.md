---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-mutante-trocas-lista
commit: 3809089f73d147b33321584ad098a1a1ab40c702
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-03
---
# QA: v048-mutante-trocas-lista (PR 1154, E14.1506)

- ci: 3809089f73d147b33321584ad098a1a1ab40c702 verde

## Escopo testado
Diff de `bin/forge-mutante` (`por_que_nao_cobre`, novo `por_que_a_troca_nao_cobre`, `casa`): mutante com `de`/`para` em lista (MUTANTE-VARIAS-TROCAS) deixa de quebrar a `--cobertura` com AttributeError; cobre quando alguma troca cobre o nó; a forma em texto segue com o mesmo motivo.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Lista não quebra; cobre se alguma troca cobre, em qualquer ordem | `Cobertura.test_varias_trocas_em_lista_cobrem_quando_alguma_troca_cobre_o_no` | ordem das trocas; troca que sai do nó; nenhuma toca; outro arquivo | verde no CI do head |
| Troca que cobre e não muda o ast é fachada (ValueError) | mesmo teste (último caso) | fachada dentro de lista | verde no CI |
| Forma em texto, mesmos motivos | `Cobertura.test_forma_texto_segue_com_o_mesmo_motivo` | `de` < 8 não brancos; fora do nó; outro arquivo | verde no CI |
| Caminho da catraca sem desdobrar | `Cobertura.test_analise_com_mutante_em_lista_sem_desdobrar_cobre_a_guarda` | coberta × sem mutante/por quê | verde no CI |

## Evidência
- CI do head (`gh pr checks 1154`): tudo verde, suítes 1 a 10, instalação, catraca e conferência, teto de pulados; só `bateria (espera parecer)` pendente (espera este parecer).
- `bin/forge-mutante --cobertura --base 8adc3059`: todas as linhas de guarda mudadas (613, 616, 630, 634, 649, 652) cobertas por mutante da spec `v048-mutante-trocas-lista.json` (8 mutantes); nenhuma linha "sem mutante". Specs antigas editadas (`guarda-sem-mutante-4/5`, `v047-mutante-diagnostico*`) só atualizam o `de` à nova forma da linha.
- Lista de mutantes conferida contra o diff: sem guarda mudada sem mutante.

## Não rodado (ordem do dono: carga baixa)
A carga ficou acima de 4 por 20 min (loadavg 6 a 56, última leitura 12,08). Por isso não rodei `bin/forge-mutante tests/mutantes/v048-mutante-trocas-lista.json` nem `forge-testes --vermelho`. O veredito de mutação e do vermelho-antes-do-verde fica, para este head, no CI e no PQ do autor; esta passada não os reproduziu.
