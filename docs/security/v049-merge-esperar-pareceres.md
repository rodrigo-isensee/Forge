---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-merge-esperar-pareceres
commit: 0deee7c382f17aa63ea09a192b3bd9bb01634aa8
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-13
---
# Review de segurança: v049-merge-esperar-pareceres (E1.1899, PR 1446)

Lido: o diff `7720723..0deee7c3` (`bin/forge-fechar`, `tests/test_fechar_esperar_pareceres.py`, `tests/test_fechar.py`, mutantes, changelog), o desenho E1.1887 (§2.3, A1 a A5, §3b) e, no `bin/forge-check`, as linhas de parecer ausente do `cmd_pr` (`:2378`, `:2382`). `gh pr view 1446`: head `0deee7c3`, nada depois dele.

Contagem por severidade: crítica 0 · alta 0 · média 0 · baixa 0 · informativa 2. Veredito: reprovado (A1 é defeito provado contra o requisito: a espera para no primeiro parecer real; nenhum caminho junta código não conferido).

## Gatilhos
Gatilhos: controle do fluxo de merge na develop (afrouxa a ordem "nunca automático"), espera em segundo plano sem decisão de agente entre o último verde e o merge.

## Ataques
- **(1) Código escondido entre pareceres: fechado.** A regra é por commit (`bin/forge-fechar:2392-2400`), não pelo diff líquido. Código sozinho ou junto do parecer para (teste `a1_ii`); código desfeito depois para no commit que apaga (S2, `D 000000 bin/x`); merge de base, mesmo com resultado só de parecer, para pelo segundo pai (`a1_iii`); commit vazio para (S6).
- **(2) Head trocado na corrida: fechado.** Na espera, só avança por descendente, com o CAS do `update-ref` ou o `--ff-only` da worktree limpa; depois dela, `head_atual` igual ao conferido (`:2506`), releitura do PR (`:1315`) e `--match-head-commit` (`:1302`, chamado em `:2730`). Teste `a1_vi`: zero `pr merge`.
- **(3) Forma do arquivo: fechado.** Modo 100755 (`a1_v`), modo 120000 (S3), renome (S4, `--no-renames` vira `D`+`A`), apagado, subpasta `aceites/` e outro pedido param. O `case` cita `$pedido` entre aspas: sem glob.
- **(4) --admin, homolog, main e combinações: fechado.** `--admin` é opção desconhecida (S5) e o `gh` falso o recusa (`tests/test_fechar.py:103-104`); base só `origin/develop` (`:310-314`); base trocada no GitHub na espera para no passo 6 (`a4`, homolog e main); `--promover`, `--corte`, `--laco`, `--lote`, `--limpar` recusados antes de qualquer chamada (`:283-285`).
- **(5) Reprovado para na hora: fechado.** Sem o modo prévio (`0deee7c3`), a saída inteira do `forge-check pr` passa por `so_parecer_ausente` (`:2416-2425`): qualquer linha que não seja ausente do pedido exato (reprovado, desatualizado, autoria, rc 1 sem linha) para na mesma volta (`reprovado_para_na_hora`, `violacao_que_nao_e_so_ausente`). Erro de classificação só prolonga a espera; o merge exige rc 0.

## Achados
- A1 (bloqueante) bin/forge-fechar:2397 · só aceita docs/<pasta>/<pedido>.md, mas o parecer real é docs/<pasta>/<branch-sem-prefixo>.md (este, os do #1439, #1435, #1445): o 1º parecer real para a espera com código 1 (S1); o corpus de legítimos do teste usa só <pedido>.md
- A2 (recomendado) tests/test_fechar_esperar_pareceres.py:88 · não explorável: o código já para; faltam no teste os casos código desfeito depois (S2), modo 120000 (S3) e renome entre pastas (S4)

## Sondas
- S1 · acao_k grava docs/{reviews,qa,security}/x.md (melhoria/x, pedido p1) e envia; forge-fechar p1 --ref melhoria/x --esperar-pareceres --espera 20 · espera: avança e junta no head final · obtido: rc 1, fora de parecer do pedido (A 100644 docs/reviews/x.md), zero pr merge

## Detalhe dos achados
- **A1.** Evidência: `bin/forge-fechar:2397`; `git ls-tree origin/develop docs/qa/` só tem `v049-<branch>.md`; o brief deste portão manda gravar em `docs/security/<branch-sem-prefixo>.md`. Caminho: nenhum ataque (falha fechada); o efeito é a junção automática nunca sair no fluxo real e o tech-lead voltar a juntar à mão. Severidade de segurança: informativa; bloqueia como defeito provado. Correção mínima: aceitar também `docs/{reviews,qa,security,devops}/<ref sem o prefixo até a 1ª barra>.md`, nome fixo derivado do `--ref`, entre aspas no `case`, mantendo A ou M, 100644 e um pai; nada de glob nem de outro nome da pasta. Teste: o `a1_i` com os 3 pareceres pelo nome da branch (`x.md`) junta; outro nome de branch (`y.md`) para. Esforço P. Dono: `tech-lead`.
- **A2.** Os três casos que as sondas S2 a S4 cobriram entram em `test_a1_ii` e `test_a1_v` (subTest). Esforço P. Dono: `qa-engineer`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Suíte: CI do head verde (run 49166254313, concluído com sucesso); a catraca espera os pareceres.
- ci: 0deee7c382f17aa63ea09a192b3bd9bb01634aa8 verde

Ferramentas: leitura do diff, `shellcheck` limpo em `bin/forge-fechar`, 6 sondas locais (S1 a S6) com o harness do próprio teste (`EsperarPareceres`) contra o head. Sem varredura de segredo nem de dependência (o diff não traz segredo, dependência nem workflow); `gitleaks`, `semgrep`, `zizmor` e `actionlint` ausentes no PATH.
