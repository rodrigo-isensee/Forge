---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-publicacoes-ci
commit: 0b708abf400586bea4dca055823570f944315918
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-08
---
# Review: v049 (E1.1086), PR 1340, PR-2 do desenho catraca-aprovado-forjado, volta 3

Base `a26f36fb`, head `0b708abf`. Revalidação (H3, `R-REVIEW`): li só o delta `d76871e8..0b708abf` que `forge-check parecer delta` apontou (o domínio é o `.github/workflows/ci.yml`). Esse delta conserta o A1 da segurança: a API `pulls/n/commits` para em 250 commits, e o head podia faltar com rc 0.

## Revalidação do delta
- `ci.yml:678`: o passo ganha `HEAD_SHA` a partir de `github.event.pull_request.head.sha`, a mesma fonte que os outros passos do arquivo usam. Não é guarda, e o `forge-mutante --cobertura` o marca só como texto sem mutante.
- `ci.yml:700`: com 250 commits ou mais, o passo falha fechado. O limite está certo, porque a API corta em 250 e a 3.ª página vem curta, de modo que a paginação sozinha não percebe o corte.
- `ci.yml:701`: o passo falha fechado quando o head não está na lista. A lista vazia ou nula também cai aqui, já que `index` não acha o head e o `jq -e` sai 1.
- Testes: `test_a1_pr_com_300_commits_a_api_corta_em_250_e_derruba` põe o head dentro da lista, então só a guarda de tamanho consegue derrubar o passo. `test_a1_com_249_commits_e_o_head_na_lista_passa` fixa a borda. `test_a1_lista_sem_o_head_derruba_mesmo_com_poucos_commits` cobre o head ausente. Rodei os três um por vez, mais o `test_legitimo_da_dona_vale_e_so_com_os_campos_do_contrato`, e os quatro deram OK.
- Mutantes: rodei a spec `tests/mutantes/v049-catraca-publicacoes-ci-a1.json` com `forge-mutante --processos 1`, e os quatro mutantes morreram: os dois da guarda de tamanho em ci.yml:700 (limite 2500 e limite 249) e os dois da guarda do head em ci.yml:701 (condição invertida e condição sempre verdadeira). `forge-mutante --cobertura --base d76871e8` sai com rc 0, e as linhas 700 e 701 aparecem cobertas.
- A1 a A7 do review ficam como no parecer anterior, porque o delta não os toca.

## Verificação
- ci: 0b708abf400586bea4dca055823570f944315918 verde
- `gh pr checks 1340` no head `0b708abf`: a suíte (10 partes), `bateria (passos)`, `bateria (verificações longas)`, `bateria (python 3.14)`, `bateria (pareceres)`, `instalação (python 3.14)` e `catraca (conferência)` estão verdes. Ficam pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.

## Parecer
Aprovado no head `0b708abf`. O conserto do A1 falha fechado nos dois gatilhos, tem teste do ramo de falha e da borda, e os quatro mutantes morreram.
