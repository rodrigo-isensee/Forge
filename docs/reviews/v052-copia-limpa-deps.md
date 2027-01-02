---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-copia-limpa-deps
commit: fd44c9ad81b2610a99c493a3c7a25e31eb0917fa
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-02
---
# Review: v052, corte C9 do COPIA-LEVE-DISCO (PR 2132, E900.2071 e E900.2089)

## Achados
- A3 (recomendado) bin/forge-copia:1910 · `fora` só conta arquivo dos caches `.vite` e `.cache`, que a D1 aceita: qualquer outro segura a cópia. Lido à letra, o critério de reversão do PR dispara no uso normal. (negocio) Dúvida ao dono: cache sozinho reabre a D1? Registre a resposta no critério.

## Parecer
Aprovado, sem bloqueante. Delta lido: `93c4e512f0cc7a05465134c7636498f63bec23ef..fd44c9ad81b2610a99c493a3c7a25e31eb0917fa`.

afrouxamento real: sim. É o da rodada anterior, coberto pela decisão D1 do dono: a cópia com a pasta do modelo passa a ser apagada. O delta da volta 1 não afrouxa nada: só acrescenta um motivo para a cópia ficar.

- ci: fd44c9ad81b2610a99c493a3c7a25e31eb0917fa verde

No `gh pr checks 2132`, pendente só o status `bateria (espera parecer)`.

### Achados da rodada anterior
- A1, recomendado: resolvido. O `limpar` e todo modo do `varrer --apagar` gravam a linha `dependencias`.
- A2, recomendado: resolvido. O fragmento do changelog diz as duas perdas aceitas e o efeito no sandbox.

### O que o brief pediu para conferir
- **Grava antes de apagar, e fica se não gravar.** São dois os caminhos que apagam uma cópia, `pelo_lixo` e `remover`. Nos dois, a gravação vem depois da última conferência no `.lixo/` e antes da marca de conferida e do `rmtree`. Sem a linha, a cópia volta ao nome. O `terminar_lixo` só apaga sobra que já passou por esse ponto.
- **A linha é da conferência certa.** O dado é guardado pelo caminho do `.lixo/` e descartado no começo de cada conferência. O HEAD é lido no fim da `sujeira`, no único ponto em que ela solta a cópia, então a linha nunca sai sem o campo.
- **A cópia sem a pasta do modelo segue igual.** Sem o dado, a função nova devolve `None` antes de tocar no registro; o teste cobre também o registro que não abre.
- **As linhas `enviadas` e `entregue` não mudam.** O código delas está intacto; a linha nova vem antes.
- **Nada a mais é apagado.** O delta não toca em condição que solta a cópia; na remoção, só acrescenta uma recusa.

### Sondas à mão, fora dos testes do autor
Em projeto temporário, quatro com o `limpar` e a última com o `varrer --apagar`, todas com o resultado esperado:
- registro trocado por link: a cópia fica, com as dependências, e o alvo do link não muda;
- registro que abre e recusa a escrita, por limite de tamanho de arquivo: a cópia fica;
- registro lido no instante em que o `rmtree` começa: a linha já está lá;
- falha e repetição: a cópia fica, e sai na segunda vez com uma linha só;
- arquivo a mais fora dos caches: a cópia fica, sem linha.

### Provas
- Mutantes, lidos no registro do job da spec `-3` no CI: LD32 a LD43, 12 de 12 `morreu`. Não rodei mutação aqui.
- `tests.test_copia_limpa_deps.Registra`, na cópia de revisão: 9 testes, `OK`.
- Tamanho: 90 linhas acrescentadas e 4 retiradas em `bin/forge-copia` no PR inteiro, um comportamento só.

## Rodada anterior (E900.2071)
Commit `93c4e512f0cc7a05465134c7636498f63bec23ef`, 2027-01-02, aprovado. Texto mantido como estava; só os títulos mudaram de nível e a linha do CI virou texto corrido.

### Achados da primeira rodada
- A1 (recomendado) bin/forge-copia:2322 · o critério de reversão depende do `limpeza.jsonl`, mas o `limpar` e o `varrer --apagar` sem `--enviadas` ou `--entregues` não gravam linha nele, e a linha gravada não diz que a cópia tinha a pasta do modelo; visto na leitura. Sugestão: registrar a saída por esta regra.
- A2 (recomendado) changelog.d/v052-copia-limpa-deps.md:2 · o texto que chega aos projetos não diz a perda aceita (arquivo em subpasta dos caches e edição com tamanho e mtime iguais), que o cabeçalho de `bin/forge-copia` e o título do PR declaram. Sugestão: uma frase a mais.

### Parecer da primeira rodada
Aprovado, sem bloqueante.

**Escopo contra a decisão D1 do dono (14/12 14:14).** A mudança faz o que ela diz: pasta de dependências com marca, chave com âncora, comparação só por `stat`, mais os caches `.vite` e `.cache`. Onde o código difere da letra, é mais estrito: compara também tipo, modo e alvo do link; no cache, só aceita arquivo comum dentro de uma subpasta; só uma pasta, na raiz ou numa subpasta direta.

**Na dúvida, segura.** Conferido por leitura:
- a chave passa por `[0-9a-f]{64}` antes de virar nome de arquivo;
- marca, pasta e âncora são abertas por fd, sem seguir link;
- erro de leitura, âncora fora da forma e tipo de arquivo inesperado viram motivo para a cópia ficar.

**As outras travas seguem iguais.** O filtro novo atua só nas entradas do `git status` dentro da `sujeira`; stash, commits, índice, submódulo, `.git` aninhado e worktree ligada continuam depois dele. A releitura antes de apagar e a feita no `.lixo` chamam a mesma `sujeira`, então a pasta é conferida de novo. O `manifesto` sem `conteudos=False` se comporta como antes.

**Sondas à mão, fora dos testes do autor**, com `limpar` em projeto temporário: FIFO na pasta, FIFO dentro do cache, nome que não é UTF-8 (arquivo e FIFO), arquivo só com o modo mudado e `__pycache__` a mais num pacote. As seis cópias ficaram, com o motivo escapado na saída. O `varrer` não foi exercitado nessas sondas; os testes do PR o cobrem nos outros ataques.

**Mutantes.** Lidos no registro dos dois jobs de mutação do CI: LD1 a LD16 e LD17 a LD31, 31 de 31 `morreu`, nenhum sobrevivente.

**Tamanho.** 66 linhas acrescentadas em `bin/forge-copia`, um comportamento só.

afrouxamento real: sim. A cópia que antes ficava no disco pela pasta de dependências passa a ser apagada, com as duas perdas declaradas no PR; a decisão D1 do dono o cobre.

O CI do `93c4e512f0cc7a05465134c7636498f63bec23ef` estava verde.
