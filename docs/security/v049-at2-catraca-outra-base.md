---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-at2-catraca-outra-base
commit: 7a751adf408dff41346352dded0651b8768cc116
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-17
---
# Review de segurança: v049, PR 1573 (E1.2703, revalidação da volta 2, cartão AT2-CATRACA-OUTRA-BASE)

Revalidação por delta (`R-REVIEW`). Li só o que `forge-check parecer delta` devolveu: o intervalo `5999cc34..7a751adf`. No domínio estão `bin/forge-fechar:381-391` (`uri_enc`) e `:1290-1300` (o filtro das rodadas pela branch e a lista dos PRs por branch), mais os testes `tests/test_fechar.py:138-154` (falso) e `tests/test_fechar_checks_do_head.py:171-277`. Fora do domínio ficaram o fragmento de changelog, a spec de mutantes e `tests/test_forge_fechar.py`.

Gatilhos: controles do Forge (o leitor dos checks exigidos antes do merge na develop), CI e workflow (leitura das rodadas e dos PRs por API)

Afrouxamento real: não. As duas mudanças só estreitam o que conta como prova; leitura que falha continua parando (`bin/forge-fechar:1292`, `:1299`).

## Resultado
- **A1 do parecer anterior: resolvido.** A correção é a que propus, nas duas partes. (1) A rodada só conta se `head_branch` é a branch do PR (`bin/forge-fechar:1291`), então a rodada de outra branch com o sha copiado não prova nada (`tests/test_fechar_checks_do_head.py:241`). (2) `outros` vem agora de `pulls?head={owner}:<ref>&state=all` (`:1298`) e recusa qualquer outro número com o mesmo `head.sha`, em qualquer estado (`:1300`). O 2.º PR fechado sem merge do CA2 agora recusa (`tests/test_fechar_checks_do_head.py:223`), e o PR velho da branch com outro sha não recusa (`:262`). O conjunto fecha: só contam rodadas desta branch e deste repositório (`head_repository.id`), e todo PR da branch, aberto, fechado ou mesclado, está na lista. A S4 e a S5 mostram que a plataforma troca o `{owner}` dentro da query e decodifica o nome codificado. A S3 do parecer anterior mostra o PR fechado na lista.
- **Codificação do nome (pedido do brief):** o nome passa por `git check-ref-format --branch` (`:316`), que ainda deixa passar `"`, `$`, `&`, `#`, `%`, `'`, `+` e não ASCII. O `uri_enc` deixa só `[A-Za-z0-9._~-]` e `%XX`, então nada quebra o texto do `--jq` nem a query (`&`, `#` e `+` saem codificados). A volta de `%2F` para `/` não confunde um `%2F` literal no nome, que vira `%252F`. A S6 mostra que o `uri_enc` sai igual ao `@uri` do gojq do `gh` em nomes hostis. Se algum dia divergirem, a rodada não casa e a leitura falha fechada.
- **Falso fiel à plataforma (A2 do QA):** agora `commits/<sha>/pulls` tira o fechado sem merge (`tests/test_fechar.py:145`), e a lista por branch o traz (`:147-154`). O teste em `tests/test_fechar_checks_do_head.py:230` prende isso.
- **Fora do delta, sem achado:** troca de base do próprio PR sem push novo. A rodada velha (base z) passaria no `any(...)`, porque o `pull_requests[]` é recalculado na leitura. Mas `.github/workflows/catraca.yml:8` reage a `edited` e cria rodada nova contra a base nova. O julgamento pega a execução de id maior (`bin/forge-fechar:1313`).
- Suíte: o CI do head `7a751adf` (runs 50200908023 e 50200907994, os dois com `head_sha` conferido) está todo verde, com a instalação e a mutação da spec do diff. Só `bateria (espera parecer)` aguarda. Localmente rodei `tests/test_fechar_checks_do_head.py`: 31 testes OK.

## Sondas
- S4 · gh api 'repos/{owner}/{repo}/pulls?head={owner}:melhoria/v049-repo-codigo-brief&state=all&per_page=100' · espera: #1546 closed 7771d4e6 · obtido: #1546 closed 7771d4e6 (o `{owner}` da query é trocado; sem a troca, `%7Bowner%7D` devolve 0)
- S5 · gh api 'repos/{owner}/{repo}/pulls?head={owner}:%6Delhoria%2Fv049-repo-codigo-brief&state=all&per_page=100' · espera: #1546 · obtido: #1546 closed 7771d4e6
- S6 · `@uri` do `gh api --jq` e `uri_enc` sobre um nome com aspas, `$&=`, não ASCII, `/+#%'!*()~._-` · espera: iguais · obtido: iguais

## Riscos aceitos e ferramentas
Nenhum risco aceito. As leituras na API foram só de leitura (lista de PRs, rodadas e o repositório), sem abrir PR nem disparar rodada. Faltam no PATH, e não instalei nada: `actionlint`, `zizmor` e `gitleaks`. O delta não toca workflow nem segredo.
