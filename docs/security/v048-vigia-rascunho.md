---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-vigia-rascunho
commit: bedadfcf6cb1cc846a8e5ceae046b4b6409d829f
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-03
---
# Review de segurança: v048, o vigia por comando (volta 1, E14.1542)

Revalidação por delta (`R-REVIEW`): `forge-check parecer delta docs/security/v048-vigia-rascunho.md`, intervalo 9d02425e..bedadfcf; no domínio só `bin/forge-vigia`. A rodada anterior (reprovado, A1 e A2, sonda S1) fica no git. Lido também, por ser o que o delta toca: `bin/forge_pareceres.py` (`gh` `:114`, `repositorio_do_remoto` `:126`, `pr view` sem `-R` `:272`, `api` com `{owner}/{repo}` `:161`, `:347`, `:350`).

ci: PR 1152 no head bedadfcf, todos os checks verdes (suíte 10/10, bateria, instalação, catraca, teto de pulados); só "bateria (espera parecer)" pendente, que espera este parecer. Rodei só os testes do delta: `python3 -m unittest -k c2 -k a2_toda -k b6_gh_repo tests.test_forge_vigia`, 6 testes OK.

## Gatilhos
Gatilhos: controle que escreve no GitHub com o token do time (`gh pr ready --undo`), entrada não confiável do GitHub lida e relatada a um modelo.

## Resumo
As duas lacunas da volta anterior estão fechadas e o delta não abre caminho novo. A escrita segue única, com `argv` fixo e agora com `-R` do `origin`.

## Achados

## Sondas

## Detalhe dos achados
Estado dos achados anteriores:
- **A1 (bloqueante), resolvido.** `bin/forge-vigia:28` sobe `TETO_PRS` a 1000, com a lista cheia ainda em Recusa (`:91-93`, fecha em erro); o fork sai depois (`do_time`), e o teto que conta para o time é o `TETO_COM_PARECER` (20). É a 2.ª correção mínima do parecer anterior. A sonda S1 virou teste e passa: `tests/test_forge_vigia.py:461` (99 forks: `rascunho pr=7`, `fim=ok`, uma escrita); a fixture da spec vira `:452` (300 PRs, 250 de fork: `fim=ok`, uma escrita, menos de 20 chamadas). Calar o vigia agora pede 1000 PRs de fork abertos, o que custa caro e fica visível. A ida ao teto de 1000 com `fim=erro` não tem teste próprio; está visível no código e não tem caminho de ataque, por isso não vira achado.
- **A2 (recomendado), resolvido.** A função `alvo` (`bin/forge-vigia:40-42`) devolve `<host>/<dono>/<repo>` do `origin`, que vai como `-R` na lista (`:91`), na releitura (`:84`) e na escrita (`:48`, onde o `GH_REPO` continua retirado). As leituras internas do `forge_pareceres` (`vigentes`, `pr view` sem `-R` em `forge_pareceres.py:272`) seguem o `GH_REPO` fixado no `origin` dentro do `try` (`:132`) e restaurado no fim (`:138-140`). As chamadas `api` de escrita do `forge_pareceres` (`:161`, `:347`) não entram no caminho do vigia. Teste: `tests/test_forge_vigia.py:468` (com `GH_REPO=outro/repo`, toda chamada mira `github.com/dono/repo` e o ambiente volta igual) e `:405` (B6).

As mitigações da rodada anterior, conferidas pelo ID, não mudam no delta. O `-R` entra como argumento fixo depois do `--json`, sem shell. O valor vem do `REMOTO.fullmatch` do `origin` e não do GitHub.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática do delta, os testes do delta e os checks do CI do PR. Ausentes no ambiente (lacuna, não instaladas): gitleaks, semgrep, zizmor, actionlint; o delta não toca workflow nem segredo.
