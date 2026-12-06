---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-faixas-locale
commit: 6282aa10c39b647f9c3f7d43c7055a1b327b9b51
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: forge-fechar confere número com [0123456789] em qualquer locale (E1.654, PR 1268)

Código testado: `6282aa10` (o head posterior, `b873f49a`, só soma o parecer de review). Diff: `bin/forge-fechar` (3 guardas: faixa das esperas, `GIT_CONFIG_COUNT`, pid e hora da trava por PR), 3 testes novos, 4 specs de mutantes.

- ci: 6282aa10c39b647f9c3f7d43c7055a1b327b9b51 verde

CI do `Revisar-sha` lido pelos check-runs do commit: suíte partes 1 a 10, teto de pulados, bateria (python 3.14), verificações longas, instalação, passos, pareceres, catraca e catraca (conferência) todos `success`; os `skipped` são só os jobs de push na develop.

## Critério → teste → resultado
| Obrigação (brief E1.654) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Faixa recusa dígito de outra escrita em en_US.UTF-8 e C | `test_fechar_faixas.FecharFaixas.test_digito_arabe_indico_e_recusado_em_qualquer_locale`, `test_digito_de_largura_cheia_e_recusado_em_qualquer_locale` | U+0663 e U+FF13 na faixa | cai na base, passa no head |
| Sinal e espaço seguem recusados nos dois locales | `test_numero_com_sinal_ou_espaco_e_recusado_em_qualquer_locale` | `+30`, `-30`, ` 30`, `30 ` | passa nos dois (guarda de regressão: não prova vermelho, esperado) |
| `GIT_CONFIG_COUNT` com dígito de outra escrita para antes de todo git | `test_fechar_git_neutro.Teste.test_contador_herdado_com_digito_de_outra_escrita_para_em_qualquer_locale` | U+0663 no contador | cai na base, passa no head |
| Trava com pid e hora de outra escrita para como ilegível | `test_fechar_trava_pr.TravaPorPr.test_trava_com_digito_de_outra_escrita_para_em_qualquer_locale` | U+0663 em pid e hora | cai na base, passa no head |

Os testes fixam `LANG` e `LC_ALL` em cada subteste (`en_US.UTF-8` e `C`); não dependem do locale do executor, e a máquina tem os dois (`locale -a`).

## Vermelho antes do verde (rodado por mim, `FORGE_SUITE_PROCS=1`, um módulo por vez)
`bin/forge-testes --vermelho d7841adcf39c41b597446be665ffc879f7aad0da --modulos <módulo>`, head da cópia `b873f49a` (a diferença para o `Revisar-sha` é só `docs/reviews/`):
- `test_fechar_faixas`: `vermelho: base=d7841adcf39c head=b873f49a0d72`; `prova (asserção)=3` (os dois de dígito estrangeiro e `test_intervalo_nao_numerico_e_recusado_antes_do_passo_1`), rc=0. Revertidos à base: `bin/forge-fechar`, changelog e review.
- `test_fechar_git_neutro`: `prova (asserção)=1` (`test_contador_herdado_com_digito_de_outra_escrita_para_em_qualquer_locale`), rc=0.
- `test_fechar_trava_pr`: `prova (asserção)=1` (`test_trava_com_digito_de_outra_escrita_para_em_qualquer_locale`), rc=0.

Todos os testes novos de ataque ficam H=ok e, na base, B=falha por asserção. Nenhum cai no HEAD.

## Mutantes e specs
Não rodei mutação local (o brief a manda para o CI). Conferi a lista contra o diff e as strings contra o `bin/forge-fechar` do head:
- Guardas mudadas: faixa, `GIT_CONFIG_COUNT` e trava. Cada uma tem mutante (`FL-M1`, `FL-M2`, `FL-M3` em `tests/mutantes/v049-fechar-faixas-locale.json`) com o teste de ataque declarado; o `para` (`[0-9]`) não existe no arquivo e o `de` tem uma ocorrência exata.
- As 3 specs alinhadas seguem a mesma condição: `lote-fechar2-4` S2 (faixa), `v048-fechar-git-neutro` M8 (contador) e `v049-fechar-trava-pr` M6 (trava) trocaram o `de` para `[0123456789]`, igual ao código; as 23 entradas das 4 specs têm `de` com 1 ocorrência no head.
- Os `[0-9]` que sobram em `bin/forge-fechar` (número de PR, run, job, `stat`, saída do `forge-contador`) não recebem texto do atacante em aritmética; fora do escopo do pedido.
- Que FL-M1 a FL-M3 morrem no teste declarado não foi provado por mim: sem saída local de `forge-mutante` colada, essa prova fica com o CI.

## Acessibilidade e permissões
Sem interface; não se aplica.
