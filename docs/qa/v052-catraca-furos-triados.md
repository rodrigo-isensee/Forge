---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-catraca-furos-triados
commit: e9d64643b9a3802947316de9773641c26e090340
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2027-01-01
---
# QA: v052, etapa E900.1662 (PR 2081: a catraca lê mais grafias da linha do rótulo, da lista da main e dos nomes que criam processo)

Aprovado. Fica um recomendado de severidade baixa.

afrouxamento real: não. As duas leituras antigas da linha do rótulo seguem iguais e a nova só se soma a elas; a lista de etiquetas e a de nomes só crescem; nenhum teste foi removido nem pulado. Os seis mutantes antigos que passam a apontar para outro teste mantêm a guarda e a troca.

- ci: e9d64643b9a3802947316de9773641c26e090340 verde

## Achados
- A1 (recomendado) tests/catraca.py:2664 · a leitura sem marcação cobre um conjunto fechado de formas, e o que fica fora dele responde como na base; completar ou registrar o limite em cartão próprio

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Corpo no modelo da fábrica, com lista, tabela e caixa de tarefa, segue aceito | sonda base contra head sobre `.github/pull_request_template.md` preenchido | linha do modelo dentro de marcação | passou |
| A recusa nova diz a causa | leitura da mensagem de `violacoes_do_rotulo_declarado` | arquivo protegido sem o rótulo | passou |
| As variantes novas caem no teste sem o conserto | vermelho contra a base | formas novas | passou |
| Nada que a base recusa passa a ser aceito | sorteio base contra head | linha do rótulo, lista e seções | passou |
| Nenhum teste deixa de rodar | diff dos testes e das listas de mutantes; CI do head | teto de pulados | passou |
| O maior corpo responde no prazo | `CorpoGrande` e peças repetidas | 65.536 caracteres | passou |

## Cenários e resultado real
Testes do diff no head: `python3 -m unittest tests.test_catraca_mensagens tests.test_catraca_corpo_do_pr`: `Ran 28 tests`, `OK`.

Corpo no modelo: o modelo preenchido, o modelo cru e o corpo com lista, tabela, caixa de tarefa e bloco de código são aceitos na base e no head, também com a linha do modelo em caixa de tarefa, tabela, citação e negrito. Duas variações da linha do modelo (o qualificador em link ou em itálico) são recusadas igualmente na base e no head.

A mensagem da recusa diz o que o corpo declara, os arquivos protegidos, o rótulo que falta e o que fazer.

Sorteio com semente 339, 60.000 corpos, head contra a base `12d03eff7ba4`: nenhum corpo recusado pela linha do rótulo passou a ser aceito; 159 passaram a ser recusados; nenhum item da lista passou a ser aceito e nenhum corpo passou a ter menos recusas de seção.

Peças repetidas até 65.536 caracteres: a pior leitura levou 0,08 s.

## Vermelho antes do verde
`forge-testes --vermelho 12d03eff7ba42159a8488436aa83011ae55972f7 --modulos test_catraca_corpo_do_pr,test_catraca_mensagens`:

~~~text
vermelho: base=12d03eff7ba4 head=e9d64643b9a3 módulos=test_catraca_corpo_do_pr,test_catraca_mensagens (restrito por --modulos)
revertidos à base: changelog.d/v052-catraca-furos-triados.md, tests/catraca.py
tests.test_catraca_corpo_do_pr.Declaracao.test_a_linha_perto_de_um_link_aberto_conta · H=ok · B=falha · prova (asserção)
tests.test_catraca_corpo_do_pr.Declaracao.test_imagem_e_referencia_em_mais_de_uma_linha_nao_escondem · H=ok · B=falha · prova (asserção)
tests.test_catraca_corpo_do_pr.Declaracao.test_link_de_qualquer_forma_nao_esconde · H=ok · B=falha · prova (asserção)
tests.test_catraca_corpo_do_pr.Declaracao.test_marcacao_e_caractere_que_a_pagina_nao_mostra_nao_escondem · H=ok · B=falha · prova (asserção)
tests.test_catraca_corpo_do_pr.ItemDaLista.test_item_escondido_ou_na_duvida_nao_conta · H=ok · B=falha · prova (asserção)
tests.test_catraca_mensagens.UsoQueCriaProcesso.test_a_familia_inteira_do_spawn_conta · H=ok · B=falha · prova (asserção)
tests.test_catraca_mensagens.UsoQueCriaProcesso.test_todo_nome_que_cria_processo_conta_tambem_o_interno · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=21; prova (asserção)=7
~~~

## Mutação
Pelo CI do head: os seis trabalhos `mutação (specs do diff)` (as três listas novas e as três antigas editadas) concluídos com `pass`. `forge-mutante --cobertura --base 12d03eff7ba42159a8488436aa83011ae55972f7` lista as três condições Python mudadas como cobertas e nenhuma sem mutante.

## O que não foi verificado
- A página gerada pelo GitHub não foi consultada; a equivalência das formas vem da regra do Markdown.
- A suíte completa não foi rodada à mão: vale o CI do head.
- Não há teste de navegador nem tela: acessibilidade não se aplica.
