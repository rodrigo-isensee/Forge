---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-teste-clone-fora-da-pasta-vigiada
commit: afca06cca0ca230872ee384294476fa7b7ca4313
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v049 E1.3719 (PR 1705, teste da sessão vigiada com HOME próprio)

- ci: afca06cca0ca230872ee384294476fa7b7ca4313 verde

Diff lido contra `bb9a9754204e`: `tests/test_hooks.py` (2 linhas novas, 1 trocada) e o fragmento em `changelog.d/`. Nenhuma linha de `hooks/`, `bin/` ou `.githooks/` muda.

## Achados

- A1 (recomendado) tests/test_hooks.py:917 · Mesma dependência em outros asserts, anterior ao PR: com o `TMPDIR` em `~/.forge-contrib`, 14 testes de fixture caem (R-CONTRIB ou R-FLUXO no lugar do esperado) e passam com ele fora. Dar `HOME` próprio às fixtures que não o declaram, em outro item.

## Parecer
**Aprovado.** A mudança é a menor que resolve a E1.3551: `em_contrib` compara a pasta com `Path.home()/.forge-contrib`, e o teste passa a declarar o `HOME` que essa conta lê, só dentro do `mock.patch.dict`.

**Afrouxamento real: não.** Os asserts são os mesmos, na mesma ordem, sem `skip`, repetição nem esperado trocado.

### Com o HOME próprio, o teste ainda distingue a pasta vigiada da não vigiada?
Sim. Executado em cópias de rascunho (`git archive` da base e do head), só com `test_raiz_de_estado_no_clone_do_forge` e `HOME` forjado:

| Código | `TMPDIR` | Resultado |
|---|---|---|
| base | fora de `~/.forge-contrib` | passa |
| base | dentro de `~/.forge-contrib` | cai no `assertFalse` (causa reproduzida) |
| head | fora | passa |
| head | dentro | passa |
| head, com a worktree do teste posta em `casa/.forge-contrib/wt/aa` | fora | cai no `assertFalse`, linha 1803: a pasta vigiada é percebida |
| head, com `hooks/_comum.py:285` trocado por `return True` | fora | cai na linha 1803 |
| head, com a condição de `hooks/_comum.py:279` trocada por `False` | fora | cai na linha 1804 |

O teste não tem um assert positivo próprio para a pasta dentro de `~/.forge-contrib`; já não tinha antes, e não é perda deste diff.

### Algum outro assert do arquivo depende do TMPDIR do mesmo jeito?
Sim, fora do teste corrigido (A1). Os 281 testes do arquivo rodaram um a um, parando na primeira falha, com o `TMPDIR` dentro do `~/.forge-contrib` forjado; os que caíram foram repetidos com ele fora. Caem dentro e passam fora, todos em `Hooks`:

- `test_fixtures_da_escrita_no_indice`, `test_fixtures_da_leitura_com_variavel`, `test_fixtures_da_substituicao_no_projeto`, `test_fixtures_da_trilha_034`
- `test_fixtures_do_ar_trava`, `test_fixtures_do_e350`, `test_fixtures_do_gh_merge_admin`, `test_fixtures_do_hook_n4`, `test_fixtures_do_lote_furo_hook_a`
- `test_fixtures_do_n2`, `test_fixtures_do_n5`, `test_fixtures_do_repo_publico`, `test_fixtures_do_v0453_push_todas`, `test_fixtures_do_v0474_tag`

A causa é a mesma: a fixture herda o `HOME` real, e o projeto dela, criado sob o `TMPDIR`, passa a contar como pasta do Forge. Não bloqueia: a E1.3551 cobre um teste só, o defeito é anterior e o CI não roda nessa condição. O "depois 0" da métrica do PR vale para o teste corrigido, não para o arquivo.

Sem conclusão para 7 dos 281:
- `test_fixtures_fatia_1`, `test_donos_dos_heredocs_iguais_aos_da_base` e as variantes `test_t1_fatia_1`, `test_t1_fatia_3` e `test_t1_fatia_4` passaram do prazo de 100 s com o `TMPDIR` dentro. No controle, só a `test_t1_fatia_4` passou; as outras quatro também estouraram.
- `test_nenhum_hook_nem_script_usa_a_funcao` e `test_marca_de_projeto_por_raiz_e_nunca_apagada` caem também fora: o primeiro porque a cópia de rascunho não tem `.git`, o segundo por rodar isolado (`No module named '_comum'`).

### Demais itens do checklist
- Escopo e tamanho: um comportamento, 3 linhas de teste; o comentário na linha 1800 diz o motivo.
- Guardas: nenhuma linha de guarda mudou, sem mutante a declarar.
- Fragmento em `changelog.d/` presente; versão e `CHANGELOG.md` intocados.
- CI: os runs CI, Catraca e Obsoletas do sha revisado terminaram em `success`. A suíte completa e a mutação não rodaram nesta máquina.
