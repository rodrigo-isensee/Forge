---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-entrega-pareceres-certos
commit: 82b2f3e848888f627e3f5d1f032ee0f0e2146160
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: v048 entrega reconhece os pareceres certos (E14.1053)

- ci: 82b2f3e848888f627e3f5d1f032ee0f0e2146160 verde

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

## Revalidação da volta 2 (head c41ea54f, delta sobre ea4d494b)
CI do head c41ea54f lido de `gh pr checks 1099` (head do PR confirmado igual ao `Revisar-sha`): `suíte` 1 a 10 de 10, `bateria (pareceres)`, `bateria (passos)`, `bateria (python 3.14)`, `bateria (verificações longas)`, `instalação`, `teto de pulados` e `catraca (conferência)` verdes; a `catraca (espera rótulo)` espera o rótulo do dono (fora da regra, PARECER-LE-O-CI).

Delta no domínio do QA: `reprovado_na_branch` passa a ler a pasta do portão (segurança A3), 5 testes novos e a spec `-4` (EPC-M23 a M26), mais o `-3` realinhado (M18, M19).

Vermelho (`bin/forge-testes --vermelho ea4d494bfbe024eeb3363c2ee4859be2b726acc8 --modulos tests.test_conferencia_dois_pedidos`, log em `/root/.forge-contrib/wt/v048-entrega-pareceres-certos-qa-vermelho.log`):
```
vermelho: base=ea4d494bfbe0 head=c41ea54fd079 módulos=test_conferencia_dois_pedidos (restrito por --modulos)
contagem: não prova (passa na base)=38; prova (asserção)=1; prova (exceção)=5
```
Provam os 6 testes novos: test_reprovado_apagado_sob_aprovado_de_outro_nome_segue_fora (asserção, a sonda S6); test_git_grep_ou_show_que_falha_conta_como_reprovado, test_git_que_falha_conta_como_reprovado, test_intervalo_sem_parecer_nao_e_reprovado, test_texto_sem_frontmatter_que_cita_reprovado_nao_conta, test_reprovado_de_outra_branch_ou_de_outro_pedido_nao_conta (exceção: a assinatura nova da função).

Mutantes (`bin/forge-mutante --processos 4 --base ea4d494bfbe024eeb3363c2ee4859be2b726acc8` nas specs v048-entrega-pareceres-certos, -2, -3 e -4; log em `/root/.forge-contrib/wt/v048-entrega-pareceres-certos-qa-mutantes.log`): `base=ea4d494b… rev=c41ea54fd079`; 24 dos 25 mutantes `morreu` (EPC-M23 a M26 novos, M18 e M19 realinhados; EPC-M26 por `(erro)` com o controle verde, vale morto). Sobrevivente:
```
EPC-M15 · sobreviveu · bin/forge-check:3497
```
Repeti só a spec `-2` e ele sobreviveu de novo (não é instabilidade). Na volta 1 o M15 morria.

## Critério → teste → resultado (volta 2)
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| ENTREGA-PARECER-FORA-DA-CLASSE (A3: reprovado apagado e regravado em outro nome) | test_reprovado_apagado_sob_aprovado_de_outro_nome_segue_fora | outro arquivo da pasta | cai na base, passa no head |
| falha fechada do grep e do show | test_git_grep_ou_show_que_falha_conta_como_reprovado, test_git_que_falha_conta_como_reprovado | git que falha | cai na base, passa no head |
| bordas da leitura da pasta | test_intervalo_sem_parecer_nao_e_reprovado, test_texto_sem_frontmatter_que_cita_reprovado_nao_conta, test_reprovado_de_outra_branch_ou_de_outro_pedido_nao_conta | intervalo vazio; sem frontmatter; branch/pedido | cai na base, passa no head |
| guarda `veredito_trocado` em `parecer_sem_peso` | test_c9_veredito_trocado_pega_o_reprovado_no_base_sha (volta 3) | reprovado já no Base-sha | EPC-M15 morre na volta 3 |

## Revalidação da volta 3 (head 82b2f3e8, delta sobre c41ea54f)
CI do head 82b2f3e848888f627e3f5d1f032ee0f0e2146160 lido de `gh pr checks 1099` (head do PR e do run 46747517870 conferidos iguais ao `Revisar-sha`): `suíte` 1 a 10 de 10, `bateria (pareceres)`, `bateria (passos)`, `bateria (python 3.14)`, `bateria (verificações longas)`, `instalação`, `teto de pulados`, `árvore já provada na develop` e `catraca (conferência)` verdes; `bateria (espera parecer)` e `catraca (espera rótulo)` pendentes pelo parecer e pelo rótulo (fora da regra, PARECER-LE-O-CI). A suíte inteira não foi rerrodada.

Delta no meu domínio: `reprovados_escondidos` e `reprovados_escondidos_do_pr` em `bin/forge-check`, 530 linhas de teste novas em `tests/test_conferencia_dois_pedidos.py` (92 testes no módulo), specs de mutantes `-5` a `-9`, `tests/apoio_volta_unica.py` (medida do corpus) e `tests/provas/v0479-corpus-custo.md`.

Módulo rodado local: `python3 -m unittest tests.test_conferencia_dois_pedidos` · Ran 92 tests, OK.

