---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-testes-sem-ambiente
commit: 41b1814ce68a8007781267b0d3d49d6e64ddc177
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-30
---
# QA: v052, testes que não dependem da carga nem do ambiente (PR 2016, E900.1156)

Base: `3d13a07b73f4eca0f5899fcd822eb060df64d066`. O diff é só de testes, mutantes e fragmento do CHANGELOG.

- ci: 41b1814ce68a8007781267b0d3d49d6e64ddc177 verde
  (`gh pr checks 2016`; pendente só a `bateria` que espera o parecer)

afrouxamento real: não

Motivo: nenhuma conferência dos testes saiu. O que muda é o teto de tempo da carga dirigida, que era de 120 s para a soma e passa a ser de 120 s por módulo (o de fora é a soma dos prazos). Assim uma lentidão repartida entre módulos deixa de reprovar, e é esse o defeito pedido. O módulo que trava segue reprovando, agora com a pilha. O HOME próprio da fixture e o filtro `GH_`/`GITHUB_` só isolam o teste de quem roda.

## Critério → teste → resultado
"Base" é o código de `3d13a07b`, "head" o de `41b1814c`, os dois extraídos por `git archive` para pastas descartáveis, sem mudar o código, salvo na coluna da sabotagem.

| Critério (E900.1156) | Condição provocada | Base | Head | Ainda pega o erro | Fronteira protegida |
|---|---|---|---|---|---|
| Defeito 1, soma das cargas | 3 módulos de 45 s, prazo de produção | `TimeoutExpired timeout 120` | rc 0 em 135 s | módulo de 200 s: rc 1 em 120 s, pilha em `m1.py, line 2` | 120 s por módulo |
| Defeito 2, fixture herda o HOME | TMPDIR em `<HOME descartável>/.forge-contrib/t`, 64 fixtures de `conformidade` | 6 falhas e 1 erro | 64 casos, 0 falhas, 0 pulados | com `bloquear` sem efeito: 44 falhas | pasta vigiada |
| Defeito 3, teste usa o `gh` de fora | `GH_TOKEN` de mentira e `gh` de mentira no PATH de fora, 15 s por resposta | `o atalho não fechou em 30 s` | OK em 1,4 s, 0 chamadas | passada de soltar trocada no `jarvis-forge`: falha | nenhuma chamada ao `gh` de fora |

Complemento do defeito 3, com o `gh` de mentira respondendo na hora: o módulo passa nos dois lados, mas a base chama o `gh` de fora 73 vezes (25 `auth token`, 24 `api repos/...`, 24 `api user`) e o head, 0. O `gh` real não foi usado.

## Cenários e resultado real
- CT-1, `python3 -m unittest tests.test_ambiente_git` no head: `Ran 39 tests in 157.419s`, `OK`.
- CT-2, `python3 -m unittest tests.test_jarvis_soltar` no head: `Ran 27 tests in 46.097s`, `OK`.
- CT-3, teste novo da fixture no head: OK. Sem a linha do HOME próprio: `FAILED (failures=3, errors=1)`.
- CT-4, teste novo do soltar sem o `gh` falso: `o gh de quem roda foi chamado`. Sem o filtro `GH_`/`GITHUB_`: `FAILED (failures=1)`.
- CT-5, mutantes M1 a M3 (`tests/mutantes/v052-testes-sem-ambiente.json`): check `mutação (specs do diff)` verde no CI do head. Não rodei a mutação local.
- CT-6, `git merge-tree` com a `origin/develop` em `7c396915`: sem conflito; o que a develop mudou desde a base não toca os arquivos deste PR.

Amostra das fixtures: as quatro nomeadas pelo teste novo mais 60 espalhadas pelo conjunto de `conformidade`. Das fixtures que citam `~` ou `$HOME` sem declarar `HOME`, li os nomes (11 que bloqueiam e 3 que liberam, por contagem); a suíte do CI passa com o HOME novo.

## Não rodado
- Suíte inteira e `forge-testes --vermelho`: ficam com o CI, por decisão do brief (máquina carregada, carga entre 14 e 29 em 4 núcleos). O vermelho antes do verde está na tabela e em CT-3 e CT-4.
- Acessibilidade e E2E: n/a, o diff não tem tela.
