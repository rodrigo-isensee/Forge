---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.48.7
branch: melhoria/v048-marca-0487-resto
commit: f68be25ca38f3f292082a785571202927c6edbf3
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-03
---
# Review de segurança: release-0.48.7, anexo dos fragmentos do #1142 e do #1145 ao [0.48.7] (E2.7, PR 1146)

Volta por delta sobre o parecer da marca e da leva (E2.4, `e12b14d3`, aprovado), que fica no git (`fb2bb418`). O revisor é o security-engineer, que não é o autor. Cópia própria: `wt/v048-marca-0487-resto-security-engineer` (`forge-copia clone --revisao`).

- ci: e32b6e80f15fa02b90095f34e5daf8a5d410dba5 verde

Gatilhos: nenhum no diff, que é só nota de versão. Os gatilhos da versão são os do parecer E2.4.

## Delta lido
- `forge-check parecer delta` (`e12b14d3..e32b6e80`, sem o que veio da develop): "delta: nenhum arquivo do domínio mudou", e só `CHANGELOG.md` fica fora do domínio.
- Diff do PR, `800ed5e4..f68be25c`, um commit: `CHANGELOG.md:38-39` ganha 2 linhas, e saem os fragmentos `changelog.d/v048-grupo-d-escopo-entrega.md` e `changelog.d/v048-hook-leitura-com-variavel.md`. O `e32b6e80` acrescenta só o parecer do review (`docs/reviews/release-0-48-7.md`).
- As duas linhas novas são cópia literal das linhas dos fragmentos. Não há linha `-` no `CHANGELOG.md`.
- A versão não sobe: `0.48.7` em `.claude-plugin/plugin.json:3` e `dev/.claude-plugin/plugin.json:3`, igual a `CHANGELOG.md:7`. `bin/forge-changelog conferir-release` dá `ok: changelog.d/ sem fragmentos pendentes`.
- Segredo e texto oculto: nas linhas acrescentadas, os padrões de token do GitHub, chave de nuvem, chave privada, token de chat e chave de API dão 0. Também não há caractere de controle, de direção bidirecional nem de largura zero.
- O texto da linha do #1142 descreve uma abertura do hook (leitura com variável). Essa mudança tem parecer próprio (`docs/security/v048-hook-leitura-com-variavel.md`) e foi classificada na leva do E2.4. Aqui só a nota de versão entra.

## O que aperta, o neutro e o que afrouxa
- **Aperta:** nada.
- **Neutro:** o diff inteiro, que é texto de nota de versão e não mexe em controle, hook, workflow, teste, invariante nem manifesto.
- **Afrouxa:** nada.

## Riscos aceitos e ferramentas
Nenhum risco aceito. `gitleaks`, `osv-scanner`, `semgrep`, `zizmor`, `actionlint` e `trivy` não estão no PATH, o que fica registrado como lacuna. As duas linhas foram lidas por inteiro, e a busca de segredo foi feita por padrões. A suíte não foi rodada aqui e vale pelo CI do head: `gh pr checks 1146` dá todos os checks verdes no `e32b6e80`, inclusive as suítes 1 a 10, as baterias, a instalação (python 3.14), o teto de pulados e a `catraca`/`catraca (conferência)`.
