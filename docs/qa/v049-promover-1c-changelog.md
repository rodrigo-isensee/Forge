---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-promover-1c-changelog
commit: ed10f034614f5a98efb716ffcdf6aa51b0e5e12b
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: v049 (PR 1215, E1.424)

Escopo: `conferir_versao` em `scripts/promover-homolog.py`. Os três problemas de CHANGELOG (entrada ausente, `[Não publicado]` com conteúdo, fragmento pendente) saem numa lista só, com um parar: `CHANGELOG: N problema(s)` e rc 1, na promoção e no `--conferir-ref`. Versão menor ou fora de X.Y.Z para antes da lista.

- ci: ed10f034614f5a98efb716ffcdf6aa51b0e5e12b verde
Check-runs do commit lidos pela API do GitHub: suíte 1 a 10 de 10, `bateria (passos)`, `bateria (pareceres)`, `bateria (verificações longas)`, `bateria (python 3.14)`, `instalação`, `catraca` e `catraca (conferência)` em success; os de push na develop, skipped. Os commits depois dele só trazem pareceres.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Entrada ausente, `[Não publicado]` com conteúdo e fragmento viram uma lista, rc 1, "3 problema(s)", na promoção | `ConferirVersaoListaUnica.test_b1_promocao_lista_os_tres_com_rc_1` | três faltas ao mesmo tempo; sem "promovível" no stdout | passou; cai na base |
| Mesmo no `--conferir-ref`; o CHANGELOG conta 1 falha (total 2 com a main) | `test_b1_changelog_sem_entrada_e_com_fragmento_da_as_linhas_juntas_no_conferir_ref` | contagem por conferência, não por linha | passou; cai na base |
| `CHANGELOG.md` ausente entra na lista sem traceback | `test_sem_changelog_md_lista_a_entrada_e_o_fragmento` | arquivo ausente; 2 problemas | passou; cai na base |
| Versão menor para antes da lista | `test_versao_menor_continua_parando_antes_do_changelog` | ordem das paradas; sem linha de fragmento | passou; guarda de regressão, passa na base (esperado) |
| Um problema só: rc 1 e a mensagem da falta | `Versao.test_entrada_da_versao_ausente_no_changelog_para`, `test_nao_publicado_com_conteudo_para`, `test_fragmento_pendente_em_changelog_d_para_mas_readme_nao` (existentes, passam no head) | uma falta; README de `changelog.d/` fora | passou (o texto "1 problema" não é assertado) |
| Nenhum problema: rc 0 | `ConferirRef.test_todos_aprovados_da_rc_0_sem_gh_e_sem_fetch`, `Versao.test_sem_versao_nova_nao_e_release_e_nao_confere_changelog` | caminho feliz e sem versão nova | passou |
| Passo 3 de `docs/promocao-integrador.md` descreve a lista | leitura do diff | n/a | confere |

## Vermelho antes do verde
`FORGE_SUITE_PROCS=1 bin/forge-testes --vermelho 086cb87f --modulos tests.test_promover_homolog`:
`vermelho: base=086cb87ff25d head=ed10f034614f módulos=test_promover_homolog (restrito por --modulos)`
Contagem: `prova (asserção)=3`, `não prova (passa na base)=65`; os 3 que provam são os de `ConferirVersaoListaUnica` acima, e nenhum cai no head (H=ok em todos).

## Afetados no head
`python3 -m unittest tests.test_promover_homolog tests.test_fechar`: `Ran 184 tests`, `OK`. A suíte inteira vale pelo check-run `bateria` do CI, sem rerrodar o sha.

## Mutantes
Não rodados nesta máquina por ordem do brief. A spec `tests/mutantes/v049-fechar-1c-lista-unica.json` (B-M1 a B-M4) fica para o CI diário.

## Notas de leitura do diff
- `changelog or ""` cobre o arquivo ausente sem traceback; `[Não publicado]` só é lido se houver o título, como antes.
- Teste novo sem a segunda linha em branco antes de `ConferirRefSaida`: só estilo.
