---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-merge-esperar-pareceres
commit: 047a762391abd5f951dc6ee4b234731558ff8814
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-13
---
# Review de segurança: v049-merge-esperar-pareceres (E1.1929, PR 1446, revalidação)

Delta lido: `21eede3b..047a7623` (`forge-check parecer delta`). Código: `bin/forge-fechar:2390` (`nome_ref` só na forma do pedido e não `README`). Testes: `tests/test_fechar_esperar_pareceres.py` (falso pula `README.md` e `_*` e confere `branch:`; subTests de `_modelo` e `README` em `:169`), `tests/test_reval_delta.py:128` (uma linha em `_NOME`) e o mutante `-5.json`. `gh pr view 1446`: head `047a7623`, nada depois dele. A rodada anterior fica no git.

Contagem por severidade: crítica 0 · alta 0 · média 0 · baixa 0 · informativa 2. Veredito: aprovado. O A3 está corrigido (S7 e S8 refeitas param sem merge), e o A5 também.

## Gatilhos
Gatilhos: controle do fluxo de merge na develop, espera em segundo plano sem decisão de agente entre o último verde e o merge.

## Ataques
- **(1) S7 e S8 refeitas: fechadas.** Com a branch `melhoria/_modelo`, o commit em `docs/security/_modelo.md` ou `docs/devops/_modelo.md` para (rc 1, `fora de parecer do pedido (A 100644 ...)`, zero merge). O mesmo vale para os pareceres gravados como `_modelo.md`. Com `melhoria/README`, o commit em `docs/reviews/README.md`, no `README.md` da pasta do QA ou nos pareceres gravados como `README.md` também para (rc 1, zero merge). Os pareceres foram gravados com `branch:` igual ao `--ref`, para o falso novo não parar antes por outra causa.
- **(2) Forma nova do nome: nenhuma pasta fora das quatro, nenhum arquivo especial.** A regex de `:2390` não aceita `/`, então nenhuma subpasta se abre (`aceites/`). Ela também não aceita `_` nem `.` no início, o que exclui `_modelo` e os nomes ocultos. `README` cai no pedido. `melhoria/README.md` dá `README.md.md`, que não é o README, e o commit no `README.md` da pasta para (S13). `..` o `check-ref-format` recusa (`:309`). O controle legítimo `melhoria/v049-x.y_z` junta e mescla com rc 0, 3 avanços e 1 merge (S14). Casar o parecer de outro pedido segue como antes (A4): o nome é o da própria branch.
- **(3) Linha nova de CITACOES_CONHECIDAS: estreita.** A chave é `(tests/test_fechar_esperar_pareceres.py, README.md)`, com contagem exata 1 e motivo `nome`. A única linha que cita é `:39`, o `case` em que o falso pula o README. Ela pula o nome e não lê o conteúdo. A contagem é exata (`achadas != conhecida`), então uma citação nova quebra o teste. Outros caminhos de TEXTO têm chave própria, que a linha não cobre. `tests/test_reval_delta.py` local: 10 testes, OK.

## Achados
- A4 (recomendado) bin/forge-fechar:2400 · não explorável: estado aberto, inalterado; o nome é o da própria branch e o forge-check pr relê pelo frontmatter
- A5 (recomendado) tests/test_fechar_esperar_pareceres.py:39 · estado: corrigido, o falso pula README.md e _* e confere branch como o real

## Sondas

## Detalhe dos achados
- **A3 (bloqueante da rodada anterior): corrigido** em `bin/forge-fechar:2390`. S7 e S8 refeitas param sem merge nas quatro pastas (ataque 1). Fica fora do bloco `## Achados` porque o parecer aprovado só leva linhas `recomendado`.
- **A4.** Segue sem mudança e sem caminho de ataque novo. A correção opcional continua a mesma da rodada anterior. Dono: `tech-lead`.
- **Informativa (estilo, vai ao `tech-lead`).** Em `tests/test_reval_delta.py:128`, o comentário da `test_conferencia_dois_pedidos.py` (`v048 E14.1029...`) foi parar no fim da linha nova, depois do comentário dela, e a linha `:127` ficou sem ele. Não afeta a guarda (o comentário não é lido). Esforço P.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Suíte: o CI do head está verde (run 49173224582, CI concluído com sucesso no `047a7623`, e a Catraca também). A catraca espera os pareceres.
- ci: 047a762391abd5f951dc6ee4b234731558ff8814 verde

Ferramentas: leitura do delta e 8 sondas (S7, S7b, S7c, S8, S8b, S8c, S13, S14) com o harness `EsperarPareceres` contra o head. O harness rodou junto os 21 testes do arquivo, todos OK. Também rodei `tests/test_reval_delta.py` local. Sem varredura de segredo nem de dependência: o delta não traz segredo, dependência nem workflow. `gitleaks`, `semgrep`, `zizmor` e `actionlint` não estão no PATH.
