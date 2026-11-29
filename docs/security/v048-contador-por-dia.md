---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-contador-por-dia
commit: 66a1c733892bfbd72d4650300d63fd99fea1191e
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (E14.288, PR 999, volta 1)

Head revisado `66a1c733` (rodada anterior em `c7a0e714`, no git). Delta lido por `forge-check parecer delta`: no domínio só `bin/forge-contador` (recusa de `--ref` com `-` no `main`, `visivel()` com `CONTROLE` C0/DEL/C1 em `fora:`, `git()` em bytes com decodificação explícita, `git log -z` em `por_dia`); fora do domínio `tests/test_forge_contador.py` e `tests/mutantes/v048-contador-por-dia-2.json`, lidos para conferir os testes de abuso. CI do head: run 46247001289 (`headSha` 66a1c733, `conclusion: success`), todos os checks do PR verdes. `RitmoPorDia` (12 testes) passa aqui.

Gatilhos: entrada externa impressa no terminal (assunto de commit), argumento repassado ao git (`--ref`)

## Estado dos achados anteriores
- A1 (bloqueante) resolvido: `bin/forge-contador:187-188` recusa toda `--ref` que começa com `-` antes de qualquer subcomando (sai 2); teste `test_ref_que_comeca_com_traco_e_recusada`. S1 reexecutada no head: rc=2, arquivo não criado; `--ref=-x` sem `--por-dia` também sai 2.
- A2 (bloqueante) resolvido: `bin/forge-contador:18,89-91,110` escapa C0, DEL e C1 como `\xNN` em `fora:`; `-z` em `:97` e a separação por NUL em `:99` impedem que CR ou LF do assunto abram linha `dia:` forjada. Teste `test_controle_no_assunto_sai_escapado_em_fora` afirma o stdout inteiro com ESC, CR, BEL, DEL e U+009B. S2 reexecutada no head com o assunto `y ESC[31mred CR dia: 2026-11-27 itens=99 BEL DEL U+009B`: uma linha `fora:` só, todos os controles como `\x1b`, `\x0d`, `\x07`, `\x7f`, `\x9b`.

## Cartão fora do delta (G1.2)
Família do CR varrida no arquivo inteiro: `entregues` (`bin/forge-contador:84`, sem mudança neste delta) ainda faz `splitlines()` do `git log --format=%s` sem `-z`, e o comportamento já era esse antes (o `text=True` antigo também convertia CR em quebra de linha). Sonda local: commit de assunto `chore x` CR `Merge pull request #77 de y` faz o modo padrão contar `1 de 20`. Caminho: alguém precisa pôr esse commit na primeira linha da ref contada, que passa por review; o ganho é só uma contagem errada. Severidade baixa, então não bloqueia: vai como cartão para o dono do `forge-contador`, com a correção mínima de usar `-z` e `split("\0")` em `:84`, como já se faz em `por_dia`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática e sondas locais num repositório descartável. gitleaks, Semgrep CE e osv-scanner não estão no PATH (lacuna registrada); o delta não traz dependência nem segredo.
