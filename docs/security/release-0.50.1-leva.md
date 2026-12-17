---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.50.1
branch: melhoria/v049-release-0.50.1b
commit: f87345ca8ecd9fedd55f269195fbb53aabf95e80
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-16
---
# Review de segurança: release-0.50.1 (E2.4, leva contra a main)

A leva vai de `origin/main` (9efc09eb, a 0.50.0) até bf60c81c, a junção da marca do PR 1565. Pela primeira linha (`git log --first-parent`), são 17 merges: o #1549 (pareceres da 0.50.0, só documentos), os 15 PRs da tabela do corpo do PR 1565 e a marca. O diff tem 114 arquivos. Um parecer só para a leva inteira.

Gatilhos: controle de portão (`bin/forge-check`: selo do brief no repositório do brief, `Repositório:` e cópia do parecer, `brief gerar` pelo repositório de código do pedido, forma `raiz`; `scripts/promover-homolog.py`), hook (`hooks/segundo_plano.py`, fora do `hooks.json`), escrita fora da cópia (`scripts/jarvis` com a base de objetos na abertura), configuração do usuário (`bin/forge-atualizar` lê `extraKnownMarketplaces`), regras afrouxadas rotuladas (tabela do PR 1565).

- ci: bf60c81c902c694ce732865b1177c99c3a973f0c verde (push na develop, run 49900342803, CI success). O commit do parecer é f87345ca, a ponta da branch dos pareceres (PR 1567) antes dos pareceres de E2: `forge-check delta --parecer docs/security/release-0.50.1-leva.md f87345ca` dá `delta: nenhum` desde bf60c81c. A suíte inteira fica para o CI do PR 1567, e este parecer não afirma esse CI.

## O que li
- Os pareceres de segurança da leva estão todos em `aprovado`: os 13 dos PRs, o `docs/security/v049.md` e o da marca (`docs/security/release-0.50.1.md`). Nenhum bloqueante ficou aberto. Os três `recomendado` abertos começam por `não explorável:` e seguem em cartão: v049-atualizar-extra-marketplaces A1, v049-copia-atalho-base A2 e v049-selar-repositorio A8.
- `bin/forge-check:11390` (PR 1558): a forma `raiz` agora exige `/` ou `~` no início. Assim, um `-` inicial não chega ao git como opção, e a regra aperta. `bin/forge-check:11432-11450` (`repositorio_do_brief`): falha fechada. Linhas `Repositório:` divergentes, um caminho que `repositorio_do_codigo` recusa ou um `git -C` no corpo sem a linha canônica (ou noutro repositório) geram um motivo e nunca caem nos shas da raiz. `copia_fora_do_sha` e `molde_da_copia_do_parecer` (`:12350-12382`) casam a linha da cópia inteira contra o molde gerado, com a raiz na forma fechada e sem `..`. Nenhum token é extraído da linha.
- `bin/forge-check:12093-12097` (PR 1550): sem `--codigo-em`, o `brief gerar` lê a linha `Repositório de código:` do pedido (`repo_de_codigo`). O valor passa pela mesma validação de `repositorio_do_codigo`: absoluto, na forma de shell, topo de um git cujo `.git` comum não é o de controle. A recusa sai antes de gerar. `mesmo_repositorio` não empata quando o git falha numa das duas pastas.
- `bin/forge-check:11978-11980` (PR 1547): a linha do scratchpad só sai quando `interpolacao_segura` aceita o nome da pasta (G-5).
- `scripts/promover-homolog.py:98-114` (PR 1540): o contrato 0 só sai da conta com o frontmatter limpo, lido cru (o CR solto chega à conferência). É um aperto.
- `hooks/segundo_plano.py:29,72-108` (PR 1557): o término só conta pelo campo do Claude Code (`origin.kind` ou `attachment.commandMode` igual a `task-notification`), numa linha de sidechain, com status de fim. Texto de saída de ferramenta não termina nada. O hook não está no `hooks.json` (`grep -c segundo_plano hooks/hooks.json`: 0) e falha aberto de propósito, como o desenho manda. Rodei `tests.test_hook_segundo_plano`, que inclui `test_so_o_campo_do_claude_code_termina` e `test_status_que_nao_e_fim_recusa`.
- `scripts/jarvis:61-91` (PR 1556): a `forge-copia base --atualizar` roda só a partir do plugin (nunca de um work tree), por `python3 -I`, com teto de 120 s e `umask 077` no estado e no registro. O nome do registro é saneado, e `FORGE_BASE` só aceita 0 ou 1. `bin/forge-copia:605` mascara o `usuario:senha@` da URL na recusa, que vai ao registro. O shellcheck passou limpo em `scripts/jarvis`.
- `bin/forge-atualizar:111-150,382-385` (PR 1562): só lê o settings do usuário e os gerenciados, e para antes de qualquer mudança. A fonte declarada vai só ao terminal de quem roda (o hook recusa ao agente a ação real de `forge atualizar`). Fica o A1 não explorável do parecer do PR.
- `scripts/varredura-divida.py`, os textos de `agents/` e `skills/`: o teste de negócio (PR 1560) preserva a exceção de segurança. `skills/kanban-scrum/SKILL.md:78` diz que achado com caminho de ataque segue `R-SEGURANCA` e não vira `(negocio)`. O `agents/security-engineer.md` repete a exceção; os outros três agentes remetem à skill.
- Rodei `tests.test_hook_segundo_plano`, `tests.test_selo_repositorio`, `tests.test_jarvis_base_abertura` e `tests.test_forge_atualizar_extra_marketplaces`: 106 testes OK. Nenhum arquivo foi apagado em relação à main. `tests/config.json`, `docs/regras/`, `hooks/hooks.json` e `.github/workflows/` ficaram intocados.
- Segredos: varri as linhas acrescentadas da leva pelas formas de token de forja, chave de nuvem, chave privada e token de chat. Nenhuma ocorrência.

