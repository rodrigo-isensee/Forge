---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-gc-auto-no-commit
commit: 8f70fd8616e334be1dab0b206946f326fc8b5d37
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049 (PR 1265, COPIA-GC-AUTO, E1.629)

- ci: 8f70fd8616e334be1dab0b206946f326fc8b5d37 verde
- detalhe do CI: run 47577207707 (CI) no head 8f70fd86, todos os jobs `success` (suíte 1/10 a 10/10, instalação, passos, verificações longas, python 3.14, teto de pulados, `bateria (pareceres)`); os jobs `push na develop` e a cobertura informativa ficam `skipped` por desenho. A catraca vale pelo run 47578157692 (`catraca` e `catraca (conferência)` verdes); o run 47578125055 no mesmo head ficou vermelho só no passo "Rodada mais nova no mesmo head decide", por desenho, não por defeito do diff. O head atual do PR (bb8b1a22) só soma `docs/security/v049-gc-auto-no-commit.md`.

## Escopo conferido
Diff `ce25daf5..8f70fd86`: `bin/forge-copia` (docstring COPIA-GC-AUTO em :40, constante `SEM_GC` em :55, `git clone` em :448), `bin/forge-testes` (MAPA de `bin/forge-copia` ganha `test_forge_copia_gc`), `tests/test_forge_copia_gc.py` (3 testes), `tests/mutantes/v049-gc-auto-no-commit.json` (M1), o `de` de M16 em `tests/mutantes/v048-forge-copia-origem-2.json` e de M6 em `tests/mutantes/v0481-copia-base.json`, e o fragmento `changelog.d/v049-gc-auto-no-commit.md`. Itens do autor com commit: E1.591 em 5d3ba58d, E1.615 em 8f70fd86.

## Checklist
1. Pedido (E1.591): o clone nasce com `gc.auto=0` e `maintenance.auto=false` gravados no config local (`git clone -c` grava no `.git/config` do clone novo), então o commit do agente na cópia não dispara `gc --auto` nem `maintenance run --auto`; a limpeza fica à parte (`git -C <cópia> gc`, documentado no docstring). A worktree não grava nada no config do repositório principal, o que é certo: o config dela é o do principal.
2. Arquitetura e regras: chamada por lista de argumentos sem shell (`git()` em bin/forge-copia:142), tupla constante sem valor externo; nada de projeto (`R-NEUTRO`), nada pago (`R-CUSTO`). Parecer de segurança citado, sem refazer: `docs/security/v049-gc-auto-no-commit.md`.
3. Legível e simples: uma constante com o ID no comentário e uma linha mudada; o ID COPIA-GC-AUTO liga docstring, constante, MAPA e changelog.
4. Erros: o ramo de falha do clone segue igual (`if git(...)` sai 1); os `de` de M16 e M6 foram alinhados à linha nova, então os mutantes antigos continuam aplicáveis.
7. Testes: o teste do commit usa config global que liga a limpeza (`gc.auto=1`, `autoPackLimit=1`, `maintenance.auto=true`, `autoDetach=false`) e roda o commit sem as chaves do `sem_manutencao`, com `GIT_TRACE`: sem o `SEM_GC` o git chamaria a manutenção e o trace a mostraria, então o teste tem dente (M1 aponta os dois testes do clone). Subprocesso com ambiente sem `GIT_*` e `python -I` para o script. A saída abaixo de 4 KB é afirmada. Rodados aqui, um por vez: `tests.test_forge_copia_gc` (3 OK) e `tests.test_forge_copia` (124 OK). Mutantes não rodados (o brief os deixa ao CI; a catraca do head está verde).
9. Commits: dois, um por mudança coerente, Conventional Commits em português.
11. Teste de ausência: `assertNotIn("maintenance"/"'gc'", trace)` lê o trace de um commit que, sem a guarda, chamaria os dois; o alvo existe no git 2.53 (o `git commit` roda `maintenance run --auto`).
Tamanho (H1): 4 linhas de código (`bin/forge-copia` +3 −1, `bin/forge-testes` +1 −1), dentro das 150.

## Parecer
Aprovado. O diff faz o que E1.591 pede, sem mais: a cópia do `forge-copia` nasce sem limpeza automática do git, o teste prova pelo trace que o commit não a dispara e que a saída fica abaixo de 4 KB, o MAPA do `bin/forge-testes` aponta o teste novo e as specs M16 e M6 seguem a linha mudada. CI do head verde.
