---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-testes-plano-barato
commit: 99de2af23030cb8cc284773d7ee61e1ea8ebd03f
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2027-01-01
---
# QA: v052 E900.1588, o corte do plano local mantém os testes baratos (PR 2070)

Base `3fae0f1f5875e7790d5cd67cd39e35735fa694f7`, head `99de2af23030cb8cc284773d7ee61e1ea8ebd03f`. Sem especificação em `docs/ux/`: os critérios são os do brief.

Linha de prova do CI, lida com `gh pr checks 2070`. Pendentes só os que esperam o parecer: `bateria (espera parecer)` e `pareceres` (descrição: falta o parecer de QA).

- ci: 99de2af23030cb8cc284773d7ee61e1ea8ebd03f verde

afrouxamento real: não

## Achados

- A1 (recomendado) tests/test_testes_plano_barato.py:122 · a contagem exata (3) de testes da classe dos invariantes faz este módulo cair quando alguém somar um teste à classe, sem defeito na ferramenta; um mínimo guarda o mesmo

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 nada que rodava deixa de rodar, com vários arquivos no diff | CT-1, CT-2 | vários arquivos | passou |
| CA-2 arquivo novo, apagado, renomeado e sem versionar | CT-3 | arquivo ausente no disco | passou |
| CA-3 o plano que cabia segue sem corte | CT-4 | limite do plano | passou |
| CA-4 a contagem guardada não fica velha | CT-5 | texto alterado | passou |
| CA-5 o tempo do plano não cresce mais de 10% | CT-6 | n/a | passou no `--listar`; execução estimada por pesos |
| CA-6 a correção é provada por teste | CT-7 | n/a | passou |

## Plano de testes
- CT-1: comparar o corte da base e do head em diffs sorteados de 2 a 12 arquivos; o do head contém o da base.
- CT-2: comparar a contagem de testes por módulo e por classe entre base e head.
- CT-3: estados reais do git (`--listar --base HEAD`) em cópia descartável: vários, novo sem versionar, apagado, renomeado, configuração e hook.
- CT-4: diff cujo plano cabe no limite; mesma lista na base e no head.
- CT-5: editar o texto de um módulo no mesmo processo e recontar.
- CT-6: tempo do `--listar` base e head; peso dos testes que entram.
- CT-7: vermelho antes do verde e cobertura dos mutantes declarados.

## Cenários e resultado real
- CT-1: 196 diffs sorteados (semente 7), 0 com perda. Os únicos acréscimos foram `test_indice_forge` e `test_forge.RegrasInviolaveis`. Pelo código, os dois entram depois de toda decisão por limite em `corte_local`, então não tomam vaga.
- CT-2: 2858 nomes (módulos e classes), 0 diferenças.
- CT-3: nos casos vários, novo sem versionar, apagados, renomeados, configuração com hook, só hook e só configuração, nenhum módulo saiu e o código de saída foi 0 nos dois lados. Entrou só o esperado.
- CT-4: diff de um arquivo solto novo: 11 módulos na base e no head, sem corte.
- CT-5: `test_a_contagem_le_cada_texto_uma_vez` passa; a chave da memória é o texto do arquivo, e a falha de leitura do `ast` não fica guardada.
- CT-6, `--listar` com a árvore completa dos dois lados (medianas): plano que cabe, CPU 0,75 s para 0,75 s; só o hook, CPU 1,75 s para 1,73 s; quatro arquivos, CPU 8,24 s para 3,86 s (parede 20,79 s para 8,96 s). O ganho vem da contagem guardada.
- CT-6, execução: `test_indice_forge` 19 testes em 22,2 s e a classe dos invariantes 3 testes em 0,19 s, rodados em série sob carga. Em 5 diffs, a soma dos pesos de `tests/pesos-d4.json` sobe de 1,6% a 2,6%. Em diff cujo corte era vazio ou de um módulo pequeno, o acréscimo relativo é maior, e é o pretendido pelo cartão. O plano inteiro não foi cronometrado.
- CT-7: `bin/forge-testes --vermelho 3fae0f1f5875 --modulos test_testes_plano_barato` e `python3 -m unittest tests.test_testes_plano_barato` (9 testes, OK). Saída abaixo.

```
vermelho: base=3fae0f1f5875 head=99de2af23030 módulos=test_testes_plano_barato (restrito por --modulos)
revertidos à base: bin/forge-testes, changelog.d/v052-testes-plano-barato.md
contagem: não prova (passa na base)=2; prova (API ausente)=1; prova (asserção)=6
```

Os 2 que passam na base são os negativos (raiz sem o teste do índice; módulo inteiro ou sem a classe).

Mutação: vale o CI do mesmo head, com `mutação (specs do diff)` verde para as duas specs do diff. `bin/forge-mutante --cobertura --base 3fae0f1f5875e7790d5cd67cd39e35735fa694f7` lista as 4 linhas de condição mudadas como cobertas. A spec da v049 mudou só o trecho do mutante para a linha nova; a guarda é a mesma.

## Afrouxamento
Nenhum controle fica mais fraco: o diff só acrescenta testes ao plano local, o limite segue o mesmo e o CI do PR segue rodando a suíte inteira.

## Carga da medição de tempo
`/sys/fs/cgroup/cpu.stat`, rodada de quatro arquivos: início `usage_usec` 1043747860024, `throttled_usec` 1299650572324, `nr_throttled` 2365226; fim 1044083851259, 1300113458625, 2366062. A rodada dos casos de plano que cabe e de só o hook estourou o prazo no terceiro caso; dela há só o início (1043064993754, 1298757957615, 2363603). O nó estava estrangulado: valem as razões entre base e head, alternados, e não os tempos absolutos.

## Não verificado
- Suíte inteira local (vale o CI).
- Tempo de execução do plano inteiro, base contra head.
