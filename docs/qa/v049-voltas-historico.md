---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-voltas-historico
commit: bd60e7553d6a35f439d92ac0b9296e61e9139658
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-07
---
# QA: v049 (PR 1318, voltas pelo Histórico, E1.952)

1ª rodada, head bd60e755 (cartão VOLTAS-NAO-MEDIDO-NO-V049). Li o diff contra a develop (`bin/forge_voltas.py`, mapa de `bin/forge-testes`, dois mutantes realinhados, três specs novas e `tests/test_voltas_historico.py`). O delta do código é só `bin/forge_voltas.py`; o resto é teste e mapa.

- ci: bd60e7553d6a35f439d92ac0b9296e61e9139658 verde

## Achados
- A1 (recomendado) bin/forge_voltas.py:298 · `sem-prova` parcial some do total: um selo provado sem volta mais um apagado dão `voltas=0` no total, sem marca de ausência; a linha `historico:` mostra `sem-prova=1`, o total não.
- A2 (recomendado) bin/forge_voltas.py:166 · `O_NOFOLLOW` só vale no último componente: `docs/briefs` como link para pasta de fora é seguido (sonda: voltas=1). O sha256 do selo limita o dano a bytes já selados; abrir por `dir_fd` fecha.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Conta só selo do `## Histórico` provado com `Volta-de:` no cabeçalho | `test_ataque1_*`, `test_ataque5_cabecalho_origem_e_recomendados` | `Volta-de:` no corpo, `Tipo: volta` sem a linha, selo sem marca vira `sem-origem` | passou |
| Texto livre e selo fora do `## Histórico` nunca contam | `test_ataque2_texto_livre_e_selo_fora_do_historico_nunca_contam` | linha sem horário, selo fora da seção | passou |
| Sem prova (apagado, alterado, link, pasta, grande) sai em `sem-prova`, nunca zero | `test_ataque3_selado_sem_prova_sai_em_sem_prova`, `test_ataque3_so_sem_prova_e_nao_medido` | tudo sem prova = `nao-medido` | passou |
| Teto do tamanho lido | `test_ataque3_teto_exato_prova_e_um_byte_acima_nao` | 1 MiB exato prova, +1 byte não | passou |
| Nome selado duas vezes é uma volta | `test_ataque4_nome_selado_duas_vezes_e_uma_volta_e_o_primeiro_sha_tambem_prova` | dois sha do mesmo nome | passou |
| Sem volta em dobro com o quadro; lista sem `--pedido` | `test_ataque6_convive_com_o_quadro_sem_volta_em_dobro`, `test_ataque6_lista_sem_pedido_inclui_o_que_so_tem_historico` | pedido com quadro e Histórico; pedido sem selo ou só sem prova | passou |
| Só leitura; regex iguais às do forge-check | `test_ataque7_so_leitura`, `test_ataque7_regex_iguais_as_do_forge_check` | mtime e bytes; deriva | passou |

## Cenários e resultado real
- Fuga de `docs/briefs`: o nome do selo só admite `[A-Za-z0-9][A-Za-z0-9._-]*` (sem barra; `docs/briefs/../pedidos/v049.md` não casa, sonda: `[]`, nao-medido). Link no arquivo, pasta no lugar do arquivo e 1 MiB+1 caem em sem-prova (testes). Link na pasta `docs/briefs` é seguido (A2).
- Dado ausente: pedido sem selo sai fora (`None`); todos sem prova dão `nao-medido` na linha e no total; o parcial é o A1.
- Volta em dobro: a soma do total usa o Histórico só no pedido sem movimento no quadro; o teste de convivência confere `voltas=5`, não 7.
- Testes, um por vez, `FORGE_SUITE_PROCS=1`: `python3 -m unittest tests.test_voltas_historico` 13 OK; `tests.test_voltas` 48 OK (1 skip herdado, não novo).
- Vermelho antes do verde: os 22 mutantes e os dois realinhados provam a regra nova (cada um cai em teste), a base não tem `historico:` nem o teste.
- Mutantes, uma spec por chamada: `v049-voltas-historico` VH1 a VH8 morreram; `-2` VH9 a VH16 morreram; `-3` VH17 a VH22 morreram; `v0457-f6-4-4` M25 a M32 morreram (M29 realinhado); `v0480-zero-nao-medido` M1 a M7 morreram (M5 realinhado). Nenhum sobrevivente.
- `forge-mutante --cobertura --base 436483d2`: toda condição mudada de `forge_voltas.py` está coberta; só avisa "spec editada" nas duas specs realinhadas.
- CI do head: o run do `bd60e755` está todo verde (suítes 1 a 10, instalação, teto de pulados, catraca); fica só `bateria (espera parecer)`, esperado.
- Acessibilidade e E2E: não se aplica (CLI).
