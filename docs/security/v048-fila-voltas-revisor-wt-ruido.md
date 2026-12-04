---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-fila-voltas-revisor-wt-ruido
commit: 65d4b010bb6ad8dfddafc21323d089f256b206ba
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-03
---
# Review de segurança: v048 (VOLTAS-REVISOR-WT-RUIDO, PR 1156), revalidação por delta

Escopo: só o delta desde o parecer aprovado em d0e9eb50 (rodada anterior no git), lido por `forge-check parecer delta`: intervalo d0e9eb50..65d4b010 sem o que veio da develop; no domínio, `bin/forge-check` e `bin/forge-testes`. O delta é o merge da develop 9b5679d6 (65d4b010), com o conflito de `bin/forge-testes:166` resolvido mantendo os dois módulos na tupla `FORGE_CHECK`.

Gatilhos: controle do Forge (mapa de módulos do `bin/forge-testes`, `bin/forge-check pr`, R-SEGURANCA)

- ci: 65d4b010bb6ad8dfddafc21323d089f256b206ba verde

## Detalhe
- `bin/forge-testes:166`: a tupla `FORGE_CHECK` no merge é a união exata das duas pontas (136 + 136 → 137, `test_forge_check_volta` da develop e `test_voltas_revisor_wt_ruido` da branch), sem duplicata; os dois arquivos existem em `tests/`. O mapa inteiro do arquivo não perde módulo: nenhum nome de módulo de qualquer pai falta no merge e nenhum nome novo fora da união entra; o merge muda só essa linha contra cada pai (numstat 1/1). Nenhum módulo de controle saiu do mapa.
- `bin/forge-check`: a mudança própria da branch contra a develop (cmd_pr, aviso de shas ilegíveis agrupado) é linha a linha a mesma já aprovada em d0e9eb50 (diff e5433f8f..d0e9eb50 igual a 9b5679d6..65d4b010 nas linhas alteradas); o resto que o delta mostra no arquivo (E1.34, VOLTA-ENTREGA-CIRCULAR) veio da develop e foi revisado no PR dele.
- Achados anteriores: nenhum (a rodada em d0e9eb50 aprovou sem achado).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: `forge-check parecer delta`, comparação dos conjuntos de módulos das três árvores (script local de leitura do `git show`), `tests.test_voltas_revisor_wt_ruido` rodado (2 testes, OK), CI do head 65d4b010 (suíte 10/10, bateria, instalação, catraca). Mutante não rodado: o código do item não mudou no delta (já 3 de 3 mortos em d0e9eb50). Suíte inteira não rodada localmente (ordem do dono). Segredo e workflow fora do delta.
