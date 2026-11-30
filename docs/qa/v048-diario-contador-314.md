---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-diario-contador-314
commit: fcf9776e95140ec2044cff3ac2f287b3e91e8a07
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048-diario-contador-314 (PR 1030, E14.515, 1ª rodada)

- ci: fcf9776e95140ec2044cff3ac2f287b3e91e8a07 verde via a3b77e1b7b2167a02677ad0dcb4b0eccd005812c
- O run do head foi cancelado pelo envio dos pareceres de review e segurança (G3.7). O diff de `fcf9776e` até `a3b77e1b` toca só `docs/reviews/` e `docs/security/`. No `a3b77e1b`, `gh pr checks 1030` fechou verde: bateria, bateria (python 3.14), instalação (python 3.14), suíte 3.12 partes 1 a 5, teto de pulados, catraca e pareceres.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E14.513: o `os.posix_spawn` chamado pela biblioteca padrão não conta de novo o filho do `subprocess` | `ContadorDeTrabalhoDoCorpus.test_posix_spawn_do_subprocess_conta_um_subprocesso_e_o_direto_segue_contado` (subprocessos == 2, e não 3) | origem do evento: biblioteca padrão contra código medido | passou no head, falha na base |
| E14.513: o `os.posix_spawn` direto do código medido segue contado | o mesmo teste (o filho direto soma 1) | o filtro não engole o código medido | passou |
| Mutantes D1 e D2 morrem | `tests/mutantes/v048-diario-contador-314.json` | uma linha de guarda mudada, dois mutantes | morreram |

## Cenários e resultado real
- Diff: 4 arquivos (`tests/apoio_volta_unica.py`, `tests/test_hooks_volta_corpus.py`, a spec de mutantes e o fragmento do changelog). A única linha de guarda mudada é `if evento == "os.posix_spawn" and ...` em `tests/apoio_volta_unica.py:154`; D1 (`if False:`) e D2 (guarda sem o filtro da biblioteca) a cobrem.
- Vermelho antes do verde. `bin/forge-testes --vermelho ec7f8cf3... --modulos tests.test_hooks_volta_corpus` saiu `sem veredito` (o módulo inteiro passa de 600 s nas duas cópias; `sem veredito=1`), e isso não vale como vermelho. Refiz à mão só o teste novo, com `tests/apoio_volta_unica.py` voltado ao da base `ec7f8cf3`:
  - base: `python3 -m unittest tests.test_hooks_volta_corpus.ContadorDeTrabalhoDoCorpus.test_posix_spawn_do_subprocess_conta_um_subprocesso_e_o_direto_segue_contado` deu `AssertionError: Tuples differ: (1, 3) != (1, 2)` e `FAILED (failures=1)`.
  - head: o mesmo comando deu `Ran 1 test ... OK`.
  - Python 3.12.3. O teste usa `close_fds=False`, que no 3.12 passa por `posix_spawn`, o mesmo caminho do 3.13+. O CI do 3.14 (bateria e instalação) está verde.
- Mutantes, `bin/forge-mutante tests/mutantes/v048-diario-contador-314.json`:
  ```
  forge-mutante: pedido=v048-diario-contador-314 rev=fcf9776e9514 spec=92a481b3cb97ca109f65fb73372ccd848bf97da75025646860a575c4ea131c31
  D1 · morreu · tests/apoio_volta_unica.py:154
  D2 · morreu · tests/apoio_volta_unica.py:154
  ```
- O teste afirma `stdout == "2"`: o próprio código confere que os dois `posix_spawn` aconteceram, então o teste não passa por acidente se o caminho mudar. Sem `skip`.
- Acessibilidade, permissões e API: não se aplicam (suporte de teste interno).
