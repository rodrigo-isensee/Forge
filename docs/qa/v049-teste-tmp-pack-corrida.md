---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-teste-tmp-pack-corrida
commit: a138460e8a0f3837fcf6e47f66bd45babe42987a
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-27
---
# QA: v049, E1.4132 (PR 1837, teste da sobra do git)

Aprovado. O diff muda o auxiliar `index_pack` de `tests/test_forge_copia_tmp_pack.py` e um fragmento do changelog; nenhuma asserção dos testes que o usam mudou.

- ci: a138460e8a0f3837fcf6e47f66bd45babe42987a verde
`gh pr checks 1837` neste head: verdes as partes 1 a 10 da suíte, o teto de pulados e a instalação. O único pendente é `bateria (espera parecer)`, que aguarda o parecer.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Não falha por sorte | `test_a2_7` e `test_a2_10` repetidos | n/a | 40 rodadas, 0 falhas |
| Não falha na ordem ruim | ordem forçada, develop e PR | arquivo criado e ainda vazio | develop falha, PR passa |
| Não prova menos | diff do auxiliar | exatamente um arquivo novo, com 12 bytes | asserções dos testes iguais |

## Cenários e resultado real
Git 2.53.0, Python 3.14.4, `SANDBOX_RUNTIME` mantida no ambiente.

- **Arquivo inteiro:** `Ran 30 tests in 14.223s`, `OK`.
- **Repetição:** 40 rodadas em sequência de `test_a2_7` e `test_a2_10` (`-k test_a2_7_ -k test_a2_10_`), com a carga que a máquina já tinha: 40 com `Ran 2 tests` e `OK`, 0 falhas.
- **Carga (cgroup, `cpu.stat`; sem `cpu.pressure`):** início `usage_usec 253190261359`, `nr_throttled 534317`, `throttled_usec 84992760663`; fim `253371062848`, `534769`, `85064902561`.

### Ordem ruim forçada
Por um executor fora do repositório, sobre cópias de `git archive` da base 4609186391569abcc9a4f82e0c175447982ee6c3 e do head: o cabeçalho chega ao git 0,5 s depois e, após o `utime` do auxiliar, há 1 s de pausa, para a gravação cair antes da limpeza.

| Versão | No `utime` | Depois da pausa | Resultado |
|---|---|---|---|
| develop (base) | 0 byte | 12 bytes, idade 1 s | `test_a2_7` e `test_a2_10` falham: `'aberto pelo processo N' not found` |
| PR (head) | 12 bytes | 12 bytes, idade 259201 s | `Ran 3 tests`, `OK` (com `test_a2_2`) |

`test_a2_2`, que usa o mesmo auxiliar, passa na base também na ordem ruim: o arquivo fica por ser novo. No PR ele volta a ser envelhecido de fato.

Só o atraso do cabeçalho, sem a pausa, não reproduz a falha: a limpeza roda antes da gravação.

## O que não foi verificado
- Suíte inteira e mutação não rodaram aqui. No CI, `mutação (specs do diff)` passou sem spec no diff ("nada a provar"); os 34 mutantes citados no corpo do PR não foram reconferidos.
- Não há teste novo, então não houve `forge-testes --vermelho`; o vermelho é a linha da base na tabela acima.
- Outra versão do git além da 2.53.0 local; a do CI é coberta pela suíte do PR.
