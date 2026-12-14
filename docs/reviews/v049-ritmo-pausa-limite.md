---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-ritmo-pausa-limite
commit: b860dd3504e8c53ce16a8f957ecbedc79991140e
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-14
---
# Review: v049 (PR 1490, SUG-AVISO-LIMITE-DA-CONTA 2.ª parte, volta 1, revalidação E1.2205)

Revalidação só do delta: `forge-check parecer delta docs/reviews/v049-ritmo-pausa-limite.md` lido, intervalo
`e2c12727..b860dd35` (o código muda só em `f6357a02..b860dd35`, os dois commits da volta: `1ed676a7` fix e `b860dd35` test).
No domínio: `bin/forge-ritmo`, `tests/test_ritmo.py` e as três specs `tests/mutantes/v049-ritmo-aviso-limite.json`,
`v049-ritmo-pausa-limite.json` e `v049-ritmo-pausa-limite-2.json`. O resto foi aprovado no parecer anterior (head `e2c12727`).

- ci: b860dd3504e8c53ce16a8f957ecbedc79991140e verde

`gh pr checks 1490` no head: suíte 10/10, instalação, verificações longas, python 3.14, passos, teto de pulados, árvore provada e as
três `mutação (specs do diff)` verdes; pendente só `bateria (espera parecer)`.

## Conferência do delta
- Correção (A1 da segurança): nas duas leituras de sessão (`bin/forge-ritmo:159` e `:209`) o `is_symlink()` mais `stat()` virou um
  `lstat()` com `stat.S_ISREG`: link, fifo e pasta com nome `*.jsonl` são pulados antes do `open`, e o `st_mtime` vem do mesmo
  `lstat` (para o arquivo regular, igual ao `stat` de antes). Comportamento do link preservado; o fifo deixa de travar o `open`.
  A mudança também vale para o `uso_da_janela`, a mesma classe de defeito, e segue o padrão já usado no histórico (`:234`).
- Tamanho: +5 -2 em `bin/forge-ritmo`, dentro do teto H1, um comportamento só.
- Testes: `test_sessao_fifo_e_ignorada` em `AvisoLimiteConta` e em `PausaPorLimite`, subprocesso com prazo (30 s): sem a guarda o
  `open` do fifo estoura o prazo e o teste falha. Rodei os dois com ambiente limpo: 2 testes, OK.
- Mutantes no head `b860dd35`, `bin/forge-mutante --processos 1 --ids`: as guardas `bin/forge-ritmo:209` e `:210` em
  `tests/mutantes/v049-ritmo-pausa-limite.json`, a `:159` em `v049-ritmo-pausa-limite-2.json` e a `:160` em
  `v049-ritmo-aviso-limite.json`, todos mortos; `--cobertura --base f6357a02` sem lacuna (linhas 160 e 210 cobertas).
  O realinhamento troca só o `de`/`para` para o texto novo das mesmas guardas; a intenção de cada mutante fica igual, e o da guarda
  do link passa a citar também o teste do fifo.
- Linha `head=` dos logs escrita à mão: não afeta a prova. O log da mutação traz o `rev=b860dd3504e8` impresso pelo próprio
  `forge-mutante`; o do pronto roda das 18:20 às 18:25, depois do commit das 18:17, sem commit posterior; e o CI do head cobre a
  suíte e as três specs de mutante, que é o que este parecer cita.

## Achados
- A1 (recomendado) tests/mutantes/v049-ritmo-pausa-limite-2.json:66 · os dois mutantes novos da guarda de `bin/forge-ritmo:159` repetem os de `v049-ritmo-aviso-limite.json` na mesma linha (mesma troca, só a âncora muda): rodada a mais no CI sem prova nova. Manter só uma spec por guarda.

## Contagem
bloqueante: 0 · recomendado: 1

## Parecer
Aprovado. O fifo na pasta de sessões não trava mais o `forge ritmo`, nas duas leituras, com teste do ramo de falha e mutante morto
em cada guarda mudada, e o CI está verde no head. Observação sem achado: a descrição do PR ainda fala em 14 mutantes e em "link
não é seguido"; atualizo o texto no fechamento, com o fifo e a contagem nova.
