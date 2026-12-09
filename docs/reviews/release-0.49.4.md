---
tipo: review
contrato: 1
pedido: release-0.49.4
branch: melhoria/release-0.49.4-revalida
commit: 0e6c434b61b4315e5d001aba8f19621f4516d2e7
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-08
---
# Review: release-0.49.4

Etapa E3.6: revalidação do parecer da leva da 0.49.4 contra a `main` no topo da `develop` 0e6c434b, que agora traz o #1341. O parecer anterior (E2.1, aprovado no 495f6eff) vale para `origin/main..495f6eff`; aqui revisei só o delta `495f6eff..0e6c434b` (#1341, #1343, #1344). Sem suíte local (roda no CI, `R-REVIEW`).

- ci: 0e6c434b61b4315e5d001aba8f19621f4516d2e7 verde

## CI
Run 48202309160 (CI, push na `develop`) no 0e6c434b: `completed success` (`gh run list --branch develop --commit 0e6c434b…`).

## Delta lido (495f6eff..0e6c434b)
- Três merges de PR, todos `MERGED` na `develop`, sem commit direto: #1341 (`melhoria/v049-pendentes-hooks`, merge 527dfbd0), #1343 (`melhoria/release-0.49.4`, pareceres da E2, merge 272ca1f1) e #1344 (`melhoria/release-0.49.4-com-1341`, merge 0e6c434b).
- 17 arquivos: 10 pareceres em `docs/` (todos `parecer: aprovado`), `CHANGELOG.md` (+1), `tests/fixtures/mutantes-pendentes.txt` (−7) e 5 specs em `tests/mutantes/`. Nenhum arquivo de código (`bin/`, `hooks/`, `scripts/`) muda.
- #1341: os 7 mutantes (M103, M104, M105 de `hk3-parecer-pasta-14`, M106 de `hk3-parecer-pasta-15`, M4 de `pesado-trava-fundo`, M3 de `s8-verde-protegido`, A5 de `v0451-n1n3`) ganham contexto no `de` e no `para`, com a mesma troca de antes; conferi que cada `de` aparece exatamente 1 vez no arquivo-alvo no 0e6c434b. As 7 linhas saem da lista de pendentes.
- `bin/forge-mutante --conferir --todas` no 0e6c434b: as 9 pendências que sobram são exatamente as 9 linhas de `tests/fixtures/mutantes-pendentes.txt` (diff das chaves vazio); as linhas de "id repetido" são anteriores ao delta.
- #1344: `CHANGELOG.md:26` é a linha do fragmento do #1341, em `### Corrigido`; a seção `[0.49.4]` passa a 16 linhas `- `; `changelog.d/` só com o `README.md`; `.claude-plugin/plugin.json:3` segue em 0.49.4.
- O #1341 não tem rótulo `afrouxa-regra`; a mudança só ancora mutantes já declarados e não toca guarda. A tabela de regras afrouxadas do parecer E2.1 segue sem linha nova.

## Parecer
Aprovado no 0e6c434b. O delta sobre o 495f6eff é o #1341 (mutantes ancorados numa ocorrência, a lista de pendentes coincide com a saída do `--conferir`), a linha dele no CHANGELOG (16 itens, versão 0.49.4) e pareceres aprovados; o CI de push da `develop` no topo está verde. O restante da leva vale pelo parecer E2.1 no 495f6eff.
