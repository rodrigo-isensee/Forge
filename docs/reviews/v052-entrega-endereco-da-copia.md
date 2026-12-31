---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-entrega-endereco-da-copia
commit: 58d00d006c37646e2df731cd3ed1f6df061b66d8
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, a entrega recusa a cópia com endereço de outro repositório (E900.1369)

## Achados
- A1 (bloqueante) tests/test_selo_e_entrega.py:679 · o teste alterado fala com o github.com: com o `origin` do Forge posto antes do `selado()`, a leitura da lista fechada traz a develop real à cópia e o `brief gerar` recusa. Vermelho no CI (suíte, parte 4, e mutação). Corrigir: chamar `origin_do_forge()` depois do `selado()`
- A2 (bloqueante) tests/test_selo_e_entrega.py:621 · o repositório bare `outra.git` nasce sem `remoto_sem_manutencao`, e o `test_todo_repositorio_bare_recebe_a_configuracao_no_remoto` cai (CI, suíte, parte 6). Corrigir: `remoto_sem_manutencao(outra)` logo depois do clone
- A3 (bloqueante) tests/test_selo_e_entrega.py:559 · o módulo passa a ler o `.claude-plugin/plugin.json`, e o mapa de testes não o roda quando esse arquivo muda: `test_todo_arquivo_lido_por_um_modulo_roda_esse_modulo` cai (CI, suíte, parte 1). Corrigir: declarar `COBRE = (".claude-plugin/plugin.json",)` no módulo
- A4 (recomendado) bin/forge_pareceres.py:519 · `repositorio_da_url` faz a mesma conta que já está em `repositorio_do_remoto` (linha 216) e no `origin_do_forge` do bin/forge-check (linha 1631): as duas podem chamar a função nova

## Parecer
**Reprovado** pelos três testes vermelhos no CI do head, todos defeito dos testes deste PR. Não achei defeito no código de produção, que não precisa mudar para a volta.

**Código.** Segue a seção 3, item 6, do desenho: a função nova fica ao lado de `por_escopo` e `REMOTO`, a leitura que diz se o head é do Forge subiu e serve aos dois usos, e a recusa vale também com `--so-leitura` e `--sem-gravar`. As mensagens não mostram o endereço lido. A conferência alcança a cópia de quem confere e a `--worktree`, um passo além do desenho e coerente com ele, porque as provas rodam ali. Chamada só de leitura em três cópias legítimas do Forge (a principal e duas de revisão, uma delas com `.git` no fim do endereço): nenhum desvio.

**Causa do A1.** A lista fechada é lida por `git_lido`, que ignora a config do usuário e, com ela, o `insteadOf` que levaria ao repositório local. Com rede, ela lê a develop do GitHub e a traz por `fetch`; a `origin/develop` da cópia do teste passa a ser a real, e a conferência seguinte, que respeita o `insteadOf`, acha a develop local e recusa. A anotação do CI mostra isso: o commit dado como local é o da develop publicada. Sem rede, a leitura falha e o teste passa.

**Teste antigo alterado.** `test_sem_worktree_com_o_head_no_forge_nao_cumpre` mantém as asserções dos três desfechos (PR em outro head, CI vermelho, CI verde). O defeito é só a ordem do preparo.

**Specs fora da lista do brief de código.** São consequência do conserto: a `v0481-d2-no-brief-2.json` acompanha o recuo da linha que subiu, com a mesma guarda e o mesmo teste; a `-2.json` nova existe porque a primeira chegou ao teto de 16.

**Prova das correções.** A1: sonda no scratchpad com as duas linhas trocadas; o teste passa e as leituras que iriam ao github.com caem de uma para nenhuma (sandbox, sem rede provada; a prova com rede é a do CI da volta). A2 e A3: lidos no código e na anotação do CI; não apliquei a correção nem rodei os dois testes estruturais.

**CI do head.** Vermelho nas partes 1, 4 e 6 da suíte e na mutação da `v0481-d2-no-brief-2.json` (controle vermelho, mesma causa do A1). As duas specs novas passaram. Por isso não há linha de CI verde.

afrouxamento real: não. A conferência ganha uma recusa e nenhuma das existentes sai.
