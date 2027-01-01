---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-ensaio-mostra
commit: 39df36a96c5c8f5d7aa7c2fedf41f170645c98da
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-31
---
# Review: v052, PR 2066 (E900.1553 e E900.1562, parecer da E900.1557)

## Achados
- A1 (recomendado) bin/forge-fechar:1686 · o ensaio agora lê a lista de PRs, mas não aplica a recusa do passo 3: com PR aberto de fork, de outra base ou dois abertos, sai com 0 e a rodada real para com 1 (reproduzido). Já era assim na base. Sugestão: uma função só para essa escolha, usada pelos dois
- A2 (recomendado) bin/forge-fechar:556 · a `ler_prs` nasceu, mas a mesma consulta segue escrita por extenso nas linhas 2062, 2149 e 3431; a última é a do passo 3, a que o ensaio do corpo imita. Sugestão: trocar as três pela função

## Parecer
Aprovado, com dois recomendados. A rodada real não mudou de comportamento, e o ensaio da limpeza usa as mesmas funções dela.

afrouxamento real: não. Nenhuma guarda da rodada real saiu nem ficou mais larga. Os três mutantes antigos ajustados acompanham o texto das linhas e miram a mesma guarda.

### A rodada real mudou?
Não. Li cada linha tocada com o ensaio desligado:
- a prova do `--limpar` passou inteira para `prova_do_limpar`, na mesma ordem, com as mesmas mensagens e saídas;
- `diz` devolve 0 sem escrever, `so_ver` e `no_ensaio` ficam vazios, e os desvios do ensaio pedem `seco=1`;
- o código de saída do `forge-copia limpar` passou a ser guardado, mas só o ensaio decide por ele; a rodada real segue decidindo pelo registro de worktrees relido;
- `antigo_preso` ganhou só o texto do motivo; condições e ordem são as mesmas;
- o fim sem merge com pendência continua saindo com 3.

Os testes antigos da limpeza não mudaram neste PR e passam no CI deste head.

### Mesma decisão, sem regra copiada?
- **Limpeza:** sim. O ensaio roda `prova_do_limpar`, `limpar_entrega`, `limpar_clones`, `limpar_antigos` e `limpar_copias_sem_merge`, e para no ponto em que cada uma apagaria. O `forge-copia` julga com o `--seco` dele. Só a recusa do `.lixo` que é link foi escrita de novo, em `ensaiar_saida`, e tem teste contra a rodada real.
- **Cartões:** a leitura do corpo é a mesma `cartoes_do_corpo`. A escolha do PR aberto é própria do ensaio (A1, A2).

### Junção com o PR 2064
A branch junta sem conflito com o commit ee6dd06363a5f15af4dd9262c37c792ea2c3faa4. Na árvore juntada, o módulo novo herda o `setUp` que copia o repositório modelo e continua válido: 14 testes dele e 16 do apoio novo, `OK`.

### Tamanho
115 linhas em `bin/`, abaixo do teto. Há fragmento em `changelog.d/`.

### Provas
- `python3 -m unittest -q tests.test_fechar_ensaio_mostra` no head: 14 testes, `OK`.
- Árvore juntada, o mesmo módulo e `tests.test_apoio_forge_fechar_rapido`: 30 testes, `OK`.
- A1, no ambiente fictício dos testes: nos três casos, ensaio com código 0 e rodada real com código 1, parada no passo 3.
- Mutação: valem os checks do CI neste head, verdes, inclusive os das três specs antigas ajustadas; não a rodei aqui.
- Checks do commit revisado: concluídos e verdes, fora os status que esperam este parecer. Os pulados são os jobs só do push na develop e a cobertura informativa.

- ci: 39df36a96c5c8f5d7aa7c2fedf41f170645c98da verde