## Regras afrouxadas (tabela do corpo do PR 1565)
- Rótulos lidos com `gh pr view` nos 17 merges da faixa: têm `afrouxa-regra` exatamente #1558, #1550, #1547, #1552 e #1561, os cinco da tabela. A tabela não esconde nenhum.
- #1558 (`bin/forge-check`, `bin/forge-testes`): confirmo que não há afrouxamento real. O selo ganha falhas fechadas novas e a forma `raiz` aperta. O `forge-testes` só acrescenta módulos ao mapa.
- #1550 (`bin/forge-check`, `bin/forge-testes`): confirmo. Sem a opção, o repositório de código vem do pedido, com a mesma validação da opção. Nenhuma guarda sai.
- #1547 (`bin/forge-check`, `bin/forge-testes`): confirmo. É só uma linha nova no `## Ler`, depois da conferência G-5.
- #1552 (`tests/test_cobertura_por_operando.py`): confirmo. Saem só os dois tetos de relógio (`assertLess(..., 20)`), e a contagem de chamadas segue. Não há caminho de ataque.
- #1561 (`docs/avaliacoes/auditoria-testes-2611-remocoes.md`): confirmo. É um documento, e nenhum teste foi removido.
- A observação do parecer da marca sobre a coluna "Arquivo de controle tocado" (#1558 também toca `skills/checagem-do-brief/por-tema.md` e testes) fica para a tabela do PR homolog -> main (E3.2). Não é achado.

## Riscos aceitos e ferramentas
Não há risco aceito novo. Os cinco rótulos são pedidos da catraca sem afrouxamento real, e o PR `homolog` -> `main` os leva na tabela. Ferramentas usadas: git, gh (leitura), shellcheck e os testes citados. Faltam no PATH a ferramenta de segredos, a de dependências, o SAST e os linters de workflow; é uma lacuna, que os passos do CI cobrem.

## Parecer
Aprovado: a leva não abre caminho de ataque novo até o merge e não afrouxa portão além do que o PR 1565 declara.
