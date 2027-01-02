---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-pronto-testes-saida-3
commit: f5495c08fc7bb5dfe71aebe25b559df8514ede16
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2027-01-01
---
# QA: v052, saída 3 dos próprios testes no pronto (PR 2092, E900.1750)

Aprovado. No head, a saída 3 dos próprios testes reprova com o código e a saída 3 pela catraca segue como espera do rótulo. As saídas 0, 1 e 2 não mudaram. Correção sem especificação nova: o critério é a linha da etapa E900.1740, sem plano antecipado.

Afrouxamento real: não. A guarda só estreita o que conta como espera: um caso que antes saía 3 sem violação da catraca agora sai 1; a saída 0 tem a mesma condição, e `bin/forge-testes` e `tests/catraca.py` não estão no diff. A catraca do CI aponta só `bin/forge_pronto.py`, arquivo protegido.

- ci: f5495c08fc7bb5dfe71aebe25b559df8514ede16 verde

Lido em `gh pr checks 2092`, com o head do PR no mesmo sha: 26 aprovados, 5 pulados e 3 pendentes (`pareceres`, que só esperava este, `bateria (espera parecer)` e `catraca (espera rótulo)`).

## Achados
- A1 (recomendado) tests/test_forge_pronto.py:36 · o ESPERA traz a violação na 1ª linha; sem o re.M os testes seguiriam verdes (lido no código, sem rodar mutante), e no forge-testes real ela vem depois da linha do plano
- A2 (recomendado) bin/forge_pronto.py:98 · testes que saem 3 e imprimem linha começada por R-<ID> ainda aparecem como espera (S8); o passo não passa, sai 3; limite já declarado no corpo do PR

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 saída 3 dos próprios testes reprova e não pede rótulo | `test_testes_que_saem_3_sem_a_catraca_reprovam`; S4, S6 | marcador no meio da linha | passou |
| CA-2 saída 3 pela catraca segue espera | `test_testes_que_saem_3_esperam_o_rotulo_e_o_pronto_sai_3`; S5, S7 | violação depois de outras linhas | passou |
| CA-3 saídas 0, 1 e 2 como antes | `test_tudo_passa_sai_0`, `test_testes_que_saem_1_seguem_reprovando`, `test_passo_que_sai_2_fica_nao_verificavel_e_sai_2`; S1 a S3 | código de saída | passou |
| CA-4 violação na saída não transforma outro código em espera | `test_testes_que_saem_1_com_violacao_da_catraca_reprovam` | código diferente de 3 | passou |

## Sondas
- S1 · forge-check pronto do head em pasta descartável, testes sai 0 · espera: ok e rc 0 · obtido: "testes: ok", "tudo passou", rc 0
- S2 · idem, testes sai 1 · espera: reprovado e rc 1 · obtido: "testes: reprovado (saída 1)", "reprovado em testes", rc 1
- S3 · idem, testes sai 2 · espera: não verificável e rc 2 · obtido: "testes: não verificável (saída 2)", rc 2
- S4 · idem, testes sai 3 sem violação · espera: reprovado e rc 1 · obtido: "testes: reprovado (saída 3)", "reprovado em testes", rc 1
- S5 · idem, testes sai 3 com a violação na 2ª linha · espera: espera e rc 3 · obtido: "espera: falta o rótulo", "espera em testes", rc 3
- S6 · conferir do head com o forge-testes real, módulo de teste que encerra o processo com 3, sem catraca no plano · espera: reprovado · obtido: "testes: reprovado (saída 3)"
- S7 · conferir do head com forge-testes e catraca reais, diff real de bin/forge_pronto.py, testes filtrados por -k · espera: espera · obtido: "testes: espera: falta o rótulo"; forge-testes disse "a catraca só pede o rótulo"
- S8 · testes sai 3 e escreve no stderr uma linha começada por R-FLUXO · espera: limite declarado, nunca rc 0 · obtido: espera, rc 3
- S9 · testes sai 3, stdout sem quebra final e R-FLUXO no stderr, colado na mesma linha · espera: reprovado · obtido: "reprovado (saída 3)", rc 1

## Vermelho antes do verde
`bin/forge-testes --vermelho aafe24463cf1cbf709e2c2bc8fccab8087c896c6 --modulos test_forge_pronto`, rc 0:

```
vermelho: base=aafe24463cf1 head=f5495c08fc7b módulos=test_forge_pronto (restrito por --modulos)
tests.test_forge_pronto.Agregador.test_testes_que_saem_3_sem_a_catraca_reprovam · H=ok · B=falha · prova (asserção)
tests.test_forge_pronto.Agregador.test_testes_que_saem_1_com_violacao_da_catraca_reprovam · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=48; prova (asserção)=1
```

O segundo teste novo passa na base por desenho: ele serve ao mutante M8 da spec antiga. Os testes que já existiam estão iguais (`git diff --numstat`: 16 linhas a mais e 0 a menos em `tests/test_forge_pronto.py`) e passam no head.

## Mutação
Pelos logs dos jobs do CI no head (base aafe24463cf1); nada rodado localmente.

- `tests/mutantes/v052-pronto-testes-saida-3.json`: M1 morreu.
- `tests/mutantes/v049-pronto-espera-rotulo.json`: M1 a M8 morreram.
- `bin/forge-mutante --cobertura --base aafe24463cf1...`, rc 0: a única guarda mudada (`bin/forge_pronto.py:98`) está coberta.

## Não verificado
- A suíte inteira e a validação do plugin: valem os checks do CI.
- Em S6 e S7 a chamada foi `forge_pronto.conferir` só com o passo `testes`, e em S7 com `-k`: o plano sem filtro passou do limite de 550 s nesta máquina carregada e foi cortado, sem resultado. O corpo falso reprovou o `pr-texto`, fora do que se media.
