---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-erros-log-sem-link
commit: 54d1e41e4320f3853ad036b1a7be0d3e0b3376b8
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-29
---
# QA: v052, etapa E900.944 (PR 1985)

Base `652c5c025108129a9e02c8e5a41308194357b520`, head `54d1e41e4320f3853ad036b1a7be0d3e0b3376b8`. Objeto: o registro de erros dos hooks.

- ci: 54d1e41e4320f3853ad036b1a7be0d3e0b3376b8 verde

Lido por `gh pr checks 1985`: tudo concluído e verde ou pulado, fora `bateria (espera parecer)` e `catraca (espera rótulo)`, pendentes.

afrouxamento real: não. A decisão e o código de saída dos hooks não mudam (0 na ação comum e 2 na crítica, base e head, em todos os casos da sonda em que a base termina). O head só restringe onde escreve. No caso em que a base ficava presa, o head decide e sai. Nos casos em que o registro deixa de ser escrito, quem o lê só para avisar não recebe linha nova; nenhuma recusa depende dele.

## Achados

- A1 (recomendado) hooks/_comum.py:2598 · onde faltam as constantes de abertura de pasta do sistema (Windows nativo, sem sandbox pela ADR 0009), a base gravava a linha e o head não grava; o código de saída é o mesmo (reproduzido por simulação)

## Critério → teste → resultado

Critérios tirados do brief e do texto do PR (correção sem especificação de UX).

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| C-1 pasta nova cria o registro | `test_pasta_nova` e sonda | registro ausente | passou |
| C-2 acréscimo no fim | `test_arquivo_comum_ganha_a_linha_no_fim` e sonda | linha anterior | passou |
| C-3 troca pelo tamanho igual à da base | `test_troca_pelo_tamanho`, `test_no_limite_exato_nao_troca` e sonda | limite e limite mais 1 | passou |
| C-4 dois hooks ao mesmo tempo | sonda (2 e 8 processos, abaixo e acima do limite; troca concorrente forçada) | concorrência | passou |
| C-5 escreve só no arquivo dele, na pasta dele | os testes restantes do módulo e sonda | o que não é arquivo comum na pasta do projeto | passou |
| C-6 mesmo código de saída sem escrita, e sem espera | `test_sem_registro_o_codigo_de_saida_e_o_mesmo`, `test_registro_que_e_fifo_sem_leitor_nao_espera` e sonda | escrita recusada pelo sistema, destino que não aceita escrita | passou |

## Cenários e resultado real

Sonda em pastas descartáveis, árvore inteira da base ao lado do head, `executar` real em subprocesso com `-I`, rodada como root (permissão de arquivo não foi usada como causa de falha).

| Cenário | Base | Head |
|---|---|---|
| pasta nova, acréscimo, no limite, acima do limite | registro e antigo como esperado | igual |
| registro ou antigo que é pasta | saída 0 e 2 | igual |
| escrita recusada no próprio `write` (limite de tamanho zero) | saída 0 e 2, sem linha | igual |
| destino que não é arquivo comum da pasta | escreve nele, ou fica preso além de 15 s | não escreve; saída 0 e 2 em menos de 1 s |
| 2 processos, 40 rodadas, abaixo do limite | 0 de 80 linhas perdidas | 0 de 80 |
| 8 processos, 15 rodadas, abaixo do limite | 0 de 120 | 0 de 120 |
| 2 e 8 processos, acima do limite | até 2 linhas perdidas | 0 perdidas; o registro cheio se manteve |
| outro hook gira entre a leitura do tamanho e a troca (forçado) | linha perdida | linha gravada |
| 300 gravações no mesmo processo | descritores 4 antes e 4 depois | igual |

A contagem de linhas perdidas sob concorrência varia de rodada para rodada; a prova da diferença é o caso forçado.

## Testes e mutação

- `python3 -m unittest tests.test_erros_log_arquivo_comum`: `Ran 13 tests`, `OK`. Árvore limpa antes deste parecer.
- A suíte e a mutação são as do CI. O check `mutação (specs do diff) (tests/mutantes/v052-erros-log-sem-link.json)` está verde no head (job 162909632644). A saída dele não foi lida aqui (rede do sandbox).
- Lista de mutantes conferida contra o diff: cada linha de guarda nova tem mutante, e a condição com `and` tem um por operando.

`bin/forge-mutante --cobertura --base 652c5c025108129a9e02c8e5a41308194357b520` (saída 0; os identificadores da spec foram trocados pelo arquivo):

```
coberta · hooks/_comum.py:2604 · tests/mutantes/v052-erros-log-sem-link.json (dois mutantes) · declarado, não provado
coberta · hooks/_comum.py:2611 · tests/mutantes/v052-erros-log-sem-link.json (dois mutantes) · declarado, não provado
isenta · hooks/_comum.py:2815(base) · a condição passou para anexar_girando
```

`bin/forge-testes --vermelho 652c5c025108129a9e02c8e5a41308194357b520 --modulos test_erros_log_arquivo_comum` (prefixo da classe omitido nas linhas):

```
vermelho: base=652c5c025108 head=54d1e41e4320 módulos=test_erros_log_arquivo_comum (restrito por --modulos)
revertidos à base: changelog.d/v052-erros-log-sem-link.md, hooks/_comum.py
mantidos no HEAD: tests/mutantes/v052-erros-log-sem-link.json, tests/test_erros_log_arquivo_comum.py
test_arquivo_comum_ganha_a_linha_no_fim · H=ok · B=ok · não prova (passa na base)
test_no_limite_exato_nao_troca · H=ok · B=ok · não prova (passa na base)
test_pasta_forge_por_link · H=ok · B=falha · prova (asserção)
test_pasta_nova · H=ok · B=ok · não prova (passa na base)
test_pasta_run_por_link · H=ok · B=falha · prova (asserção)
test_registro_antigo_por_link · H=ok · B=ok · não prova (passa na base)
test_registro_com_outro_nome · H=ok · B=falha · prova (asserção)
test_registro_por_link · H=ok · B=falha · prova (asserção)
test_registro_por_link_sem_alvo · H=ok · B=falha · prova (asserção)
test_registro_que_e_fifo · H=ok · B=falha · prova (asserção)
test_registro_que_e_fifo_sem_leitor_nao_espera · H=ok · B=erro · prova (exceção)
test_sem_registro_o_codigo_de_saida_e_o_mesmo · H=ok · B=ok · não prova (passa na base)
test_troca_pelo_tamanho · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=6; prova (asserção)=6; prova (exceção)=1
```

Os 6 que passam na base guardam o que não devia mudar.

Acessibilidade e permissões de usuário: n/a (sem interface).
