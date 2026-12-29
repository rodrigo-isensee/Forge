---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-log-check-sem-tmpdir
commit: 2796d06dec57fa2919f2d37ec79d4457f73c3591
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-29
---
# QA: v052, E900.688, registro de checks sem TMPDIR (PR 1942)

Aprovado. Os 12 testes de `tests/test_fechar_log_check.py` passam com e sem `TMPDIR` no head, e nenhuma asserção mudou.

- ci: 2796d06dec57fa2919f2d37ec79d4457f73c3591 verde

Lido em `gh pr checks 1942`: tudo em `pass` ou `skipping`, salvo o estado `bateria (espera parecer)`, pendente porque falta o parecer. A suíte inteira e a mutação são as do CI; à mão rodou só este módulo.

afrouxamento real: não. O diff muda só o preparo do ambiente de teste (o `mktemp` falso passa a ser montado no `setUp`) e o fragmento de changelog; os valores esperados e o `bin/forge-fechar` são os mesmos, e no CI, onde `/tmp` aceita escrita, o que o módulo detecta não muda. Ressalva medida: ver "Alcance do `mktemp` falso".

## Plano
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: o módulo passa com e sem `TMPDIR` | CT-01 | variável ausente, `/tmp` só de leitura | passou |
| CA-2: os três testes afetados ainda detectam defeito no fechamento | CT-02 | código de saída, linha do check, linha `subida:` | passou |
| CA-3: não conferir menos | CT-03 | asserções do módulo | passou |

Permissões, acessibilidade e E2E: não se aplicam (mudança só em teste de linha de comando).

## CT-01: módulo no head e na base
Ambiente: `/tmp` e `/var/tmp` sem escrita. A rodada sem `TMPDIR` remove também `TEMP` e `TMP`.

| Commit | com `TMPDIR` | sem `TMPDIR` |
|---|---|---|
| base `369936645a0be5df04d9ceacf4a6b5fd59ad591a` | 12 verdes | 3 falhas em 12 |
| head `2796d06dec57fa2919f2d37ec79d4457f73c3591` | 12 verdes | 12 verdes |

Vermelho antes do verde (base sem `TMPDIR`): caem `test_checks_verdes_continuam_com_run_e_job_pela_funcao_nova`, `test_fechamento_grava_uma_linha_subida_por_passo_e_a_do_6_com_merged` e `test_parada_no_passo_4_fecha_a_linha_do_4_com_rc_1`. As duas primeiras saídas mostram `mktemp: Read-only file system` e `parou no passo 1`; a terceira falha com `['1'] != ['1', '1c', '2', '3', '2b', '4']`, parada no mesmo passo. `forge-testes --vermelho` não foi usado: não há teste novo, e a falha depende da variável ausente.

## CT-02: mudança de propósito no fechamento
Em clone descartável, no head, uma mudança por vez em `bin/forge-fechar`, rodando os três testes com e sem `TMPDIR`, com o mesmo resultado nos dois modos.

| Mudança | Caem | Motivo visto |
|---|---|---|
| a saída final soma 3 ao código | os três | `3 != 0`, `3 != 0`, `4 != 1` |
| a linha do check imprime `job=?` | o da linha do check | `check bateria pass run=111 job=222` ausente |
| a linha `subida:` do passo 6 troca `MERGED` | o do fechamento com merged | listas diferem |
| a linha `subida:` grava sempre `rc 0` | o da parada no passo 4 | `['rc', '0'] != ['rc', '1']` |

Nenhuma dessas quedas vem do ambiente.

## CT-03: alcance do `mktemp` falso
O falso agora vale para todos os testes da classe e define `TMPDIR` para o `mktemp`, inclusive quando o teste passa outro. Os caminhos completos (o do arquivo do log) não mudam de lugar.

Medido: com o passo 1 alterado para `env -u TMPDIR mktemp`, a base derruba os três testes neste ambiente e o head passa. Com `/tmp` gravável, como no CI, a base não teria essa queda (leitura do código, não rodado). Nenhuma asserção do módulo cobria o local desse arquivo temporário, por isso não é achado. A cobertura equivalente em outros módulos do fechamento não foi rodada.
