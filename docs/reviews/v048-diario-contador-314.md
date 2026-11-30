---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-diario-contador-314
commit: fcf9776e95140ec2044cff3ac2f287b3e91e8a07
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 · E14.514 (PR 1030, 1ª rodada no head fcf9776e)

Escopo revisado: o diff de `ec7f8cf3..fcf9776e` (E14.513), 4 arquivos: `tests/apoio_volta_unica.py` (+4 linhas na guarda do `_contar`), `tests/test_hooks_volta_corpus.py` (teste novo), `tests/mutantes/v048-diario-contador-314.json` (D1, D2) e o fragmento `changelog.d/v048-diario-contador-314.md`.

## Verificação
- ci: fcf9776e95140ec2044cff3ac2f287b3e91e8a07 verde
- `gh pr checks 1030` no head fcf9776e: todos `pass`, inclusive `bateria (python 3.14)` (o diário que estava vermelho) e as cinco partes da `suíte (python 3.12)`.
- Teste afetado, local (Python 3.12.3): `python3 -m unittest tests.test_hooks_volta_corpus.ContadorDeTrabalhoDoCorpus` · 14 testes, OK.
- Mutantes declarados: `bin/forge-mutante tests/mutantes/v048-diario-contador-314.json` · D1 morreu, D2 morreu (`tests/apoio_volta_unica.py:154`). Uma linha de guarda mudada, dois mutantes que cobrem os dois ramos (a guarda desligada conta em dobro; a guarda sem o filtro de origem esconde o `posix_spawn` direto).

## Leitura
1. Faz o que o pedido pede: a guarda ignora só o evento `os.posix_spawn` cujo chamador imediato (`sys._getframe(1)`) está na biblioteca padrão; o `subprocess` sempre audita `subprocess.Popen` antes de `_posix_spawn` no `_execute_child`, então o filho segue contado uma vez. O `posix_spawn` direto do código medido tem chamador fora da biblioteca e segue contado. É o mesmo critério de origem que o `_sono` já usa (mesmo `_biblioteca`, só subido de lugar), sem mecanismo novo.
2. A medida do corpus no 3.12 não muda: lá o `subprocess` com `close_fds` padrão sai por `_fork_exec`, que não dispara `os.posix_spawn`; o CI 3.12 verde confirma.
3. O teste reproduz os dois eventos no 3.12 com `close_fds=False` e afirma a pré-condição (os dois filhos saíram por `os.posix_spawn`, `stdout == "2"`), então não fica verde por não exercitar o caminho. Ambiente limpo (`PATH` fixo e as variáveis do contador); a falta de `-I` está justificada, porque o `sitecustomize` do contador entra pelo `PYTHONPATH`, que o `-I` ignora, como no teste vizinho.
4. O `sys._getframe(1)` só é avaliado no evento `os.posix_spawn` (curto-circuito), que sempre tem um quadro Python chamador; sem risco de `ValueError` nos outros eventos.
5. Tamanho: 4 linhas na guarda, um comportamento (H1 dentro do teto). Commit único em Conventional Commits, com a etapa citada; fragmento do changelog presente.

## Sondas

## Parecer
Aprovado. A correção é mínima, usa o critério de origem que o contador já tinha para o `time.sleep`, não esconde subprocesso do código medido (D2 prova) e não muda a contagem do 3.12. CI do head verde, inclusive no 3.14.
