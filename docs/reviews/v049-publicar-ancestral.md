---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-publicar-ancestral
commit: 026342417049bd15c5a46dce6607b37cc50c5a2f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-12
---
# Review: v049 (E1.1599, PR 1412, PR-3a do CATRACA-APROVADO-FORJADO)

- ci: 026342417049bd15c5a46dce6607b37cc50c5a2f verde

Base 711643cd (Base-sha do brief, merge-base da branch). Diff lido inteiro: `bin/forge-check`, `bin/forge_pareceres.py`, `bin/forge-testes`, `docs/adr/0019-parecer-como-status.md`, `changelog.d/v049-publicar-ancestral.md`, `tests/mutantes/v049-publicar-ancestral.json`, `tests/test_publicar_ancestral.py`. CI do head (run 48879509514, `headSha` 02634241): todos os checks verdes, fora `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer e o rótulo do dono.

## Achados
- A1 (recomendado) bin/forge-check:3984 · head ausente e fetch que falha recusam com "o commit X não é ancestral do head H", o mesmo texto do force-push (P6); o portão lê como história reescrita. Dizer "head H ausente na cópia depois do fetch" quando `tem_commit` segue falso.

## Parecer
Aprovado. Faz o que o desenho B1, opção a, pede, nem mais nem menos:
- `pr_aberto(..., aceito=None)` e `publicar(..., aceito=None)` em `bin/forge_pareceres.py:136` e `:383`; só o `publicar` repassa o `aceito` (`:390`). `ler`, `vigentes` e `cmd_parecer_agregar` não o passam e seguem exigindo o head igual (P8 verde; PA2 e PA7 morrem).
- `cmd_parecer_publicar` (`bin/forge-check:4734`) passa `aceito_no_publicar`, que busca o head ausente pelo `git_lido` (sem a config da cópia, como a `lista_fechada`) e recusa por `fora_de_parecer`. A recusa sobe como `Recusa` antes de qualquer POST (o `pr_aberto` é o primeiro passo do `publicar`), então nada fica gravado (AR-2; `nada_gravado` nos testes P1 a P7).
- `so_pareceres_depois` vira invólucro de `fora_de_parecer`, sem mudar a condição (E1.568). A mensagem nomeia o commit do intervalo que não é só de parecer (P1 a P5 conferem o prefixo).
- Status e agregado seguem no `commit:` X (L1 confere cada `/statuses/<X>`).
- ADR 0019: seção 3 e CA3 com o texto da D-3 do desenho, palavra por palavra; nenhum texto de `docs/regras/` muda.
- `bin/forge-testes`: só a entrada `test_publicar_ancestral` no mapa `FORGE_CHECK`.
- Tamanho (H1): 43 linhas somadas em `bin/` (`--numstat`: 32 + 2 + 9, docstrings incluídas), um comportamento.
- Título e corpo do PR trazem `afrouxa-regra: ADR 0019 seção 3 e CA3` e o motivo (D-3 do dono de 2026-12-10 08:25), com critério de reversão e medida.
- A única mudança do autor no teste do QA (`02634241`) põe o `env` pelo `sem_manutencao`; não afrouxa asserção.

Ferramentas, citadas e não refeitas: `forge-mutante --cobertura --base 711643cd` rc 0 (linhas 3974, 3983, 3985 e `forge_pareceres.py:150` cobertas); `--conferir --base 711643cd` rc 0. A rodada de `forge-mutante` de PA1 a PA7 recusou por carga (load1/nproc 1.00, teto 0.75, rc 2, nada executado); matei os sete à mão num clone do head, um por vez, com os testes da spec: os 7 morrem, e os 11 testes de `tests.test_publicar_ancestral` passam no original.

Sondas extras, sem bloqueante: as três linhas `return` de erro mudadas em `fora_de_parecer` trocadas por `return None` morrem (a de "nenhum commit lido" pelo `SoPareceresDepois` de `test_entrega_ancestral_pareceres`, as outras pelos testes novos); `na_raiz` trocado por `startswith` morre (P4). Tirar o `len(pais) != 1` sobrevive, mas é mutante equivalente: o `diff-tree` sem `-m` não lista nomes de um merge e o `not nomes` recusa; a linha não está no diff.

AR conferidos (PA-7): AR-4 (o `env` do teste sai do `GhFalso` e do `sem_manutencao`), AR-5 (o `git` falso roda com `-I`), AR-12 (spec conferida pelo `--conferir`) sem ocorrência.
