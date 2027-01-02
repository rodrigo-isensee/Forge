---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-hook-linha-em-branco
commit: feb91d03cfd0c83f3bc4b0f1fbca15ab46c75931
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2027-01-02
---
# QA: v052 E900.1830, PR 2104 (linhas em branco antes de uma linha protegida)

- ci: feb91d03cfd0c83f3bc4b0f1fbca15ab46c75931 verde

`gh pr checks 2104` no head acima: concluídos e verdes; ficam fora os `skipping` de push na develop e o `catraca (espera rótulo)`, pendente.

## Veredito
Aprovado. Tirar só linhas em branco passa; tirar ou mudar linha protegida segue recusado.

afrouxamento real: sim. Motivo: a edição que difere do pedido só em linhas em branco deixa de ser recusada (na base era). Vale para tirar e também para acrescentar linha em branco. Cobertura: decisão do dono de 30/12 15:24, item 8 (a trava principal deixa de recusar 3 casos legítimos, um PR cada; este é o LINHA-PROTEGIDA-ATRAVESSA-LINHA).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E900.1721: tirar uma ou várias linhas em branco antes de uma decisão passa | `test_tirar_so_linhas_em_branco_antes_da_decisao_passa`; sondas S1 e S2 | uma, várias, só espaços, CRLF pelo Write | passou |
| Linha de decisão, parecer conferido ou de portão tirada ou mudada segue recusada | `test_tirar_ou_mudar_a_linha_depois_da_em_branco_recusa`; sondas S3 a S6 | junto com linha em branco, ordem, repetida, vazio | passou |
| Nenhum caminho de escrita antigo passa a ser aceito | os outros 7 testes do módulo | Write, Edit, MultiEdit, Bash | passou |

## Execução
- Teste do item, na cópia de revisão: `python3 -m unittest tests.test_historico_sem_remover_selo`, 9 testes, OK, rc=0.
- Sondas em projetos falsos, numa pasta de rascunho vazia criada para isso; as mesmas 47 rodaram no head e numa exportação da base. No head, as 9 livres passam e as recusas esperadas recusam; na base, 7 dessas livres eram recusadas.
- Suíte inteira: só o CI do head.

## Vermelho antes do verde
`python3 bin/forge-testes --vermelho b42d46c6d0eea1b467a366832a8d6d01246f4803 --modulos test_historico_sem_remover_selo`, rc=0:

```
vermelho: base=b42d46c6d0ee head=feb91d03cfd0 módulos=test_historico_sem_remover_selo (restrito por --modulos)
revertidos à base: changelog.d/v052-hook-linha-em-branco.md, hooks/conformidade.py
test_tirar_so_linhas_em_branco_antes_da_decisao_passa · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=8; prova (asserção)=1
```

Os outros 8 testes guardam o que já era recusado ou livre, e por isso passam na base.

## Mutação (registro do CI, job 164909441983; não rodada aqui)
`base=5b1c87f5708f5a6fe8e0b1ea6711afa294481c67`, `rev=15b874312684839b2eece1a575b28df64481c388` (merge do head na develop); spec `tests/mutantes/v052-hook-linha-em-branco.json`. Dez linhas de veredito, todas "morreu":

| Guarda em `hooks/conformidade.py` | O que o mutante quebra | Resultado |
|---|---|---|
| 2126 | a exceção no Edit e no MultiEdit deixa de existir | morreu |
| 2126 | basta uma leitura da edição ser só de linhas em branco | morreu |
| 2128 | a exceção no Write deixa de existir | morreu |
| 2103 | texto que o hook não lê conta como linhas em branco | morreu |
| 2103 | linha passa a ser a do `splitlines()` | morreu |
| 2103 | a ordem das linhas deixa de contar | morreu |
| 2103 | junção de linhas passa | morreu |
| 2103 | some a conferência de que o texto é `str` | morreu |
| 2125 | toda edição conta como tirando linha protegida | morreu |
| 2128 | todo Write conta como tirando linha protegida | morreu |

`bin/forge-mutante --cobertura --base b42d46c6d0eea1b467a366832a8d6d01246f4803` (só a lista, sem rodar mutante): linhas 2103, 2125 e 2128 cobertas. Conferido contra o diff: nenhuma linha de guarda sem mutante.

## Observações
- Merge simulado com `origin/develop` em 87c5c583f8a0a275167d4411b348f3683235e5a3: sem conflito.
- Tirar linha em branco na mesma edição que acrescenta outra linha segue recusado, como na base; em duas edições, passa o que já passava.
- Nas linhas de portão, a recusa de uma mudança chega pela mensagem de linha de portão escrita à mão, que vem antes; igual na base.

## Sondas
- S1 · Write que tira ou acrescenta só linhas em branco em pedido com linhas protegidas · espera: rc=0 · obtido: rc=0
- S2 · Edit (inclusive replace_all, texto novo vazio e aspas retas) e MultiEdit que tiram só linhas em branco · espera: rc=0 · obtido: rc=0
- S3 · Write sem as linhas em branco e sem uma linha protegida, ou com ela mudada, com recuo ou espaço no fim · espera: rc=2 com o motivo · obtido: rc=2, mensagem da linha protegida ou de portão
- S4 · Write vazio, só com linhas em branco, com uma de duas decisões iguais, ou com a decisão em outra seção · espera: rc=2 · obtido: rc=2
- S5 · MultiEdit que tira linha em branco e também tira, muda ou troca de lugar linha protegida · espera: rc=2 · obtido: rc=2
- S6 · Edit que muda a decisão por aspas retas, o sha do parecer conferido ou tira a linha de entrega · espera: rc=2 · obtido: rc=2
