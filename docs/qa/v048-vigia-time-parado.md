---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-vigia-time-parado
commit: 70eb121b0dd5684ab387044f7c999f360a5dcbf2
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048 vigia time parado, volta 1 (delta ce20bff6..70eb121b)

- ci: 70eb121b0dd5684ab387044f7c999f360a5dcbf2 verde

CI do head: `gh pr checks` do PR 1024, run 46304622027 com `headSha` 70eb121b; tudo `pass` (suítes 1 a 5 de 5, catraca, bateria) fora os `skipping` de push na develop.

## Delta lido (`forge-check parecer delta`)
Domínio do QA: `hooks/vigia.py`, `tests/test_hook_vigia.py`, as duas specs de mutantes, `changelog.d`. Os commits 50c962b e 70eb121 (isenção e revert) não deixam efeito líquido no diff do intervalo.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A marca dispensa só o último #n antes dela | MarcaDoProprioPr.test_marca_vale_para_o_pr_logo_antes | dois PRs no trecho | passou (erro na base) |
| entregue/resolvido pelo dispensa o #n logo depois | MarcaDoProprioPr.test_entregue_pelo_vale_so_para_o_pr_logo_depois | #n depois da marca | passou (erro na base) |
| Palavra inteira ("esperado" não é espera) | MarcaDoProprioPr.test_marca_dentro_de_outra_palavra_nao_dispensa | limite de palavra | passou (erro na base) |
| Não depois de "não" | MarcaDoProprioPr.test_mesclado_negado_nao_dispensa | negação | passou (erro na base) |
| Colunas Pronto e Fechado sem entrega: só mesclado | PrDispensadoPeloQuadro.test_espera_em_coluna_encerrada_nao_dispensa | coluna encerrada | passou (falha na base) |
| Quadro lido uma vez por Stop, passado por quadro=None | AvisoUmaLeitura.test_pr_dispensado_pelo_quadro_lido_no_stop | quadro ilegível calado | passou (falha na base) |
| Rodada 1 (espera, mesclado, trecho, sem quadro) | PrDispensadoPeloQuadro (4 testes) | trecho, None | passaram |

As sondas S1 a S4 do pedido estão entre esses testes; nada do escopo ficou sem teste.

## Vermelho antes do verde
```
vermelho: base=1e2ac34505f7 head=70eb121b0dd5 módulos=test_hook_vigia (restrito por --modulos)
revertidos à base: changelog.d/v048-vigia-time-parado.md, docs/qa/..., docs/reviews/..., docs/security/..., hooks/vigia.py
mantidos no HEAD: tests/mutantes/v048-vigia-time-parado-2.json, tests/mutantes/v048-vigia-time-parado.json, tests/test_hook_vigia.py
contagem: não prova (passa na base)=2; prova (API ausente)=4; prova (asserção)=4
```
Os 2 que passam na base são `test_pr_citado_sem_marca_segue_no_aviso` e `test_sem_quadro_nada_sai` (contenção, herdados da rodada 1; morrem sob M1 e M4).

## Mutantes (`--processos 2 --base ce20bff6`)
```
base=ce20bff602a67168408c3ed28a0db8b0ae63c684 mb=ce20bff602a67168408c3ed28a0db8b0ae63c684 rev=70eb121b0dd5684ab387044f7c999f360a5dcbf2
M1 · morreu · hooks/vigia.py:698
M2 · morreu · hooks/vigia.py:728
M3 · morreu · hooks/vigia.py:715
M4 · morreu · hooks/vigia.py:724 · (erro) o teste declarado deu erro sob o mutante e passa sem ele
M5 · morreu · hooks/vigia.py:732
M6 · morreu · hooks/vigia.py:709
M7 · morreu · hooks/vigia.py:709
M8 · morreu · hooks/vigia.py:714
M9 · morreu · hooks/vigia.py:725
M10 · morreu · hooks/vigia.py:704
M11 · morreu · hooks/vigia.py:697
M12 · morreu · hooks/vigia.py:792
M13 · morreu · hooks/vigia.py:726
```
Sem sobrevivente. `--cobertura --base 1e2ac345`: 697, 698, 724, 725, 726 e 728 cobertas (M11, M1, M4, M9, M13, M2); nenhuma condição Python mudada sem mutante.

## Testes locais
`python3 -m unittest tests.test_hook_vigia tests.test_hook_vigia_f4`: 56 testes, OK.

## Sondas fora da spec (QA)
`prs_dispensados` com: `#5 Não mesclado` e `#5 não  mesclado` (dois espaços) não dispensam; `#5 nao mesclado` (sem acento) e `#5 ainda não foi mesclado` dispensam; `## Pronto` com `#5 espera o conserto` não dispensa; `## Fechado sem entrega` com `#9 mesclado` dispensa. As duas que dispensam só escondem o aviso de um PR (dúvida cala, não bloqueia); ver A1.

## Achados
- A1 (recomendado) hooks/vigia.py:709 · a negação só pega "não " com acento e logo antes da marca: "nao mesclado" e "ainda não foi mesclado" ainda dispensam o #n; vira cartão, sem bloquear o merge (o efeito é calar um aviso).
