---
tipo: qa
contrato: 1
pedido: release-0.51.2
branch: melhoria/release-0.51.2
commit: 3848fcd47ddd9d77d27cee323af2fcb2f5082186
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-29
---
# QA: release-0.51.2 (a leva contra a main)

Julga o conjunto de `origin/main..3848fcd47ddd9d77d27cee323af2fcb2f5082186` (PR 1970, 23 PRs). Cada PR já tem parecer próprio; aqui não se rejulga um a um.

**Veredito: aprovado.** Nada encontrado que quebre quem atualiza da 0.51.1 ou que perca dado. Um achado recomendado, de aviso a quem atualiza.

- ci: 3848fcd47ddd9d77d27cee323af2fcb2f5082186 verde

CI lido por `gh pr checks 1970` (run 52567294702): as dez partes da suíte, instalação, mutação, teto de pulados e catraca verdes; pendente só `bateria (espera parecer)`. Suíte e mutação não rodaram localmente (ordem do brief: máquina carregada). Sem teste novo neste PR, sem vermelho antes do verde nem mutante a conferir.

afrouxamento real: não. A marca só mexe em versão e CHANGELOG (da develop `345520248` ao head: os dois `plugin.json`, o `CHANGELOG.md` e os 23 fragmentos). A leva não muda `docs/regras`, `tests/config.json`, `.github`, `.githooks` nem a catraca, nenhuma exceção foi declarada, e os pareceres dos PRs que respondem a essa linha dizem não. O que a catraca acusa contra a main (rodada neste head, rc 1, 9 violações `R-CONFORMIDADE`) é o da tabela; o rótulo do dono é pedido na promoção.

Regras afrouxadas na versão: nenhuma.

| Regra | O que a catraca acusa | PR | Afrouxa? |
|---|---|---|---|
| `R-CONFORMIDADE` | `bin/forge-check` | #1928, #1951, #1962 | não |
| `R-CONFORMIDADE` | `bin/forge-mutante` | #1950 | não |
| `R-CONFORMIDADE` | `bin/forge_pareceres.py` | #1920 | não |
| `R-CONFORMIDADE` | `hooks/conformidade.py` | #1931, #1948 | não |
| `R-CONFORMIDADE` | `hooks/parecer.py` | #1923 | não; o atalho ficou mais restrito |
| `R-CONFORMIDADE` | valor esperado em `tests/test_pq_entrega_do_head.py` (2) e `tests/test_pre_envio_brief.py` (1) | #1962 | não; li o diff: a asserção acompanha o comando e a linha novos |
| `R-CONFORMIDADE` | valor esperado em `tests/test_testes_tocados.py` (1) | #1963 | não; li o diff: a lista esperada ganhou dois módulos e não perdeu nenhum |

## Achados

- A1 (recomendado) bin/forge-copia:2190 · No sandbox, sem a trava da limpeza já criada, o limpar sai 2 e mantém a cópia; a 0.51.1 apagava. Nada se perde e a mensagem diz a saída (rodar uma vez fora do sandbox), mas nem o "Para quem atualiza" nem o CHANGELOG avisam.

## Severidade do achado
Baixa: afeta só a primeira limpeza de quem nunca rodou `varrer --apagar` nem `deps --selar` fora do sandbox, com contorno de um comando. Vira cartão (`R-QA`).

## Critério → teste → resultado
| Critério (E2.2) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 projeto novo | CT-01 | projeto vazio, sem `package.json` | passou |
| CA-2 atualização da 0.51.1 | CT-02 | projeto criado na versão anterior | passou, pelas funções |
| CA-3 volta à 0.51.1 | CT-03 | atualização já mesclada; sobra da limpeza nova lida pela versão antiga | passou, pelas funções |
| CA-4 limpeza das cópias junta | CT-04 | trabalho não enviado, trava ocupada, sobra interrompida, base em uso | passou; ver A1 |
| CA-5 como os 23 PRs se juntam | CT-05 | lista do corpo; recusa nova em comando de rotina | passou |
| CA-6 falta algo para quem atualiza | CT-06 | `n/a` | nada que quebre; A1 |
| CA-7 afrouxamento | CT-07 | `n/a` | passou |

