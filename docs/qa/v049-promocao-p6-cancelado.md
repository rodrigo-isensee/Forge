---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-promocao-p6-cancelado
commit: 8f148ddcba9bc8449a5a0f32ce3adbf2e353560a
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-03
---
# QA: v049 P6 do --promover com cancelado superado (E1.22)

- ci: 8f148ddcba9bc8449a5a0f32ce3adbf2e353560a verde

CI lido no `gh pr checks 1163`: suíte 1 a 10, python 3.14, instalação, catraca (conferência), teto de pulados, passos, verificações longas e pareceres, todos pass no head. Só `bateria (espera parecer)` pendente (espera este parecer). Suíte inteira não rodada aqui (ordem do dono).

## Critério → teste → resultado
O pedido não traz `CA-n` numerados para a etapa; o critério é o comportamento declarado no comentário PROMOCAO-P6-CANCELADO e no fragmento do changelog.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Push cancelado da marca + skipped do PR mais novo promove (caso real 0.48.4) | test_push_cancelado_da_marca_superado_pelo_skipped_do_pr_promove | vale a mais nova verde/pulada, não a primeira lida | passou |
| Cancelled superado promove mesmo com push verde | test_cancelado_superado_promove_mesmo_com_o_push_verde | cancelled sem p3 | passou |
| Falha de verdade para (superada com push verde, mais nova que o skipped, sem execução nova) | test_falha_de_verdade_para | failure nunca some sem p3; id maior | passou |
| Cancelado sem execução mais nova verde/pulada para | test_cancelado_sem_execucao_mais_nova_verde_ou_pulada_para | sem substituta | passou |
| Exigido só cancelado e pulado fica ausente e para | test_exigido_so_cancelado_e_pulado_fica_ausente_e_para | exigido não é satisfeito por skipped | passou |
| Ambiente não liga o P3 | test_o_ambiente_nao_liga_o_p3_cancelado | variável herdada | passou |

## Vermelho antes do verde
`bin/forge-testes --vermelho origin/develop --modulos test_promover_homolog` (carga 7,44), rc=0: `contagem: não prova (passa na base)=57; prova (asserção)=3`. Os 3 que provam são da classe PromocaoP6Cancelado, vistos como `H=ok · B=falha`; o primeiro: `test_push_cancelado_da_marca_superado_pelo_skipped_do_pr_promove`. Os 57 são herdados do módulo, não novos. Os demais testes novos são provados pelos mutantes abaixo.

## Mutantes
Lista conferida contra o diff: as 3 linhas de guarda mudadas (inicialização `p3_cancelado=0`, condição do awk, `p3_cancelado=1` no P3) têm mutante (M1, M2 a M7, M8). `bin/forge-mutante tests/mutantes/v049-promocao-p6-cancelado.json` (carga 7,68 na partida), rc=0:

```
forge-mutante: pedido=v049-promocao-p6-cancelado rev=8f148ddcba9b spec=f800f998...
M1 morreu bin/forge-fechar:108 · M2 morreu :1190 · M3 morreu :1190 · M4 morreu :1192
M5 morreu :1193 · M6 morreu :1193 · M7 morreu :1193 · M8 morreu :1649
```

Os 8 morreram, nenhum sobrevivente. O ajuste do mutante IL-M61 da spec v047 acompanha a linha do P3 mudada.

## Observações
- Aviso do `pesado`: semáforo indisponível no sandbox; a carga foi conferida à mão.
