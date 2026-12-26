---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-contador-zero
commit: 8e4f949e3ce2af6ce34d9d1ae87737cbaa6dfe52
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-25
---
# QA: v052, contador de config do git no `forge-fechar` (E900.130, PR 1748)

Aprovado, com um defeito baixo no texto da recusa (vira cartão, `R-QA`). Afrouxamento real: não.

- ci: 8e4f949e3ce2af6ce34d9d1ae87737cbaa6dfe52 verde
<!-- check-runs do sha lidos pela API: todos concluídos com sucesso ou pulados, incluídas as 10 partes da suíte e os 3 jobs de mutação -->

## Achados
- A1 (recomendado) bin/forge-fechar:289 · A recusa de `010` diz "número de até 3 dígitos", forma que `010` cumpre: não cita o zero à esquerda nem o que fazer. Sugestão: "0 ou 1 a 3 dígitos sem zero à esquerda; corrija ou tire a variável e rode de novo".

## Perguntas do brief
1. **Ambiente normal vê tudo igual?** Sim. Neste container o contador é `5`, na forma. O script de ambiente local grava `3` e `bin/forge_pareceres.py` gera `len(pares)`, sem zero à esquerda. Ausente, vazio, `0`, `1`, `10` e `100` passam no teste novo, com as chaves herdadas preservadas. Só deixa de passar o valor com zero à esquerda.
2. **A mensagem diz o que aconteceu e o que fazer?** Em parte. Nomeia a variável e diz que nada foi feito; não diz o que fazer, e para o caso novo a forma descrita está errada (A1). O texto é o mesmo de antes.
3. **Os testes falham com a regra antiga e cada guarda tem mutante?** Sim. O teste da recusa falha na base. O teste dos valores aceitos passa na base por desenho (guarda contra regressão), e o mutante que tira o `0` da forma o cobre. A única linha de guarda mudada tem 2 mutantes na spec nova; as 2 specs que citavam a linha foram reapontadas com a mesma guarda e o mesmo teste.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E900.110: zero à esquerda para antes de todo git | `test_contador_herdado_com_zero_a_esquerda_para_antes_de_todo_git` | `00`, `01`, `08`, `010`, `077`, `000`, `0010`, `1000` | passou; falha na base |
| E900.110: valor na forma segue | `test_contador_herdado_na_forma_leva_as_chaves_herdadas_e_as_do_script` | ausente, vazio, `0`, `1`, `10`, `100` | passou |
| E900.110: não afrouxa | sonda de brinquedo, forma antiga contra a nova, nos locales `C` e `en_US.UTF-8` | todo texto de dígitos de 0 a 4 posições, sinais, espaços, quebra de linha, dígito de outra escrita | passou |
| Valor que não é número, ou de outra escrita | `test_contador_herdado_fora_da_forma_nao_e_avaliado`, `test_contador_herdado_com_digito_de_outra_escrita_para_em_qualquer_locale` | forma e locale | passou |

Permissões, API e teclado: n/a (comando de linha, sem tela).

## Cenários e resultado real
O `forge-fechar` só rodou pelos testes, em repositório de brinquedo.

- `python3 -m unittest tests.test_fechar_git_neutro`: 48 testes, OK.
- Sonda, igual nos dois locales: `aceitos=1001 passou_a_aceitar=0 deixou_de_aceitar_com_zero=110 deixou_de_aceitar_sem_zero=0`.
- `bin/forge-testes --vermelho f6eebbd41eb9a893c5212433557bd639d24a32cb --modulos test_fechar_git_neutro`, saída 0:

```text
vermelho: base=f6eebbd41eb9 head=8e4f949e3ce2 módulos=test_fechar_git_neutro (restrito por --modulos)
revertidos à base: bin/forge-fechar, changelog.d/v052-fechar-contador-zero.md
tests.test_fechar_git_neutro.Teste.test_contador_herdado_com_zero_a_esquerda_para_antes_de_todo_git · H=ok · B=falha · prova (asserção)
tests.test_fechar_git_neutro.Teste.test_contador_herdado_na_forma_leva_as_chaves_herdadas_e_as_do_script · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=47; prova (asserção)=1
```

- Mutantes: só no CI, por ordem do brief. Jobs `mutação (specs do diff)` no sha, com sucesso: `v052-fechar-contador-zero` (check-run 159914593706), `v048-fechar-git-neutro` (159914531274) e `v049-fechar-faixas-locale` (159914531524). A saída dos jobs não foi baixada.
- `bin/forge-mutante --cobertura`: não rodou (fila do `R-TETO`, duas tentativas). Ele lista condição Python, e o código de produção do diff é uma linha de bash.
- Carga: sem `cpu.pressure` no kernel e sem rodada de velocidade ou E2E neste parecer.
