---
tipo: qa
contrato: 1
pedido: release-0.50.4
branch: melhoria/v050-retro-le-pedido-grande
commit: cd7d096a1966af3aaa57f17d5de1aeafebc6d4f6
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-21
---
# QA: release-0.50.4 E3.9, PR 1634 (revalidação da volta 1: vencimento do teto em UTC)

Delta testado (`forge-check parecer delta`): `6ce873bc..cd7d096a`, em `bin/forge_erros.py` (nova `hoje()` em UTC; `teto_do_pedido()` a lê), `tests/test_forge_erros.py` e a spec de mutantes `tests/mutantes/v050-retro-le-pedido-grande.json`. O parecer anterior (E3.6, head 6ce873bc, aprovado) vale para o resto: a tabela critério → teste → resultado dele segue, e o teste do relógio mudou de `agora` para `hoje`, com o mesmo resultado.

- ci: cd7d096a1966af3aaa57f17d5de1aeafebc6d4f6 verde

`gh pr checks 1634` no head cd7d096a (o run é do mesmo sha): suíte partes 1 a 10, teto de pulados, passos, python 3.14, verificações longas, instalação, mutação (lista e as 4 specs do diff, incluso `v050-retro-le-pedido-grande.json`), árvore já provada e catraca (conferência) verdes; pendente só `bateria (espera parecer)`, que espera os pareceres.

## Critério → teste → resultado (só o delta)
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| vencimento lido em UTC, o fuso do processo não o adia | `TetoAmpliado.test_o_fuso_do_processo_nao_adia_o_vencimento` | fuso deslocado para os dois lados (+24:59 e -24:59), vencimento ontem em UTC = 1 MB, hoje = 2 MB | passa |
| teto pelas datas (21/12, 10/01 23:59, 11/01 00:00) com `hoje` fixado | `test_teto_pelas_datas` | dia do vencimento inclusivo, virada | passa |
| v049 de 1,02 MB no prazo e depois dele; limite de 2 MB e aviso a 90% | os outros testes de `TetoAmpliado` e `AvisoDeTamanho` (agora fixam `fe.hoje`) | 1.800.000, 2.000.000, 2.000.001 | passam |

`Base.setUp` fixa `fe.hoje` e o `tearDown` restaura os dois relógios: sem vazamento. O teste de fuso roda em subprocesso com `python3 -I` e `env` só com `TZ`: não depende do relógio fixado pelos outros e cobre os dois sentidos. Assinatura de `hoje()` confere com o uso nos testes.

## Vermelho antes do verde
O teste novo é o do fuso. Contra o código anterior (a troca do relógio de volta para o local, que é o defeito da sonda da revisão de segurança) ele cai nos dois fusos: `FAIL ... (fuso='AAA+24:59')` e `(fuso='AAA-24:59')`, `FAILED (failures=2)`. No head passa. `bin/forge-testes --vermelho 6ce873bc --modulos test_forge_erros` deu "prova (API ausente)=76" porque o `setUp` da base do delta não tem `hoje`: não é veredito útil para este delta, e a prova acima vale no lugar.

## Mutação
`bin/forge-mutante tests/mutantes/v050-retro-le-pedido-grande.json --base 6ce873bc` recusou: "o semáforo da máquina saiu 3 e a máquina está acima do teto: load1/nproc 1.00 no teto 0.75 ou acima. Nada foi executado" (saída, `base=6ce873bc39f62d35e8cab43bc9b4804f193b3ef2 mb=6ce873bc39f62d35e8cab43bc9b4804f193b3ef2 rev=cd7d096a1966af3aaa57f17d5de1aeafebc6d4f6`). À mão, em cópia descartável do head com `python3 -m unittest tests.test_forge_erros`, os três mutantes do delta (a inversão do `<=` em `hoje()`, a troca por `<`, a troca do relógio UTC pelo local) morreram: `FAILED (failures=11)`, `FAILED (failures=4)`, `FAILED (failures=2)`. O check do CI "mutação (specs do diff) (tests/mutantes/v050-retro-le-pedido-grande.json)" passou no head, com a ferramenta: vale como a prova da spec.

## Janela de carga
`cpu.pressure` não existe; `cpu.stat` no início: `nr_throttled 41235`, `throttled_usec 11802251682`; no fim: `nr_throttled 41246`, `throttled_usec 11803523768`. À mão rodou só o afetado (`tests.test_forge_erros`: 76 testes, OK, 1 s). A suíte é a do CI.
