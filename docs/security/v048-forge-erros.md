---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-forge-erros
commit: 003a911d28efc1282b218f3ee8459250dc2e2d5f
parecer: reprovado
revisor: forge:security-engineer
data: 2026-11-30
---
# Review de segurança: v048 (PR 1075, P1 do aprendizado com os erros, E14.887)

1ª rodada, só o diff contra a develop (7cc653a3..003a911d): `bin/forge_erros.py` novo, o mapa do `bin/forge-testes`, o índice, a citação em `tests/test_reval_delta.py`, os testes e os mutantes.
ci: `gh pr checks 1075` no head 003a911d (run 46551076333, conclusion success): suíte 1/5 a 5/5, bateria, instalação, catraca e árvore em pass; os jobs de push na develop em skipping.
Rodado aqui: `python3 -m unittest tests.test_forge_erros` (21 OK) e as sondas abaixo.

## Gatilhos
Gatilhos: controles-do-forge (módulo do portão de promoção da regra 1, chamado no P4 e no P6), entrada-nao-confiavel (Histórico dos pedidos, retro de erros e historico.md do quadro)

O que está bem: leitura com O_NOFOLLOW, O_NONBLOCK, só arquivo regular e teto (`bin/forge_erros.py:26-37`); versão validada antes de virar caminho (`:69`); pedido ilegível e retro ausente ou fora da forma falham fechado (`:52`, `:72-80`, `:102-103`); a linha de erro fora do formato entra com classe None e ainda exige linha na retro (`:61-63`, `:112`); as expressões são lineares (1 MB adversarial em 0,01 s).

## Achados
- A1 (bloqueante) bin/forge_erros.py:79 · o fim da janela não tem teto: a retro N com fim 2099 e completa passa, e a janela da N+1 vira (2099, fim], que exclui todo erro real; a promoção de toda versão seguinte passa com retro vazia (S1, S2). Recusar fim depois do relógio, aqui e na retro anterior.
- A2 (recomendado) bin/forge_erros.py:62 · a chave leva o nome do pedido cru (caractere de controle sai no motivo do portão), ao contrário da linha 52, que o sanea; e um nome fora de [A-Za-z0-9._-] nunca casa com a LINHA_DA_RETRO e recusa a promoção até renomear o pedido. Sanear o stem como na 52.

## Sondas
- S1 · retro erros-0.48.5.md com `Janela: 2026-11-01 00:00 a 2099-12-31 23:59` e a linha da chave do erro de 2026-11-30; falta_na_retro(raiz, "0.48.5") · espera: recusa (fim no futuro) · obtido: []
- S2 · depois de S1, erro de 2026-12-05 no Histórico e erros-0.48.6.md sem linhas, janela 2026-12-01 a 2026-12-31; falta_na_retro(raiz, "0.48.6") · espera: erro fora da retro · obtido: []

## Detalhe dos achados
Outras execuções (não provam bloqueante): linha de 999000 pontos no Histórico lida em 0,01 s; o pedido `a<ESC>[2Jb.md` sai no motivo como `erro a\x1b[2Jb@2026-11-30 10:00#0980e499: fora da retro` (A2).

**A1.** Evidência: `bin/forge_erros.py:79` só confere `fim < inicio`; `:104` começa a janela no `fim` da anterior, sem limite. Caminho: quem grava `docs/retrospectivas/erros-*.md` (a autoria é declarada, não provada: D1 do desenho) põe um fim distante numa retro que, na hora, está completa; ela passa, e daí em diante nenhum erro cai em janela nenhuma. Também vale para uma retro intermediária criada só para isso (a `anterior` é a maior versão abaixo com arquivo). Ganho: a ordem do dono (promoção só com a retro dos erros da versão) deixa de valer para sempre com uma linha. Severidade: alta para o portão; hoje sem chamador (P4 e P6 vêm depois), por isso o conserto é barato agora. Correção mínima: em `retro()`, recusar `fim` depois de `datetime.datetime.now()` (o motivo diz "fim da janela no futuro"); como `janela()` relê a anterior por `retro()`, a anterior com fim no futuro também recusa. Teste: as duas sondas S1 e S2 como casos, mais um mutante que tira a comparação. Esforço P. Dono: tech-lead (autor do P1).
Cartão para o P4 (não é achado deste delta): a retro com fim antes do último erro da versão adia esses erros para a janela seguinte; o `promover-homolog` pode exigir que o fim cubra o último erro anotado até a promoção.

**A2.** Evidência: `bin/forge_erros.py:62` monta `f"{arq.stem}@..."` com o nome cru, que sai no motivo em `:113`; `:52` já troca o que não for `[A-Za-z0-9._-]` por `?`. Caminho: um arquivo em `docs/pedidos/` com caractere de controle ou espaço no nome; o motivo leva sequência de terminal à saída do portão, e a chave nunca casa com `LINHA_DA_RETRO` (`:22`), então a promoção fica recusada até alguém renomear o pedido. Severidade: baixa. Correção mínima: usar o mesmo `re.sub(r'[^A-Za-z0-9._-]', '?', arq.stem)` na chave (o pedido com nome saneado continua sem casar e falha fechado, mas sem controle na saída). Esforço P. Dono: tech-lead.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. D1 (autoria declarada da retro) é decisão em aberto do desenho, fora deste delta.
Ferramentas: varredura de segredos e SAST não estão no PATH desta estação (lacuna registrada); o diff não tem credencial nem configuração.
