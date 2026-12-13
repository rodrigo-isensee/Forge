---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-ambiente-positivo-semaforo
commit: 3d8b2f4b69245da5cb70fd57cef11d0fe6ca034f
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-10
---
# QA: v049-ambiente-positivo-semaforo (PR 1399, V0)

- ci: 3d8b2f4b69245da5cb70fd57cef11d0fe6ca034f verde

Escopo: o diff troca o `AMBIENTE` de `tests/test_semaforo_rodada.py` e `tests/test_forge_mutante_teto.py` de `sem_manutencao({**os.environ, ...})` para `sem_git_herdado` sobre lista positiva (PATH, LANG, LC_ALL, TMPDIR) mais as identidades do git, na forma de `tests/test_mutante_vez_na_pasta.py`, e traz o fragmento `changelog.d/v049-ambiente-positivo-semaforo.md`. Sem suíte nem mutação, por ordem do brief.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Nenhuma asserção nem teste mudou | CT-01: `git diff origin/develop...HEAD` em `tests/` | só as linhas de `import` e de `AMBIENTE` por arquivo; nenhum `def test` nem `self.assert*` tocado | passou |
| O ambiente herdado não vaza `FORGE_VEZ`, `FORGE_ENTRADA` nem `GIT_*` herdado | CT-02: importei os dois módulos com `FORGE_VEZ`, `FORGE_ENTRADA` e `GIT_DIR` exportados e listei `AMBIENTE` | nenhuma chave `FORGE*` nem `GIT_DIR`; restam só `GIT_AUTHOR/COMMITTER_*`, `GIT_CONFIG_*`, PATH, LANG, LC_ALL, TMPDIR | passou |
| Preparo verde, sem guarda nova | CT-03: o diff não toca `bin/`, `hooks/`, `.githooks/` nem `tests/catraca.py` | sem linha de guarda mudada, logo sem mutante | passou |
| Fragmento de changelog | CT-04: `changelog.d/v049-ambiente-positivo-semaforo.md`, tipo `### Alterado` | n/a | passou |

## Cenários e resultado real
- CT-01: 2 arquivos de teste, 4 linhas trocadas em cada (import e `AMBIENTE`); o único `assert` no diff é linha de contexto do `TESTE` embutido, que não mudou.
- CT-02: com `FORGE_VEZ=x FORGE_ENTRADA=y GIT_DIR=/x`, a lista de chaves `FORGE`/`GIT_DIR` do `AMBIENTE` saiu vazia nos dois módulos.
- Observação sem achado: `test_semaforo_rodada.py` ainda soma `FORGE_MAQUINA` de propósito (`self.env`) e usa `mock.patch.dict(os.environ, ..., clear=False)` em processo; isso não faz parte do diff e o diff não o altera.
- Vermelho antes do verde e mutação: não se aplicam, pois é preparo de ambiente sem regra nem teste novos.
- Janela de carga: não se aplica; não rodei suíte nem E2E.

## Prova do CI
`gh pr checks 1399` no head 3d8b2f4b: todos os checks concluídos e verdes (bateria dos pareceres, passos, python 3.14, verificações longas, suíte python 3.12 partes 1 a 10, teto de pulados, catraca (conferência), instalação, árvore já provada, cancela runs obsoletos), fora `bateria (espera parecer)`, que espera este parecer, e `catraca`/`bateria`, que esperam o parecer ou o rótulo. Os `skipping` são jobs de push na develop.
