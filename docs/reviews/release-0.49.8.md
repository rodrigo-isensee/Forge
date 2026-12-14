---
tipo: review
contrato: 1
pedido: release-0.49.8
branch: melhoria/v049-release-0498b
commit: cd68a8f9d9ff19f3a9733df8058f4947803cbd36
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-13
---
# Review: release-0.49.8

Etapa E2.1: review da leva da 0.49.8 inteira contra a `main` (`origin/main..cd68a8f9`, junção da marca do PR #1449 na `develop`), num parecer só. Cada item já passou pelos portões no próprio PR; este parecer olha o conjunto: interações entre PRs, regressões cruzadas, a marca e as regras afrouxadas. Sem suíte nem mutação locais (a suíte roda no CI, `R-REVIEW`).

- ci: cd68a8f9d9ff19f3a9733df8058f4947803cbd36 verde

## CI
Sem PR aberto para a branch: o CI de referência é o da `develop` no cd68a8f9 (`gh run list --commit cd68a8f9...`): run 49191669814, `CI`, evento `push`, `completed success`.

## Leva lida
`git log --first-parent origin/main..cd68a8f9`: 25 junções (#1427, #1417, #1423, #1421, #1422, #1365, #1431, #1430, #1433, #1432, #1444, #1438, #1443, #1445, #1435, #1439, #1434, #1437, #1448, #1436, #1441, #1442, #1446, #1440 e a marca #1449); 177 arquivos, +9684 -134. Arquivos de controle tocados no conjunto: `.github/workflows/ci.yml`, `.github/workflows/diario.yml`, `bin/forge-check`, `bin/forge-testes`, `bin/forge-changelog`, `bin/forge_pareceres.py`, `bin/forge_tamanho.py`, `hooks/conformidade.py`, `docs/adr/0019-parecer-como-status.md`.

Ferramentas no cd68a8f9 (citadas, não refeitas à mão):
- `bin/forge-changelog conferir-release`: "ok: changelog.d/ sem fragmentos pendentes", rc=0.
- `scripts/conferir-release.py --base origin/main`: "versão base: 0.49.7 | versão da release: 0.49.8".
- `bin/forge-changelog conferir --base origin/main`: "arquivos da fábrica alterados: 95 | versão base: 0.49.7 | versão do PR: 0.49.8".
- `git diff --check origin/main cd68a8f9`: limpo.

## Interações entre os PRs
- #1432 e #1444: o revert é limpo. `git diff origin/main..cd68a8f9 -- tests/catraca.py` é vazio; o #1444 tira também `tests/test_catraca_autoria.py`, as specs `tests/mutantes/v049-e1819-{4,5,6}.json`, o fragmento e os pareceres do #1432. A catraca da versão fica igual à da 0.49.7, como a tabela do #1449 declara.
- #1417 e #1443: os dois mexem no registro de autoria de `hooks/conformidade.py`. O #1417 abre o clone da área liberada (`clone_liberado`, `origin_do_disco`, `gravar_no_controle`); o #1443 estende o mesmo caminho à worktree desse clone (`hooks/conformidade.py:4580`). As travas se somam sem conflito: filho direto da área, `.git` próprio, `origin` igual ao da sessão, `O_NOFOLLOW` no registro. A ADR 0019 (linha 42) descreve só o clone, não a worktree dele (A1).
- #1430 e #1434: os dois mudam `forge-check entrega`. O #1430 faz a forma antiga sem `--brief` usar o brief selado da branch (o `confira` vira `ok (declarado no brief)` ou `fora do declarado no brief`, que reprova), o mesmo mecanismo da forma `--pedido`; o #1434 faz o `--brief` sem selo reprovar e sair da união. Caminhos disjuntos (com e sem `--brief`), sem sobreposição de regra.
- #1441 e #1442: `aspas_de_fora_literais` (releitura do hook) e `e_parecer` único em `bin/forge_pareceres.py` não se cruzam.
- #1446 (`--esperar-pareceres` no `forge-fechar`): só na `develop`, recusado com `--promover`, `--corte`, `--laco`, `--lote` e `--limpar`, e o `--armar` segue recusado (FECHAR-SEM-AUTO-MERGE); não alcança `homolog` nem `main` (`R-MAIN`).
- #1422, #1431 e #1433 (workflows): o `apt-get update` só das fontes do Ubuntu segue falhando fechado no install; `PR_NUMBER` só acrescenta variável ao passo da catraca; a matriz de 3 partes do diário recusa `PARTE` fora de 1 a 3. Parecer de pipeline é do `devops-engineer` (E2.3), citado aqui sem refazer.
- Skill desatualizada pela leva: `skills/briefs-e-conferencia/envio-de-parecer.md:8` ainda diz que o `publicar` recusa por autoria em cópia de `forge-copia clone`, o que o #1417 e o #1443 mudaram (A2).

## A marca (#1449)
`.claude-plugin/plugin.json` e `dev/.claude-plugin/plugin.json` em 0.49.8 (patch); `CHANGELOG.md` com `## [0.49.8] - 2026-12-13` e 23 entradas, uma por PR da leva fora o #1432 (fragmento apagado pelo #1444, que traz o próprio); `changelog.d/` só com o `README.md`. O #1447 fica de fora, como o pedido decide.

## Regras afrouxadas (do corpo do PR #1449, para o PR da `main`)
Treze PRs com o rótulo `afrouxa-regra`; afrouxamento real só no #1417 e no #1444.

| PR | Arquivo de controle tocado | Afrouxamento |
|---|---|---|
| #1417 | `bin/forge-check`, `bin/forge-testes`, `hooks/conformidade.py`, ADR 0019 | **real, ADR 0019** (título `[afrouxa-regra: ADR 0019]`): autoria do parecer gravado em clone da área, pela DECISÃO DO DONO da D-4 |
| #1444 | `tests/catraca.py` | **real, R-CONFORMIDADE e R-QA** (título): reverte o #1432 pela DECISÃO DO DONO de 13/12 13:49; somado ao #1432, a catraca fica como na 0.49.7 |
| #1432 | `tests/catraca.py` | nenhum: acrescentava condição ao portão; revertido pelo #1444 |
| #1443 | `hooks/conformidade.py`, `bin/forge-testes` | estende o caminho do #1417 à worktree do clone liberado, com as mesmas travas (rótulo decidido pelo Jarvis; ver A1) |
| #1430 | `bin/forge-check`, `bin/forge-testes` | nenhum declarado (linha `Rótulo:` vazia no PR): a forma antiga passa a decidir o escopo pelo brief selado, como a forma `--pedido`, e reprova o que está fora dele |
| #1440 | `bin/forge-check`, `bin/forge-testes` | nenhum: acrescenta reprovação a brief com `Sobre:` inválido |
| #1441 | `hooks/conformidade.py`, `bin/forge-testes` | nenhum: a releitura passa a ver a substituição atrás de aspa literal |
| #1442 | `bin/forge-changelog`, `bin/forge_pareceres.py`, `bin/forge-testes` | nenhum: refatoração |
| #1434 | `bin/forge-check`, `bin/forge-testes` | nenhum: o `--brief` sem selo passa a reprovar |
| #1433 | `.github/workflows/diario.yml` | nenhum: matriz de 3 partes |
| #1431 | `.github/workflows/ci.yml` | nenhum: `PR_NUMBER` no env |
| #1423 | `bin/forge_tamanho.py` | nenhum: recusa o item com ponto no fim |
| #1422 | `.github/workflows/ci.yml` | nenhum: `apt-get update` só das fontes do Ubuntu |

## Achados
- A1 (recomendado) docs/adr/0019-parecer-como-status.md:42 · A linha "Quem escreveu (papel)" cobre o clone da área (#1417), mas não a worktree desse clone, que o #1443 passou a registrar (clone_liberado, E1.1816). Sugestão: citar a worktree do clone liberado na mesma célula.
- A2 (recomendado) skills/briefs-e-conferencia/envio-de-parecer.md:8 · O passo 2 ainda diz que o publicar recusa por autoria em cópia de forge-copia clone (M9.1); depois do #1417 e do #1443 o registro do clone da área existe. Sugestão: trocar a frase pelo caminho do clone liberado.

## Parecer
Aprovado no cd68a8f9. A leva é coerente no conjunto: o par #1432/#1444 se anula na catraca, os PRs que mexem no mesmo arquivo de controle (#1417/#1443 no hook, #1430/#1434 na entrega) não se sobrepõem, a marca bate com a leva (23 entradas, versão 0.49.8 nos dois manifestos, fragmentos zerados) e o CI da `develop` no cd68a8f9 está verde. A tabela acima vai ao PR `homolog` → `main` (E3.1). Os dois achados são texto atrasado em relação ao código (ADR e skill), sem defeito de comportamento: recomendados, viram cartão depois do merge (`R-REVIEW`).
