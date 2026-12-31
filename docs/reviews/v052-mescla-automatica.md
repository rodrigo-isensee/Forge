---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-mescla-automatica
commit: fcad2563dfe1fa15ae632afb42af5afa87269e22
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, junção automática na develop, desligada por padrão (E900.1353, volta 1 do PR 2034)

## Achados
- A1 (recomendado) bin/forge-testes:309 · Quem muda só o bin/forge-fechar não roda o test_fechar_disparo nem o test_fechar_automatico no plano local, nem no corte: nenhum dos dois está no mapa. O CI roda os dois. Vale um item próprio, que os inclua sem tirar o test_fechar_ensaio_igual do corte.
- A2 (recomendado) docs/fechamento-integrador.md:55 · Segue de fora da seção o que falta: nada chama o comando sozinho, as proteções do servidor não são lidas e o botão está ao alcance dos agentes.
- A3 (recomendado) changelog.d/v052-mescla-automatica.md:5 · Falta a vírgula em "vai à junção manual) para se a develop andou"; do jeito que está, a frase muda de sentido.

## Sondas
- S1 · a develop recebe, durante o passo 4, um commit em outra linha de um arquivo do PR · espera: código 1, nenhuma junção · obtido: código 1, nenhuma junção
- S2 · a develop recebe, depois do 6b, um commit com o CI do push em failure · espera: código 1, nenhuma junção · obtido: código 1, nenhuma junção
- S3 · na releitura final, uma rodada mais nova da catraca está completed/failure · espera: código 1, nenhuma junção · obtido: código 1, nenhuma junção
- S4 · na releitura final, a catraca não aparece na lista de rodadas · espera: código 1 sem esperar, nenhuma junção · obtido: código 1 após 0 s, nenhuma junção
- S5 · a develop anda durante o 1.º de dois PRs elegíveis, e ele para · espera: o 2.º é tentado com a develop nova · obtido: o 2.º recebeu a develop nova

## Parecer
**Aprovado.** Os três bloqueantes da rodada anterior estão resolvidos, e as três sondas que os provavam agora param sem juntar.

afrouxamento real: não. A ferramenta nasce desligada e o `--disparo` ficou mais restrito do que na base. Risco em uma frase: depois de ligada, ela junta sem um agente decidir, e qualquer agente da mesma máquina consegue criar o arquivo do botão.

Delta lido: de e47954c79f73ad8f4cb3c36adcc603639afe8172 a 4aba6741b086a37ec5e0b805ff121b48e06601e5. Depois dele, o head fcad2563dfe1fa15ae632afb42af5afa87269e22 só traz a develop 09edac6ee609e39d2ae9f36a74481c164a04fc41 por merge: o diff do PR contra ela tem o mesmo patch-id nos dois heads (39b5a01f4596c8668d9276b61a6d53dced547ed4).

### A releitura com `espera=0`
A divergência se sustenta e é melhor do que a correção que o parecer anterior sugeria. Ali, com o prazo do passo 4, um check pendente faria a ferramenta esperar no meio da releitura, e o que já tinha sido relido envelheceria. Com zero, o que não está verde naquele instante para (S4). O valor vale só para aquela chamada: a espera pelo estado final do PR, depois da junção, segue com o prazo normal.

Sobra o intervalo entre as últimas leituras e a junção, de poucas chamadas. Ele já existia e não dá para zerar do lado do cliente; o head continua preso pela própria junção.

### Parar quando a develop anda não prende o laço
O laço passa por cada PR uma vez só. O que para sai com código 1, o laço avisa e segue para o próximo, e busca a develop de novo antes de cada um (S5). O PR que parou entra na volta seguinte. O custo é adiar: se outra pessoa juntar na develop durante cada tentativa, a volta termina sem junção, mas não trava nem junta errado.

### Os mutantes que mudaram de trecho
Nenhum ficou mais fraco.
- `tests/mutantes/v0480-d1-integrador-laco-2.json` e `-3.json` retiram o mesmo `continue` de antes, com os mesmos testes. Só o texto em volta mudou.
- O que troca a comparação do conteúdo do botão agora mexe só nela, porque a função ganhou outras duas condições. Cada uma tem o seu mutante: arquivo com link e arquivo de outro usuário.

### O mapa do forge-testes
Está igual ao da base, e o `test_plano_roda_o_teste_certo` voltou a passar. O preço é o A1: o teste novo entra no corte quando ele próprio muda, mas não quando muda só o `bin/forge-fechar`. Não bloqueia, porque o CI roda a suíte inteira e a retirada foi a correção pedida.

### CI do head
- ci: fcad2563dfe1fa15ae632afb42af5afa87269e22 verde

Run 52867164176: as dez partes da suíte, os sete jobs de mutação do diff, a instalação e a catraca passaram.

### O que foi conferido
- As cinco sondas, no head 4aba6741b086a37ec5e0b805ff121b48e06601e5, com HOME, `gh` e `forge-check` de teste. Nenhum botão foi criado e nenhum `--disparo` rodou contra o servidor real.
- No mesmo head, dez testes do `tests/test_fechar_disparo.py`, os oito do plano local e os dois do laço que os mutantes antigos usam: verdes. O módulo inteiro não terminou em 165 s com a máquina carregada; no CI, passou.
