---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-vez-na-pasta-da-rodada
commit: 897c8a5a34588187b6e76cf0c39b2d818366852e
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-10
---
# Review: v049-mutante-vez-na-pasta-da-rodada (E1.1523, PR 1394, PR-2b do semáforo)

Diff `34899e71..897c8a5a` (Base-sha do brief): `esperar_a_vez(raiz, pasta)` com `cwd=pasta` e o `main` passando `Path.cwd()` (`bin/forge-mutante:1744-1757` e `:1917`), os 3 testes do PR-2b em `tests/test_mutante_vez_na_pasta.py`, a spec `tests/mutantes/v049-mutante-vez-na-pasta-da-rodada.json` (SP-M3, SP-M5), `test_mutante_vez_na_pasta` no `FORGE_CHECK` de `bin/forge-testes:178` e o fragmento `changelog.d/v049-mutante-vez-na-pasta-da-rodada.md`. Código: 2 linhas de lógica mais a docstring, dentro do teto H1. Commits: 7291eb82 (fix), 10e1227b (chore do mapa), 897c8a5a (merge da `develop`).

## CI
- ci: 897c8a5a34588187b6e76cf0c39b2d818366852e verde

Run CI 48665238489 com `headSha` igual ao Revisar-sha: 18 jobs `success`, 5 `skipped` (os de push na `develop`), nenhum outro; Catraca 48665238485 e Obsoletas 48665238645 verdes. O head do PR antes deste parecer, 0a4e1af9, só soma `docs/qa/` (parecer de QA). As 50 falhas de `test_forge_mutante` no sandbox não aparecem no CI do head: a suíte inteira passou lá.

## A vez no registro do projeto, não no do Forge
- `main` faz `os.chdir(git rev-parse --show-toplevel)` sem condição em `bin/forge-mutante:1869`, antes da chamada em `:1917`; o `Path.cwd()` passado é o toplevel do repositório da rodada. O hook `hooks/pesado.py` acha a raiz pelo `cwd` (`:473`, `:573`), então a vez nasce em `<projeto>/.forge/run/pesado.json`.
- O hook continua vindo de `Path(raiz) / "hooks" / "pesado.py"` e os dois ramos sem a vez continuam em `teto_sem_vez(raiz, ...)`: só o `cwd` mudou. As guardas do PR-2a (hook do projeto nunca roda, teto do plugin) seguem iguais no arquivo.
- Único chamador de `esperar_a_vez` no `bin/forge-mutante` é o `main` (`git grep`); a função homônima de `bin/forge-testes:1470` é outra e roda no próprio clone do Forge.

## Prefixos de SR-M2, M1, M2 e M7
`grep -c` no head: `    recusa = esperar_a_vez(Path(__file__)` (SR-M2), `return None if r.returncode == 0 else` (M1), `return teto_sem_vez(raiz, "o semáforo da máquina passou do prazo ou falhou")` (M2) e `if recusa:  # E1.358` (M7) dão 1 cada, como na base. Os `de` novos, `cwd=pasta` e `, Path.cwd())`, também são únicos.

## Testes
- 4 testes na base, 7 no head; nenhum `expectedFailure`. Nenhuma asserção saiu: o diff só tira a pasta `sub/` do `setUp` e a leva ao teste de subpasta (A1 do review do PR-2a) e a linha em branco a mais (A2).
- Os 3 testes novos são de comportamento: rodam o `forge-mutante` copiado para `plugin/bin` com o cwd no projeto (ou em `projeto/sub`, A2) e leem onde o evento ou a vez nasceu; o ponta a ponta usa o hook real com `bin/` inteiro (A5 dos ataques) e confere `pesado.json` no projeto, a ausência no plugin e a ausência de `erros.log`.
- SP-M3 (`cwd=pasta` → `cwd=raiz`) e SP-M5 (`Path.cwd()` → raiz do plugin) desfazem exatamente as duas linhas de lógica; mutação fora do sandbox pelo Controlador: rc=0, 2 de 2 morreram, sem erro (dado do brief, não rerrodei).

## Parecer
Aprovado. O PR faz o que o PR-2b pede, sem mais: a vez é pedida no repositório da rodada, hook e medida seguem vindo do plugin, os prefixos de que dependem as specs antigas ficaram iguais e nenhum teste foi afrouxado.
