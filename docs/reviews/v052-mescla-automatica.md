---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-mescla-automatica
commit: e47954c79f73ad8f4cb3c36adcc603639afe8172
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, junção automática na develop, desligada por padrão (E900.1310, PR 2034)

## Achados
- A1 (bloqueante) bin/forge-fechar:3192 · A base que anda depois do 2b não é reconferida antes da junção: o --disparo junta com arquivo em comum e com a develop vermelha. O documento e o corpo do PR dizem que não junta. Reproduzido em S1 e S2.
- A2 (bloqueante) bin/forge-fechar:3180 · A releitura final só para em rodada não concluída e ignora a conclusão: a catraca nova que termina em failure entre a conferência dos checks e a junção não segura o PR. Reproduzido em S3.
- A3 (bloqueante) bin/forge-testes:309 · Os dois módulos novos no mapa tomam 94 vagas do corte local e tiram dele o test_fechar_ensaio_igual: o test_plano_roda_o_teste_certo falha no head e passa na base. É uma das duas falhas da parte 1/10 do CI.
- A4 (recomendado) docs/fechamento-integrador.md:55 · A seção não diz o que falta: nada chama o comando sozinho, as proteções do servidor não são lidas e o botão está ao alcance dos agentes. O corpo do PR diz.
- A5 (recomendado) bin/forge-fechar:3175 · O comentário ainda descreve a comparação com o status lido no 3c, que saiu; hoje a releitura exige os três pareceres publicados e o botão ligado.

## Sondas
- S1 · a develop recebe, durante o passo 4, um commit em outra linha de um arquivo do PR · espera: código 1, nenhuma junção · obtido: código 3, uma junção
- S2 · a develop recebe, depois do 6b, um commit com o CI do push em failure · espera: código 1, nenhuma junção · obtido: código 3, uma junção
- S3 · na releitura final, uma rodada mais nova da catraca está completed/failure · espera: código 1, nenhuma junção · obtido: código 3, uma junção

## Parecer
**Reprovado**, por três pontos pequenos. O desenho está certo: o botão, a trava, a leitura dos pareceres e o laço fazem o que dizem. Falta reler duas condições no instante da junção e devolver ao plano local um teste que o mapa novo tirou.

afrouxamento real: não. A ferramenta nasce desligada, nada a chama e o `--disparo` ficou mais restrito do que na base. Risco em uma frase: depois de ligada, ela junta sem um agente decidir, e qualquer agente da mesma máquina consegue criar o arquivo do botão.

### Correção mínima
**A1 e A2.** Duas linhas no `reler_no_merge`, antes do `exigir_pareceres`:

```bash
checks_do_head_verdes 6 "$inicio" prova
[ "$(remoto_exato "$alvo")" = "$base_2b" ] || die "parou no passo 6: a $alvo andou desde o passo 2b; nada foi mesclado; rode de novo"
```

Aplicadas numa cópia descartável, as três sondas passam a sair com código 1 e sem junção, e sete testes vizinhos seguem verdes. O PR parado assim entra na próxima volta do laço, que busca a base de novo. Cada linha pede o seu teste e o seu mutante declarado.

**A3.** O plano local tem limite de testes, e quem está no mapa entra antes de quem declara o arquivo no próprio teste. Medido no head: com os dois módulos falta o `test_fechar_ensaio_igual`; tirar só um deles não resolve; sem os dois não falta nenhum. O CI roda os dois de qualquer forma.

### Condições relidas logo antes da junção
| Condição | Relida? |
|---|---|
| Head, base do PR, fork e PR aberto | sim, e a junção é presa ao head |
| Rascunho, título, rótulo e item marcado | sim |
| Os três pareceres publicados pela conta dona | sim |
| Botão ligado | sim, por último |
| Autor, arquivos do portão e texto dos pareceres | não precisa: dependem do head, que está preso |
| Checks concluídos | sim |
| Checks verdes | não (A2) |
| Arquivo em comum e develop verde | não (A1) |

### O furo do status lido só no head
Fechado. A leitura agora cobre o `commit:` de cada parecer e todo commit dele até o head. Conferido também num PR real já juntado, o 2021: os três status estão no commit revisado, com a descrição de aprovado, e o head não tem nenhum. Os testes provam os dois lados: head sem status junta, e um reprovado mais novo no head vence o aprovado antigo.

### As três asserções do último envio
Ficaram mais exatas. Duas passaram a exigir o passo em que a parada acontece, e a do arquivo do portão ganhou uma conferência a mais, sem perder a anterior. As seis specs de mutante do diff estão verdes no CI.

### Uma junção por vez
A trava cai com o processo, o laço passa um item por vez e o segundo processo para com o motivo. Teste rodado e verde.

### CI do head
Run 52849514461: vermelho. Mutação, instalação, catraca e nove das dez partes da suíte passaram. A parte 1/10 falhou em dois testes:
- `test_plano_roda_o_teste_certo`, causado por este PR (A3);
- `test_forge_git`, no caso da pasta neutra: não é deste PR. A mesma falha está no PR 2027 e o conserto é o PR 2036, que precisa entrar antes para este ficar verde.

### O que foi conferido
- Oito testes do `tests/test_fechar_disparo.py`, verdes. O módulo inteiro não terminou em 165 s com a máquina carregada; no CI, a única falha ligada a este PR é a do A3.
- As três sondas, com HOME, `gh` e `forge-check` de teste. Nenhum botão foi criado e nenhum `--disparo` rodou contra o servidor real.
- O que falta para o cartão fechar, como o corpo do PR lista: quem chama o comando, a leitura das proteções do servidor e o botão fora do alcance dos agentes. O menor próximo corte é a leitura das proteções, porque ela vem antes de ligar.
