---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-fechar-rele-pr
commit: 5c3b1078c7cf3376dd96547535717fc2118b3491
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048, releitura do PR depois do `gh pr ready` que falha (E14.259; PR #997), 1ª rodada

Diff `a25d07ab..5c3b1078`: `bin/forge-fechar` (função `reler_apos_ready` e o passo 6), `tests/test_forge_fechar.py` (classe `ReleituraAposReady`, 7 testes), `tests/mutantes/v048-fechar-rele-pr.json` (8 mutantes), o M3 de `tests/mutantes/lote-unico-032-l02.json` realinhado e o fragmento `changelog.d/v048-fechar-rele-pr.md`.

## Achados
- A1 (recomendado) tests/test_forge_fechar.py:438 · O ramo MERGED da releitura não tem teste com head ou base diferente do conferido. A conferência comum barra os dois casos (sondas no parecer), mas nenhum teste da classe prende isso; um teste com `head_final` diferente fecharia o caso.

## Sondas

## Parecer
**Aprovado** (`R-REVIEW`). O passo 6 faz o que o cartão FECHAR-RELE-PR-NO-ERRO pede, sem caminho novo para um segundo merge e sem pular a conferência do head.

- **Um merge só.** `mesclado_por` é zerado antes do `pr ready` (`bin/forge-fechar:2085`). A releitura só o preenche no ramo MERGED (`:1084`, `"-"` sem login, nunca vazio). Com ele preenchido, o `mesclar_direto` não roda (`:2089`). Se o `pr ready` passa, ou se o PR não está em rascunho, nada muda em relação à base (RP1, RP2).
- **Conferência do head mantida.** O ramo MERGED cai no `esperar_o_merged` e na conferência comum de estado, head, base e commit de merge (`:2095` a `:2100`). Conferi com duas sondas, derivadas da classe nova: o PR relido como MERGED com `head_final` `fff…` para com "consta MERGED com o head ffff…, não o conferido", rc 1 e nenhum `gh pr merge`; com `base_final` `main`, para com "consta MERGED na base main, não em develop", rc 1. Daí o A1, recomendado: o comportamento está certo, só falta o teste que o prenda.
- **Aberto e pronto** segue para o merge preso ao `--match-head-commit` de sempre. Rascunho, outro estado (CLOSED) e releitura que falha param no passo 6 com mensagem própria (RP4, RP6, RP7).
- **Leitura.** A releitura passa pelo `ler`, com repetição (o teste conta 3 tentativas). O `gh` falso da releitura aceita só a forma exata do pedido (`$# = 7`, `--jq` literal), conforme o item 12 do checklist.
- **M3 do lote-unico-032-l02**: o `de` agora casa a linha nova (`if [ "$pre_rascunho" = true ] && ! "$gh" pr ready`), e o `para` `if false && …` continua morto.
- **Tamanho (H1):** +22 linhas de código (4 removidas), só em `bin/forge-fechar`, e um comportamento só.

Ferramentas e provas:
- ci: 5c3b1078c7cf3376dd96547535717fc2118b3491 verde
- Leitura do CI, `gh pr checks 997` (run 46244626979): suíte 1/5 a 5/5, teto de pulados, instalação, baterias de passos, longas e 3.14, catraca (conferência) e árvore já provada, todos verdes no Revisar-sha.
- Mutantes (`bin/forge-mutante`, rev 5c3b1078c7cf): `v048-fechar-rele-pr.json` 8 de 8 morreram (RP1 a RP8, `bin/forge-fechar:1081`, `:1083`, `:1085`, `:1088`, `:2086`, `:2089`); `lote-unico-032-l02.json` 4 de 4 morreram, com o M3 em `:2086`.
- Cobertura de guardas (`bin/forge-mutante --cobertura --base a25d07ab`): rc 0. O `bin/forge-fechar` aparece como "não coberto" porque a ferramenta não modela shell; as guardas dele são os RP1 a RP8.
- `shellcheck bin/forge-fechar`: sem achados.
- Testes do diff: `tests.test_forge_fechar.ReleituraAposReady` e `tests.test_fechar_rascunho`, 10 testes, OK.
