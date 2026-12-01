---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-fechar-pareceres-release
commit: 00fd97369686da26e079a9e82631dd909ab90504
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (E14.1126, PR 1109, 1ª rodada no head 00fd9736)

Diff contra a develop (Base-sha 37048f5a): `bin/forge-fechar` (+35 linhas de código, dentro do teto H1), fragmento em `changelog.d/`, specs de mutante `v048-fechar-pareceres-release.json` (M1 a M6) e `-2.json` (M7 a M9), M21 de `v048-limpeza-mp6-3.json` ajustado e `tests/test_fechar_pareceres_release.py` (7 testes).

- ci: 00fd97369686da26e079a9e82631dd909ab90504 verde

`gh pr checks 1109`: todos `pass` no run 46682260896 (headSha 00fd9736, conclusion success), fora `bateria (pareceres)`, `bateria` e `catraca`, que esperam o parecer.

## O que conferi
- **Comportamento.** `commits_dos_pareceres` lê só o `commit:` do frontmatter dos quatro pareceres do pedido na árvore conferida (no `--promover`, o pedido é `release-<versão>` e a árvore é a da marca); `buscar_pelos_prs` lê os `refs/pull/<n>/head` por uma chamada de `remoto_exato --prs` e busca só os que casam o sha, sem ref nova nem FETCH_HEAD; leitura ou busca que falha avisa e o resto segue por `buscar_de` pelo sha40. No passo 1, o `sha_conferido` já existe aqui antes da leitura (o ramo só remota o busca antes). Faz o que o cartão pede, sem mais.
- **Segurança da entrada.** As refs vão sem aspas ao `git fetch`, mas o awk de `--prs` aceita só `^refs/pull/[0-9]+/head$`: nada começa por `-` nem tem branco.
- **Guardas do diff e mutantes.** Cada linha de guarda mudada tem mutante: 376 (M7), 378 (M9, M21), 379 (M8), 778 (M1), 779 (M2), 783 (M3), 785 (M4), 786 (M5), 789 (M6). `bin/forge-mutante` nas duas specs: M1 a M9 morreram; `--conferir --base 37048f5a`: trechos no lugar; `--cobertura`: shell sai `não coberto` por arquivo (a lista acima é a conferência manual).
- **M21 ajustado.** A guarda do `--nomes` passou de `[ "$nomes" = 0 ] ||` para `[ "$nomes" != 1 ] ||` (o 2 agora é o `--prs`); o mutante `[ "$nomes" = "$nomes" ]` segue tirando o ramo do `--nomes`, que cai na saída de shas, o mesmo defeito de antes. `bin/forge-mutante --ids M21`: morreu em `bin/forge-fechar:378` pelo `LimparAntigos.test_clone_antigo_de_branch_viva_nao_mesclada_fica`. Ajuste fiel, aceito.
- **Testes.** `python3 -m unittest tests.test_fechar_pareceres_release`: 7 testes, OK. Os falsos do `git` só injetam falha e anotam chamadas; o resto é o git real contra um origin local, sem regra mais frouxa que a do script (checklist 12). `shellcheck bin/forge-fechar`: limpo.

## Achados
- A1 (recomendado) bin/forge-fechar:778 · o fim do frontmatter (`$0 == "---" { exit }`) não tem teste: um `commit:` no corpo depois do frontmatter não é exercitado, e trocar a condição por `0` sobreviveria; teste com o parecer de frontmatter válido e outro `commit:` no corpo, mais o mutante.

## Parecer
Aprovado. A1 é recomendado (o efeito do defeito seria só um fetch a mais, sem veredito errado) e vira cartão depois do merge.
