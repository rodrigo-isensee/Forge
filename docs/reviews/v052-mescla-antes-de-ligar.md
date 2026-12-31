---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-mescla-antes-de-ligar
commit: 4a97e01e2a58d7266d3089aba3d5198c3b4ccb00
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-31
---
# Review: v052, o --disparo para antes de mudar algo quando não pode juntar (E900.1430, PR 2042)

## Achados
- A1 (recomendado) bin/forge-fechar:465 · a guarda que só aceita arquivo comum como registro (`-e`/`-f`) não tem teste nem mutante: trocada por `true`, os 35 testes seguem verdes, porque a pasta já falha na abertura. Só a fila (FIFO) a exercita. Acrescentar esse caso ao teste de pasta e link, com o mutante.

## Sondas

## Parecer
**Aprovado.** Os três consertos fazem o que a segurança pediu (A5, A6 e A7 de `docs/security/v052-mescla-automatica.md`), num comportamento só. O achado é de teste: o código recusa a fila, como a sonda mostra. Não pede commit novo neste PR.

afrouxamento real: não. O diff só acrescenta paradas (botão e registro no início, registro antes do merge) e tira a única dispensa da trava global. Nenhuma guarda ou asserção saiu; o botão segue conferido no 3c e no 6.

- ci: 4a97e01e2a58d7266d3089aba3d5198c3b4ccb00 verde

Run 52972915577 concluído com sucesso: as 10 partes da suíte, a instalação, a catraca e a mutação das duas specs do diff. Ficam pendentes só `bateria (espera parecer)` e `pareceres`.

### Os três consertos
| Conserto | O que o código faz | Prova |
|---|---|---|
| A5, registro | `exigir_registro` no início e em `reler_no_merge`, que precede o único merge do `--disparo` | pasta sem escrita, pasta e link param no início; registro que vira pasta durante a espera para no passo 6 |
| A6, botão | `exigir_ligada` logo depois da leitura das opções, antes de PR, branch e trava | desligada, nenhuma chamada de criar, pôr em pronto ou juntar PR |
| A7, repetição | a trava é sempre pedida; o recomeço usa o descritor 9 herdado do pai | `--repetida` à mão com a trava ocupada para; o recomeço de verdade junta uma vez e grava uma linha |

O `--laco` não passa pela conferência do início: desligado, sai com 0 como antes, e cada item que ele chama passa por ela. O `--dry-run` segue sem pedir o botão.

### Os três testes que passaram a esperar "passo 0"
Provam a mesma parada: botão ausente, botão que é link e botão de outro usuário. Os três usam a mesma função `ligada`, agora chamada mais cedo, e seguem exigindo código 1 e nenhum merge. O que deixaram de alcançar, a conferência do 3c, passou ao teste novo `test_botao_desligado_depois_do_inicio_para_na_elegibilidade`, que apaga o botão depois do início.

### O mutante M16
Mata a mesma guarda: o trecho e a troca (`exigir_ligada "3c"`) não mudaram, só o teste. A troca é necessária, porque o teste antigo agora para no início e deixaria o mutante vivo. Sem o 3c, a rodada só pararia no passo 6, e o teste novo exige a mensagem do 3c. Prova pelo CI: o job da spec reprova com mutante sobrevivente e está verde. A rodada local do M16 foi recusada por carga da máquina.

### O que foi conferido aqui
- `tests.test_mescla_antes_de_ligar` e `tests.test_fechar_disparo`: 35 testes verdes.
- `forge-mutante --cobertura` contra o Base-sha: código 0, todas as linhas de condição mudadas cobertas. Ela conta por linha, e por isso não viu o A1.
- Linhas da trava e do registro, isoladas em pasta de teste: a fila é recusada; o descritor 9 aberto à mão, sem a trava, para; o filho que herda a trava passa.
- Nenhuma junção de verdade, e o arquivo do botão não foi criado fora de pasta de teste.

### Limite conhecido
A conferência abre o registro e não escreve. Disco cheio entre ela e a gravação ainda deixa só o aviso, como o corpo do PR declara.
