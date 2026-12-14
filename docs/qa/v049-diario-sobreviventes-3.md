---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-diario-sobreviventes-3
commit: e89b93f5ece0faedcd39bdfa2a39e1a52ef43875
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-14
---
# QA: v049 diario-sobreviventes-3 (E1.2209, PR 1492)

PR só de testes (3 testes novos em `tests/`, 3 specs em `tests/mutantes/` que passam a declarar o teste novo, 1 fragmento de changelog); nenhum código de produção muda (diff contra o Base-sha vazio em `bin/` e `hooks/`). A obrigação é a do pedido (E1.2202, issue 1371, corte 3): os três sobreviventes do CI diário em `bin/forge-check` morrem por teste novo, e o controle vermelho de `heredoc-donos.json` (teste declarado que não existe mais) não precisa de mudança.

- ci: e89b93f5ece0faedcd39bdfa2a39e1a52ef43875 verde

`gh run list` da branch: o run `CI` do sha e89b93f5 (49399071446) concluiu `success`; o run do PR no head atual (só pareceres depois do código) tem todos os checks `pass`, fora `bateria (espera parecer)`, pendente por esperar os pareceres.

## Critério → teste → resultado
O pedido não tem `CA-n` de UX; as obrigações são os 3 sobreviventes e o controle de `heredoc-donos.json` (guarda em `arquivo:linha`).

| Obrigação (guarda) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| `bin/forge-check:4350` (arquivo igual ao da base só sai nas etapas de merge) | `Entrega.test_arquivo_que_a_base_ja_tem_igual_sai_so_nas_etapas_de_merge`, declarado em `conferente-c1.json` | etapa de merge (duas) vs etapa `codigo` | morreu; limpo passa, mutante falha (failures=2) |
| `bin/forge-check:1835` (base sem flag acha a branch pelo sha do head) | `RevalidaSoQuemBarrou.test_base_sem_flag_com_a_ref_em_sha_acha_a_branch_pelo_head`, declarado em `v0479-meta85-forge-check-7.json` | sha de branch de trabalho vs sha da develop (None) | morreu; limpo passa, mutante falha (failures=1) |
| `bin/forge-check:3185` (Base-sha como `--desde` com a conferida de outro item na base conta a base) | `ConferidaDeOutroItem.test_forma_antiga_aceita_o_base_sha_como_desde_com_a_conferida_de_a_na_base`, declarado em `v047-conferida-por-branch-2.json` | conferida de outro item na base; sem a mensagem "sem conferência anterior" | morreu; limpo passa, mutante falha (failures=1) |
| `hooks/conformidade.py:2734` (laço dos corpos não pula os restantes), spec `heredoc-donos.json` | `Hooks.test_fixtures_fatia_1` a `_4` (existem em `tests/test_hooks.py:772-781`) | n/a | spec sem mudança no diff; morreu |

## Cenários e resultado real
Mutantes pelo `forge-mutante` no head e89b93f5ece0, cada um por `--ids` (a primeira tentativa recusou por carga 1.00 e foi repetida depois de esperar):

```
bin/forge-check:4350 · morreu   (spec conferente-c1.json)
bin/forge-check:1835 · morreu   (spec v0479-meta85-forge-check-7.json)
bin/forge-check:3185 · morreu   (spec v047-conferida-por-branch-2.json)
hooks/conformidade.py:2734 · morreu   (spec heredoc-donos.json)
```

Vermelho com o mutante, verde sem ele: cada teste novo foi rodado sozinho (`python -m unittest <teste>`) numa cópia do head, primeiro limpa e depois com o `para` do mutante aplicado (o trecho `de` aparece uma só vez no arquivo):

```
bin/forge-check:4350 limpo: OK  · mutante: FAILED (failures=2)
bin/forge-check:1835 limpo: OK  · mutante: FAILED (failures=1)
bin/forge-check:3185 limpo: OK  · mutante: FAILED (failures=1)
```

`bin/forge-testes --vermelho 1ebf03c2 --modulos test_volta_por_delta,test_conferida_por_branch,test_meta85_revalida` sai com `contagem: não prova (passa na base)=139` e `nenhum teste prova a mudança.` É o esperado de um PR sem mudança de produção: o teste novo passa na base e na head, e a prova de que ele detecta algo é o mutante (acima), a mesma forma do corte 2 (PR 1489). Nenhum teste cai no head.

Sem dependência da máquina: os três usam o repositório temporário da classe base (`Repositorio`), sem ler `~/.claude` nem rede. Sem `skip`. Sem redundância: um teste por sobrevivente; o primeiro percorre só as duas etapas de merge (subTest) e a etapa `codigo`, as duas fronteiras do filtro.

Janela de carga: `forge-mutante` leu `load1/nproc 0.00 (teto 0.75)` e 12,1 GB livres na rodada que valeu. `cpu.pressure` não existe no cgroup; `cpu.stat` no fim: `nr_throttled 166164`, `throttled_usec 15104309698` (sem leitura do início).

## Melhoria vista
nenhuma
