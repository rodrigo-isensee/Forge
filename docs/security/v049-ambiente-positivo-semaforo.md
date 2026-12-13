---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-ambiente-positivo-semaforo
commit: 3d8b2f4b69245da5cb70fd57cef11d0fe6ca034f
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-10
---
# Review de segurança: v049 (PR 1399, V0 ambiente positivo dos testes do semáforo, E1.1530)

1ª rodada, head 3d8b2f4b. Li o diff inteiro contra a develop (34899e71): `tests/test_semaforo_rodada.py:21-26`, `tests/test_forge_mutante_teto.py:20-25` e o fragmento `changelog.d/v049-ambiente-positivo-semaforo.md`. Nenhum arquivo de produção, hook, workflow ou dependência muda; preparo verde sem guarda nova, sem mutante. CI do head pelo `gh pr checks 1399` (run 48680533583): suíte 1 a 10, instalação, bateria e catraca verdes; só `bateria (espera parecer)` pendente, que espera este parecer.

- ci: 3d8b2f4b69245da5cb70fd57cef11d0fe6ca034f verde

## Gatilhos
Gatilhos: ambiente herdado por testes de controle (semáforo da rodada e teto do mutante), sem mudança de produção

## Achados

## Sondas

## Detalhe dos achados
**Nenhuma asserção mudou.** O diff dos dois testes troca só o import (`sem_manutencao` por `sem_git_herdado`) e a linha de `AMBIENTE`; nenhuma linha `assert*`, método de teste nem fixture além dessa muda (0 linhas `assert` no diff).

**O ambiente não vaza FORGE_VEZ nem FORGE_ENTRADA (V0).** `AMBIENTE` agora parte de lista positiva (`PATH`, `LANG`, `LC_ALL`, `TMPDIR`) e passa por `sem_git_herdado` (`tests/ambiente_git.py:44-48`), que tira todo `GIT_*` herdado e acrescenta só as identidades e o config nulo do git; é a forma de `tests/test_mutante_vez_na_pasta.py:30`. Sondado com `FORGE_VEZ`, `FORGE_ENTRADA` e `GIT_DIR` exportados: as chaves de `AMBIENTE` nos dois módulos são só `PATH`, `LANG`, `TMPDIR`, as quatro identidades, `GIT_CONFIG_GLOBAL`/`SYSTEM` e as três chaves de manutenção; nenhum `FORGE_*` nem `GIT_DIR`. Os dois módulos rodados com essas variáveis no ambiente: 27 testes OK. A troca também fecha o `GIT_DIR` herdado de um hook, que antes passava por `{**os.environ}`.

**Observado, sem achado (fora do delta).** `tests/test_semaforo_rodada.py:139` e `:142` usam `mock.patch.dict(os.environ, ..., clear=False)` no próprio processo; `hooks/pesado.py` lê dali só `FORGE_MAQUINA` e os `FORGE_PESADO_*`, não `FORGE_VEZ` nem `FORGE_ENTRADA`, então não há vazamento pelo caminho do V0.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff e do utilitário de ambiente, sonda das chaves de `AMBIENTE`, os dois testes do delta e o CI do head. Faltam no PATH gitleaks, zizmor, semgrep e osv-scanner (lacuna); o delta não traz segredo, dependência nem workflow.
