---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-ambiente-positivo-semaforo
commit: 3d8b2f4b69245da5cb70fd57cef11d0fe6ca034f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-10
---
# Review: v049-ambiente-positivo-semaforo (PR 1399, E1.1528)

1.ª rodada do code review do V0 (AMBIENTE por lista positiva nos testes do semáforo, E1.1506) no head 3d8b2f4b, base 34899e71 (develop). Cópia de revisão própria (`forge-copia clone --revisao`), um commit só no diff.

- ci: 3d8b2f4b69245da5cb70fd57cef11d0fe6ca034f verde
- ci, detalhe: `gh pr checks 1399` com as 10 partes da suíte, passos, pareceres, verificações longas, python 3.14, instalação, teto de pulados, árvore já provada, `bateria (suíte verde, falta parecer)`, `catraca` e `catraca (conferência)` em `pass` (run 48680533583); só `bateria (espera parecer)` pendente, que espera este parecer
- testes e mutantes: não rodei (brief: sem suíte nem mutação); o CI do head basta

## O que li
- `tests/test_semaforo_rodada.py:24` e `tests/test_forge_mutante_teto.py:23`: o `AMBIENTE` deixa de partir de `{**os.environ, ...}` e passa a `sem_git_herdado` sobre só `PATH`, `LANG`, `LC_ALL` e `TMPDIR` (os presentes), com `GIT_CONFIG_GLOBAL`/`GIT_CONFIG_SYSTEM` em `/dev/null` e as quatro identidades do git; mesma forma de `tests/test_mutante_vez_na_pasta.py:30`. `sem_git_herdado` (`tests/ambiente_git.py:44`) ainda tira qualquer `GIT_*` e aplica `sem_manutencao`.
- Vazamento: todo subprocesso dos dois arquivos usa `AMBIENTE` ou `self.env` derivado dele (`test_semaforo_rodada.py:49`, `:66`, `:71`, `:152`, `:198`, `:220-227`; `test_forge_mutante_teto.py:48`, `:60`, `:68`). Pela lista positiva, `FORGE_VEZ` e `FORGE_ENTRADA` do processo que roda a suíte não chegam mais a eles; o `FORGE_ENTRADA=push` do pre-push, que o `bin/forge-mutante:1752` lê para pular a vez, deixa de mudar o resultado do teste. O que os testes põem (`FORGE_MAQUINA`, `HOME`, `XDG_RUNTIME_DIR`, `CLAUDE_PROJECT_DIR`, `FORGE_PESADO_ESPERA_S`) segue explícito no `env=` de cada chamada.
- Os testes em processo (`test_semaforo_rodada.py:139-142` com `mock.patch.dict(os.environ, clear=False)` e `test_forge_mutante_teto.py:182-186`, que já filtra `FORGE_`) estão fora do diff e não mudaram; o `pesado.evento_da_rodada` que o primeiro chama só lê `FORGE_MAQUINA`, que o teste fixa.
- Asserções: nenhuma linha `assert*` nem `def test_*` no diff (`git diff 34899e71 3d8b2f4b -- tests | grep -E '^[-+]\s*(self\.assert|def test)'` vazio). Só o import e a montagem do `AMBIENTE` mudaram.
- Guardas: nenhuma linha de guarda (`if`, `||`, `&&`, `die`, `exit`, `return` de erro, `raise`) no diff; é preparo verde, sem mutante a declarar. O PR não precisa de mutação.
- Tamanho (H1): 0 linhas de código de produção; 8 de teste e o fragmento `changelog.d/v049-ambiente-positivo-semaforo.md`, no formato.
- Item 11 e 12 do checklist: sem teste de ausência nem falso de `git`/`gh` no diff. Com a lista positiva, o filtro `FORGE_` de `test_forge_mutante_teto.py:48` fica redundante, mas inofensivo; não vira achado.

## Sondas

## Parecer
Aprovado. Faz o que o V0 pede, sem mais: o ambiente dos dois testes do semáforo vem de lista positiva, sem herdar `FORGE_*` nem `GIT_*` de quem roda a suíte, nenhuma asserção mudou, e o CI do head está verde. Sem guarda nova, sem mutante.
