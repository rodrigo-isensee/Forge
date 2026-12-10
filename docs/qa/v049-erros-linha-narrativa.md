---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-erros-linha-narrativa
commit: 37d172be9408aa3e97feb153cafa24073a90b96e
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-07
---
# QA: v049-erros-linha-narrativa

- ci: 37d172be9408aa3e97feb153cafa24073a90b96e verde

`gh pr checks 1300` no head: todos pass (suíte 1 a 10 de 10, catraca, instalação, pareceres, passos, verificações longas); o run 47899466307 é do sha 37d172be. Revalidação só do delta d986de19..37d172be (`forge-check parecer delta`: `bin/forge_erros.py`, `tests/test_forge_erros.py`, dois JSON de `tests/mutantes/`, o fragmento do changelog).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E1.845 marca abrindo frase depois da narração (`. `, `; `, `(`) conta | test_marca_que_abre_frase_depois_da_narracao_conta | abertura de frase fora da hora | passou; cai em d986de19 |
| E1.845 segunda hora `hh:mm: ` antes da marca conta | test_hora_repetida_antes_da_marca_conta | hora repetida | passou; cai em d986de19 |
| E1.845 marca em crase, colada em `-` ou em letra não conta | test_marca_entre_crases_ou_colada_em_hifen_ou_letra_nao_conta | crase, `-`, letra colada | passou (guarda; passa em d986de19) |
| E1.860 marca no meio da frase não conta (herdado) | test_marca_no_meio_da_frase_nao_conta | meio da frase | passou |
| Condição da marca (spec do v048 realinhada) | spec do v048 em `tests/mutantes/` | condição `search` com crase | coberta pelo mutante da condição, abaixo |

## Cenários e resultado real
- `python3 -m unittest tests.test_forge_erros`: Ran 54 tests, OK.
- Vermelho: `bin/forge-testes --vermelho d986de19 --modulos test_forge_erros`: `vermelho: base=d986de19e97a head=37d172be9408`; `prova (asserção)=2` (test_hora_repetida_antes_da_marca_conta e test_marca_que_abre_frase_depois_da_narracao_conta); `não prova (passa na base)=52`. O terceiro teste novo é guarda de regressão, como declarado.
- Mutantes: `bin/forge-mutante tests/mutantes/v049-erros-linha-narrativa.json --base d986de19` imprimiu `base=d986de19e97ac5307692d98aaffc878c98556d48 mb=d986de19e97ac5307692d98aaffc878c98556d48 rev=37d172be9408aa3e97feb153cafa24073a90b96e`, mas não executou: o semáforo da máquina recusou (load1/nproc 1.00, teto 0.75), três tentativas. Prova manual: cada um dos 7 mutantes da spec (mesmo `de`/`para`, 1 ocorrência cada) aplicado em cópia descartável, com os testes declarados e controle verde (54 OK): 7 de 7 morreram (rc 1), nenhum sobreviveu.
- Linha de guarda mudada no delta: a regex `MARCA_DE_ERRO` e a condição de `erros_dos_pedidos`; ambas têm mutante (grupo de abertura, `.`/`;`, `(`, hora repetida, `(?![-\w])`, `^`, crase).
- Contagens do brief (v049 com 8 chaves, pasta de controle com 335): não reproduzi; dependem da pasta de controle do dono, fora do que o delta altera nos testes.
- Suíte inteira: no CI do PR, verde no head.
