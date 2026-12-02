---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-grupo-b-movimento-proximo
commit: 7e686a1f87ea44f78764810469510399c4960c0b
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-02
---
# Review de segurança: v048, grupo B (PR 1136; volta 2, E14.1457)

Volta por delta. Rodada anterior (aprovada no `af72ae81`, achado A1 recomendado) fica no git. Delta lido: `forge-check parecer delta` de `af72ae81..7e686a1f`; no domínio, `bin/forge-check`, `docs/regras/R-DECISAO.md`, `skills/kanban-scrum/SKILL.md` e `skills/kanban-scrum/movimento.md`; fora dele (lidos para conferir), `tests/test_proximo.py`, `tests/test_sobreposicao_quadro.py` e os dois JSON de mutantes.

- ci: 7e686a1f87ea44f78764810469510399c4960c0b verde (CI run 46949826212: 18 verdes, 5 pulados; Catraca run 46949826310: 2 verdes; Obsoletas run 46949825746 verde; headSha conferido em cada run).

Gatilhos: controle do Forge (forge-check que decide o que vai ao dono), afrouxamento de regra por ordem do dono (28/11 21:44, item 4), escrita em arquivo de controle (KANBAN.md, docs/kanban/historico.md).

## Estado dos achados anteriores
- A1 (recomendado): resolvido. `docs/regras/R-DECISAO.md:38` agora põe `dono: <main|custo|trava|escopo>` no formato da Obs e diz que decisão, rótulo e aceite levam `trava`; `skills/kanban-scrum/SKILL.md:39` e `skills/kanban-scrum/movimento.md:13` repetem a marca, com `dono: main` para o PR à main e `dono: trava` para aceite de risco e rótulo afrouxa-regra. O invariante "um comando, um efeito" segue na linha do painel (`test_painel_do_dono_mantem_um_comando_um_efeito` e `RegrasInviolaveis.test_trechos_obrigatorios`, rodados aqui).

## Conferências do delta sem achado
- `cartoes_do_painel` (`bin/forge-check:9353`) lê a classe só da Obs (`cartao[-1]`). O `quadro_do_texto` (`bin/forge-check:5617`) só aceita linha com `len(COLUNAS)` células, então a última é sempre a Obs e a lista nunca é vazia. A marca no título deixa de levar ao dono. A mudança é coerente com o formato agora documentado, e os controles duros continuam (aceites só do usuário em `hooks/conformidade.json`, catraca do rótulo, proteção da main). Teste: `test_classe_fora_da_obs_nao_vale`.
- A recusa do ID repetido (`bin/forge-check:6098`) passa a contar linhas, e não seções. As seções vão sem repetição por `dict.fromkeys` e seguem por `nome_seguro`, e a recusa continua antes de qualquer escrita. Teste: `test_id_repetido_na_mesma_secao_nomeia_a_secao_uma_vez`.
- Rodados aqui: `ProximoSoDoDono`, `MovimentoVarios`, `MovimentoMoveALinha`, `RegrasEmTexto` e `RegrasInviolaveis.test_trechos_obrigatorios`, 35 testes OK. A suíte inteira vale pelo CI do head.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Revisão estática do delta. Varredura de segredo e de workflow não se aplica, porque o delta não toca workflow, dependência nem credencial.
