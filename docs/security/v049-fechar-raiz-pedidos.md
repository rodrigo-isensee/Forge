---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-raiz-pedidos
commit: 1d3b3bae88cfa0bafa951096a291799100f68a86
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-15
---
# Review de segurança: v049 fechar-raiz-pedidos (PR 1504, E1.2281)

Escopo: `bin/forge-fechar` ganha `--raiz-pedidos PASTA`, repassada como um argumento só ao `forge-check pr` do passo 1 (E1.2265, I-273). Diff lido inteiro desde a base `8790562b` (2 commits: a opção e o realinhamento de linhas de três specs de `tests/mutantes/`).

## Gatilhos
Gatilhos: controle do Forge (forge-fechar, o portão de merge do integrador; argumento repassado a um verificador).

## 1. O valor não vira opção nem injeção
- Leitura: `bin/forge-fechar:239-241` guarda o valor numa variável e monta o vetor `raiz_check=(--raiz-pedidos "$raiz_pedidos")`; `bin/forge-fechar:2527` o expande entre aspas (`"${raiz_check[@]}"`), sem `eval` nem texto reinterpretado. As linhas `bin/forge-fechar:2252` e `:2503` só imprimem (a função `passo` faz `echo`), com o valor citado por `printf '%q'`.
- Opção: valor vazio ou que começa com `-` é recusado (`bin/forge-fechar:240`); a forma `--raiz-pedidos=X` cai em "opção desconhecida". Um valor que começa com quebra de linha e depois `-` passa a guarda, mas o analisador de argumentos do `forge-check` só trata como opção o que começa com `-`: ele chega como valor, é resolvido sob a raiz do repositório e o `pr` falha fechado (rc 1). Não há caminho de opção.
- Confinamento: quem confere a pasta é o `forge-check` (`bin/forge-check:13374-13382`, anterior ao PR): fora de `~/.forge-contrib` e da raiz do repositório, rc 2 sem ler nada. Pasta inexistente ou recusada para no passo 1, sem PR nem merge (teste `test_dir_que_o_check_recusa_para_no_passo_1_sem_pr_nem_merge`).
- Recomeço do 2b (`bin/forge-fechar:1464`): reusa `args_originais`, então a opção segue igual na cadeia trazida, sem nova fonte de valor.
- Herança do ambiente: `raiz_pedidos` e `raiz_check` nascem vazias (`bin/forge-fechar:218`).

## 2. Recusas antes de qualquer chamada
Todas no laço de argumentos ou logo depois dele, antes da primeira chamada externa: sem valor e vazio (`:239-240`), começando com `-` (`:240`), com `--lote` (`:259`), `--laco` (`:279`), `--corte` (`:285`) e `--promover` (`:295`). Provado por sonda própria com `git`, `gh`, `forge-check`, o interpretador e `timeout` falsos que registram cada chamada: os 11 casos de recusa saíram com rc 1 e 0 chamadas registradas. O teste do PR cobre os mesmos casos contra o registro do `gh` e do `forge-check` falsos (`tests/test_fechar_raiz_pedidos.py:65`, `:73`, `:89`).

## 3. Controle tocado
O passo 1 continua sendo o portão: mesma chamada, mesmas opções, só um par a mais no fim, e sem a opção o vetor é vazio e a chamada sai byte a byte igual (`test_sem_a_opcao_o_passo_1_sai_igual`). A opção não afrouxa nada: só aponta o `forge-check pr` para a pasta de pedidos que ele já aceitava pela linha de comando, dentro do mesmo confinamento, e a falha continua fechada. O `FORGE_FECHAR_PASSO_1` e os checks exigidos não mudam. Os três modos que não repassam a recusam, em vez de ignorá-la em silêncio.

## Detalhe dos achados
Sem achado. Observação fora da segurança, ao `tech-lead`: `buscar_pareceres_citados` (`bin/forge-fechar:2487`) procura o pedido só em `~/.forge-contrib` e na raiz do clone; com `--raiz-pedidos` numa subpasta de `~/.forge-contrib`, os commits citados não são buscados, o que só pode fazer o passo 1 falhar fechado, nunca aprovar.

## Provas
- Teste novo rodado na cópia de revisão: `tests/test_fechar_raiz_pedidos.py`, 9 testes, OK.
- Sonda de recusas (falsos que registram): 11 casos, rc 1, 0 chamadas; o caso de valor com quebra de linha seguido de `-` passa a guarda e segue como valor.
- Sonda do confinamento no `forge-check pr`: `/etc` dá rc 2 ("fora de ~/.forge-contrib e da raiz do repositório"); o valor com quebra de linha dá rc 1 (falha fechada, lido como valor).
- CI do head `1d3b3bae`: suíte 10/10, verificações longas, instalação, mutação das 4 specs do diff, catraca e conferência verdes; pendentes só `bateria (espera parecer)` e `pareceres`, que esperam este parecer e o de QA.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Revisão estática e sondas locais com executáveis falsos; sem varredura de segredos nem de dependências, porque o diff não toca nenhuma das duas.
