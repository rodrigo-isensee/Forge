---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-testes-hooks-rapidos
commit: 7ece407a6590c45250ae1bd50e1c3ca8029f49d5
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 2
data: 2027-01-02
---
# QA: PR 2113, os hooks de tests/test_hooks.py num fork (v052 E900.1910)

- ci: 7ece407a6590c45250ae1bd50e1c3ca8029f49d5 verde

`gh pr checks 2113` no head: concluídos e verdes, salvo o status que espera parecer. O run 53269771044 testou o merge do head com a develop em 667c9605e75cc226b213182509f6858be7d12703.

## Achados
- A1 (recomendado) tests/test_hooks.py:1071 · os casos em série das fatias (26 de pesado, todos os dele, e 18 de agentes) vão por fork direto apesar do por_fork=False; submódulo da stdlib sem import passa neles. No pesado, outros módulos ainda acusam. Levar o por_fork à série.
- A2 (recomendado) tests/test_hooks.py:785 · hook que falha ao carregar: por subprocesso, rc=1 por fixture; por fork, a exceção sobe no processo do teste e, no pool, derruba o lote antes dos subTest. Os dois acusam; o diagnóstico por fixture se perde.

## Sondas
- S1 · cópia com o conformidade que nunca decide, 12 fixtures, fork direto e servidor · espera: os dois caminhos acusam · obtido: 6 acusadas em cada um, as mesmas, sem diferença de código, saídas ou arquivos
- S2 · cópia com a recusa do módulo comum saindo com outro código · espera: os dois acusam · obtido: 10 de 12 acusadas em cada caminho, as mesmas
- S3 · cópia com exceção na decisão do parecer, 6 fixtures · espera: os dois acusam · obtido: 6 em cada caminho; o stderr difere só nos quadros do traceback
- S4 · hook que dorme, e hook que sai com um neto segurando os tubos, prazo de 3 s · espera: PrazoEstourado nos três caminhos · obtido: PrazoEstourado em 3,0 s por subprocesso, fork direto e servidor
- S5 · hook com erro de carga ou de sintaxe · espera: a mesma resposta · obtido: subprocesso devolve rc=1; fork levanta a exceção no teste (A2)
- S6 · pesado com submódulo sem import, os 26 fixtures dele · espera: os dois acusam · obtido: como a fatia os roda, 0 falhas; por subprocesso, 26 (A1)
- S7 · a mesma cópia da S6 nos módulos test_hooks_pesado e test_pesado_fila · espera: acusam · obtido: 8 e 9 falhas; na cópia sem a quebra, 25 e 20 testes verdes

## Critério → teste → resultado
Não há especificação de UX; a obrigação é a da E900.1853 (o resto de tests/test_hooks.py roda em menos tempo, com os mesmos testes) e os itens da E900.1910.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Mesmos testes e asserções | CT-01: árvore sintática da base e do head | nenhum teste sumido ou novo | passou |
| Mesmos pulados no CI | CT-02: artefatos de pulados da develop e do PR | o mesmo id, não só a contagem | passou |
| O fork responde como o subprocesso | CT-03: amostra pareada | código, stdout, stderr e arquivos | passou |
| Hook quebrado é acusado nos dois caminhos | CT-04: S1 a S7 | carga, decisão, prazo | passou, com a ressalva de A1 e A2 |
| Menos tempo | CT-05: registros do CI | partes com o módulo | passou |

## Cenários e resultado real

### CT-01: conta da base (f9ed17fbda295735422ae1c0f82570585cc56926) e do head
- Base e head: 287 funções `test_*`; 786 chamadas `.assert*` (783 delas em `self`) e 3 `assert`; 7 referências a pulo. Nenhum teste sumiu nem nasceu.
- Um só corpo de teste mudou: `EscritaPublica.test_paridade_com_o_hook_em_cada_fixture_de_escrita`, que passa a abrir o servidor de fork em volta do mesmo pool.

### CT-02: pulados no CI
- Develop (run 53267507037, f9ed17fbd) e PR (run 53269771044): 1 pulado, na parte 5/10, o mesmo id (`test_pre_push_trava.PrePushTrava.test_duracoes_de_outro_dono_nao_e_tocado`), fora do módulo.
- Testes rodados: 15280 na develop e 15282 no PR. Os 2 a mais são os dois testes de `linha_movida` que a develop ganhou em 667c9605e.

### CT-03: amostra pareada
Cópia descartável do head, fora da árvore. Cada fixture roda duas vezes, em pastas próprias, comparando código, stdout, stderr e os arquivos ao fim (com caminho, hash e data normalizados).

| Caminho | Fixtures | Hooks | Chamadas por caminho | Arquivos comparados | Diferenças |
|---|---|---|---|---|---|
| fork direto | 79 | 18 | 83 | 970 | 1, o nome sorteado da pasta num texto truncado |
| servidor de fork | 73 | 17 | 77 | 895 | 1, a mesma |

Uma fixture de agentes que depende do namespace de PID falha nos dois caminhos neste sandbox e passa no CI.

### CT-04: hook quebrado
Resultados em `## Sondas`. Nas quebras de decisão, de recusa, de exceção e de prazo, os dois caminhos acusam igual.

### CT-05: tempo no CI
Segundos de relógio da linha `Ran N tests in` de cada parte; o módulo tem unidades nas 10.

| Parte | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | soma |
|---|---|---|---|---|---|---|---|---|---|---|---|
| develop f9ed17fbd | 280,8 | 395,5 | 323,9 | 402,3 | 365,4 | 414,8 | 352,7 | 453,6 | 418,0 | 502,5 | 3909,5 |
| PR 7ece407a6 | 306,7 | 448,0 | 253,3 | 396,8 | 311,3 | 356,6 | 306,2 | 450,6 | 246,6 | 502,4 | 3478,5 |

- Soma das unidades do módulo: 1741,6 s na develop e 1623,7 s no PR (7% a menos). Sem as quatro fatias de fixtures: 1009,6 e 884,0 s (12% a menos).
- A parte mais longa não mudou (502,5 e 502,4 s): o tempo de parede da suíte no CI não caiu nesta amostra.
- Uma amostra de cada lado, em máquinas diferentes do CI, com quatro processos disputando: há ruído (a fatia 2, cujas linhas em paralelo seguem por subprocesso, foi de 136,6 para 143,3 s). A CPU do autor (29% na unidade 2) não foi repetida aqui.
- Nenhuma medição de velocidade foi feita nesta máquina; o CI não registra a carga do cgroup.

## Vermelho antes do verde e mutação
Sem teste novo nem regra nova, e sem mudança em `bin/`, `hooks/` ou `.githooks/`: `forge-testes --vermelho` e mutantes não se aplicam. O brief veda mutação e suíte nesta máquina.

## Afrouxamento
afrouxamento real: não. Nenhum teste, asserção, invariante ou regra saiu ou mudou de esperado, o código de produção é o mesmo e o prazo de produção e as linhas em paralelo das fatias seguem por subprocesso. O que A1 descreve é perda de fidelidade de uma classe estreita dentro de test_hooks, que outros módulos cobrem no caso de pesado.

## Não verificado
- Fora do Linux o fork não é usado e nada rodou.
- agentes com a mesma quebra da S6 nos casos em série não foi sondado.
- O módulo inteiro e a suíte não rodaram nesta máquina; vale o check do CI no head.
