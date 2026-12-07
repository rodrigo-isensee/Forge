---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-classe-promocao-sha
commit: 04e2250080a13739f1a8f487e3567e834032264f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-07
---
# Review: v049 (CLASSE-PROMOCAO-POR-SHA, E1.908)

PR 1308, head revisado 04e22500 sobre a base d288abf3. Cópia própria criada pelo `forge-copia clone --revisao` e `git fetch origin` antes das provas.

## Escopo lido
- `bin/forge-check:1877-1887` (`promocao`): a base passa por `BASE_SEM_PREFIXO` (o mesmo regex de `tres_da_catraca`, linha 1296, ancorado em `^`, uma troca só) e decide por `.get(nome, ())`. A exigência do head na ponta da integração anterior (`ponta_da_integracao`) ficou intacta.
- O único chamador (`bin/forge-check:1825`) já passava a base sem `origin/` e recusa antes o que não está em `BASES_DO_FLUXO`; a saída do `forge-check pr` não muda. A correção vale para a função como API (testes e chamadas futuras).
- `tests/test_promocao_por_marca.py:87-104`: os 6 ataques da seção B2 do lote, com subTest por base; o ataque 6 espia o `git` e afirma que `-homolog` e `--upload-pack=x` nunca chegam a ele.
- `tests/mutantes/v049-classe-promocao-sha.json` (as duas guardas: `base or ""` e o `.get(nome, ...)`) e o realinhamento em `tests/mutantes/lote-l08-e7b.json` (a guarda "só homolog e main são base de promoção", agora sobre `nome`): fora do brief, necessário para o mutante continuar aplicável; aceito.
- `changelog.d/v049-classe-promocao-sha.md`: fragmento presente.

## Promoção falsa (o risco do cartão)
Não abre: o nome normalizado só entra se for exatamente `homolog` ou `main`; `refs/heads/origin/main`, `origin/origin/main`, sha, vazia, `None`, `develop` e opção seguem com `()` e dão False. Com base aceita, a branch de trabalho segue False porque o head não está na cadeia de primeiros pais da integração (ataque 5, linhas 102-104). O parecer de segurança no descendente ad1f2218 cobre o mesmo ponto; cito sem refazer.

## Provas
- `python3 -m unittest tests.test_promocao_por_marca`: 7 testes, OK.
- `python3 -m unittest tests.test_forge.ConferenciaPresaAoHead.test_promocao_nao_cobra_a_conferencia_e_branch_de_trabalho_segue_cobrada`: OK.
- `bin/forge-mutante --processos 1 tests/mutantes/v049-classe-promocao-sha.json`: `bin/forge-check:1884` morreu (o teste dá erro com `None` sem o `or ""`), `bin/forge-check:1885` morreu.
- `bin/forge-mutante --processos 1` na guarda realinhada de `tests/mutantes/lote-l08-e7b.json`: morreu em `bin/forge-check:1885`.
- `bin/forge-mutante --cobertura --base d288abf3`: a guarda do diff coberta por spec declarada; spec editada: só o realinhamento acima.
- Tamanho (H1): 4 linhas de código em `bin/forge-check`, dentro do teto.
- ci: 04e2250080a13739f1a8f487e3567e834032264f verde
  (`gh pr checks`: run CI 47931900443 e Catraca 47934403322 no head 04e22500, concluídos com sucesso; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`, e o `catraca` vermelho do run 47931900503, que espera o rótulo.)

## Sondas

## Parecer
Aprovado no head 04e22500. Faz o que o cartão B2 pede, nem mais nem menos (o realinhamento do mutante antigo é consequência direta da troca de nome); reusa o regex existente em vez de duplicar a normalização; a decisão de promoção continua presa ao head na ponta da integração anterior (`R-FLUXO`), sem abrir promoção falsa.
