---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-varredura-pre-filtro
commit: bac18653f21cbef854189e49d452f698181f9eab
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-31
---
# QA: v052, varredura de segredo com pré-filtro (PR 2048)

Aprovado em `bac18653f21c`. O veredito atual está em "Revalidação"; a primeira rodada, reprovada e não enviada, fica antes como registro.

afrouxamento real: não. O laço que decide é o mesmo, os padrões são os mesmos, o filtro só tira linha que nenhum deles casa e o erro novo recusa (saída 2). Nas comparações, nada que a base acusava deixou de ser acusado.

- ci: bac18653f21cbef854189e49d452f698181f9eab verde

## Primeira rodada (head b467cd536b4d, reprovada)
O motivo da reprovação não era o script: o CI do head estava vermelho na parte 1/10 da suíte.

- Bloqueante, fechado nesta volta (era o A1): `tests/test_contribuicao_pre_filtro.py` não declarava `COBRE`, e `MapaCobreOQueOsTestesLeem` falhava.
- Recomendado, segue aberto: o A2 da lista abaixo.

### Critério e resultado naquele head
| Critério (E900.1461) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Base e head dão a mesma saída e o mesmo código | sondas S1 e S2, `test_mesmo_resultado...` | vazio, sem quebra no fim, nome com espaço, exceção, byte inválido e nulo | passou |
| Delta grande medido nas duas versões | medida abaixo | 32.043 linhas | passou |
| Testes novos falham na base | `forge-testes --vermelho` | n/a | 3 de 4 |
| Erro do filtro recusa | `test_erro_do_grep...`, `test_entrada_do_filtro...` | grep com 2 e 137, arquivo que não grava | passou |
| CI do head verde | `gh pr checks 2048` | n/a | falhou |

Na S1, as 3 rodadas do caso binário só diferem no caminho do próprio script dentro do aviso do bash sobre byte nulo, igual nas duas versões.

### Delta grande (não repetido na volta)
`47fa3b2d3..abeb92739`, o de `docs/kanban/envio-tempo-3112.md` (32.043 linhas em 560 arquivos), uma vez cada:

| Versão | Tempo | Código | Saída |
|---|---|---|---|
| base | 735,56 s | 0 | sem achado |
| head | 0,37 s | 0 | igual byte a byte |

Carga pelo `cpu.stat` do cgroup (cota de 4 CPUs; sem `cpu.pressure`): na rodada da base, 15:34:02 a 15:46:17 UTC, 2.915 s de CPU (média de 3,97 CPUs) e 6.871 de 7.357 períodos com estrangulamento; na do head, 3 de 4. A base levou mais que os 427 s do ensaio anterior, com a máquina no teto.

## Revalidação (head bac18653f21c)
De `b467cd536b4d` até aqui muda uma linha, `COBRE = ("scripts/verificar-contribuicao.sh",)` no módulo de teste; o script é o mesmo. O bloqueante está fechado e o conserto não trouxe defeito.

| Critério (E900.1461) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Bloqueante anterior fechado | `MapaCobreOQueOsTestesLeem` | arquivo lido por teste | passou |
| Develop e head iguais em saída e código | S5, sondas lado a lado | com e sem segredo, `forge:exemplo`, nome com espaço, vazio, sem quebra no fim | passou |
| Testes novos falham na base | `forge-testes --vermelho` | n/a | 3 de 4; ver abaixo |
| Guardas provadas | `forge-mutante` | n/a | 5 de 5 morreram |
| CI do head verde | `gh pr checks 2048` | n/a | passou; pendente só o que espera o parecer |

`python3 -m unittest tests.test_testes_tocados.MapaCobreOQueOsTestesLeem tests.test_contribuicao_pre_filtro`: 10 testes, OK.

### Vermelho antes do verde
`forge-testes --vermelho 38a4e64fbbc09d3d2c5e852a84ab80b6f26a167b --modulos test_contribuicao_pre_filtro` (rodada como root; o head `2aff9a19` é o `bac18653` mais o parecer não enviado, que volta à base na rodada):

```
vermelho: base=38a4e64fbbc0 head=2aff9a1935e8 módulos=test_contribuicao_pre_filtro (restrito por --modulos)
revertidos à base: changelog.d/v052-varredura-pre-filtro.md, docs/qa/v052-varredura-pre-filtro.md, scripts/verificar-contribuicao.sh
mantidos no HEAD: tests/mutantes/v052-varredura-pre-filtro.json, tests/test_contribuicao_pre_filtro.py
contagem: não prova (passa na base)=1; prova (asserção)=3
```

O que passa na base é `test_entrada_do_filtro_que_nao_abre_recusa`, que guarda uma recusa que a base já tinha; quem o prova é o mutante da entrada do filtro.

### Mutação
```
forge-mutante: pedido=v052 rev=2aff9a1935e8 spec=832f70adbf222100d9a6a990f8a4ab8305f74e83ef5b730a3b5e38f15b1b2dfb
M1 · morreu · scripts/verificar-contribuicao.sh:65
M2 · morreu · scripts/verificar-contribuicao.sh:55
M3 · morreu · scripts/verificar-contribuicao.sh:55
M4 · morreu · scripts/verificar-contribuicao.sh:54
M5 · morreu · scripts/verificar-contribuicao.sh:55
```
Saída 0. A máquina tinha folga e a rodada seguiu sem a vez, como a ferramenta avisou.

## Achados
- A2 (recomendado) scripts/verificar-contribuicao.sh:54 · o filtro casa na linha `arquivo TAB número TAB texto`: um padrão futuro começado por `^` deixaria de ser visto, e só o comentário guarda isso. Os 7 padrões de hoje não têm âncora.

## Sondas
- S1 · 15 deltas (com e sem segredo, `forge:exemplo`, nome com espaço, vazio, sem quebra no fim, CR, bytes inválidos e nulos), 3 locales · espera: igual · obtido: 45 rodadas, mesmo código e achados
- S2 · 6 arquivos de 400 linhas de fragmentos sorteados, 3 locales · espera: igual · obtido: 18 comparações iguais, 649 linhas de saída na base
- S3 · linha com caractere incompleto e `forge:exemplo` antes de linha com segredo · espera: segredo acusado · obtido: acusado nas duas versões
- S4 · `MapaCobreOQueOsTestesLeem` no head b467cd536b4d · espera: passa · obtido: 1 falha, módulo `test_contribuicao_pre_filtro`
- S5 · volta: 8 deltas em 2 locales, script da develop 38a4e64fbbc0 e o de bac18653f21c · espera: igual · obtido: 16 de 16 rodadas com o mesmo código, stdout e stderr
