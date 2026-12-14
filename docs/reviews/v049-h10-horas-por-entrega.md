---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-h10-horas-por-entrega
commit: 122a0aac866982044fe94bf9cac7d09e28508222
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-14
---
# Review: v049 (E1.2226, PR 1494, H10-ENTREGA-GRANDE-EM-PARTES)

## Achados
- A1 (recomendado) bin/forge_voltas.py:7 · a docstring do módulo lista as chaves do ctx e não traz COLUNAS_NA_DEVELOP nem tempo_ativo, que horas_da_entrega lê; acrescentar no item da ligação ao ctx_das_voltas.
- A2 (recomendado) bin/forge_voltas.py:184 · parte só com linhas de registro (para em NAO_MOVIMENTO) sai parte-aberta, e não parte-sem-movimento; segue nao-medido (sem número falso), só o motivo engana. Sonda: ent-p1 só com uma nota dá nao-medido:parte-aberta:ENT-P1.

## Sondas

## Parecer
Aprovado. Revisado o diff 614739fa..122a0aac (4 arquivos: bin/forge_voltas.py +46, tests/test_voltas_entrega.py, a spec em tests/mutantes/v049-h10-horas-por-entrega.json e o fragmento do changelog) contra o desenho staging/architect-1825/desenho.md e o escopo da E1.2218 (função pura, sem forge-check; a ligação e o caso 10 ficam para outro item, como o pedido e o PR dizem).

- Escopo e desenho: casamento exato `<MAE>-P<n>` com n de 1 a 9 (fullmatch, mãe escapada); início no primeiro movimento da mãe ou de uma parte; fim de cada parte na primeira chegada a COLUNAS_NA_DEVELOP, com o trecho aberto na chegada fora (opção a); fim da entrega o maior fim de parte; parede sem tempo_ativo (o paralelismo não desconta); esforço pela soma do tempo_ativo de cada parte; `nao-medido:<motivo>` nos cinco motivos do desenho, derrubando todos os campos ou só o campo dito. Sem import cruzado com forge_medidas: tempo_ativo vem pelo ctx.
- Consistência: `_fases_fechadas` usa a mesma regra de fase de tempo_do_cartao (dono primeiro, coluna fora do mapa numa chave que não sai), e tempo_do_cartao fica intocado. A chave casefold bate com o agrupamento de cmd_voltas (bin/forge_voltas.py:297) e as constantes do ctx falso batem com as de bin/forge-check (COLUNAS_NA_DEVELOP, _sem_acento).
- Sondas minhas, fora de bloqueio: mãe com ponto no ID não casa `axb-p1`; P0 e P10 ficam fora; movimentos fora de ordem saem ordenados; trecho em Bloqueado conta na parede e no esforço, sem fase, como no tempo_do_cartao.
- Tamanho (H1): 46 linhas de código, um comportamento.
- Testes: 13 casos do desenho (1 a 9, 11, 12 e o esforço sem tempo ativo), commitados antes do código; rodei `python3 -m unittest tests.test_voltas_entrega` em ambiente limpo: 13 OK. Os mutantes declarados cobrem cada guarda do diff (16, dentro do teto da skill qa-testing); a rodada local recusou pela carga da máquina, e cito o check `mutação (specs do diff)` verde no CI do head.
- Commits: 4, Conventional Commits em português, teste antes do código, fragmento em changelog.d/.

- ci: 122a0aac866982044fe94bf9cac7d09e28508222 verde
gh pr checks 1494: todos pass, incluso instalação, suíte 10/10 e mutação das specs do diff; só `bateria (espera parecer)` pendente, que espera este parecer.