## Cenários e resultado real
Ensaios em pastas descartáveis, com `HOME`, configuração do Claude, pasta de estado e origins próprios (o do Forge servido em loopback); nada na instalação em uso nem em projeto real.

- **CT-01.** `forge-init` da 0.51.1 criou 39 arquivos e ligou os hooks; o envio da develop passou pelo pre-push, o direto à main foi barrado, e `forge-check docs` saiu ok. O `forge-init` não mudou nesta leva.
- **CT-02.** Claude Code 2.1.358 instalou a 0.51.1 pela tag; com a entrada do marketplace descartável apontada para `v0.51.2` (tag criada só no origin do ensaio), `trocar_marketplace` subiu o plugin. `forge-upgrade --simular` não gravou; o real criou `forge/upgrade-0.51.2` com um commit, só `.forge/versao`, `docs` ok e envio aceito. Sem migração nova.
  - O projeto existente segue com o `docs/security/_modelo.md` dele: a atualização não copia o modelo novo do #1937.
- **CT-03.** Troca para baixo e `voltar_projeto` da 0.51.1, sobre a atualização mesclada: branch `forge/voltar-0.51.2`, `.forge/versao` 0.51.1, `docs` ok e `doutor.py` rc 0.
- **CT-04.** Ambiente dos testes do fechamento, com `gh` falso, e roteiro meu:
  - `forge-fechar --limpar` apagou o clone mesclado, um clone antigo limpo e um arquivo solto antigo; manteve, com o motivo e o comando de leitura, o clone com conteúdo só no reflog (novo e antigo) e o de pasta de trabalho em outro lugar. `.lixo/` vazio ao fim.
  - `varrer --seco` (head) e `limpar --seco` (head e 0.51.1) também mantêm o clone antigo com commit só no reflog: o que o fechamento segura a limpeza geral não leva.
  - Sobra interrompida no `.lixo/` com arquivo não salvo: `varrer --apagar` do head e o da 0.51.1 a devolveram ao nome, sem apagar.
  - `limpar`: `--seco` diz que sairia; com a pasta de estado que não abre, sai 2; com a trava exclusiva tomada, sai 2; livre, apaga, e o `.lixo/` fica vazio.
  - `dependentes` achou a cópia que usa a base, também a parada no `.lixo/`. O `base --desligar` de ponta a ponta recusa no sandbox e não foi forçado.
- **CT-05.** 23 merges de PR na história contra os 23 do corpo. Do `hooks/conformidade.py` (dois PRs), 26 comandos de rotina e de guarda deram a mesma decisão na 0.51.1 e no head: nenhuma recusa nova entre eles.
- **CT-06.** O corpo traz "Para quem atualiza", com as mudanças de comportamento do `limpar`, do `base --desligar` e do `forge-fechar --limpar`; falta a do A1.
- **CT-07.** Catraca rodada no head; tabela acima. Os 69 arquivos de parecer somados pela leva estão `aprovado`.

Acessibilidade: não se aplica (sem interface).

## O que não foi verificado
- `forge atualizar` e `forge voltar-versao` de ponta a ponta (recusam rodar de dentro do Claude Code). Ensaiadas as funções que eles chamam; o ponto de retorno foi montado pelo roteiro com `criar_ponto`.
- `forge-fechar --limpar` e `varrer --apagar` ao mesmo tempo (a corrida); fica com os testes do CI.
- `base --atualizar` e `--desligar`, que só rodam fora do sandbox, e `varrer --enviadas` e `--entregues`.
- Sessão real do Claude Code com os hooks carregados; placar de mutação e bench da versão.
