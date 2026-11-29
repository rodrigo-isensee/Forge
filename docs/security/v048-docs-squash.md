---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-docs-squash
commit: 4ef303c40e50677ba3f4d19a4725321542e2b410
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (PR 1016, E14.439, 1ª rodada)

Gatilhos: texto de controle do fluxo de integração (R-FLUXO, método de merge na develop e na homolog), guia de hook (`parecer`, `conformidade`)

- ci: 4ef303c40e50677ba3f4d19a4725321542e2b410 verde

## Resumo
Diff lido inteiro contra `develop` (base 6cf0da50): `docs/fechamento-integrador.md` (passo 6), `docs/hooks.md` (Flags do merge na integração), `tests/test_docs_metodo_merge.py`, `bin/forge-testes` (2 entradas de mapa) e o fragmento de changelog. Só texto e teste; nenhum código de controle muda.

- O passo 6 passa a dizer `gh pr merge --merge --match-head-commit <head conferido no passo 2>`, igual ao que o script faz (`bin/forge-fechar:224` define `metodo=--merge` para a develop; `bin/forge-fechar:1060` monta o merge sempre com `--match-head-commit`). O `--match-head-commit` e a recusa de base `main` seguem no texto; nenhum trecho passa a mandar juntar sem a trava do head, por squash ou por rebase.
- `docs/hooks.md` deixa de chamar o `gh pr merge --squash` de "livre" e diz que o hook `parecer` o recusa com o `--rebase` na develop e na homolog: confere com `hooks/parecer.py:385-395` (`so_merge_commit`, `BASES_SO_MERGE_COMMIT`, bloqueio por R-FLUXO). O texto antigo era o risco: orientava um caminho que o hook já barra e que, se passasse, deixaria parecer e entrega apontando para commits fora da integração.
- A main não é citada nem alterada: segue só do dono (R-MAIN).
- O teste novo lê o método do próprio `bin/forge-fechar` em vez de fixar a string, então a doc e o script não divergem em silêncio; rodei: 3 testes, OK. As entradas no mapa do `bin/forge-testes` só incluem o teste em LEITORES_DE_TEXTO e no mapa do `forge-fechar`; não afrouxam seleção.

Observação fora do escopo (não é achado deste PR): `docs/propostas/g1-g3-fluxo-rapido.md:46` ainda cita `--squash` no exemplo de merge; é proposta histórica, não guia operacional.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática, `unittest` do teste novo, `gh pr checks` do head. Lacuna: o varredor de segredos não está no PATH desta estação (o diff é só texto de processo, sem credencial).