### Os 10 caminhos da segurança (docs/security/v048-entrega-pareceres-certos-caminhos.md) → teste
| Caminho | Teste(s) | Fronteira protegida | Resultado |
|---|---|---|---|
| C1 (S7, S8, S5) | test_c1_s7_…, test_c1_s8_…, test_c1_s5_review_regravado_pelo_autor_sem_m2 | âncora sem histórico; par release; review sem M2 | cai na base, passa no head |
| C2 (S12, S12b) | test_c2_s12_…, test_c2_s12b_… | mandado de outro pedido, outro nome e mesmo nome | cai na base, passa no head |
| C3 (S14) | test_c3_s14_mesclado_na_volta | commit só da pasta na volta | cai na base, passa no head |
| C4 (S13, S4) | test_c4_s13_…, test_c4_s4_com_pedido_igual_ao_slug_segue_fora | trazido por merge; pedido igual ao slug | cai na base, passa no head |
| C5 (S9, checkout) | test_c5_s9_reprovado_apagado_sem_mais_nada, ReprovadoNaBase.test_c5_checkout_da_versao_anterior_ao_intervalo | diff líquido; versão anterior ao intervalo | cai na base, passa no head |
| C6 (S10, S10b, S10c) | test_c6_s10_…, test_c6_s10b_…, test_c6_s10c_… | `_x.md`, subpasta, README.md | cai na base, passa no head |
| C7 (S11 com e sem M2) | test_c7_s11_replay_sem_m2, test_c7_s11_replay_com_m2, test_c7_replay_do_aprovado_antigo_no_mesmo_commit, test_c7_replay_de_aprovado_de_ramo_lateral | replay do aprovado antigo; não descendente | cai na base, passa no head |
| C8 (S15, par release no pr) | test_c8_s15_aprovado_forjado_sem_autoria_no_pr, test_c8_reprovado_do_par_release_no_head_reprova_o_pr_do_codigo | autoria do tipo não exigido; pedido do par | cai na base, passa no head |
| C9 (Base-sha) | ReprovadoNaBase.test_c9_reprovado_no_base_sha_regravado_como_aprovado, test_c9_veredito_trocado_pega_o_reprovado_no_base_sha | reprovado já no Base-sha (fecha o A1 da volta 2) | cai na base, passa no head |
| C10 | nenhum teste, por decisão da segurança (cartão do dono, mudança de arquitetura) | CI sem autoria | n/a |

Corpus de legítimos (seguem passando): test_volta_normal_com_o_reprovado_no_head_passa, test_revisor_regrava_o_reprovado_como_aprovado_passa, test_revisor_troca_o_reprovado_por_outro_reprovado_passa, test_reprovado_de_outra_branch_ou_fora_dos_aceitos_e_ignorado, test_texto_sem_frontmatter_que_cita_reprovado_e_ignorado, test_git_que_falha_conta_como_escondido. Extras de borda: git que falha em merge-base, rev-parse e grep; contrato zero (D2); nome de branch por prefixo; parada no grep sem versão que cite.

### Vermelho antes do verde
`bin/forge-testes --vermelho c41ea54fd079e2555d82a4e435a62f67cae08913 --modulos tests.test_conferencia_dois_pedidos` (log em `/root/.forge-contrib/wt/v048-entrega-pareceres-certos-qa-vermelho-v3.log`):
```
vermelho: base=c41ea54fd079 head=82b2f3e84888 módulos=test_conferencia_dois_pedidos (restrito por --modulos)
contagem: não prova (passa na base)=47; prova (API ausente)=20; prova (asserção)=25
```
Todos os testes dos caminhos C1 a C9 provam (asserção ou API ausente). Os 47 que "não provam" são os testes antigos do módulo e guardas de borda do corpus de legítimos, que passam na base por desenho.

### Mutantes
`bin/forge-mutante --processos 4 --base c41ea54fd079e2555d82a4e435a62f67cae08913` nas specs `-2`, `-5`, `-6`, `-7`, `-8`, `-9` (log em `/root/.forge-contrib/wt/v048-entrega-pareceres-certos-qa-mutantes-v3.log`): `base=c41ea54f… rev=82b2f3e84888`, rc 0; 57 mutantes `morreu`, nenhum sobrevivente nem sem veredito. EPC-M27 a EPC-M60 novos; EPC-M15 (o sobrevivente da volta 2) agora `morreu · bin/forge-check:3592`. Os `-3` e `-4` não mudaram no delta.
`bin/forge-mutante --cobertura --base c41ea54f…`: toda linha de guarda mudada de `bin/forge-check` tem mutante declarado; nenhuma sem cobertura.

### Medida do corpus calibrada pelo CI
`tests/apoio_volta_unica.py`: `MEDIDA_DO_CORPUS` passa a subprocessos 6047 e interpretador 6719012 (o CI contou 6719472 = 6719012 + 460 do nível a mais do tmp; +192 passos, 0,003%, sobre o aceito pelo dono). A prova em `tests/provas/v0479-corpus-custo.md` traz as decisões (dono, 01/12 17:26 e 17:56; time, 18:07), a medida da develop, a do head antes e depois das reduções e o tempo em segundos (pico de 1,0003 s numa rodada sob carga, avisado e aceito). O teste do corpus roda na parte 3/10 da suíte, verde no CI do head, então a medida vale no CI. Não remedi os passos localmente: a referência é a do CI.

## Achados
- A1 (recomendado) tests/mutantes/t1-conf-escopo.json:120 · o trecho do M14 (if violacoes:) aparece 3 vezes em bin/forge-check: forge-mutante o dá inválido (rc 2). Já era assim na base e71f97ba; vira cartão.
