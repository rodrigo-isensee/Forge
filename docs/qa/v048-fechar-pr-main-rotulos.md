---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-fechar-pr-main-rotulos
commit: 2e3903f9b57a7cf59ba0ec4688c603c924c55cbf
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048-fechar-pr-main-rotulos (E14.467, PR 1022, 1ª rodada)

- ci: 2e3903f9b57a7cf59ba0ec4688c603c924c55cbf verde

`gh pr checks` do PR 1022: todos os checks do head (bateria passos, python 3.14, verificações longas, suíte 1/5 a 5/5, teto de pulados, instalação, árvore já provada, catraca conferência) com pass; bateria (pareceres), bateria (espera parecer) e catraca também pass. O headRefOid do PR é o Revisar-sha.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| PR-MAIN-CITA-ROTULOS: lista só merge na homolog e fora da main, pelo rótulo | Corte.test_pr_da_main_cita_os_itens_com_afrouxa_regra (#874 e #908 entram; na main, só na develop, oid desconhecido e linha sem oid ficam fora; item sem rótulo, #99, fica fora) | main (versão anterior), só develop | passou |
| Sem item: "nenhum" | mesmo teste, subTest itens_rotulo vazio | vazio | passou |
| Leitura falha: aviso em stderr e "não li" no corpo, rc 0 | mesmo teste, subTest itens_falha | falha do gh | passou |

## Cenários e resultado real
- Vermelho antes do verde (bin/forge-testes --vermelho 1e2ac34505f7679905c3bcd92c5c69095bc10f79 --modulos test_fechar_corte, rc 0): vermelho: base=1e2ac34505f7 head=2e3903f9b57a módulos=test_fechar_corte; tests.test_fechar_corte.Corte.test_pr_da_main_cita_os_itens_com_afrouxa_regra · H=ok · B=falha · prova (asserção); contagem: não prova (passa na base)=30; prova (asserção)=1.
- Mutantes (bin/forge-mutante tests/mutantes/v048-fechar-pr-main-rotulos.json, rc 0): M1 a M5 morreu (bin/forge-fechar:1646, 1649, 1650, 1644, 1653). Um mutante por linha de guarda mudada (falha da leitura, homolog, main, rótulo, "nenhum"); a chamada no corpo do PR é coberta pelo assertIn do corpo. A checagem --cobertura --base 1e2ac345 sai "não coberto: bin/forge-fechar" (shell, esperado).
- Local, em série: test_fechar_corte 31 testes OK; test_forge_fechar 47 testes OK.
- Diff lido contra o brief: só bin/forge-fechar, o teste, a spec de mutantes e o fragmento de changelog; sem escopo extra.
