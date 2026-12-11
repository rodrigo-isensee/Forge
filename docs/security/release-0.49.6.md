---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.49.6
branch: melhoria/v049-release-0496
commit: b0f4d6788bb029ca854ded07a7502ba127269d91
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-10
---
# Review de segurança: release-0.49.6 (E2.4)

Escopo: a leva da 0.49.6 inteira contra a main, `origin/main` (`ae6b35a5`) .. `b0f4d678` (branch da marca, PR 1395). De `197317d1` (a marca) a `b0f4d678` só entram os 3 pareceres da marca (`docs/qa`, `docs/reviews`, `docs/security`), sem código. Não é review novo de cada item: confere a leva como um todo e o que nenhum portão de item vê sozinho.

- ci: b0f4d6788bb029ca854ded07a7502ba127269d91 verde

Gatilhos: bin/forge-copia (lista da config da cópia), hooks/_comum.py (prazo do vigia dos hooks), hooks/salvar.py, hooks/pesado.py, bin/forge-check, bin/forge-abrir-pr, bin/forge-vigiar-ci, bin/forge-mutante, bin/forge-testes, scripts/abrir-pedido-release.py

## Conferência da leva
- Diff `origin/main..b0f4d678`: 141 arquivos (5606 inserções, 200 remoções). Fora de `docs/`, `tests/` e `changelog.d/`, só os 10 do gatilho, `plugin.json` (dois), `CHANGELOG.md` e 3 skills de texto (`esperar-estado`, `qa-testing/comandos.md`). Na primeira linha da leva, 20 merges de PR, a marca `197317d1` e os 3 commits de parecer dela; nenhum commit solto. Nada em `.github/`, `.githooks/` nem `hooks/hooks.json`.
- Pareceres de segurança dos itens: 21 em `docs/security/v049-*.md` no diff (os 20 itens e a marca), todos `parecer: aprovado`, nenhuma linha `(bloqueante)`. Nenhum aceite em `docs/security/aceites/` nem risco aceito na leva.
- Controles tocados, lidos no diff contra a main: todos ficam iguais ou mais fechados.
  - `bin/forge-copia:533`: `core.hookspath` só com o valor exato `.githooks`, um só; o varrer segue com `core.hooksPath=/dev/null` em todo git (`bin/forge-copia:88`), então o valor aceito não roda nada (afrouxamento A7 aceito pelo dono em 10/12 17:16).
  - `hooks/salvar.py:62`: os pares de `FIXAS` são chave e valor exatos, sem prefixo; nenhuma chave que roda código entra.
  - `hooks/_comum.py:3083`: o rearme do prazo só sobe até o teto já existente (`teto_do_prazo`), uma vez; vencido, segue o `prazo_vencido` de antes (falha fechada).
  - `bin/forge-abrir-pr:113` e `bin/forge-vigiar-ci:167` e `:218`: o `merge=union` da branch não esconde conflito, e o vigia não dá verde a PR em conflito nem sem `MERGEABLE`.
  - `bin/forge-check:2310` (estrito na branch de trabalho) e `:10484` (pasta de desenho que é link para fora é pulada; leitura só de arquivo regular): mais recusa, nenhuma liberação.
  - `hooks/pesado.py:476`: o `--rodada` muda só a fila de recurso (R-TETO), não autorização.
  - `bin/forge-mutante:301`: SIGTERM e SIGHUP apagam as cópias e fecham o log com `rc=`; o rc da leva com vários pedidos é o pior deles.
- Segredos: as linhas adicionadas do diff passaram por busca de formatos de token e chave privada e de chamada de rede, `shell=True`, `os.system`, `eval`, `exec` e `pickle` em `bin/`, `hooks/`, `scripts/` e `tests/`: 0 ocorrências de código (só literais de caminho em teste).
- Interação entre itens: os arquivos tocados por mais de um item (`bin/forge-copia`, `bin/forge-testes`, `bin/forge-mutante`, `hooks/pesado.py`) estão na marca, cujo CI rodou a bateria inteira sobre a soma.
- CI de `b0f4d678` (`gh pr view 1395`): suíte 1 a 10, bateria, catraca, instalação e teto de pulados em `SUCCESS`; os `SKIPPED` são só os jobs de push na develop e a cobertura informativa; nenhum `FAILURE`.

## Achados
- A1 (recomendado) tests/config.json:786 · O A1 (recomendado) do parecer do item 1393 (docs/security/v049-agente-preso-texto.md) chegou à develop aberto, sem correção nem `não explorável:`: o invariante de skills/qa-testing/comandos.md não cobre "nunca pelo texto". Some a frase à lista.

## Detalhe dos achados
**A1.** Evidência: `tests/config.json:786` lista só "o laço casa consigo e nunca sai" e "Toda espera em primeiro plano tem teto de 170 s"; a frase de encerramento está em `skills/qa-testing/comandos.md:25`. Caminho: uma edição futura apaga a frase e a suíte segue verde; um agente volta a encerrar processo pelo texto do comando e derruba o teste de outro agente. Severidade baixa (disponibilidade de trabalho local, sem segredo, branch nem permissão). Correção mínima: acrescentar `"nunca pelo texto"` à lista de `skills/qa-testing/comandos.md` em `tests/config.json:786`. Esforço P. Dono: `qa-engineer` (autor do item). Pela leva: é recomendação herdada de um item, não defeito novo; vai como cartão, fora desta marca, que só junta pareceres.

## Riscos aceitos e ferramentas
Sem risco aceito. Ferramentas: git, gh (leitura) e busca de padrões nas linhas adicionadas. `gitleaks`, `osv-scanner`, `semgrep`, `zizmor`, `actionlint` e `trivy` não estão no PATH (lacuna; a varredura de cada item ficou no portão dele e no CI). Sem dependência nova nem workflow tocado.

## Parecer
Aprovado: a leva de 20 itens e a marca chega à main com parecer de segurança aprovado em cada item, sem bloqueante aberto, sem workflow nem permissão nova no CI, sem segredo nas linhas adicionadas, e com os controles tocados iguais ou mais fechados.
