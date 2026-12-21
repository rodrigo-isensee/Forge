---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.50.4
branch: melhoria/release-0.50.4
commit: fe8e350867735cd1fb9b931cf467d5a1020c4568
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-20
---
# Review de segurança: release-0.50.4 (E2.4, leva contra a main)

Leva `origin/main..fe8e3508` (PR 1629, branch `melhoria/release-0.50.4`): os 23 PRs já na develop até 1d6dff5b (1602 a 1628, sem 1605, 1609, 1611 e 1615) e a marca. A marca é 07ffcc94 (versão 0.50.4 nos dois `plugin.json` e `CHANGELOG.md`), o merge 62543a0b (traz 1626 e 1627 da develop) e fe8e3508 (junta os fragmentos no `CHANGELOG.md`). `git diff 1d6dff5b fe8e3508` só toca os dois `plugin.json`, o `CHANGELOG.md` e `changelog.d/`. A marca não tem linha de código.

O diff tem 195 arquivos. Fora de `docs/`, `tests/` e `changelog.d/`, são 23. Só um arquivo sai: `tests/mutantes/worktree-orfas.json` (1603). `tests/config.json` não muda. Em `docs/regras/`, só a `R-REVIEW` muda (1618), e a mudança aperta. Nenhum arquivo de `.github/` muda.

Gatilhos: controles-do-forge (hook conformidade, hook segundo_plano no SubagentHandback, hook parecer, vigia, pre-push, `forge-check` brief e pronto), apagamento de cópia (`forge-fechar` passo 7 pelo `forge-copia limpar`, cópia sem worktree), leitura de ruleset pelo gh (`forge-vigiar-ci`), saída ao terminal (`forge-status`), regras afrouxadas.

- ci: fe8e350867735cd1fb9b931cf467d5a1020c4568 verde

No run 50694503073 do Revisar-sha, os 20 jobs de suíte (10/10), bateria, instalação, mutação, árvore e teto passaram. Os 5 pulados são os do push na develop e a cobertura informativa. Depois do Revisar-sha, a branch só recebeu os pareceres de devops, QA e review (06cd22f8, d556372d, 587250ff), sem caminho de execução.

## Achados
- A1 (recomendado) bin/forge-copia:672 · não explorável: segue da 0.50.3 (cartão C-LIMPAR-SUJEIRA-POS-RENAME). O arquivo não muda na leva. O 1603 passa a usar o limpar no passo 7 do fechar, mas só na cópia do item acabado, limpa e com tudo na origem; o risco é perda de escrita, sem atacante.
- A2 (recomendado) bin/forge-status:79 · fora do delta (G1.2): segue no cartão do parecer do 1627. O nome do pedido e a coluna do KANBAN.md saem sem sem_controle. Quem escreve esses campos já escreve no terminal do dono; não há ganho de privilégio.

## Sondas

## O que li nesta leva
- Cada um dos 23 PRs tem parecer de segurança próprio em `docs/security/v049-*.md`, `aprovado`, com `commit:` ancestral do Revisar-sha.
- Dos 23 arquivos fora de `docs/`, `tests/` e `changelog.d/`, 17 estão no Revisar-sha iguais ao `commit:` do parecer do último PR que os tocou (`git diff <commit> fe8e3508 -- <arquivo>` vazio). Os outros: os dois `plugin.json` e o `CHANGELOG.md` são da marca; `bin/forge-contador` e `bin/forge-status` vêm pelo merge 62543a0b e saem iguais aos `commit:` dos pareceres do 1626 e do 1627; `bin/forge-testes` difere do `commit:` do parecer do 1623 só pela junção com o 1622, e a diferença é só a lista de módulos de teste e o mapa (`bin/forge-testes:175-188`, `:252`, `:318`), sem caminho de execução.
- `hooks/hooks.json:35-49` (1613) liga `hooks/segundo_plano.py` no PreToolUse do SubagentHandback com `python3 -s -E` e prazo de 10 s, como os outros hooks. `.githooks/pre-push:585` (1622) só soma a guarda de link do `bin/forge_semaforo.py`, mais estrita.
- A varredura das linhas acrescentadas por forma de chave de serviço, chave privada e token literal não achou nada. Permissões e SHAs das ações não mudam, porque nenhum workflow muda.

## Afrouxamento
Afrouxamento real: sim

| PR | Regra | Rótulo | Afrouxamento real | Leitura |
|---|---|---|---|---|
| 1603 | R-CONFORMIDADE (testes do prune do fechar) | sim | sim, no comportamento | O prune automático sai e o fechar deixa de podar órfãos de outra sessão. Os testes do prune trocam pelo contrato "nunca prune", mais forte. Tira operação destrutiva e não abre caminho de ataque. |
| 1606 | R-CONFORMIDADE (destino opaco) | sim | sim, na grafia | O destino com `$` ou crase só entre aspas simples ou escapado no nível 0 passa, e o valor é o texto literal, já conferido pelas regras do caminho. Decisão do dono de 15/12 (opção A). |
| 1621 | R-CONFORMIDADE (`$?`) | sim | sim, na grafia | O `$?` só impresso por echo ou printf depois da ação deixa de ser recusado. A linha é reconferida inteira com `0` no lugar (`hooks/conformidade.py:2865`), e a sonda diferencial do parecer do PR não achou diferença de efeito. |
| 1602, 1614, 1619, 1620, 1622, 1623 | R-CONFORMIDADE e outras no título | sim | não | Só acrescentam recusa, apertam a forma (1614, 1623), mudam texto de aviso (1619, 1620) ou somam guarda de link (1622). |
| 1607 | ADR 0003 item 7 no título | não | não | A frase nova só descreve o desempate que `hooks/vigia.py` já fazia; nenhuma guarda sai. |
| 1618 | R-REVIEW | não | não (aperta) | Acrescenta que o diff que afrouxa leva o rótulo `afrouxa-regra`. |
| 1624 | R-VERIFY (cópia sem worktree) | não | não | O parecer do PR confere os hooks na cópia nas configurações da fábrica; resta o A2 dele, não explorável (`bin/forge-fechar:2055`). |

Os três com afrouxamento real têm o rótulo, e a `catraca` passou em todos. O PR 1629 não afrouxa nada.

## Detalhe dos achados
- A1, severidade baixa. Evidência, correção mínima e dono: os da 0.50.3 (`docs/security/release-0.50.3.md`, volta 1, em e51dda0a), sem mudança. Esforço P, dono `tech-lead`.
- A2, severidade baixa. Correção mínima: passar a linha montada inteira por `sem_controle`, como em `bin/forge-status:123` e `:194`. Esforço P, dono `tech-lead`, no cartão aberto pelo parecer do 1627.

## Fora do diff e anterior à leva
- Os recomendados não exploráveis dos pareceres do 1612 (`bin/forge_pronto.py:97`), do 1613 (`hooks/hooks.json:36`), do 1624 (`bin/forge-fechar:2055`) e o A2 do 1627 (`bin/forge-status:54`) seguem nos cartões de cada parecer. A leva não os piora.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: git, gh (só leitura) e a leitura dos pareceres de cada PR. A ferramenta de segredos, a de dependências, o SAST e os linters de workflow não estão no PATH. É uma lacuna, que os passos do CI cobrem (`bateria (passos)` verde no run 50694503073).
