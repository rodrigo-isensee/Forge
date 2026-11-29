---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-catraca-modulos-controle
commit: 2981084066abc589914b99b6443700970358eca4
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (E14.451, PR #1019, 1ª rodada no head 29810840)

Escopo: MODULOS-DE-CONTROLE-FORA-DA-CATRACA (E14.429). Diff inteiro lido contra a base `1e2ac34505f7679905c3bcd92c5c69095bc10f79` (1 commit, 4 arquivos, +27/-1): `tests/catraca.py`, `tests/test_catraca.py`, `tests/mutantes/v048-catraca-modulos-controle.json` e o fragmento `changelog.d/v048-catraca-modulos-controle.md`.

- ci: 2981084066abc589914b99b6443700970358eca4 verde

## Leitura
- Faz o pedido, nem mais nem menos: `bin/forge_autorizacao.py` e `bin/forge_tamanho.py` entram em `PROTEGIDOS` (`tests/catraca.py:50`); nada mais muda na catraca. A parte do hash no `bin/forge-check` fica para a faixa do forge-check, como o brief manda (pendente registrado no parecer de segurança).
- Os dois módulos são de fato carregados pelo `forge-check` no caminho do resultado e da concessão (`modulo_do_bin("forge_tamanho")` em `bin/forge-check:1310`, `:1539`, `:1563`, `:1584`; `modulo_do_bin("forge_autorizacao")` em `:11942`). `VIGIADOS_DO_ROTULO` (`tests/catraca.py:1422`) deriva de `PROTEGIDOS`, então também passa a vigiá-los sem outra mudança.
- Âncoras dos testes m9_s2: os literais que eles substituem (`"scripts/conferir-release.py")`, `"hooks/parecer.py", `, `SENSIVEIS = ("hooks/",`) seguem no arquivo; a quebra de linha nova fica antes de `"scripts/arvore-testada.py"`, fora das âncoras.
- O acréscimo é só literal numa constante de `MONOTONICAS` (S2): passa sem rótulo e vale a lista da base, então o próprio PR não se beneficia da lista nova.
- Teste novo (`tests/test_catraca.py:2429`) exige o prefixo `R-CONFORMIDADE` e o texto da violação para cada módulo, por comportamento (fixture `Repo`, commit real), e não pela leitura da fonte; um mutante por item de guarda (M1, M2), os dois mortos.
- Regras de leitura do `praticas.md` que alcançam o diff (nomes e duplicação; regras com ID): sem desvio. Commit em Conventional Commits, com a etapa.

## Parecer
Aprovado. Um comportamento, dentro do teto H1, com teste do ramo de falha e mutantes mortos. A família de módulos de controle fora da lista (`hooks/_gh_api.py`) já está no A1 recomendado do parecer de segurança; não repito.
