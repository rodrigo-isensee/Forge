---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/marca-0.48.1
commit: 9b01504431b77e51c41224f561aa26bbaaa61635
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-28
---
# Review de segurança: marca da 0.48.1 (#989) e a versão 0.48.1 inteira (v048 E14.181)

Gatilhos: nenhum de código na marca. Na versão, o hook de conformidade, o hook parecer, a catraca, o workflow da catraca, o `forge-check` e o `forge_pareceres.py` (todos nos dez PRs com o rótulo `afrouxa-regra`, cada um com parecer de segurança próprio).

A marca é neutra: não muda código, hook, workflow nem regra. Ela só junta o changelog e sobe a versão. Nada aperta e nada afrouxa.

## Marca (c6edfe25..9b015044)
- **Escopo:** são 30 arquivos. Três foram modificados (`.claude-plugin/plugin.json`, `dev/.claude-plugin/plugin.json` e `CHANGELOG.md`) e 27 apagados, todos em `changelog.d/`. Nenhum outro caminho foi tocado.
- **Release reproduzida:** numa worktree temporária em `c6edfe25`, `bin/forge-changelog release 0.48.1 2026-11-29` gera uma árvore cujo `git diff --cached 9b015044` é vazio. `conferir-release` responde `ok: changelog.d/ sem fragmentos pendentes`.
- **Fragmentos:** na base havia 28 arquivos em `changelog.d/`, os 27 fragmentos mais o `README.md`. Cada um dos 27 fragmentos apagados tem o texto inteiro na seção `## [0.48.1] - 2026-11-29` (`CHANGELOG.md:7-38`): Adicionado 6, Alterado 4 e Corrigido 17. Os 27 fragmentos batem com os 27 PRs de primeiro pai em `v0.48.0..c6edfe25`. Os três PRs que entraram depois (#985, #986, #983) têm fragmento próprio na develop, fora desta branch, e ficam para a 0.48.2.
- **Versão:** `0.48.1` em `.claude-plugin/plugin.json:3` e em `dev/.claude-plugin/plugin.json:3`, igual a `CHANGELOG.md:7`. `tests.test_changelog` roda 100 testes, OK. A catraca contra `c6edfe25` não dá saída e sai com rc 0.
- **Data:** o commit é de 2026-11-28T21:42:21-03:00, que é 2026-11-29 em UTC. A data `2026-11-29` segue o dia UTC, e o dia local é 28. Não há efeito de segurança.
- **Segredos:** nenhum padrão de token, chave de nuvem ou chave privada nas linhas acrescentadas.

## Versão inteira (v0.48.0..c6edfe25): regras afrouxadas
- **Rótulos:** dos 27 PRs, dez levam o rótulo `afrouxa-regra`: #984, #982, #977, #971, #969, #964, #944, #947, #940 e #952. Eles batem com a lista de referência.
- **Arquivos vigiados pelo rótulo:** cruzei cada PR com `VIGIADOS_DO_ROTULO` (`tests/catraca.py:1420`, que soma `PROTEGIDOS` de `tests/catraca.py:48-50` com `tests/config.json`, `hooks/conformidade.json` e `hooks/hooks.json`). Só os dez rotulados tocam esses arquivos. Nenhum PR sem rótulo toca arquivo protegido.
- **Configuração e regras:** `tests/config.json` (invariantes, tetos e termos), `hooks/hooks.json` e `docs/regras/` têm diff vazio na versão. Nenhuma invariante nem regra com ID saiu.
- **Afrouxamento real só no #984,** por decisão do dono de 14/11 (Q1). Em `hooks/conformidade.py:1418-1443`, `--show-current` só passa como lista exata de argumentos e `-a` só como palavra exata. Um padrão sem `--list`, uma opção agrupada (`-ar`) e qualquer opção de escrita (`-d`, `-D`, `-m`, `-M`, `-c`, `-C`, `-f`, `-u`, `-t`, `--set-upstream-to`) caem em `return False`. Nenhuma escrita foi liberada. Os outros nove são controle protegido sem afrouxamento real; o #977 até aperta, com `permissions: {}`. Os dez têm parecer de segurança `aprovado` em `docs/security/` (`v048-conferente-git-a-e-atual`, `v048-pareceres-recusa-pr`, `v048-catraca-agregador-permissoes`, `v048-bateria-pareceres-amarela`, `v048-hook-disable-auto`, `v0481-f1p2-c3`, `v0481-f1p2-c1b2`, `v0481-f1p2-c2b`, `v0481-f1p2-c1b3` e `v0481-brief-sonda-escrita`).
- **Sem rótulo, com folga em detector:** o #962 (`hooks/vigia.py:68`, `_DESCARTE`) tira a redireção para `/dev/null` da conta de contorno do vigia. O vigia só avisa depois do fato, não é guarda, e não está na `PROTEGIDOS`. A escrita no alvo continua acusada pelo `>` ou pelo verbo que vem antes, e o PR tem parecer de segurança próprio (`docs/security/v048-parada-redirecao.md`). Isso não é regra afrouxada.
- **Workflows:** na versão, o único workflow tocado é `.github/workflows/catraca.yml` (+2 linhas, `permissions: {}`, #977).

## CI do head 9b015044
- ci: 9b01504431b77e51c41224f561aa26bbaaa61635 verde (fora a catraca)

Esse resultado vem do run 46212284515, que concluiu com `success` sobre o head. Passaram as suítes 1/5 a 5/5, o teto de pulados, as baterias (passos, python 3.14, verificações longas, pareceres e o agregado), a instalação e "árvore já provada na develop". A catraca (run 46212284442) falha no modo `pr-texto` por um único motivo: o corpo do #989 não tem as seções `Projeto de origem` e `Como medir` (R-CONTRIB). É texto do PR, que o corpo diz que "vem pelo Jarvis"; não é código nem segurança. O merge continua cobrando esse check.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usei leitura estática, a release reproduzida em worktree temporária, `tests.test_changelog`, a catraca local, uma busca de segredos por padrões e a leitura dos rótulos pelo GitHub. Não estão no PATH: `gitleaks`, `osv-scanner`, `semgrep`, `zizmor`, `actionlint` e `trivy` (lacuna; não instalei nada). A marca não toca workflow nem dependência.
