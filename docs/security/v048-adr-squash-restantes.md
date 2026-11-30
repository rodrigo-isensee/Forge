---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-adr-squash-restantes
commit: 2e966c196b4da62eafacef53b0d8947ef143fe6e
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (E14.460, PR 1021, 1ª rodada, ADR-SQUASH-RESTANTES da E14.447)

- ci: 2e966c196b4da62eafacef53b0d8947ef143fe6e verde

Base 1e2ac34505f7679905c3bcd92c5c69095bc10f79, head 2e966c19 (1 commit: notas datadas em docs, fragmento de changelog e um teste). CI lido por `gh run view 46282792548` (`headSha` igual ao Revisar-sha, `completed`, `success`); `gh pr checks 1021` rc 0. O head atual da branch (0eae083d) só acrescenta `docs/reviews/v048-adr-squash-restantes.md` sobre o Revisar-sha.

## Gatilhos
Gatilhos: texto de governança do fluxo de branches e do método de merge (`R-FLUXO`, `R-MAIN`), exceção por rótulo do dono na catraca (S-16 da ADR 0008).

## O que foi conferido
- Nenhuma das quatro notas autoriza squash, rebase ou junção sem o head conferido: todas remetem o método a `R-FLUXO` pelo ID e à nota de 29/11 da ADR 0012 (merge commit preso ao head, `--match-head-commit`), que bate com `docs/regras/R-FLUXO.md:18` e `bin/forge-fechar:17` e `:224`. A `main` não é tocada; segue só do dono (`R-MAIN`).
- ADR 0008 (`docs/adr/0008-governanca-de-contribuicoes.md:100`): a frase de que a cobertura do rótulo (S-16) passa a alcançar a promoção `develop` → `homolog` não cria exceção nova nem afrouxa condição: descreve o efeito do merge commit sobre a condição já existente na linha 48 (head rotulado pelo dono, ancestral do merge, mesmo blob e modo; dono só da base). O rótulo segue exclusivo do dono; nada muda em código da catraca.
- ADR 0019 (`docs/adr/0019-parecer-como-status.md:99`): troca a leitura do "commit de squash" pelo merge commit do `forge-fechar`, com as linhas `Parecer:` no corpo, o que bate com `bin/forge-fechar:1953-1963`. Os critérios de reversão (status forjado aceito, parecer perdido) não mudam.
- `docs/governanca.md:28` e `docs/melhoria-continua.md:10`: restringem o limite do squash aos itens antigos, só métrica; sem efeito em controle.
- Teste `NotaSquashNaDevelop` rodado à mão no Revisar-sha: 1 teste, OK. Não há teste de abuso novo: a mudança não toca guarda nem hook.
- Sem segredo, URL, credencial nem dado pessoal no diff (lido à mão).

## Achados

## Sondas

## Detalhe dos achados
Sem achados.

## Riscos aceitos e ferramentas
Sem riscos aceitos. Ferramentas: leitura do diff, `gh` (CI), a suíte do teste novo. Lacuna: o varredor de segredos não está no PATH desta estação; a varredura foi a leitura manual do diff (6 arquivos, 28 linhas).
