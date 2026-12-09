---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-recusa-causa
commit: e6003ba6cad5e40de3113a196ab259b766f10079
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-08
---
# Review: v049 (E1.1042, PR 1336, cartão ENTREGA-RECUSA-WORKTREE)

## Escopo lido
Diff `45603a33..e6003ba6`: `bin/forge-check` (+29 -9), `tests/test_forge_check_entrega.py` (classe nova, 7 testes), `tests/mutantes/v049-entrega-recusa-causa.json` (7 mutantes), `changelog.d/v049-entrega-recusa-causa.md`. Três commits, um por mudança coerente, Conventional Commits em português.

## Checklist
1. Faz o que o cartão pede: a recusa de `cmd_entrega_conferir` diz o campo que falta (Base, Base-sha ou os dois) e a branch que não resolve, com nome e pasta; a de `comparar_com_o_forge` diz a base procurada e como informá-la. rc 1, `resultado: não cumpriu` e estado `erro` iguais.
2. `base_do_repositorio` passou a devolver `(sha, ref)`; o único chamador fora do teste é `comparar_com_o_forge` (busca por `base_do_repositorio` em `bin/`, `tests/`, `hooks/`), atualizado. A sugestão `--base <base> --base-sha <sha40>` bate com os argumentos de `entrega` (`bin/forge-check:12878-12879`).
3. Legível: `causa_da_recusa` é pequena e de um propósito; a constante `BASE_PADRAO_PROCURADA` documenta por que a padrão sai sem escape (custo do hook `parecer`).
4. Entrada de fora (branch, `--base`, `--base-sha`) passa por `nome_seguro(sem_controle(...))`; a constante padrão é literal do código. Teste de ESC e quebra de linha cobre as três saídas.
5. Segurança: sem segredo nem execução nova; parecer de segurança no próprio PR.
7. Testes cobrem cada causa, as duas juntas, a base sem resolver nas formas `entrega` e `pr`, o nome forjado e a sonda da worktree (ataque 4, rc 0).
9. Commits limpos; fragmento em `changelog.d/`, sem tocar o `CHANGELOG.md`.
11. O texto antigo da recusa (`não tem a base (origin/develop ou --base-sha)` e `não tem Base e Base-sha`) não aparece mais em teste nem fixture.

## Verificação
- ci: e6003ba6cad5e40de3113a196ab259b766f10079 verde via eeee9ecec60865a87f011d768a155c229c96e23b
- O run do `Revisar-sha` caiu só na parte 8/10, em `tests/test_pre_envio_brief.py:102`: o teste procura `-d2` no brief gerado e a pasta temporária do CI (`/tmp/forge-partes-d2aeg98i/`) contém essa sequência por acaso. Instável e alheio ao diff; o run 48144166733 do descendente `eeee9ece` (diff só em `docs/qa/` e `docs/security/`) concluiu verde, com a parte 8/10 inclusa.
- Testes afetados, um processo: `python3 -m unittest tests.test_forge_check_entrega` (25 testes, OK) e `tests.test_forge.FerramentaDefasadaNoForge` (12 testes, OK; cobre o aviso de versão sem base).
- `bin/forge-mutante tests/mutantes/v049-entrega-recusa-causa.json --processos 1`: os 7 morreram (`bin/forge-check:12213`, `:12214`, `:12216`, `:12217`, `:12465`, `:12466`, `:12469`), rc 0. `bin/forge-mutante --cobertura --base 45603a33...`: toda guarda do diff coberta por mutante declarado, rc 0.
- `bin/forge-check` é protegido: a catraca espera o rótulo do dono, fora deste parecer.

## Achados
- A1 (recomendado) tests/test_forge_check_entrega.py:254 · nome da classe `EntregaDiziACausa` tem erro de digitação (Dizi); sugestão: `EntregaDizACausa`, sem mudar comportamento.

## Parecer
Aprovado no head e6003ba6. A mudança é pequena, de um comportamento só, mantém rc, resultado e estado, escapa toda entrada de fora e cada guarda nova tem teste do ramo de falha e mutante morto. O único achado é cosmético e vira cartão depois do merge.
