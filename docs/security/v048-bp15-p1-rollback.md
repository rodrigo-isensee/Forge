---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-bp15-p1-rollback
commit: 21ba4856e1e4a93b8e55fdfa797c3206ac65262b
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048 (PR 1111, BP15 P1, E14.1131)

Diff lido: `37048f5a...21ba4856` (modelo `templates/projeto/docs/devops/rollback.passos` e `rollback.md`, comentário do modelo de PR, uma linha em cada skill `ci-cd` e `observabilidade-incidentes`, mapa do `bin/forge-testes`, teste novo e fragmento de changelog). O `scripts/pos-release` não muda neste PR; as garantias dele são as já revisadas no pós-release.

- ci: 21ba4856e1e4a93b8e55fdfa797c3206ac65262b verde

Gatilhos: modelo copiado para N projetos que roda comandos num alvo de produção (rollback por `scripts/pos-release real`).

## Achados

## Sondas

## Detalhe dos achados
Sem achado. O que foi conferido:

- **Nada destrutivo do jeito que vem:** todas as linhas de chave do modelo estão comentadas (`templates/projeto/docs/devops/rollback.passos:4-14`); o script recusa antes do primeiro comando. Sonda local, com o alvo inventado de produção do próprio exemplo: `ALVO_ROLLBACK=https://host-real/producao bash <cópia de templates/projeto/scripts/pos-release> real templates/projeto/docs/devops/rollback.passos` deu `pos-release: RECUSADO · alvo-variavel ausente ou inválida ... · nenhum comando rodou` e `rc=2`. O teste novo prova o mesmo em ensaio (`tests/test_modelo_rollback.py:60-63`) e rodou verde localmente (4 testes, OK).
- **Modo real:** não há confirmação interativa; a trava é a do script existente: modo obrigatório sem padrão (`templates/projeto/scripts/pos-release:20-24`), alvo explícito sem reserva (`:53-54`), recusa do valor padrão (`:58-60`), regra ambígua (`:69-71`) e real só em `real-aceita` (`:75`). O teste prova que o real com alvo de ensaio recusa sem rodar nada (`tests/test_modelo_rollback.py:72-76`). O exemplo usa variável própria (`ALVO_ROLLBACK`, `rollback.passos:5`), diferente da do pós-release, o que evita rodar o arquivo errado se o caminho for esquecido. Observação de operação, sem caminho de ataque (não vira achado): se o projeto usar a mesma variável nos dois arquivos, esquecer o argumento do arquivo roda os passos do pós-release; o comando do `rollback.md:11-12` traz o caminho explícito.
- **Globs do exemplo:** `ensaio-aceita` e `real-aceita` (`rollback.passos:6-7`) têm host literal e não se cruzam; o aviso de que `*` atravessa `/` fica em `pos-release.passos:8`, citado pela linha 2 do modelo.
- **Segredo e custo:** nenhum valor real, credencial ou serviço pago no diff; hosts e scripts do exemplo são inventados (`rollback.passos:4`). O alvo impresso sai mascarado pelo script (`pos-release:56`).
- **Neutralidade (`R-NEUTRO`):** sem nome de projeto, stack ou provedor; o texto fala em "artefato", "tag" e "migração de banco" de forma genérica.
- **Rollback seguro como requisito:** reimplantar o mesmo artefato da tag anterior, sem construir de novo (`rollback.md:8`, `rollback.passos:3`), e migração com volta antes do deploy (`rollback.md:8`, comentário do modelo de PR `templates/projeto/.github/pull_request_template.md:17`).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática do diff, o teste novo e uma sonda local (apagada). Faltou no ambiente a ferramenta de varredura de segredos; a busca foi manual no diff (só valores inventados).
