---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-fechar-pareceres-release
commit: 00fd97369686da26e079a9e82631dd909ab90504
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048 (melhoria/v048-fechar-pareceres-release, PR 1109, 1ª rodada, E14.1128)

Gatilhos: controles-do-forge (portão do merge na develop e do P2 do --promover, bin/forge-fechar; docs/regras/R-SEGURANCA.md), entrada-nao-confiavel (frontmatter dos pareceres da árvore conferida e nomes de ref lidos do origin).

Lido: o diff 37048f5a...00fd9736 (bin/forge-fechar, tests/test_fechar_pareceres_release.py, tests/mutantes/*.json, changelog.d). Sem achado.

## Detalhe dos achados
Ataques conferidos, sem caminho realista:
- `commit:` forjado que busca o head de outro PR e confere o parecer errado: a busca só traz objetos (sem ref nova, `--no-write-fetch-head`, bin/forge-fechar:782-789), escolhidos pela igualdade de sha com o `commit:` (awk `$1 in q`). O parecer conferido continua sendo o da árvore de `ref_check` lido pelo `forge-check pr` (bin/forge-fechar:2077), que decide pelo delta ou pelo diff efetivo sobre a base entre o `commit:` e o head; um head alheio só passa se o diff efetivo for igual, isto é, se o código revisado for o mesmo. Quem escreve o `commit:` já escreve o parecer na branch; os objetos são endereçados por conteúdo, e o origin já servia qualquer sha alcançável pelo `buscar_de origin <sha40>`. Nada novo concedido.
- Ref injetada pelo nome: os refs vêm do ls-remote do origin e só passam com `^refs/pull/[0-9]+/head$` (bin/forge-fechar:379); entram no fetch sem aspas, mas sem branco, curinga nem `-` inicial. Sonda em /tmp/claude-0/sonda1128 (apagada): origin com `refs/pull/-x/head`, `refs/pull/7/head;x/head` e `refs/pull/8/headx` devolve só `refs/pull/7/head`. O `commit:` só passa com 40 hex no frontmatter (bin/forge-fechar:778-779); sonda com `commit: --upload-pack=...`, `commit: <sha>;x` e um `commit:` depois do `---` devolve só o sha válido entre aspas. O caso fora do frontmatter também está em tests/test_fechar_pareceres_release.py:98.
- Falha da busca que vira aceite: com `set -euo pipefail` (bin/forge-fechar:107), a falha do ls-remote ou do fetch só avisa e segue pelo sha40 (bin/forge-fechar:785,788-789); o objeto ausente continua ausente e o `forge-check pr` recusa o `commit:` que não existe (bin/forge-check:982, falha fechada). Testes tests/test_fechar_pareceres_release.py:117 e :125.
- Passo 1 pelo sha40 do histórico: os `parecer conferido <sha40>` do `## Histórico` continuam na mesma lista, unida aos `commit:` (bin/forge-fechar:2048-2053), e o que o refs/pull não trouxe segue para o `buscar_de` de cada fonte (origin e --principal) pelo sha40. Teste tests/test_fechar_pareceres_release.py:88. O P2 lê os `commit:` da árvore da marca e busca pelo refs/pull e depois pelo sha40 antes do `promovivel` (bin/forge-fechar:1628-1632; teste :150).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodei tests/test_fechar_pareceres_release.py no head 00fd9736 (7 testes, OK) e o shellcheck em bin/forge-fechar (limpo). A suíte inteira roda só no CI: `gh pr checks 1109` no head 00fd9736 com todos os jobs de suíte e verificação verdes; só `bateria (espera parecer)` pendente, a catraca que espera os pareceres (R-REVIEW). Faltam no PATH, como lacuna: gitleaks, osv-scanner, Semgrep CE, zizmor e actionlint; nada instalado (R-CUSTO). O diff não toca workflow nem dependência.

- ci: 00fd97369686da26e079a9e82631dd909ab90504 verde
