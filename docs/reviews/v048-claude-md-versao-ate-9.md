---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-claude-md-versao-ate-9
commit: 37ddb1fabb68688da4292ded8e5db833ef5e43e7
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-02
---
# Review: v048 (proposta em patch CLAUDE-MD-VERSAO-ATE-9, E14.1327)

1ª rodada, só o delta: `docs/propostas/v048-claude-md-versao-ate-9.patch` no commit 5ba421c sobre a Base-sha 268766e. O alvo (`.claude/CLAUDE.md`) está sob trava; o dono aplica o patch depois da aprovação (decisão do dono 02/12, 1a). Fecha o A1 (recomendado) de `docs/reviews/v048-versao-ate-9.md`.

## CI
- ci: 37ddb1fabb68688da4292ded8e5db833ef5e43e7 verde via 791cceb5370de1e98cdb085b874af3ba019e1410
- suíte: 37ddb1fabb68688da4292ded8e5db833ef5e43e7 rc=0 módulos=test_changelog

## Verificações
- Cópia limpa fora do repositório (`git archive` de 5ba421c em `$TMPDIR`): `git apply --check` limpo; o patch aplica nos três arquivos.
- `tests/test_changelog.py` com o patch aplicado: 102 testes, OK; o teste novo `test_regra_de_versao_do_claude_md_diz_o_corte_no_9` passa.
- Mutante à mão: com o `.claude/CLAUDE.md` da develop, o teste novo falha (3 subtestes: `VERSAO-PATCH-ATE-9`, `depois de X.Y.9`, `X.(Y+1).0`); sem a linha `- **Versão:**`, falha com `StopIteration`.
- Nada afrouxa: a linha só ganha o corte no .9; `correção → patch`, `melhoria compatível → minor`, `quebra para os projetos → major`, o CI que confere as duas e o fluxo de fragmentos ficam iguais, e o teste novo prende os três trechos antigos. Nenhum invariante de `tests/config.json` toca essa linha.
- O texto bate com as ferramentas: `bin/forge-contador:74` calcula o corte e `bin/forge-changelog:206` recusa patch acima de 9 (ambos com `VERSAO-PATCH-ATE-9`).
- Fragmento `changelog.d/v048-claude-md-versao-ate-9.md` com o nome da branch sem prefixo.
- Tamanho (H1): 1 linha de documentação e 9 de teste, um comportamento.

## Revalidação (E14.1375, head 37ddb1f)
- delta lido: `forge-check parecer delta` = `revalida: sim (desatualizado: .claude/CLAUDE.md mudou depois do parecer; ...)`; o delta é o commit do dono 37ddb1f (pai 21e5cbb).
- Commit do dono igual ao patch aprovado: `git apply --check -R` do patch no head limpo; com o patch aplicado sobre os arquivos do pai 21e5cbb, `git diff --cached HEAD` dá 0 linhas. O commit toca só os três arquivos do patch (`.claude/CLAUDE.md`, `changelog.d/v048-claude-md-versao-ate-9.md`, `tests/test_changelog.py`); nada mais mudou.
- Teste novo no head: `python3 -m unittest -k test_regra_de_versao_do_claude_md_diz_o_corte_no_9 tests.test_changelog` OK.
- CI: sem PR; a suíte inteira fica para o CI do PR. Este parecer não afirma CI verde.
- O A1 (recomendado) segue igual; nenhum bloqueante novo no delta.

## Revalidação (E14.1391, PR 1137, head 791cceb)
- delta lido: `git diff --stat 37ddb1f 791cceb` toca só os três pareceres (`docs/qa/`, `docs/reviews/`, `docs/security/` de `v048-claude-md-versao-ate-9.md`); nada de código, teste ou regra mudou desde o `commit:`.
- PR 1137 em rascunho (decisão do dono 02/12 11:35), head 791cceb, rótulo `afrouxa-regra` posto.
- `gh pr checks 1137` rc=0 no head 791cceb: bateria, bateria (pareceres), catraca, catraca (conferência), instalação (python 3.14), suíte 1/10 a 10/10 e teto de pulados, todos `pass`; pulados só os jobs de push na develop e a cobertura informativa.
- Veredito inalterado.

## Achados
- A1 (recomendado) docs/propostas/v048-claude-md-versao-ate-9.patch:32 · `next(...)` sem padrão: se a linha `- **Versão:**` sumir, o teste dá erro `StopIteration` em vez de falha legível; `next(..., "")` mantém o vermelho com a mensagem do `assertIn`

## Sondas

## Parecer
Aprovado no head 37ddb1f (revalidação E14.1375: o commit do dono é o patch aprovado, sem mais nada). Rodada anterior: aprovado. O patch faz só o que a etapa pede (a regra escrita acompanha o corte no .9 que as ferramentas já aplicam), não afrouxa nada e traz teste que falha sem a mudança. O A1 é recomendado e não devolve. Sem PR, o CI do head fica para o PR que nascer depois que o dono aplicar o patch.
