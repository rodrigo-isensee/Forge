---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-entrega-pareceres-certos
commit: ea4d494bfbe024eeb3363c2ee4859be2b726acc8
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: v048 entrega reconhece os pareceres certos (E14.1053)

- ci: ea4d494bfbe024eeb3363c2ee4859be2b726acc8 verde

CI lido de `gh pr checks 1099` no head: tudo verde (suíte 1 a 10 de 10, bateria pareceres, passos, verificações longas, python 3.14, instalação, teto de pulados) fora `catraca` e `catraca (conferência)`, que ficam fora da regra (PARECER-LE-O-CI). A falha da conferência é "API do GitHub não respondeu por inteiro (RemoteDisconnected)" mais R-CONFORMIDADE por mudança em `bin/forge-check`; não é defeito de teste.

## Escopo conferido (só o diff contra a base e71f97ba)
Três pontos em `bin/forge-check`: parecer ancorado na volta (`parecer_ancorado`, `ancorado` fora do M2), par release e código (`pedidos_que_se_reconhecem`) e parecer sem peso (`parecer_sem_peso`); 13 testes novos em `tests/test_conferencia_dois_pedidos.py`; 14 mutantes novos e 6 realinhados.

## Critério → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| ENTREGA-VOLTA-PARECER-SUPERADO | VoltaParecerSuperado.test_parecer_ancorado_na_volta_nao_e_superado | parecer ancorado | falha na base, passa no head |
| idem, bordas | test_parecer_sem_ancora_segue_superado, test_fora_da_etapa_de_codigo_nem_ancorado_nem_sem_peso | sem âncora; etapa fora de código | passou |
| ENTREGA-RECONHECE-PARECER-DE-RELEASE | ReconheceParecerDeRelease.test_parecer_da_release_ancorado_vale_na_entrega_do_codigo, test_entrega_da_release_reconhece_so_o_pedido_com_codigo_na_branch | par release e código | falha na base (asserção; API ausente) |
| idem, bordas | test_parecer_da_release_de_outra_branch_segue_fora, test_parecer_de_outro_pedido_de_codigo_segue_fora | outra branch; outro pedido de código | passou |
| ENTREGA-PARECER-FORA-DA-CLASSE | ParecerForaDaClasse.test_parecer_de_portao_que_a_classe_nao_exige_nao_e_escopo, test_classe_que_exige_o_portao_mantem_fora | classe que exige | falha na base (asserção; API ausente) |
| idem, bordas | test_parecer_de_portao_exigido_segue_fora, test_parecer_de_outra_branch_ou_de_outro_pedido_segue_fora, test_parecer_sem_frontmatter_segue_fora, test_portao_nao_chamado_segue_fora | exigido; branch/pedido; sem frontmatter; portão não chamado | passou |

## Vermelho antes do verde
`bin/forge-testes --vermelho e71f97bac38db11ea90f45a31ee8fce46cc3b32e --modulos tests.test_conferencia_dois_pedidos`:
```
vermelho: base=e71f97bac38d head=c1aa1f0b52a1 módulos=test_conferencia_dois_pedidos (restrito por --modulos)
revertidos à base: bin/forge-check, changelog.d/v048-entrega-pareceres-certos.md
contagem: não prova (passa na base)=27; prova (API ausente)=2; prova (asserção)=3
```
Os 5 testes novos que provam comportamento novo caem na base (2 por API ausente, 3 por asserção). Os "não prova" são guardas de borda (negativos que já passavam na base) e os testes antigos do módulo; o comportamento novo que cada borda protege é morto pelos mutantes abaixo.

## Mutantes
`bin/forge-mutante --processos 4 tests/mutantes/v048-entrega-pareceres-certos.json tests/mutantes/v048-entrega-pareceres-certos-2.json`: saída 0, `rev=c1aa1f0b52a1`; EPC-M1 a EPC-M14, todos `morreu`, nenhum sobrevivente nem sem veredito.

Os 6 realinhados seguem casando (uma chamada por pedido; todos `morreu`, o `de` casou e o teste declarado cai):
- mp1311-conferencia-janela M1 · morreu · bin/forge-check:3764
- revisor-wt-e6a-3 M14 e M15 · morreu · bin/forge-check:3768
- v0457-escopo-ponto-2 M10 · morreu · bin/forge-check:3784
- v0457-escopo-ponto-5 M36 · morreu · bin/forge-check:3765
- v047-conferencia-dois-pedidos M7 · morreu · bin/forge-check:3493

Cobertura (`--cobertura --base e71f97ba`): linhas de guarda mudadas 3447 a 3474, 3764 a 3768, 3784 e 3795 com mutante declarado; o `elif` da base (3738) isento com justificativa.

## Revalidação da volta 1 (head ea4d494b, delta sobre c1aa1f0b)
CI do head ea4d494b lido nos check-runs do commit: 27 success, 5 skipped, nenhum falho (a `catraca` inclusive).

Vermelho (`bin/forge-testes --vermelho c1aa1f0b52a1dd1a51951c7e073f41c23fd7fa9b --modulos tests.test_conferencia_dois_pedidos`): os 7 testes novos das sondas S1 a S4 caem no head anterior.
```
vermelho: base=c1aa1f0b52a1 head=ea4d494bfbe0 módulos=test_conferencia_dois_pedidos (restrito por --modulos)
contagem: não prova (passa na base)=32; prova (API ausente)=1; prova (asserção)=5; prova (exceção)=1
```
Provam: test_git_que_falha_conta_como_reprovado (API ausente), test_classe_que_exige_o_portao_mantem_fora (exceção), test_parecer_sem_ancora_trazido_por_merge_segue_fora, test_reprovado_em_outro_arquivo_da_pasta_segue_fora, test_reprovado_sob_aprovado_de_outro_brief_segue_fora, test_reprovado_trocado_por_aprovado_segue_fora, test_parecer_ancorado_sem_autoria_do_papel_segue_superado (asserção).

Mutantes (`bin/forge-mutante --processos 4` nas três specs v048-entrega-pareceres-certos, -2 e -3): saída 0, `rev=ea4d494bfbe0`; EPC-M1 a EPC-M21 todos `morreu` (M5 refeito e M14 a M21 novos inclusos), nenhum sobrevivente. revisor-wt-e6a-3 M14 e M15 realinhados: `morreu` em bin/forge-check:3788.
