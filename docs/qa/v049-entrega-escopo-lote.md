---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-escopo-lote
commit: 55392f8f888bbee88269a40ebc8c1b574340f593
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: v049-entrega-escopo-lote (PR 1204, E1.334)

- ci: 55392f8f888bbee88269a40ebc8c1b574340f593 verde

Checks do head 55392f88 concluídos e verdes (suíte 10/10, instalação python 3.14, bateria (passos, pareceres, verificações longas, python 3.14), teto de pulados, catraca (conferência)); `bateria` e `catraca` esperam parecer e rótulo. Suíte inteira não rodada aqui (ordem do dono). Diff testado: `9f84baaa..55392f88` sem o merge da develop (commits 123ec22d e 07e2e457).

## Achados
- A1 (bloqueante) bin/forge-check:11625 · o declarado do portão vem de `escopo_declarado`, que sem a linha `- arquivos:` cai nos caminhos citados no Entregar: brief de portão sem a linha torna anexo o código do autor (mesmo A1 do review, S1). Nenhum teste de `AnexoDoBriefDoPortao` cobre o brief sem `arquivos:`.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| I-212: spec trazida pelo merge da develop não é cobrada | `ProvasDaEntrega.test_spec_de_pr_ja_integrado_pelo_merge_da_develop_nao_e_cobrada` | spec herdada sem mudança do autor | passou |
| I-212: spec herdada e mudada por cima segue cobrada | `ProvasDaEntrega.test_spec_herdada_mudada_por_cima_segue_cobrada` | blob diferente do merge-base remoto | passou |
| ANEXO: arquivo declarado no `arquivos:` do portão é anexo | `AnexoDoBriefDoPortao.test_arquivo_declarado_no_brief_do_portao_e_anexo` | declarado e só commit do portão | passou |
| ANEXO: commit que mistura código segue fora | `...test_commit_que_muda_o_anexo_com_codigo_segue_fora` | commit só do declarado | passou |
| ANEXO: fora do declarado, outro papel, outro pedido | `...test_arquivo_fora_do_declarado_do_portao_segue_fora`, `...test_brief_de_outro_papel_nao_vale`, `...test_brief_selado_no_pedido_errado_nao_vale` | papel e pedido | passou |
| ANEXO: aceite do usuário nunca é anexo | `...test_aceite_do_usuario_nunca_e_anexo` | `docs/security/aceites/` | passou |
| ANEXO: git que falha não isenta; sem commit no intervalo | `...test_git_que_falha_nao_isenta`, `...test_arquivo_fora_do_declarado_sem_commit_no_intervalo_nao_e_anexo` | falha fechada | passou |
| ANEXO: brief do portão sem a linha `arquivos:` não ancora nada | nenhum | brief sem `arquivos:` | sem teste (A1) |

## Vermelho antes do verde
`FORGE_SUITE_PROCS=1 bin/forge-testes --vermelho 9f84baaa --modulos test_meta85_entrega` e `--modulos test_conferencia_dois_pedidos`, um por vez:

```
vermelho: base=9f84baaa9bc5 head=3ea2fd2beb9f módulos=test_conferencia_dois_pedidos (restrito por --modulos)
test_arquivo_declarado_no_brief_do_portao_e_anexo · H=ok · B=falha · prova (asserção)
test_arquivo_fora_do_declarado_sem_commit_no_intervalo_nao_e_anexo · H=ok · B=erro · prova (API ausente)
test_git_que_falha_nao_isenta · H=ok · B=erro · prova (API ausente)
contagem: não prova (passa na base)=97; prova (API ausente)=2; prova (asserção)=1
test_meta85_entrega: test_spec_de_pr_ja_integrado_pelo_merge_da_develop_nao_e_cobrada · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=30; prova (asserção)=1
```

Os demais testes novos passam na base: guardas de não regressão (a spec mudada por cima, o aceite, o papel, o pedido, o commit misto), esperado.

## Mutantes (um por vez, à mão, `FORGE_SUITE_PROCS=1`)
- `--cobertura --base 9f84baaa`: todas as linhas de guarda do diff têm mutante declarado (EA-M1 a M9, EL-M1, EL-M2, EP-M1); EP2 isenta (já na spec da base).
- `bin/forge-mutante tests/mutantes/v049-entrega-escopo-lote.json`: EL-M1 e EL-M2 morreram, rc=0.
- `bin/forge-mutante tests/mutantes/v049-entrega-escopo-lote-2.json`: EA-M1 a EA-M8 morreram, rc=0.
- `bin/forge-mutante tests/mutantes/v049-entrega-escopo-lote-3.json`: EA-M9 morreu, rc=0.
- As specs v048 (EP-M1, EP2-M1), só realinhadas à assinatura nova, não foram rodadas aqui.

A lista não prova a linha 11625 (fonte do declarado do portão), por isso A1 passa por todos os mutantes.

## Parecer
Reprovado por A1, o mesmo bloqueante do review (3ea2fd2b), confirmado por leitura de `escopo_declarado`: o ramo `else` usa `CAMINHO_NO_PQ` sobre o Entregar. Os módulos dos PQ e o fragmento do changelog também entram no declarado do portão. Correção: no portão, montar o declarado só com a linha `- arquivos:`, e acrescentar o teste com a sonda S1 (rc=1) e o mutante dessa guarda. O resto do PR está conforme o aceite: I-212 e o anexo declarado funcionam, com vermelho provado e mutantes mortos.
