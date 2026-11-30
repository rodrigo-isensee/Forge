---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-abrir-pr-arquivos
commit: a24b24b7d580386633e3e4317eba1d40b42c4069
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (PR 1003, E14.483, revalidação por delta)

Delta lido: `forge-check parecer delta` de `f478aec3..a24b24b7`, sem o que veio da develop; no domínio, `bin/forge-abrir-pr` (commit 5df50ece) e `bin/forge-testes` (a24b24b7, só o nome `test_forge_abrir_pr` no mapa `FORGE_CHECK`). Lidos também, fora do domínio, `tests/test_forge_abrir_pr.py` e as specs de mutante do PR. A 1ª rodada (f478aec3) fica no git.

## Gatilhos
Gatilhos: controle do Forge (guarda de escopo do PR pelo brief selado, antes do cliente do GitHub).

## Resumo
- ci: a24b24b7d580386633e3e4317eba1d40b42c4069 verde (runs 46289879253 e 46289939991 no head, `success`; suíte 1/5 a 5/5, bateria, catraca e instalação passaram).
- A1 anterior (renomeação) corrigido: `bin/forge-abrir-pr:158` usa `--no-renames`, então a origem da renomeação entra na lista. A minha sonda S1 virou teste: `test_renomeacao_acusa_a_origem_fora_da_linha_sem_gh` (rc=1, `brief: fora.py ...`, gh não chamado).
- A2 anterior (brief sem selo) corrigido: `:159-161` passa o brief pelo `selo_do_brief` do forge-check com os mesmos bytes lidos uma vez (`:137`, sem corrida entre o hash e a leitura). Brief fora de `docs/briefs/` ou mudado depois do selo vira falta `brief:` e sai 1 antes do gh (`:176-179`). Testes `test_brief_fora_de_docs_briefs_sai_1_sem_gh` e `test_brief_mudado_depois_do_selo_sai_1_sem_gh`.
- Aceitos mais estreitos (`:81-82`): parecer só `.md` direto na pasta. A sonda direta na função confirma que `docs/security/aceites/x.md` agora é falta; antes, o `startswith` aceitava a pasta de aceites do usuário. `docs/devops/run.sh`, `docs/reviews/x.py`, `docs/security/sub/x.md` e `tests/mutantes/v0480-y.json` também são faltas.
- A guarda `__main__` (`:190`) só deixa o teste importar o módulo; o comando continua com o mesmo comportamento.
- Testes: `tests.test_forge_abrir_pr` na cópia de revisão, 25 testes OK.

## Achados

## Sondas

## Detalhe dos achados
Estado dos achados anteriores: A1 (bloqueante) resolvido em 5df50ece (`bin/forge-abrir-pr:158`). A2 (recomendado) resolvido em 5df50ece (`:159-161`), pela segunda opção da correção mínima (o selo).

Observações sem caminho de ataque (não bloqueiam):
- O `selo_do_brief` acha o pedido a partir da raiz do próprio brief (`bin/forge-check:10696`). Uma árvore `<qualquer>/docs/briefs` + `<qualquer>/docs/pedidos` montada pelo autor passa no selo; o próprio teste monta a fábrica assim. Isso não dá ao autor mais do que omitir o `--brief`, que é opcional (`test_sem_brief_o_diff_nao_e_conferido`). O hook `agentes` usa o mesmo modelo de confiança. Prender a raiz ao repositório de contribuição só tem efeito quando quem chama tornar o `--brief` obrigatório.
- A spec aceita `tests/mutantes/<pedido>(-[^/]+)?\.json` (`:81`). Com o id do pedido (ex.: `v048`), isso aceita a spec de qualquer branch do mesmo pedido, não só `<pedido>-<n>`. São testes, revistos pelos portões; o assunto é do tech-lead (A2 do review dele).

## Riscos aceitos e ferramentas
Nenhum risco aceito. As ferramentas de varredura de segredos, de SAST e de workflows não estão no PATH desta estação (lacuna registrada). Fiz revisão manual, rodei o teste do PR e uma sonda direta em `fora_do_brief`.
